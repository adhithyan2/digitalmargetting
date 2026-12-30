"""Increment 11 workstream A: PostgreSQL backup/restore hardening
+ admin backup API.

Unit tests run everywhere. Live PostgreSQL tests skip unless
TEST_DATABASE_URL points at Postgres AND pg_dump/pg_restore are
discoverable (LASAK_PG_BIN_DIR or PATH), so the default SQLite run
stays green and the PG run exercises a real dump/restore cycle.
The API tests build their own app (own DB + tmp BACKUP_DIR) like
test_increment8_pilot.py; on a PG run the API backup/restore is a
real pg_dump/pg_restore of the app database.
"""
import hashlib
import importlib.util
import json
import os
import re
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from conftest import isolated_test_database_uri

_BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_script(name):
    path = os.path.join(_BACKEND, 'scripts', f'{name}.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


backup = _load_script('backup_restore')

_PG_URL = 'postgresql://lasak:s3cret-value@db.example.test:5433/lasak'


def _live_pg_available():
    url = os.environ.get('TEST_DATABASE_URL') or ''
    return (url.startswith(('postgresql', 'postgres://'))
            and backup.postgres_binaries_available())


live_pg = pytest.mark.skipif(
    not _live_pg_available(),
    reason='needs TEST_DATABASE_URL=postgresql... and pg_dump/'
           'pg_restore discoverable via LASAK_PG_BIN_DIR or PATH')


def _fake_pg_archive(tmp_path, database='lasak', payload=b'fake-dump',
                     filename='lasak-pg-20260101-000000.dump'):
    """A .dump + sidecar manifest with a correct checksum."""
    archive = tmp_path / filename
    archive.write_bytes(payload)
    manifest = {
        'format_version': 1,
        'kind': 'postgres',
        'created_at': '2026-01-01T00:00:00+00:00',
        'database': database,
        'files': [{
            'path': filename,
            'sha256': hashlib.sha256(payload).hexdigest(),
            'size': len(payload),
        }],
    }
    (tmp_path / f'{filename}.manifest.json').write_text(
        json.dumps(manifest))
    return archive


# --- unit: command construction ----------------------------------------

def test_pg_socket_host_sslmode_and_no_password_in_argv():
    url = ('postgresql+psycopg2://postgres:s3cret-value@/lasakdb'
           '?host=/tmp/inc11-pgdata&sslmode=require')
    argv, env = backup.postgres_commands(url, '/tmp/x.dump', 'backup')
    assert argv[0] == 'pg_dump' and '-Fc' in argv
    assert argv[argv.index('-h') + 1] == '/tmp/inc11-pgdata'
    assert argv[argv.index('-U') + 1] == 'postgres'
    assert argv[-1] == 'lasakdb'
    assert 's3cret-value' not in ' '.join(argv)
    assert env['PGPASSWORD'] == 's3cret-value'
    assert env['PGSSLMODE'] == 'require'

    argv, env = backup.postgres_commands(url, '/tmp/x.dump', 'restore')
    assert argv[0] == 'pg_restore'
    for flag in ('--clean', '--if-exists', '--no-owner',
                 '--no-privileges', '--exit-on-error'):
        assert flag in argv
    assert argv[argv.index('-h') + 1] == '/tmp/inc11-pgdata'
    assert argv[argv.index('-d') + 1] == 'lasakdb'
    assert 's3cret-value' not in ' '.join(argv)

    # Plain TCP URL keeps host/port behaviour.
    argv, _env = backup.postgres_commands(_PG_URL, '/tmp/x.dump',
                                          'backup')
    assert argv[argv.index('-h') + 1] == 'db.example.test'
    assert argv[argv.index('-p') + 1] == '5433'


def test_pg_binary_discovery_env_is_authoritative(tmp_path,
                                                   monkeypatch):
    fake = tmp_path / 'pg_dump'
    fake.write_text('#!/bin/sh\n')
    fake.chmod(0o755)
    monkeypatch.setenv('LASAK_PG_BIN_DIR', str(tmp_path))
    assert backup.find_pg_binary('pg_dump') == str(fake)
    # No PATH fallback when LASAK_PG_BIN_DIR is set but incomplete.
    assert backup.find_pg_binary('pg_restore') is None
    assert backup.postgres_binaries_available() is False
    monkeypatch.delenv('LASAK_PG_BIN_DIR')
    monkeypatch.setenv('PATH', str(tmp_path))
    assert backup.find_pg_binary('pg_dump') == str(fake)


# --- unit: missing binary is never a silent success ---------------------

def test_missing_pg_binary_raises_and_cli_exits_nonzero(
        tmp_path, monkeypatch):
    monkeypatch.setenv('LASAK_PG_BIN_DIR', str(tmp_path / 'nope'))
    with pytest.raises(backup.BackupError, match='pg_dump not found'):
        backup.backup_postgres(_PG_URL, str(tmp_path / 'backups'))
    with pytest.raises(backup.BackupError, match='LASAK_PG_BIN_DIR'):
        backup.run_postgres(_PG_URL, str(tmp_path / 'x.dump'), 'backup')
    # Dry-run still just prints, password never shown.
    lines = []
    assert backup.run_postgres(
        _PG_URL, str(tmp_path / 'x.dump'), 'backup', dry_run=True,
        out=lines.append) is None
    assert 'pg_dump' in lines[0] and 's3cret-value' not in lines[0]
    # CLI: missing binary -> nonzero exit, not success.
    monkeypatch.setenv('DATABASE_URL', _PG_URL)
    assert backup.main(['backup', '--postgres', '--out-dir',
                        str(tmp_path / 'backups')]) == 2
    archive = _fake_pg_archive(tmp_path, database='lasak')
    assert backup.main(['restore', '--postgres', '--archive',
                        str(archive),
                        '--i-understand-restore']) == 2


def test_pg_backup_refuses_overwrite(tmp_path, monkeypatch):
    monkeypatch.setenv('LASAK_PG_BIN_DIR', str(tmp_path / 'nope'))
    out_dir = tmp_path / 'backups'
    out_dir.mkdir()
    (out_dir / 'lasak-pg-20260102-030405.dump').write_bytes(b'old')
    with pytest.raises(backup.BackupError, match='already exists'):
        backup.backup_postgres(
            _PG_URL, str(out_dir),
            now=datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc))


def test_pg_dump_failure_scrubs_password_and_removes_partial(
        tmp_path, monkeypatch):
    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    fake = bin_dir / 'pg_dump'
    fake.write_text('#!/bin/sh\n')
    fake.chmod(0o755)
    monkeypatch.setenv('LASAK_PG_BIN_DIR', str(bin_dir))

    def failing_run(argv, env=None, stdout=None, stderr=None,
                    text=None):
        # Simulate pg_dump writing a partial archive then failing
        # with the password in its stderr.
        target = argv[argv.index('-f') + 1]
        with open(target, 'wb') as handle:
            handle.write(b'partial')
        return SimpleNamespace(
            returncode=1, stdout='',
            stderr='connection failed: password s3cret-value rejected')

    monkeypatch.setattr(
        backup, 'subprocess',
        SimpleNamespace(run=failing_run, PIPE=-1, DEVNULL=-3))
    out_dir = tmp_path / 'backups'
    with pytest.raises(backup.BackupError) as excinfo:
        backup.backup_postgres(_PG_URL, str(out_dir))
    assert 's3cret-value' not in str(excinfo.value)
    assert 'connection failed' in str(excinfo.value)
    assert list(out_dir.iterdir()) == []  # no partial, no manifest


# --- unit: manifest / tamper / database guard ---------------------------

def test_pg_verify_tamper_and_missing_manifest(tmp_path, monkeypatch):
    monkeypatch.setenv('LASAK_PG_BIN_DIR', str(tmp_path / 'nope'))
    archive = _fake_pg_archive(tmp_path)
    manifest = backup.verify_postgres_archive(str(archive))
    assert manifest['database'] == 'lasak'
    # CLI verify supports .dump archives.
    assert backup.main(['verify', '--archive', str(archive)]) == 0

    archive.write_bytes(b'fake-dumq')  # same size, different bytes
    with pytest.raises(backup.BackupError, match='checksum'):
        backup.verify_postgres_archive(str(archive))
    with pytest.raises(backup.BackupError, match='checksum'):
        backup.restore_postgres(_PG_URL, str(archive))
    assert backup.main(['verify', '--archive', str(archive)]) == 2

    orphan = tmp_path / 'lasak-pg-20260101-000001.dump'
    orphan.write_bytes(b'no-manifest')
    with pytest.raises(backup.BackupError, match='manifest'):
        backup.verify_postgres_archive(str(orphan))


def test_pg_restore_refuses_different_database(tmp_path, monkeypatch):
    monkeypatch.setenv('LASAK_PG_BIN_DIR', str(tmp_path / 'nope'))
    archive = _fake_pg_archive(tmp_path, database='otherdb')
    with pytest.raises(backup.BackupError,
                       match='different database'):
        backup.restore_postgres(_PG_URL, str(archive))
    # Explicitly allowing it passes the guard (then the missing
    # pg_restore binary is the failure, proving order of checks).
    with pytest.raises(backup.BackupError, match='pg_restore not found'):
        backup.restore_postgres(_PG_URL, str(archive),
                                allow_different_database=True)


@pytest.mark.skipif(backup.find_pg_binary('pg_restore') is None,
                    reason='pg_restore not discoverable')
def test_pg_verify_rejects_structurally_corrupt_dump(tmp_path):
    # Checksum-valid (manifest matches) but not a real dump:
    # pg_restore --list must reject it.
    archive = _fake_pg_archive(tmp_path, payload=b'not a pg dump' * 16)
    with pytest.raises(backup.BackupError, match='corrupt'):
        backup.verify_postgres_archive(str(archive))


# --- live PostgreSQL -----------------------------------------------------

@live_pg
def test_live_pg_backup_restore_round_trip_and_tamper(tmp_path):
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url

    uri = isolated_test_database_uri(
        'inc11pg', f'sqlite:///{tmp_path}/unused.db')
    assert uri.startswith('postgresql')
    dbname = make_url(uri).database

    def rows(engine):
        with engine.connect() as conn:
            return conn.execute(text(
                'SELECT id, note FROM inc11_probe ORDER BY id')
            ).fetchall()

    engine = create_engine(uri)
    with engine.begin() as conn:
        conn.execute(text(
            'CREATE TABLE inc11_probe '
            '(id INTEGER PRIMARY KEY, note TEXT)'))
        conn.execute(text(
            "INSERT INTO inc11_probe VALUES (1, 'alpha'), (2, 'beta')"))
    engine.dispose()

    archive = backup.backup_postgres(uri, str(tmp_path / 'backups'))
    assert re.search(r'lasak-pg-\d{8}-\d{6}\.dump$', archive)
    manifest = backup.verify_postgres_archive(archive)
    assert manifest['kind'] == 'postgres'
    assert manifest['database'] == dbname
    # Manifest carries no host/credentials.
    raw_manifest = open(
        backup.postgres_manifest_path(archive)).read()
    assert 'host' not in manifest and 'password' not in raw_manifest

    # Mutate, then restore: original rows must come back.
    engine = create_engine(uri)
    with engine.begin() as conn:
        conn.execute(text('DELETE FROM inc11_probe'))
        conn.execute(text(
            "INSERT INTO inc11_probe VALUES (9, 'mutated')"))
    engine.dispose()
    backup.restore_postgres(uri, archive)
    engine = create_engine(uri)
    assert rows(engine) == [(1, 'alpha'), (2, 'beta')]
    engine.dispose()

    # Different-database guard against a second isolated database.
    other_uri = isolated_test_database_uri(
        'inc11pgother', f'sqlite:///{tmp_path}/unused2.db')
    with pytest.raises(backup.BackupError,
                       match='different database'):
        backup.restore_postgres(other_uri, archive)
    backup.restore_postgres(other_uri, archive,
                            allow_different_database=True)
    other = create_engine(other_uri)
    assert rows(other) == [(1, 'alpha'), (2, 'beta')]
    other.dispose()

    # Tamper: verify and restore both refuse, data unchanged.
    with open(archive, 'r+b') as handle:
        handle.seek(16)
        original = handle.read(1)
        handle.seek(16)
        handle.write(bytes([original[0] ^ 0xFF]))
    with pytest.raises(backup.BackupError, match='checksum'):
        backup.verify_postgres_archive(archive)
    with pytest.raises(backup.BackupError, match='checksum'):
        backup.restore_postgres(uri, archive)
    engine = create_engine(uri)
    assert rows(engine) == [(1, 'alpha'), (2, 'beta')]
    engine.dispose()


# --- admin API -----------------------------------------------------------

@pytest.fixture(scope='module')
def api(tmp_path_factory):
    from app import create_app
    from models import Admin, Student, db
    from routes.auth import generate_token
    from routes.lasak_pilot import lasak_pilot_bp

    root = tmp_path_factory.mktemp('inc11api')
    backup_dir = root / 'backups'
    uploads_dir = root / 'uploads'
    uploads_dir.mkdir()
    (uploads_dir / 'note.txt').write_text('upload-v1')
    uri = isolated_test_database_uri(
        'inc11api', f'sqlite:///{root}/api.db')
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': uri,
        'AUTH_RATE_LIMIT_ENABLED': False,
        'BACKUP_DIR': str(backup_dir),
        'LASAK_UPLOAD_DIR': str(uploads_dir),
    })
    if 'lasak_pilot' not in app.blueprints:
        app.register_blueprint(lasak_pilot_bp, url_prefix='/api/lasak')
    with app.app_context():
        student = Student(name='Stu Backup',
                          email='stu@backup.test')
        student.set_password('stu-backup-password')
        admin = Admin(username='backupadmin',
                      email='admin@backup.test', role='superadmin')
        admin.set_password('admin-backup-password')
        db.session.add_all([student, admin])
        db.session.commit()
        ids = {'student': student.id, 'admin': admin.id}
    tokens = {
        'student': generate_token(ids['student'], 'student'),
        'staff': generate_token(ids['admin'], 'staff'),
        'admin': generate_token(ids['admin'], 'admin'),
    }
    return {'app': app, 'client': app.test_client(), 'ids': ids,
            'tokens': tokens, 'uri': uri,
            'backup_dir': backup_dir, 'uploads_dir': uploads_dir}


def _auth(token):
    return {'Authorization': f'Bearer {token}'}


_BACKUP_ENDPOINTS = [
    ('GET', '/api/lasak/admin/backup/status', None),
    ('POST', '/api/lasak/admin/backup', None),
    ('GET', '/api/lasak/admin/backup/archives', None),
    ('POST', '/api/lasak/admin/backup/verify',
     {'filename': 'lasak-pg-20260101-000000.dump'}),
    ('POST', '/api/lasak/admin/backup/restore',
     {'filename': 'lasak-pg-20260101-000000.dump',
      'confirm': 'RESTORE'}),
]


def test_backup_api_admin_only(api):
    client, tokens = api['client'], api['tokens']
    for method, path, payload in _BACKUP_ENDPOINTS:
        anon = client.open(path, method=method, json=payload)
        assert anon.status_code == 401, (method, path)
        for role in ('student', 'staff'):
            resp = client.open(path, method=method, json=payload,
                               headers=_auth(tokens[role]))
            assert resp.status_code == 403, (method, path, role)


def test_backup_api_status_no_paths_or_credentials(api):
    resp = api['client'].get('/api/lasak/admin/backup/status',
                             headers=_auth(api['tokens']['admin']))
    assert resp.status_code == 200
    data = resp.get_json()
    is_pg = api['uri'].startswith('postgresql')
    assert data['dialect'] == ('postgresql' if is_pg else 'sqlite')
    assert data['backupDirConfigured'] is True
    assert data['pgBinariesAvailable'] is (True if is_pg else None)
    assert isinstance(data['archives'], int)
    body = resp.get_data(as_text=True)
    assert str(api['backup_dir']) not in body
    assert 'password' not in body.lower()


def test_backup_api_create_list_verify_restore_flow(api):
    from models import Student, db

    client = api['client']
    admin = _auth(api['tokens']['admin'])
    is_pg = api['uri'].startswith('postgresql')

    created = client.post('/api/lasak/admin/backup', headers=admin)
    assert created.status_code == 201, created.get_data(as_text=True)
    payload = created.get_json()
    filename = payload['filename']
    assert re.match(
        r'^lasak-(backup|pg)-\d{8}-\d{6}\.(tar\.gz|dump)$', filename)
    assert payload['kind'] == ('postgres' if is_pg
                               else 'sqlite+uploads')
    assert payload['size'] > 0 and payload['createdAt']
    if is_pg:
        assert payload['database']  # name only, no host/creds
        assert '@' not in payload['database']
    assert (api['backup_dir'] / filename).is_file()

    listing = client.get('/api/lasak/admin/backup/archives',
                         headers=admin)
    assert listing.status_code == 200
    archives = listing.get_json()
    assert isinstance(archives, list)
    assert filename in [entry['filename'] for entry in archives]
    assert all(set(entry) == {'filename', 'kind', 'size', 'createdAt'}
               for entry in archives)

    verified = client.post('/api/lasak/admin/backup/verify',
                           json={'filename': filename}, headers=admin)
    assert verified.status_code == 200, verified.get_data(as_text=True)
    assert verified.get_json()['valid'] is True

    # Restore guards: confirm must be exactly 'RESTORE'; traversal
    # and unknown names rejected; absent archive is 404.
    for bad_confirm in (None, 'restore', 'RESTORE '):
        resp = client.post(
            '/api/lasak/admin/backup/restore',
            json={'filename': filename, 'confirm': bad_confirm},
            headers=admin)
        assert resp.status_code == 400
    for bad_name, expected in (
            ('../lasak-pg-20260101-000000.dump', 400),
            ('/etc/passwd', 400),
            ('evil.dump', 400),
            ('lasak-pg-20000101-000000.dump', 404)):
        resp = client.post('/api/lasak/admin/backup/verify',
                           json={'filename': bad_name}, headers=admin)
        assert resp.status_code == expected, bad_name
        resp = client.post(
            '/api/lasak/admin/backup/restore',
            json={'filename': bad_name, 'confirm': 'RESTORE'},
            headers=admin)
        assert resp.status_code == expected, bad_name

    # Tampered copy: verify and restore both refuse (400), live
    # data untouched.
    if is_pg:
        tampered_name = 'lasak-pg-20000101-000001.dump'
        data = bytearray((api['backup_dir'] / filename).read_bytes())
        data[16] ^= 0xFF
        (api['backup_dir'] / tampered_name).write_bytes(bytes(data))
        manifest = json.loads(
            (api['backup_dir'] / f'{filename}.manifest.json')
            .read_text())
        manifest['files'][0]['path'] = tampered_name
        (api['backup_dir'] / f'{tampered_name}.manifest.json') \
            .write_text(json.dumps(manifest))
    else:
        tampered_name = 'lasak-backup-20000101-000001.tar.gz'
        data = bytearray((api['backup_dir'] / filename).read_bytes())
        data[len(data) // 2] ^= 0xFF
        (api['backup_dir'] / tampered_name).write_bytes(bytes(data))
    resp = client.post('/api/lasak/admin/backup/verify',
                       json={'filename': tampered_name}, headers=admin)
    assert resp.status_code == 400, resp.get_data(as_text=True)
    resp = client.post(
        '/api/lasak/admin/backup/restore',
        json={'filename': tampered_name, 'confirm': 'RESTORE'},
        headers=admin)
    assert resp.status_code == 400, resp.get_data(as_text=True)

    # Mutate live data after the backup, then restore for real:
    # the marker row (and, on SQLite, the upload) must revert.
    with api['app'].app_context():
        marker = Student(name='Marker After Backup',
                         email='marker@backup.test')
        marker.set_password('marker-password')
        db.session.add(marker)
        db.session.commit()
        db.session.remove()
    if not is_pg:
        (api['uploads_dir'] / 'note.txt').write_text('upload-v2')

    restored = client.post(
        '/api/lasak/admin/backup/restore',
        json={'filename': filename, 'confirm': 'RESTORE'},
        headers=admin)
    assert restored.status_code == 200, restored.get_data(as_text=True)
    assert restored.get_json() == {'restored': True,
                                   'filename': filename}

    with api['app'].app_context():
        db.session.remove()
        assert Student.query.filter_by(
            email='marker@backup.test').first() is None
        assert Student.query.filter_by(
            email='stu@backup.test').first() is not None
        db.session.remove()
    if not is_pg:
        assert (api['uploads_dir'] / 'note.txt').read_text() \
            == 'upload-v1'

    # App/DB still usable after restore.
    status = client.get('/api/lasak/admin/backup/status',
                        headers=admin)
    assert status.status_code == 200
    assert status.get_json()['archives'] >= 2
