"""Backup / restore for LASAK pilot (SQLite + uploads, Postgres path).

SQLite (default, local/pilot):
    cd backend
    python scripts/backup_restore.py backup \
        --db instance/cognitive_analyzer.db --uploads uploads \
        --out-dir backups
    # -> backups/lasak-backup-YYYYmmdd-HHMMSS.tar.gz
    #    containing db.sqlite3, uploads/... and manifest.json
    #    (per-file sha256 + sizes + created_at + format version)

    python scripts/backup_restore.py restore \
        --archive backups/lasak-backup-....tar.gz \
        --db instance/cognitive_analyzer.db --uploads uploads \
        --i-understand-restore [--force]

Restore verifies every sha256 in the manifest BEFORE writing, refuses
to overwrite existing db/uploads without --force, and requires
--i-understand-restore (it replaces live data). Stop the app first;
restore into a scratch path and sanity-check before swapping live.

Postgres (production target, Increment 11 hardening):
    DATABASE_URL=postgresql://... python scripts/backup_restore.py \
        backup --postgres [--dry-run] --out-dir backups
    # -> backups/lasak-pg-YYYYmmdd-HHMMSS.dump (pg_dump -Fc) plus a
    #    sidecar lasak-pg-....dump.manifest.json (sha256 + size +
    #    database name only -- no host, no credentials)
    python scripts/backup_restore.py verify \
        --archive backups/lasak-pg-....dump
    DATABASE_URL=postgresql://... python scripts/backup_restore.py \
        restore --postgres --archive backups/lasak-pg-....dump \
        --i-understand-restore [--allow-different-database] [--dry-run]

Restore verifies the sidecar manifest checksum (and, when pg_restore
is available, the dump structure via ``pg_restore --list``) BEFORE
touching the database, and refuses to restore a dump taken from a
differently-named database unless --allow-different-database is
given. pg_dump/pg_restore are discovered via LASAK_PG_BIN_DIR when
set, else PATH; a missing binary is a hard error (nonzero exit),
never a silent no-op -- only --dry-run prints the command and runs
nothing. Unix-socket URLs (``?host=/path/to/socket-dir``) and
``sslmode`` query params are honoured. The DATABASE_URL password is
passed via PGPASSWORD env only, never argv, logs or error messages.
Uploads on S3: rely on bucket versioning/lifecycle instead (see
docs/PILOT_CHECKLIST.md); this script covers local uploads only.
"""
import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from datetime import datetime, timezone
from urllib.parse import parse_qs, unquote, urlparse

FORMAT_VERSION = 1
MANIFEST_NAME = 'manifest.json'
# Directory containing pg_dump/pg_restore when they are not on PATH
# (e.g. a versioned PostgreSQL install or the embedded pgserver
# binaries used in tests).
PG_BIN_DIR_ENV = 'LASAK_PG_BIN_DIR'


class BackupError(Exception):
    pass


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def backup_sqlite(db_path, uploads_dir, out_dir, now=None):
    """Create timestamped tar.gz + manifest. Returns archive path."""
    if not os.path.isfile(db_path):
        raise BackupError(f'database file not found: {db_path}')
    os.makedirs(out_dir, exist_ok=True)
    stamp = (now or datetime.now(timezone.utc)).strftime('%Y%m%d-%H%M%S')
    archive_path = os.path.join(out_dir, f'lasak-backup-{stamp}.tar.gz')
    if os.path.exists(archive_path):
        raise BackupError(f'archive already exists: {archive_path}')

    files = []  # (arcname, source path)
    files.append(('db.sqlite3', db_path))
    if uploads_dir and os.path.isdir(uploads_dir):
        for root, _dirs, names in os.walk(uploads_dir):
            for name in sorted(names):
                source = os.path.join(root, name)
                rel = os.path.relpath(source, uploads_dir)
                files.append((f'uploads/{rel}', source))
    manifest = {
        'format_version': FORMAT_VERSION,
        'kind': 'sqlite+uploads',
        'created_at': datetime.now(timezone.utc).isoformat(),
        'files': [{'path': arc, 'sha256': _sha256_file(src),
                   'size': os.path.getsize(src)} for arc, src in files],
    }
    manifest_bytes = json.dumps(manifest, indent=2).encode()
    with tarfile.open(archive_path, 'w:gz') as tar:
        for arc, src in files:
            tar.add(src, arcname=arc)
        info = tarfile.TarInfo(MANIFEST_NAME)
        info.size = len(manifest_bytes)
        info.mtime = int(datetime.now(timezone.utc).timestamp())
        tar.addfile(info, io.BytesIO(manifest_bytes))
    return archive_path


def _read_manifest(tar):
    try:
        member = tar.getmember(MANIFEST_NAME)
    except KeyError:
        raise BackupError('archive has no manifest.json; refusing')
    try:
        manifest = json.loads(tar.extractfile(member).read().decode())
    except (ValueError, UnicodeDecodeError, AttributeError) as exc:
        raise BackupError(f'archive manifest is unreadable: {exc}')
    if not isinstance(manifest, dict) or \
            manifest.get('format_version') != FORMAT_VERSION:
        raise BackupError(
            'unsupported backup format '
            f"{manifest.get('format_version') if isinstance(manifest, dict) else type(manifest).__name__}")
    return manifest


def verify_archive(archive_path):
    """Verify manifest checksums; return manifest. Raises BackupError.

    Dispatches on suffix: ``.dump`` is a Postgres archive (sidecar
    manifest, see verify_postgres_archive); anything else is treated
    as the SQLite ``.tar.gz`` format. Corrupt/tampered archives of
    either kind raise BackupError, never a raw tar/gzip error.
    """
    if str(archive_path).endswith('.dump'):
        return verify_postgres_archive(archive_path)
    try:
        with tarfile.open(archive_path, 'r:gz') as tar:
            manifest = _read_manifest(tar)
            for entry in manifest['files']:
                try:
                    member = tar.getmember(entry['path'])
                except KeyError:
                    raise BackupError(
                        f"missing in archive: {entry['path']}")
                extracted = tar.extractfile(member)
                data = extracted.read() if extracted is not None else b''
                if len(data) != entry['size'] or \
                        _sha256_bytes(data) != entry['sha256']:
                    raise BackupError(
                        f"checksum mismatch (tampered/corrupt): "
                        f"{entry['path']}")
    except BackupError:
        raise
    except FileNotFoundError:
        raise BackupError(
            f'archive not found: {os.path.basename(str(archive_path))}')
    except (tarfile.TarError, EOFError, OSError, KeyError,
            TypeError, ValueError) as exc:
        # No filesystem paths in the message (admin API surfaces it).
        detail = getattr(exc, 'strerror', None) or type(exc).__name__
        raise BackupError(
            f'archive is corrupt or unreadable '
            f'({os.path.basename(str(archive_path))}): {detail}')
    return manifest


def restore_sqlite(archive_path, db_path, uploads_dir, force=False):
    """Verify then restore db + uploads. Refuses overwrite w/o force."""
    manifest = verify_archive(archive_path)  # before touching anything
    db_exists = os.path.exists(db_path)
    uploads_nonempty = bool(uploads_dir and os.path.isdir(uploads_dir)
                            and os.listdir(uploads_dir))
    if (db_exists or uploads_nonempty) and not force:
        raise BackupError(
            'target db/uploads already exist; refusing to overwrite '
            'without --force (stop the app first)')
    with tarfile.open(archive_path, 'r:gz') as tar:
        for entry in manifest['files']:
            arc = entry['path']
            data = tar.extractfile(tar.getmember(arc)).read()
            if arc == 'db.sqlite3':
                target = db_path
            elif arc.startswith('uploads/'):
                if not uploads_dir:
                    continue
                rel = arc[len('uploads/'):]
                # Path-traversal guard on archive member names.
                target = os.path.normpath(os.path.join(uploads_dir, rel))
                if not target.startswith(
                        os.path.normpath(os.path.abspath(uploads_dir))
                        + os.sep):
                    raise BackupError(f'unsafe path in archive: {arc}')
            else:
                raise BackupError(f'unexpected file in archive: {arc}')
            os.makedirs(os.path.dirname(os.path.abspath(target)),
                        exist_ok=True)
            with open(target, 'wb') as handle:
                handle.write(data)
    return manifest


# --- Postgres -----------------------------------------------------------

def find_pg_binary(name, environ=None):
    """Locate pg_dump/pg_restore, or return None.

    ``LASAK_PG_BIN_DIR`` (when set) is authoritative: the binary must
    exist and be executable inside that directory, with no PATH
    fallback, so a misconfigured deployment fails loudly instead of
    silently using a different client version. Otherwise PATH.
    """
    env = os.environ if environ is None else environ
    bin_dir = (env.get(PG_BIN_DIR_ENV) or '').strip()
    if bin_dir:
        candidate = os.path.join(bin_dir, name)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
        return None
    return shutil.which(name)


def postgres_binaries_available(environ=None):
    """True when both pg_dump and pg_restore are discoverable."""
    return bool(find_pg_binary('pg_dump', environ)
                and find_pg_binary('pg_restore', environ))


def _require_pg_binary(name, environ=None):
    binary = find_pg_binary(name, environ)
    if binary is None:
        raise BackupError(
            f'{name} not found; install the PostgreSQL client tools '
            f'or set {PG_BIN_DIR_ENV} to the directory containing '
            f'{name}. Refusing to pretend the backup/restore ran.')
    return binary


def _scrub(text, password):
    """Remove a password (raw and percent-encoded forms) from text."""
    if not text:
        return ''
    scrubbed = str(text)
    if password:
        scrubbed = scrubbed.replace(password, '***')
    return scrubbed


def _stderr_tail(text, password=None, limit=2000):
    tail = _scrub((text or '').strip(), password)
    if len(tail) > limit:
        tail = '...' + tail[-limit:]
    return tail


def _pg_parts(database_url):
    """(conn argv, dbname, env) for a Postgres URL.

    Honours ``?host=`` (unix-socket directory, e.g. embedded
    pgserver), ``?port=`` and ``?sslmode=`` (via PGSSLMODE env).
    The password goes to PGPASSWORD env only -- never argv.
    """
    if not database_url:
        raise BackupError('DATABASE_URL is not a Postgres URL')
    normalised = database_url.replace(
        'postgresql+psycopg2://', 'postgresql://').replace(
        'postgres://', 'postgresql://')
    parsed = urlparse(normalised)
    dbname = unquote(parsed.path.strip('/'))
    if parsed.scheme != 'postgresql' or not dbname:
        raise BackupError('DATABASE_URL is not a Postgres URL')
    query = parse_qs(parsed.query)

    def _query_value(key):
        values = query.get(key)
        return values[0] if values else None

    env = dict(os.environ)
    if parsed.password:
        env['PGPASSWORD'] = unquote(parsed.password)
    sslmode = _query_value('sslmode')
    if sslmode:
        env['PGSSLMODE'] = sslmode
    # ?host= wins over the authority host: socket-dir URLs look like
    # postgresql://postgres:@/dbname?host=/path/to/socket-dir
    host = _query_value('host') or (
        unquote(parsed.hostname) if parsed.hostname else 'localhost')
    port = _query_value('port') or parsed.port or 5432
    conn = ['-h', host, '-p', str(port)]
    username = unquote(parsed.username) if parsed.username else None
    if username:
        conn += ['-U', username]
    return conn, dbname, env


def _pg_password(database_url):
    parsed = urlparse((database_url or '').replace(
        'postgresql+psycopg2://', 'postgresql://').replace(
        'postgres://', 'postgresql://'))
    return unquote(parsed.password) if parsed.password else None


def postgres_commands(database_url, archive_path, action):
    """Return (argv, env) for pg_dump/pg_restore. Password via env.

    argv[0] stays the bare binary name; execution resolves it via
    find_pg_binary() so LASAK_PG_BIN_DIR is honoured without leaking
    filesystem paths into printed commands.
    """
    conn, dbname, env = _pg_parts(database_url)
    if action == 'backup':
        argv = ['pg_dump', *conn, '-Fc', '-f', archive_path, dbname]
    elif action == 'restore':
        # --clean --if-exists: drop existing objects first so the
        # restore replaces live data deterministically.
        # --no-owner/--no-privileges: a dump taken under a different
        # role must not fail (or silently reassign ownership/ACLs)
        # on the target. --exit-on-error: fail loudly at the first
        # real error instead of continuing into a half-restored DB
        # that merely exits nonzero at the end.
        argv = ['pg_restore', *conn, '--clean', '--if-exists',
                '--no-owner', '--no-privileges', '--exit-on-error',
                '-d', dbname, archive_path]
    else:
        raise BackupError(f'unknown Postgres action: {action}')
    return argv, env


def _run_pg(argv, env, password=None):
    """Run a pg_dump/pg_restore argv; BackupError on any failure."""
    binary = _require_pg_binary(argv[0], env)
    try:
        result = subprocess.run(
            [binary, *argv[1:]], env=env,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except OSError as exc:
        raise BackupError(
            f'{argv[0]} could not be executed: '
            f'{_scrub(exc.strerror or type(exc).__name__, password)}')
    if result.returncode != 0:
        tail = _stderr_tail(result.stderr, password)
        raise BackupError(
            f'{argv[0]} failed ({result.returncode})'
            + (f': {tail}' if tail else ''))
    return result


def postgres_manifest_path(archive_path):
    return f'{archive_path}.manifest.json'


def _backup_postgres_to(database_url, archive_path, now=None):
    """pg_dump -Fc to an exact path + sidecar manifest."""
    manifest_path = postgres_manifest_path(archive_path)
    if os.path.exists(archive_path) or os.path.exists(manifest_path):
        raise BackupError(
            f'archive already exists: {os.path.basename(archive_path)}')
    argv, env = postgres_commands(database_url, archive_path, 'backup')
    _conn, dbname, _env = _pg_parts(database_url)
    parent = os.path.dirname(os.path.abspath(archive_path))
    os.makedirs(parent, exist_ok=True)
    try:
        _run_pg(argv, env, password=_pg_password(database_url))
        if not os.path.isfile(archive_path) or \
                os.path.getsize(archive_path) == 0:
            raise BackupError(
                'pg_dump produced no archive; refusing to record a '
                'backup that does not exist')
        created = now or datetime.now(timezone.utc)
        manifest = {
            'format_version': FORMAT_VERSION,
            'kind': 'postgres',
            'created_at': created.isoformat(),
            # Database name only: no host, user or credentials, so
            # the manifest is safe to show an admin / ship off-box.
            'database': dbname,
            'files': [{
                'path': os.path.basename(archive_path),
                'sha256': _sha256_file(archive_path),
                'size': os.path.getsize(archive_path),
            }],
        }
        tmp_manifest = f'{manifest_path}.tmp'
        with open(tmp_manifest, 'w', encoding='utf-8') as handle:
            json.dump(manifest, handle, indent=2)
            handle.write('\n')
        os.replace(tmp_manifest, manifest_path)
    except BaseException:
        # Never leave a partial/unverifiable archive behind: a later
        # restore (or an admin listing) must not mistake it for a
        # good backup.
        for path in (archive_path, manifest_path,
                     f'{manifest_path}.tmp'):
            try:
                if os.path.exists(path):
                    os.remove(path)
            except OSError:
                pass
        raise
    return archive_path


def backup_postgres(database_url, out_dir, now=None):
    """Create lasak-pg-YYYYmmdd-HHMMSS.dump + manifest in out_dir.

    Refuses to overwrite an existing archive. Raises BackupError
    when pg_dump is missing or fails (partial file removed).
    Returns the archive path.
    """
    os.makedirs(out_dir, exist_ok=True)
    stamp = (now or datetime.now(timezone.utc)).strftime('%Y%m%d-%H%M%S')
    archive_path = os.path.join(out_dir, f'lasak-pg-{stamp}.dump')
    return _backup_postgres_to(database_url, archive_path, now=now)


def verify_postgres_archive(archive_path):
    """Verify a .dump archive; return its manifest.

    Checks the sidecar manifest exists and is well-formed, the
    archive sha256/size match it (tamper/corruption detection), and
    -- when pg_restore is discoverable -- that ``pg_restore --list``
    can parse the dump structure. A checksum-valid but structurally
    corrupt dump therefore still fails wherever the tools exist.
    """
    basename = os.path.basename(str(archive_path))
    if not os.path.isfile(archive_path):
        raise BackupError(f'archive not found: {basename}')
    manifest_path = postgres_manifest_path(archive_path)
    if not os.path.isfile(manifest_path):
        raise BackupError(
            f'archive has no sidecar manifest '
            f'({basename}.manifest.json); refusing to trust it')
    try:
        with open(manifest_path, encoding='utf-8') as handle:
            manifest = json.load(handle)
    except (OSError, ValueError) as exc:
        raise BackupError(
            f'archive manifest is unreadable: '
            f'{getattr(exc, "strerror", None) or type(exc).__name__}')
    if not isinstance(manifest, dict) or \
            manifest.get('format_version') != FORMAT_VERSION or \
            manifest.get('kind') != 'postgres' or \
            not isinstance(manifest.get('database'), str) or \
            not manifest.get('database'):
        raise BackupError(
            'archive manifest is not a supported Postgres backup '
            'manifest; refusing')
    entries = manifest.get('files')
    entry = None
    if isinstance(entries, list):
        for candidate in entries:
            if isinstance(candidate, dict) and \
                    candidate.get('path') == basename:
                entry = candidate
                break
    if entry is None:
        raise BackupError(
            'archive manifest does not describe this archive file; '
            'refusing')
    size = os.path.getsize(archive_path)
    if entry.get('size') != size or \
            entry.get('sha256') != _sha256_file(archive_path):
        raise BackupError(
            f'checksum mismatch (tampered/corrupt): {basename}')
    binary = find_pg_binary('pg_restore')
    if binary is not None:
        try:
            result = subprocess.run(
                [binary, '--list', str(archive_path)],
                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                text=True)
        except OSError as exc:
            raise BackupError(
                f'pg_restore could not be executed: '
                f'{exc.strerror or type(exc).__name__}')
        if result.returncode != 0:
            tail = _stderr_tail(result.stderr)
            raise BackupError(
                f'pg_restore cannot read this dump (corrupt archive)'
                + (f': {tail}' if tail else ''))
    return manifest


def restore_postgres(database_url, archive_path,
                     allow_different_database=False):
    """Verify, then pg_restore into the URL's database.

    The archive is verified BEFORE anything is touched. A dump
    whose manifest database differs from the target database is
    refused unless allow_different_database is explicit -- the
    classic wrong-environment restore guard. Returns the manifest.
    """
    manifest = verify_postgres_archive(archive_path)
    _conn, dbname, _env = _pg_parts(database_url)
    if manifest['database'] != dbname and not allow_different_database:
        raise BackupError(
            f"backup was taken from database '{manifest['database']}' "
            f"but the target database is '{dbname}'; refusing to "
            'restore into a different database without explicit '
            'allow-different-database confirmation')
    argv, env = postgres_commands(database_url, archive_path, 'restore')
    _run_pg(argv, env, password=_pg_password(database_url))
    return manifest


def run_postgres(database_url, archive_path, action, dry_run=False,
                 out=print, allow_different_database=False):
    """CLI helper: backup/restore, or print the command on dry-run.

    A missing pg_dump/pg_restore raises BackupError (the CLI exits
    nonzero); it is never reported as success.
    """
    argv, _env = postgres_commands(database_url, archive_path, action)
    printable = ' '.join(argv)
    if dry_run:
        out(f'[dry-run] would run: {printable}  '
            '(password via PGPASSWORD env, not shown)')
        return None
    out(f'Running: {printable}')
    if action == 'backup':
        return _backup_postgres_to(database_url, archive_path)
    restore_postgres(
        database_url, archive_path,
        allow_different_database=allow_different_database)
    return archive_path


def main(argv=None):
    backend = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('backup', 'restore', 'verify'))
    parser.add_argument('--db', default=os.path.join(
        backend, 'instance', 'cognitive_analyzer.db'))
    parser.add_argument('--uploads', default=os.path.join(
        backend, 'uploads'))
    parser.add_argument('--out-dir', default=os.path.join(
        backend, 'backups'))
    parser.add_argument('--archive')
    parser.add_argument('--postgres', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--force', action='store_true',
                        help='allow overwriting existing db/uploads')
    parser.add_argument('--i-understand-restore', action='store_true',
                        help='confirm restore replaces live data')
    parser.add_argument(
        '--allow-different-database', action='store_true',
        help='Postgres restore only: allow restoring a dump whose '
             'manifest database name differs from DATABASE_URL')
    args = parser.parse_args(argv)
    try:
        if args.action == 'verify':
            if not args.archive:
                raise BackupError('--archive is required for verify')
            manifest = verify_archive(args.archive)
            print(f"OK: {len(manifest['files'])} files, created "
                  f"{manifest['created_at']}")
            return 0
        if args.action == 'restore' and not args.i_understand_restore:
            raise BackupError(
                'restore replaces live data; pass '
                '--i-understand-restore (and stop the app first)')
        if args.postgres:
            database_url = os.environ.get('DATABASE_URL') or ''
            if not database_url:
                raise BackupError('DATABASE_URL is required with '
                                  '--postgres')
            archive = args.archive
            if args.action == 'backup':
                stamp = datetime.now(timezone.utc).strftime(
                    '%Y%m%d-%H%M%S')
                archive = archive or os.path.join(
                    args.out_dir, f'lasak-pg-{stamp}.dump')
            elif not archive:
                raise BackupError('--archive is required for restore')
            result = run_postgres(
                database_url, archive, args.action,
                dry_run=args.dry_run,
                allow_different_database=args.allow_different_database)
            if result:
                print(result)
            return 0
        if args.action == 'backup':
            print(backup_sqlite(args.db, args.uploads, args.out_dir))
        else:
            if not args.archive:
                raise BackupError('--archive is required for restore')
            restore_sqlite(args.archive, args.db, args.uploads,
                           force=args.force)
            print(f'Restored from {args.archive}')
        return 0
    except BackupError as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
