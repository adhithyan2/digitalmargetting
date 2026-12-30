"""Increment 18: 31-tool registry + per-student workspace state."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def _student(app):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name=f'Inc18 {n}', email=f'inc18-{n}@example.test',
                    role='student')
        s.set_password('inc18-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def test_registry_has_31_tools_reused_and_new(app, client, seeded):
    _, token = _student(app)
    resp = client.get('/api/lasak/tools', headers=auth_header(token))
    assert resp.status_code == 200, resp.get_json()
    body = resp.get_json()
    assert body['counts'] == {'total': 31, 'reused': 17, 'new': 14}
    keys = [t['key'] for t in body['tools']]
    assert len(set(keys)) == 31
    for tool in body['tools']:
        assert tool['modules'] and tool['phase'] in (1, 2, 3, 4)
        assert tool['simulated'] is True
        if tool['kind'] == 'reused':
            assert tool['href'].startswith(('/labs/', '/simulate',
                                             '/tutor', '/prompts',
                                             '/workflows'))
        else:
            assert tool['href'] == f"/tools/{tool['key']}"
            assert tool['workspace']
    assert client.get('/api/lasak/tools').status_code == 401


def test_tool_state_round_trip_isolated_per_student(app, client, seeded):
    _, token_a = _student(app)
    _, token_b = _student(app)
    headers_a, headers_b = auth_header(token_a), auth_header(token_b)
    state = {'headline': 'Hello', 'showReviews': True}
    put = client.put('/api/lasak/tools/website-builder/state',
                     json={'state': state}, headers=headers_a)
    assert put.status_code == 200, put.get_json()
    got = client.get('/api/lasak/tools/website-builder/state',
                     headers=headers_a).get_json()
    assert got['state'] == state
    other = client.get('/api/lasak/tools/website-builder/state',
                       headers=headers_b).get_json()
    assert other['state'] is None
    # Update overwrites, unknown tool 404s, non-object 400s.
    client.put('/api/lasak/tools/website-builder/state',
               json={'state': {'headline': 'V2'}}, headers=headers_a)
    assert client.get('/api/lasak/tools/website-builder/state',
                      headers=headers_a).get_json()['state'] == \
        {'headline': 'V2'}
    assert client.get('/api/lasak/tools/nope/state',
                      headers=headers_a).status_code == 404
    assert client.put('/api/lasak/tools/crm/state',
                      json={'state': [1, 2]},
                      headers=headers_a).status_code == 400
