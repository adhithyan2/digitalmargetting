"""Pytest fixtures for the backend security baseline.

Environment is pinned BEFORE any backend module is imported:
- test-only secrets (config must never fall back to known constants,
  and token signing/verification must agree across modules);
- a dummy GROQ_API_KEY, because routes/student.py -> chat_tutor.py
  raises at import time when it is missing (no network call is made);
- FLASK_ENV=testing so production fail-fast does not trigger.

The app is built once per session against a temp SQLite file via
create_app(config_overrides=...); the real dev database is untouched.
Increment 9: set TEST_DATABASE_URL to run the tests against another
database (e.g. embedded PostgreSQL) instead. Increment 10: every
test module that builds its own app/fixture DB goes through
``isolated_test_database_uri`` below, so on PostgreSQL each module
gets its OWN freshly created database (mirroring the separate temp
SQLite files) instead of all modules colliding in one shared DB.
Auth rate limiting is disabled by default here and enabled explicitly
in the rate-limit test.
"""
import atexit
import itertools
import os
import re
import sys

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

os.environ.setdefault('FLASK_ENV', 'testing')
os.environ['SECRET_KEY'] = 'test-only-secret-key-not-for-production'
os.environ['JWT_SECRET_KEY'] = 'test-only-jwt-secret-not-for-production'
os.environ.setdefault('GROQ_API_KEY', 'test-dummy-groq-key-no-network')

import pytest  # noqa: E402

_db_counter = itertools.count()
_created_pg_databases = []  # (maintenance_uri, database_name)


def _drop_created_pg_databases():
    """Best-effort cleanup of per-module Postgres databases.

    Names embed pid+counter, so a leftover from a crashed run never
    collides with a later run; FORCE (PostgreSQL 13+) terminates any
    connections the test process still holds at exit.
    """
    if not _created_pg_databases:
        return
    try:
        from sqlalchemy import create_engine, text
    except ImportError:
        return
    for maintenance_uri, name in _created_pg_databases:
        try:
            engine = create_engine(maintenance_uri,
                                   isolation_level='AUTOCOMMIT')
            with engine.connect() as conn:
                conn.execute(text(
                    f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
            engine.dispose()
        except Exception:
            pass


def isolated_test_database_uri(name, sqlite_fallback):
    """Database URI for one test module's own app/fixture.

    Without TEST_DATABASE_URL: ``sqlite_fallback`` unchanged (the
    historical temp-file behaviour). With a PostgreSQL
    TEST_DATABASE_URL: create a brand-new database
    ``lasak_test_<name>_<pid>_<n>`` on that server and return a URI
    for it, so modules that each ``create_all`` + seed (and mutate
    shared-looking rows) stay isolated exactly as they are with
    separate SQLite files. The connecting role therefore needs
    CREATEDB (true for the embedded pgserver superuser and the CI
    postgres service user); failure raises instead of silently
    falling back, which would fake PostgreSQL coverage. Created
    databases are dropped at process exit (best effort).

    A plain ``postgresql://`` / ``postgres://`` base is normalised to
    ``postgresql+psycopg2://`` (psycopg3 is not installed; config.py
    and migrations/env.py do the same rewrite). A SQLite file
    TEST_DATABASE_URL gets a per-module sibling file; any other
    scheme is returned unchanged.
    """
    base = os.environ.get('TEST_DATABASE_URL')
    if not base:
        return sqlite_fallback
    for prefix in ('postgres://', 'postgresql://'):
        if base.startswith(prefix):
            base = 'postgresql+psycopg2://' + base[len(prefix):]
            break
    if base.startswith('postgresql'):
        from sqlalchemy import create_engine, text
        from sqlalchemy.engine import make_url

        safe = re.sub(r'[^a-z0-9_]', '_', name.lower())[:24]
        db_name = (f'lasak_test_{safe}_{os.getpid()}_'
                   f'{next(_db_counter)}')[:63]
        engine = create_engine(base, isolation_level='AUTOCOMMIT')
        try:
            with engine.connect() as conn:
                conn.execute(text(f'CREATE DATABASE "{db_name}"'))
        finally:
            engine.dispose()
        if not _created_pg_databases:
            atexit.register(_drop_created_pg_databases)
        _created_pg_databases.append((base, db_name))
        return make_url(base).set(database=db_name).render_as_string(
            hide_password=False)
    if base.startswith('sqlite:///') and ':memory:' not in base:
        stem, dot, ext = base.rpartition('.')
        if dot and '/' not in ext:
            safe = re.sub(r'[^A-Za-z0-9_]', '_', name)
            return f'{stem}_{safe}_{next(_db_counter)}.{ext}'
    return base


@pytest.fixture(scope='session')
def app(tmp_path_factory):
    from app import create_app

    db_path = tmp_path_factory.mktemp('db') / 'test.db'
    flask_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': isolated_test_database_uri(
            'conftest', f'sqlite:///{db_path}'),
        'AUTH_RATE_LIMIT_ENABLED': False,
    })
    yield flask_app


@pytest.fixture(scope='session')
def seeded(app):
    """Two students + one platform admin; returns ids and JWTs."""
    from models import Admin, Student, db
    from routes.auth import generate_token

    with app.app_context():
        alice = Student(name='Alice Example', email='alice@example.test')
        alice.set_password('alice-test-password')
        bob = Student(name='Bob Example', email='bob@example.test')
        bob.set_password('bob-test-password')
        admin = Admin(username='rootadmin', email='admin@example.test',
                      role='superadmin')
        admin.set_password('admin-test-password')
        db.session.add_all([alice, bob, admin])
        db.session.commit()
        return {
            'alice_id': alice.id,
            'bob_id': bob.id,
            'admin_id': admin.id,
            'alice_token': generate_token(alice.id, 'student'),
            'bob_token': generate_token(bob.id, 'student'),
            'admin_token': generate_token(admin.id, 'admin'),
            'faculty_token': generate_token(admin.id, 'faculty'),
        }


@pytest.fixture()
def client(app, seeded):
    return app.test_client()


def auth_header(token):
    return {'Authorization': f'Bearer {token}'}
