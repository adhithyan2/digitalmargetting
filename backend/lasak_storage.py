"""LASAK upload storage (Increment 9).

Assignment and capstone uploads used to write straight to the local
disk under ``LASAK_UPLOAD_DIR`` (default ``backend/uploads/lasak``),
which does not survive restarts on ephemeral hosts (Render). They now
go through :mod:`storage`: local disk by default with exactly the
same on-disk layout as before, S3-compatible object storage when
``STORAGE_BACKEND=s3`` / ``S3_BUCKET`` is set.

The value stored in the DB (``file_path``) is unchanged:
``lasak/<student_id>/<uuid>.<ext>`` for assignments and
``lasak/<student_id>/capstone/<uuid>.<ext>`` for capstone files. With
S3 that string is also the object key; locally it maps to
``LASAK_UPLOAD_DIR/<student_id>/...`` as before, so existing files and
rows keep working. Reads validate the stored path shape and the
owning student before touching storage (traversal defence), and fall
back to the legacy local locations so pre-Increment-9 files on a
persistent disk remain downloadable after switching to S3.
"""
import os
import re

from storage import LocalStorage, get_storage, safe_key

_SAFE_SEGMENT = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]*$')

# Test seam, mirroring ratelimit.set_redis_client: inject a fake
# boto3-compatible client so S3 paths are exercised without AWS.
_s3_client_override = None


def set_s3_client_override(client):
    """Inject (or clear, with None) a fake S3 client for tests."""
    global _s3_client_override
    _s3_client_override = client


def s3_client_override():
    return _s3_client_override


def upload_root(config=None):
    """Local root that contains ``<student_id>/`` upload folders."""
    configured = None
    if config is not None:
        try:
            configured = config.get('LASAK_UPLOAD_DIR')
        except AttributeError:
            configured = getattr(config, 'LASAK_UPLOAD_DIR', None)
    if configured:
        return os.path.abspath(configured)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'uploads', 'lasak')


def _is_s3(config):
    backend = ''
    bucket = None
    if config is not None:
        try:
            backend = str(config.get('STORAGE_BACKEND') or '').lower()
            bucket = config.get('S3_BUCKET')
        except AttributeError:
            backend = str(getattr(config, 'STORAGE_BACKEND', '')
                          or '').lower()
            bucket = getattr(config, 'S3_BUCKET', None)
    if not backend:
        backend = str(os.environ.get('STORAGE_BACKEND') or '').lower()
    if not bucket:
        bucket = os.environ.get('S3_BUCKET')
    return backend == 's3' or (not backend and bool(bucket))


class LasakUploadStorage:
    """Put/get LASAK uploads by DB ``file_path`` value."""

    def __init__(self, config=None):
        self.config = config
        self.root = upload_root(config)
        if _is_s3(config):
            # Object keys are the DB file_path values (lasak/...).
            self._storage = get_storage(
                config, prefix='lasak', client=_s3_client_override)
            self.backend = 's3'
        else:
            # Local layout unchanged: root/<student_id>/...
            self._storage = LocalStorage(self.root)
            self.backend = 'local'

    @staticmethod
    def _key_for(db_path):
        """Storage key for a DB file_path (strip the lasak/ prefix
        for local; S3 storage re-adds it via its prefix)."""
        return db_path[len('lasak/'):]

    def put(self, student_id, stored_name, data, content_type=None,
            subdir=None):
        """Store one upload; returns the DB file_path value."""
        parts = [str(int(student_id))]
        if subdir:
            parts.append(safe_key(subdir))
        parts.append(safe_key(stored_name))
        key = '/'.join(parts)
        self._storage.put(key, data, content_type=content_type)
        return f'lasak/{key}'

    def get(self, db_path, student_id):
        """Bytes for a stored file, or None if invalid/missing.

        Validates shape + owning student exactly like the previous
        local-path resolver, then reads via storage with a legacy
        local-disk fallback (files written before S3 was enabled).
        """
        key = validated_key(db_path, student_id)
        if key is None:
            return None
        try:
            return self._storage.get(key)
        except Exception:
            pass
        for candidate in self._legacy_candidates(key):
            if os.path.isfile(candidate):
                with open(candidate, 'rb') as fh:
                    return fh.read()
        return None

    def _legacy_candidates(self, key):
        root = self.root
        candidates = [
            os.path.join(root, *key.split('/')),
            os.path.join(root, 'lasak', *key.split('/')),
            os.path.join(os.path.dirname(root), 'lasak',
                         *key.split('/')),
        ]
        allowed = [root, os.path.dirname(root)]
        out = []
        for candidate in candidates:
            resolved = os.path.abspath(candidate)
            if any(os.path.commonpath([resolved, base]) == base
                   for base in allowed):
                out.append(resolved)
        return out

    def health(self):
        try:
            return self._storage.health()
        except Exception:
            return {'backend': self.backend, 'status': 'degraded'}


def validated_key(db_path, student_id):
    """Storage key for a DB file_path owned by ``student_id``.

    Accepts ``lasak/<sid>/<file>`` and
    ``lasak/<sid>/capstone/<file>`` only; anything else (absolute
    paths, ``..``, another student's folder) returns None.
    """
    stored = (db_path or '').replace('\\', '/')
    parts = [p for p in stored.split('/') if p not in ('', '.')]
    if len(parts) not in (3, 4) or parts[0] != 'lasak' \
            or not parts[1].isdigit() \
            or int(parts[1]) != int(student_id) \
            or '..' in parts \
            or not all(_SAFE_SEGMENT.match(p) for p in parts[1:]):
        return None
    if len(parts) == 4 and parts[2] != 'capstone':
        return None
    return '/'.join(parts[1:])


def get_lasak_storage(config=None):
    return LasakUploadStorage(config)
