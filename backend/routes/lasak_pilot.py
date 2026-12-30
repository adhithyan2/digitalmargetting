"""LASAK pilot APIs (Increment 8 analytics; Increment 11 backups).

Coordinator registration (app.py):
    from routes.lasak_pilot import lasak_pilot_bp
    app.register_blueprint(lasak_pilot_bp, url_prefix='/api/lasak')

Contracts:
- POST /analytics/events {eventType|event_type, entityType, entityId,
  metadata} — student only, always recorded for the JWT student (a
  body student_id that disagrees is 403). Only FRONTEND_EVENT_TYPES
  (video_completed, tutor_used) are client-emittable; completions are
  server-authoritative. 201 {recorded: true}; 503 when the
  lasak_analytics_events table is absent (pre-migration-0009); 429 past
  ANALYTICS_RATE_LIMIT_PER_MINUTE (default 60, per student, in-memory
  — pilot scale; move to Redis limiter if multi-instance).
- GET /admin/analytics/funnel?from=YYYY-MM-DD&to=YYYY-MM-DD — platform
  admin only. 503 {analyticsAvailable: false} pre-0009 rather than
  fabricated zeros.
- Admin backup/restore (platform admin only; 401 anon, 403 any
  non-admin role incl. student/staff). Archives live in BACKUP_DIR
  (env LASAK_BACKUP_DIR, default backend/backups) and are created /
  verified / restored by scripts/backup_restore.py against the
  configured SQLALCHEMY_DATABASE_URI only -- there is deliberately
  no way to target another database or path through this API, and
  responses never contain filesystem paths or DB credentials:
  - GET  /admin/backup/status   -> {dialect, backupDirConfigured,
    pgBinariesAvailable (bool for Postgres, null otherwise),
    archives: count}
  - POST /admin/backup          -> 201 {filename, kind, size,
    createdAt, database?} (database name only, Postgres only)
  - GET  /admin/backup/archives -> [{filename, kind, size,
    createdAt}] newest first, known archive patterns only
  - POST /admin/backup/verify {filename} -> {valid, filename, kind,
    createdAt, database?}; filename must be a plain archive basename
    inside BACKUP_DIR (traversal/unknown names are 400, absent 404)
  - POST /admin/backup/restore {filename, confirm,
    allowDifferentDatabase} -> {restored: true, filename}. Requires
    confirm == 'RESTORE' exactly (else 400). The archive checksum /
    manifest is verified BEFORE anything is applied; a Postgres dump
    from a differently-named database additionally requires
    allowDifferentDatabase=true. SQLite restore overwrites the live
    DB file + uploads (force semantics) only after verify+confirm.
    WARNING: restore replaces live data. Stop the app / use a
    maintenance window first; in-flight requests and pooled
    connections are not coordinated beyond disposing this process's
    SQLAlchemy engine before applying the restore.
"""
import importlib.util
import os
import re
import sys
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from urllib.parse import unquote

from flask import Blueprint, current_app, jsonify, request

from authz import current_identity, current_role, current_user_id, \
    is_admin_role
from lasak_analytics import (
    ALLOWED_EVENT_TYPES, FRONTEND_EVENT_TYPES, AnalyticsUnavailable,
    funnel_stats, record_event,
)
from models import Student

lasak_pilot_bp = Blueprint('lasak_pilot', __name__)

_hits = defaultdict(deque)
_hits_lock = threading.Lock()


def _error(message, status=400, **extra):
    payload = {'error': message}
    payload.update(extra)
    return jsonify(payload), status


def _rate_limited(student_id):
    limit = int(current_app.config.get(
        'ANALYTICS_RATE_LIMIT_PER_MINUTE', 60) or 60)
    now = time.monotonic()
    with _hits_lock:
        bucket = _hits[student_id]
        while bucket and bucket[0] <= now - 60:
            bucket.popleft()
        if len(bucket) >= limit:
            return True
        bucket.append(now)
        return False


@lasak_pilot_bp.route('/analytics/events', methods=['POST'])
def post_analytics_event():
    if current_identity() is None:
        return _error('Authentication required', 401)
    if current_role() != 'student':
        return _error('Student account required', 403)
    student = Student.query.get(current_user_id())
    if not student or (student.role or 'student') != 'student':
        return _error('Student not found', 404)
    if (student.status or 'active') != 'active':
        return _error('Account is inactive', 403)
    data = request.get_json(silent=True) or {}
    claimed = data.get('student_id', data.get('studentId'))
    if claimed is not None:
        try:
            claimed = int(claimed)
        except (TypeError, ValueError):
            return _error('Invalid student_id', 400)
        if claimed != student.id:
            return _error('Students may only record their own events', 403)
    event_type = data.get('eventType') or data.get('event_type')
    if event_type not in ALLOWED_EVENT_TYPES:
        return _error('Unknown event type', 400,
                      allowed=sorted(FRONTEND_EVENT_TYPES))
    if event_type not in FRONTEND_EVENT_TYPES:
        return _error('Event type is server-recorded only', 403,
                      allowed=sorted(FRONTEND_EVENT_TYPES))
    if _rate_limited(student.id):
        return _error('Too many analytics events; slow down', 429)
    recorded = record_event(
        student.id, event_type,
        entity_type=data.get('entityType') or data.get('entity_type'),
        entity_id=data.get('entityId', data.get('entity_id')),
        metadata=data.get('metadata') or {})
    if not recorded:
        return _error('Analytics storage unavailable', 503,
                      analyticsAvailable=False, recorded=False)
    return jsonify({'recorded': True, 'eventType': event_type}), 201


@lasak_pilot_bp.route('/admin/analytics/funnel', methods=['GET'])
def admin_analytics_funnel():
    if current_identity() is None:
        return _error('Authentication required', 401)
    if not is_admin_role(current_role()):
        return _error('Admin account required', 403)
    try:
        stats = funnel_stats(date_from=request.args.get('from'),
                             date_to=request.args.get('to'))
    except ValueError as exc:
        return _error(f'Invalid date range: {exc}', 400)
    except AnalyticsUnavailable as exc:
        return _error(str(exc), 503, analyticsAvailable=False)
    return jsonify(stats), 200


# --- Admin backup / restore (Increment 11) ------------------------------
#
# scripts/ is not a package, so the backup module is loaded once from
# its file path and cached. That keeps a single implementation shared
# by the CLI and this API instead of duplicating checksum/manifest
# logic in the routes layer.

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_backup_module = None
_backup_module_lock = threading.Lock()

# Only archives this platform creates are listable/restorable via the
# API; anything else in BACKUP_DIR is ignored (and unrestorable).
_ARCHIVE_RE = re.compile(
    r'^lasak-(?:backup-\d{8}-\d{6}\.tar\.gz|pg-\d{8}-\d{6}\.dump)$')


def _backup():
    global _backup_module
    if _backup_module is None:
        with _backup_module_lock:
            if _backup_module is None:
                path = os.path.join(
                    _BACKEND_DIR, 'scripts', 'backup_restore.py')
                spec = importlib.util.spec_from_file_location(
                    'lasak_backup_restore', path)
                module = importlib.util.module_from_spec(spec)
                sys.modules.setdefault('lasak_backup_restore', module)
                spec.loader.exec_module(module)
                _backup_module = module
    return _backup_module


def _require_admin():
    """Error response for anon/non-admin callers, else None."""
    if current_identity() is None:
        return _error('Authentication required', 401)
    if not is_admin_role(current_role()):
        return _error('Admin account required', 403)
    return None


def _backup_dir():
    configured = current_app.config.get('BACKUP_DIR')
    if configured:
        return str(configured)
    env_dir = os.environ.get('LASAK_BACKUP_DIR')
    if env_dir:
        return env_dir
    return None


def _database_uri():
    return str(current_app.config.get('SQLALCHEMY_DATABASE_URI') or '')


def _dialect(uri):
    scheme = uri.split('://', 1)[0].lower() if '://' in uri else ''
    if scheme.startswith('postgres'):
        return 'postgresql'
    if scheme.startswith('sqlite'):
        return 'sqlite'
    return scheme or 'unknown'


def _sqlite_path(uri):
    """Filesystem path for a sqlite URI, or None if in-memory."""
    if not uri.startswith('sqlite:///'):
        return None
    remainder = unquote(uri[len('sqlite:///'):].split('?', 1)[0])
    if not remainder or remainder == ':memory:':
        return None
    if remainder.startswith('/'):
        return remainder  # sqlite:////abs/path
    # Relative SQLite paths resolve against the Flask instance dir
    # (Flask-SQLAlchemy 3 behaviour).
    return os.path.join(current_app.instance_path, remainder)


def _uploads_dir():
    """Local uploads to include in a SQLite backup, or None.

    With S3 storage the local tree is not authoritative (rely on
    bucket versioning), so it is excluded rather than backing up a
    stale copy. LASAK_UPLOAD_DIR wins when configured; otherwise the
    CLI default backend/uploads (which contains lasak/<student>/...).
    """
    backend = str(current_app.config.get('STORAGE_BACKEND')
                  or '').lower()
    if backend == 's3' or (not backend
                           and current_app.config.get('S3_BUCKET')):
        return None
    configured = current_app.config.get('LASAK_UPLOAD_DIR')
    if configured:
        return str(configured)
    default = os.path.join(_BACKEND_DIR, 'uploads')
    return default if os.path.isdir(default) else None


def _archive_kind(filename):
    return 'postgres' if filename.endswith('.dump') \
        else 'sqlite+uploads'


def _archive_entry(backup_dir, filename):
    path = os.path.join(backup_dir, filename)
    stat = os.stat(path)
    return {
        'filename': filename,
        'kind': _archive_kind(filename),
        'size': stat.st_size,
        'createdAt': datetime.fromtimestamp(
            stat.st_mtime, tz=timezone.utc).isoformat(),
        '_mtime': stat.st_mtime,
    }


def _list_archives(backup_dir):
    if not backup_dir or not os.path.isdir(backup_dir):
        return []
    entries = []
    for filename in os.listdir(backup_dir):
        if not _ARCHIVE_RE.match(filename):
            continue
        if not os.path.isfile(os.path.join(backup_dir, filename)):
            continue
        entries.append(_archive_entry(backup_dir, filename))
    entries.sort(key=lambda e: (e['_mtime'], e['filename']),
                 reverse=True)
    for entry in entries:
        del entry['_mtime']
    return entries


def _resolve_archive(filename):
    """(path, error_response): validate an API-supplied filename.

    Must be a plain known-pattern basename resolving inside
    BACKUP_DIR (symlinks escaping the directory are rejected too).
    """
    backup_dir = _backup_dir()
    if not backup_dir:
        return None, _error('Backup directory is not configured', 503)
    if not isinstance(filename, str) or not filename or \
            filename != os.path.basename(filename) or \
            not _ARCHIVE_RE.match(filename):
        return None, _error('Invalid archive filename', 400)
    path = os.path.join(backup_dir, filename)
    real_dir = os.path.realpath(backup_dir)
    if os.path.dirname(os.path.realpath(path)) != real_dir:
        return None, _error('Invalid archive filename', 400)
    if not os.path.isfile(path):
        return None, _error('Archive not found', 404)
    return path, None


def _backup_error_response(exc):
    """Map BackupError to 503 (server/tooling) or 400 (archive)."""
    message = str(exc)
    server_side = ('LASAK_PG_BIN_DIR' in message
                   or 'database file not found' in message
                   or 'not a Postgres URL' in message)
    return _error(message, 503 if server_side else 400)


def _dispose_engine():
    """Drop pooled connections before replacing live data."""
    try:
        from models import db
        db.session.remove()
        db.engine.dispose()
    except Exception:  # never block a verified restore on cleanup
        current_app.logger.exception(
            'engine dispose before backup restore failed')


@lasak_pilot_bp.route('/admin/backup/status', methods=['GET'])
def admin_backup_status():
    denied = _require_admin()
    if denied is not None:
        return denied
    dialect = _dialect(_database_uri())
    backup_dir = _backup_dir()
    return jsonify({
        'dialect': dialect,
        'backupDirConfigured': bool(backup_dir),
        'pgBinariesAvailable': (
            _backup().postgres_binaries_available()
            if dialect == 'postgresql' else None),
        'archives': len(_list_archives(backup_dir)),
    }), 200


@lasak_pilot_bp.route('/admin/backup', methods=['POST'])
def admin_backup_create():
    denied = _require_admin()
    if denied is not None:
        return denied
    backup_dir = _backup_dir()
    if not backup_dir:
        return _error('Backup directory is not configured', 503)
    uri = _database_uri()
    dialect = _dialect(uri)
    backup = _backup()
    try:
        if dialect == 'postgresql':
            archive = backup.backup_postgres(uri, backup_dir)
            manifest = backup.verify_postgres_archive(archive)
            database = manifest.get('database')
            created_at = manifest.get('created_at')
        elif dialect == 'sqlite':
            db_path = _sqlite_path(uri)
            if not db_path:
                return _error(
                    'Cannot back up an in-memory SQLite database', 503)
            archive = backup.backup_sqlite(
                db_path, _uploads_dir(), backup_dir)
            database = None
            created_at = None
        else:
            return _error(
                f'Backup is not supported for dialect {dialect}', 503)
    except backup.BackupError as exc:
        return _backup_error_response(exc)
    except OSError:
        current_app.logger.exception('admin backup failed')
        return _error('Backup failed due to a filesystem error', 503)
    filename = os.path.basename(archive)
    entry = _archive_entry(backup_dir, filename)
    payload = {
        'filename': filename,
        'kind': entry['kind'],
        'size': entry['size'],
        'createdAt': created_at or entry['createdAt'],
    }
    if database:
        payload['database'] = database
    return jsonify(payload), 201


@lasak_pilot_bp.route('/admin/backup/archives', methods=['GET'])
def admin_backup_archives():
    denied = _require_admin()
    if denied is not None:
        return denied
    return jsonify(_list_archives(_backup_dir())), 200


@lasak_pilot_bp.route('/admin/backup/verify', methods=['POST'])
def admin_backup_verify():
    denied = _require_admin()
    if denied is not None:
        return denied
    data = request.get_json(silent=True) or {}
    path, error = _resolve_archive(data.get('filename'))
    if error is not None:
        return error
    backup = _backup()
    try:
        manifest = backup.verify_archive(path)
    except backup.BackupError as exc:
        return _backup_error_response(exc)
    filename = os.path.basename(path)
    payload = {
        'valid': True,
        'filename': filename,
        'kind': manifest.get('kind') or _archive_kind(filename),
        'createdAt': manifest.get('created_at'),
    }
    if manifest.get('database'):
        payload['database'] = manifest['database']
    return jsonify(payload), 200


@lasak_pilot_bp.route('/admin/backup/restore', methods=['POST'])
def admin_backup_restore():
    """Restore an archive into the configured database.

    Replaces live data: stop the app / use a maintenance window.
    The archive is verified before the engine is disposed or any
    data is touched, and only the configured database is targeted.
    """
    denied = _require_admin()
    if denied is not None:
        return denied
    data = request.get_json(silent=True) or {}
    if data.get('confirm') != 'RESTORE':
        return _error(
            "Restore replaces live data; pass confirm='RESTORE' "
            'to proceed (stop the app / use a maintenance window '
            'first)', 400)
    path, error = _resolve_archive(data.get('filename'))
    if error is not None:
        return error
    filename = os.path.basename(path)
    uri = _database_uri()
    dialect = _dialect(uri)
    if filename.endswith('.dump') and dialect != 'postgresql':
        return _error(
            'Postgres archive cannot be restored into a '
            f'{dialect} database', 400)
    if filename.endswith('.tar.gz') and dialect != 'sqlite':
        return _error(
            'SQLite archive cannot be restored into a '
            f'{dialect} database', 400)
    backup = _backup()
    try:
        # Verify BEFORE disposing connections or touching live data.
        backup.verify_archive(path)
        if dialect == 'postgresql':
            _dispose_engine()
            backup.restore_postgres(
                uri, path,
                allow_different_database=bool(
                    data.get('allowDifferentDatabase')))
        else:
            db_path = _sqlite_path(uri)
            if not db_path:
                return _error(
                    'Cannot restore into an in-memory SQLite '
                    'database', 503)
            _dispose_engine()
            # Force overwrite only here: verify + explicit RESTORE
            # confirmation have both already passed.
            backup.restore_sqlite(
                path, db_path, _uploads_dir(), force=True)
    except backup.BackupError as exc:
        return _backup_error_response(exc)
    except OSError:
        current_app.logger.exception('admin backup restore failed')
        return _error('Restore failed due to a filesystem error', 503)
    return jsonify({'restored': True, 'filename': filename}), 200
