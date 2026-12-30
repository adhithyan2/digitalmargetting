"""Demo student: everything unlocked for testing (quick fix).

With LASAK_DEMO_ACCOUNTS=true the labelled demo student can open all
18 modules/topics/labs/simulations (Simulator Explore cards playable),
while a normal student keeps sequential locking. Flag off restores
normal locking for the demo account too.
"""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def _normal_student(app):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name=f'Unlock {n}',
                    email=f'unlock-{n}@example.test', role='student')
        s.set_password('unlock-password')
        db.session.add(s)
        db.session.commit()
        return generate_token(s.id, 'student')


def _demo_token(client):
    resp = client.post('/api/lasak/demo-login', json={'role': 'student'})
    assert resp.status_code == 200, resp.get_json()
    return resp.get_json()['token']


def _map_states(client, token):
    body = client.get('/api/lasak/course/map',
                      headers=auth_header(token)).get_json()
    modules = [m for phase in body['phases'] for m in phase['modules']]
    return modules


def test_demo_student_everything_unlocked(app, client, seeded,
                                          monkeypatch):
    monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'true')
    from lasak_demo import ensure_demo_accounts
    with app.app_context():
        ensure_demo_accounts()
    headers = auth_header(_demo_token(client))

    config = client.get('/api/lasak/demo-config').get_json()
    assert config['studentAllUnlocked'] is True

    # World map: all 18 modules + every topic unlocked.
    modules = _map_states(client, _demo_token(client))
    assert len(modules) == 18
    assert all(m['state'] != 'locked' for m in modules)
    topics = [t for m in modules for t in m['topics']]
    assert len(topics) == 63
    assert all(t['state'] != 'locked' for t in topics)

    # Topic labs: none locked, including Module 18; detail opens.
    labs = client.get('/api/lasak/labs', headers=headers).get_json()['labs']
    assert len(labs) == 65
    assert all(not lab['locked'] for lab in labs)
    last = max(labs, key=lambda lab: lab['moduleNumber'])
    assert last['moduleNumber'] == 18
    detail = client.get(f"/api/lasak/labs/{last['slug']}",
                        headers=headers)
    assert detail.status_code == 200, detail.get_json()

    # Module simulations: none locked (Explore cards playable).
    sims = client.get('/api/lasak/simulations',
                      headers=headers).get_json()['simulations']
    assert sims and all(not s['locked'] for s in sims)

    # Google Ads simulator (Module 06) accessible without completing
    # Modules 01-05.
    ga = client.get('/api/lasak/simulations/google-ads/scenario',
                    headers=headers)
    assert ga.status_code == 200, ga.get_json()
    assert ga.get_json().get('locked') is False
    scenario = client.get('/api/lasak/simulations/meta_ads/scenario',
                          headers=headers)
    assert scenario.status_code == 200, scenario.get_json()


def test_normal_student_still_locked(app, client, seeded, monkeypatch):
    monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'true')
    token = _normal_student(app)
    headers = auth_header(token)

    modules = _map_states(client, token)
    states = {m['number']: m['state'] for m in modules}
    assert states[1] != 'locked'
    assert states[2] == 'locked' and states[18] == 'locked'

    labs = client.get('/api/lasak/labs', headers=headers).get_json()['labs']
    assert any(lab['locked'] for lab in labs)
    locked_lab = next(lab for lab in labs if lab['locked'])
    assert client.get(f"/api/lasak/labs/{locked_lab['slug']}",
                      headers=headers).status_code == 403

    sims = client.get('/api/lasak/simulations',
                      headers=headers).get_json()['simulations']
    assert any(s['locked'] for s in sims)


def test_demo_unlock_requires_flag(app, client, seeded, monkeypatch):
    monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'true')
    from lasak_demo import ensure_demo_accounts, is_demo_student
    from models import Student
    with app.app_context():
        ensure_demo_accounts()
        demo = Student.query.filter_by(
            email='demo.student@lasak.edu').first()
        assert is_demo_student(demo) is True
        monkeypatch.delenv('LASAK_DEMO_ACCOUNTS')
        assert is_demo_student(demo) is False
        # A different student is never the demo student.
        other = Student(name='X', email='x@example.test', role='student')
        monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'true')
        assert is_demo_student(other) is False
