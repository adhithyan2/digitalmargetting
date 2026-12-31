"""LASAK EDU v3 Phase 5: topic player Learn/Practice/Simulate gating,
server-persisted learn resume, locked-topic enforcement."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def phase5_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def make_student(app):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name='Player Student',
                    email=f'player{n}@example.test', role='student')
        s.set_password('player-test-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def first_topics(app):
    from lasak_models import LasakModule, LasakTopic
    with app.app_context():
        module = LasakModule.query.order_by(LasakModule.number).first()
        topics = (LasakTopic.query.filter_by(module_id=module.id)
                  .order_by(LasakTopic.order_index).all())
        return topics[0].id, topics[1].id


def assignment_id(client, h):
    rows = client.get('/api/lasak/journey/assignments',
                      headers=h).get_json()['assignments']
    return rows[0]['id']


def test_player_blocks_gating_and_resume(app, client, phase5_seeded):
    sid, token = make_student(app)
    h = auth_header(token)
    aid = assignment_id(client, h)
    topic_id, locked_id = first_topics(app)
    base = f'/api/lasak/journey/assignments/{aid}/topics'

    # Locked topic cannot be opened by typed URL.
    assert client.get(f'{base}/{locked_id}',
                      headers=h).status_code == 403
    # Cross-student assignment is invisible.
    _, other = make_student(app)
    assert client.get(f'{base}/{topic_id}',
                      headers=auth_header(other)).status_code == 404
    assert client.get(f'{base}/{topic_id}').status_code == 401

    payload = client.get(f'{base}/{topic_id}', headers=h).get_json()
    blocks = payload['learn']['blocks']
    assert len(blocks) >= 5
    types = [b['type'] for b in blocks]
    for expected in ('introduction', 'objectives', 'concepts',
                     'example', 'takeaways'):
        assert expected in types
    assert payload['topic']['contentStatus'] == 'draft'
    assert 'Student Learning Guide' in payload['topic']['sourceReference']
    assert 'video' in payload['learn']['missingMaterial']
    # Learn removed from student flow: Practice opens directly.
    assert payload['sections']['practice']['status'] == 'open'
    assert payload['sections']['simulate']['status'] == 'locked'
    assert payload['learn']['position'] == 0

    # Cannot finish Learn before reading to the last block.
    r = client.post(f'{base}/{topic_id}/complete-learn', headers=h)
    assert r.status_code == 409
    # Resume position persists server-side (survives new session).
    last = len(blocks) - 1
    r = client.put(f'{base}/{topic_id}/learn-progress', headers=h,
                   json={'position': last})
    assert r.status_code == 200
    assert client.put(f'{base}/{topic_id}/learn-progress', headers=h,
                      json={'position': 999}).status_code == 400
    again = client.get(f'{base}/{topic_id}', headers=h).get_json()
    assert again['learn']['position'] == last
    assert again['state'] == 'learning'

    r = client.post(f'{base}/{topic_id}/complete-learn', headers=h)
    assert r.get_json()['state'] == 'learn_done'
    payload = client.get(f'{base}/{topic_id}', headers=h).get_json()
    assert payload['sections']['practice']['status'] == 'open'
    assert payload['sections']['simulate']['status'] == 'locked'
    assert payload['sections']['practice']['labs']

    # Practice cannot complete without a real lab attempt.
    r = client.post(f'{base}/{topic_id}/complete-practice', headers=h)
    assert r.status_code == 409
    from lasak_labs_models import LasakLabAttempt, LasakTopicLab
    from models import db
    with app.app_context():
        lab = LasakTopicLab.query.filter_by(topic_id=topic_id).first()
        db.session.add(LasakLabAttempt(
            student_id=sid, lab_id=lab.id, submission={}, score=80,
            passed=True))
        db.session.commit()
    r = client.post(f'{base}/{topic_id}/complete-practice', headers=h)
    assert r.get_json()['state'] == 'practice_done'
    payload = client.get(f'{base}/{topic_id}', headers=h).get_json()
    assert payload['sections']['simulate']['status'] == 'open'
    assert payload['sections']['simulate']['href']
