"""Increment 20: demo accounts, demo-config/login, onboarding."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def test_demo_disabled_by_default(app, client, seeded, monkeypatch):
    monkeypatch.delenv('LASAK_DEMO_ACCOUNTS', raising=False)
    body = client.get('/api/lasak/demo-config').get_json()
    assert body['demoEnabled'] is False and body['accounts'] == []
    resp = client.post('/api/lasak/demo-login', json={'role': 'student'})
    assert resp.status_code == 403


def test_demo_seeding_idempotent_and_login(app, client, seeded,
                                           monkeypatch):
    monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'true')
    from lasak_demo import ensure_demo_accounts
    from models import Admin, Student
    with app.app_context():
        first = ensure_demo_accounts()
        second = ensure_demo_accounts()
        assert first['status'] == second['status'] == 'enabled'
        assert Student.query.filter_by(
            email='demo.student@lasak.edu').count() == 1
        assert Admin.query.filter(
            Admin.email.in_(['demo.staff@lasak.edu',
                             'demo.admin@lasak.edu'])).count() == 2
        assert Admin.query.filter_by(
            email='demo.staff@lasak.edu').first().role == 'staff'
    body = client.get('/api/lasak/demo-config').get_json()
    assert body['demoEnabled'] is True
    assert [a['role'] for a in body['accounts']] == [
        'student', 'staff', 'admin']
    assert 'password' not in str(body).lower()
    for role in ('student', 'staff', 'admin'):
        resp = client.post('/api/lasak/demo-login', json={'role': role})
        assert resp.status_code == 200, resp.get_json()
        assert resp.get_json()['user']['role'] == role
        assert resp.get_json()['token']
    assert client.post('/api/lasak/demo-login',
                       json={'role': 'root'}).status_code == 400


def _student(app):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name=f'Inc20 {n}', email=f'inc20-{n}@example.test',
                    role='student')
        s.set_password('inc20-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def test_onboarding_state_and_dismiss(app, client, seeded):
    sid, token = _student(app)
    headers = auth_header(token)
    dash = client.get('/api/lasak/student/dashboard',
                      headers=headers).get_json()
    onboarding = dash['onboarding']
    assert onboarding['total'] == 4 and onboarding['completed'] == 0
    assert onboarding['dismissed'] is False
    assert [s['key'] for s in onboarding['steps']] == [
        'practice_brand', 'module_01', 'topic_lab', 'tools_hub']

    # Real DB state flips steps: practice brand + tool state.
    from lasak_labs_models import LasakPracticeBrand
    from lasak_tools_models import LasakToolState
    from models import db
    with app.app_context():
        db.session.add(LasakPracticeBrand(
            student_id=sid, name='Kovai Brew', business_type='Cafe',
            city='Coimbatore', audience='Students'))
        db.session.add(LasakToolState(student_id=sid,
                                      tool_key='website-builder',
                                      state={'headline': 'Hi'}))
        db.session.commit()
    dash = client.get('/api/lasak/student/dashboard',
                      headers=headers).get_json()
    done = {s['key']: s['done'] for s in dash['onboarding']['steps']}
    assert done['practice_brand'] is True and done['tools_hub'] is True
    assert dash['onboarding']['completed'] == 2

    resp = client.post('/api/lasak/student/onboarding/dismiss',
                       headers=headers)
    assert resp.status_code == 200
    assert resp.get_json()['onboarding']['dismissed'] is True
    dash = client.get('/api/lasak/student/dashboard',
                      headers=headers).get_json()
    assert dash['onboarding']['dismissed'] is True
    assert client.post(
        '/api/lasak/student/onboarding/dismiss').status_code == 401
