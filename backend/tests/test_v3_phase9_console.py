"""LASAK v3 Phase 9: staff/admin console."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(900)


@pytest.fixture(scope='session')
def phase9_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def _actor(app, role):
    from models import Admin, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        a = Admin(username=f'console{n}', email=f'console{n}@example.test',
                  role=role, name=f'Console {role}')
        a.set_password('console-test-password')
        db.session.add(a)
        db.session.commit()
        return a.id, auth_header(generate_token(a.id, role))


def _keyword_topic(app):
    from lasak_models import LasakModule, LasakTopic
    with app.app_context():
        m = LasakModule.query.filter_by(number=3).first()
        t = (LasakTopic.query.filter_by(module_id=m.id)
             .filter(LasakTopic.title.ilike('%keyword%')).first())
        other = (LasakTopic.query.filter_by(module_id=m.id)
                 .filter(~LasakTopic.title.ilike('%keyword%')).first())
        return t.id, other.id


def test_permissions_and_overview(app, client, phase9_seeded):
    assert client.get('/api/lasak/staff/console/overview').status_code == 401
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name='Plain', email=f'plain{n}@example.test',
                    role='student')
        s.set_password('plain-test-password')
        db.session.add(s)
        db.session.commit()
        sh = auth_header(generate_token(s.id, 'student'))
    assert client.get('/api/lasak/staff/console/overview',
                      headers=sh).status_code == 403
    _aid, staff = _actor(app, 'staff')
    r = client.get('/api/lasak/staff/console/overview', headers=staff)
    assert r.status_code == 200
    body = r.get_json()
    assert len(body['topics']) == 63
    assert body['rewardRules']['enabled'] is False
    assert body['integrations'] and body['users']
    kw = [t for t in body['topics'] if t['moduleCode'] == '03'
          and 'keyword' in t['title'].lower()][0]
    assert kw['gate']['ready'] is True, kw['gate']
    # Staff cannot set reward rules / scopes (admin only).
    assert client.put('/api/lasak/staff/console/reward-rules',
                      json={'rules': {}}, headers=staff).status_code == 403


def test_publish_gate_and_workflow(app, client, phase9_seeded):
    _aid, staff = _actor(app, 'staff')
    kw_id, other_id = _keyword_topic(app)
    # Unknown sim type + bogus tutorial target -> gate fails.
    r = client.put(f'/api/lasak/staff/console/topics/{other_id}/config',
                   json={'simType': 'no-such-sim',
                         'tutorialTargets': ['no-such-target'],
                         'criticalFailures': ['x']}, headers=staff)
    assert r.status_code == 200
    gate = r.get_json()['gate']
    assert gate['ready'] is False
    assert any('not yet available' in m for m in gate['missing'])
    assert any('tutorial target' in m for m in gate['missing'])
    client.post(f'/api/lasak/staff/console/topics/{other_id}/transition',
                json={'to': 'draft'}, headers=staff)
    client.post(f'/api/lasak/staff/console/topics/{other_id}/transition',
                json={'to': 'review'}, headers=staff)
    r = client.post(
        f'/api/lasak/staff/console/topics/{other_id}/transition',
        json={'to': 'published'}, headers=staff)
    assert r.status_code == 409 and r.get_json()['missing']
    # Keyword topic: draft -> review -> published passes the gate.
    for to in ('draft', 'review', 'published'):
        r = client.post(
            f'/api/lasak/staff/console/topics/{kw_id}/transition',
            json={'to': to}, headers=staff)
        assert r.status_code == 200, (to, r.get_json())
    assert r.get_json()['publishState'] == 'published'
    # Invalid jump + bad passing score.
    assert client.post(
        f'/api/lasak/staff/console/topics/{kw_id}/transition',
        json={'to': 'review'}, headers=staff).status_code == 409
    assert client.put(
        f'/api/lasak/staff/console/topics/{kw_id}/config',
        json={'passingScore': 101}, headers=staff).status_code == 400


def test_preview_move_assign_review(app, client, phase9_seeded):
    _aid, staff = _actor(app, 'staff')
    kw_id, _other = _keyword_topic(app)
    r = client.get(f'/api/lasak/staff/console/topics/{kw_id}/preview',
                   headers=staff)
    assert r.status_code == 200
    body = r.get_json()
    assert body['previewAs'] == 'student' and body['learnBlocks']
    assert body['passingScore'] == 70
    # Move swaps order within module and back.
    before = client.get('/api/lasak/staff/console/overview',
                        headers=staff).get_json()['topics']
    kw = [t for t in before if t['id'] == kw_id][0]
    direction = 'down' if kw['orderIndex'] == min(
        t['orderIndex'] for t in before
        if t['moduleCode'] == kw['moduleCode']) else 'up'
    r = client.post(f'/api/lasak/staff/console/topics/{kw_id}/move',
                    json={'direction': direction}, headers=staff)
    assert r.status_code == 200
    assert r.get_json()['orderIndex'] != kw['orderIndex']
    client.post(f'/api/lasak/staff/console/topics/{kw_id}/move',
                json={'direction': 'up' if direction == 'down' else 'down'},
                headers=staff)
    # Assign journey (camelCase) + pending review override with audit.
    from test_v3_phase7_sim import setup_student
    sid, _h, topic_id, _o = setup_student(app, client,
                                          state='pending_review')
    from lasak_journey_models import LasakTopicJourneyState
    from models import db
    with app.app_context():
        row = LasakTopicJourneyState.query.filter_by(
            student_id=sid, topic_id=topic_id).first()
        row.submission_type, row.submission_id = 'sim_attempt', 1
        db.session.commit()
    r = client.post('/api/lasak/staff/journey/assignments',
                    json={'studentId': sid, 'dueDate': '2027-01-15'},
                    headers=staff)
    assert r.status_code in (200, 201)
    overview = client.get('/api/lasak/staff/console/overview',
                          headers=staff).get_json()
    assert any(p['studentId'] == sid
               for p in overview['progress']['pendingReviews'])
    r = client.post(f'/api/lasak/staff/journey/topics/{topic_id}/review',
                    json={'studentId': sid, 'outcome': 'completed',
                          'score': 85,
                          'attestation': 'Reviewed submission manually'},
                    headers=staff)
    assert r.status_code == 200 and r.get_json()['state'] == 'completed'
    overview = client.get('/api/lasak/staff/console/overview',
                          headers=staff).get_json()
    assert any(a['action'] == 'console.topic.transition'
               for a in overview['audit'])


def test_admin_reward_rules_and_scope(app, client, phase9_seeded):
    admin_id, admin = _actor(app, 'admin')
    r = client.put('/api/lasak/staff/console/reward-rules',
                   json={'rules': {'enabled': True, 'topicPassPoints': 10,
                                   'starPoints': 2, 'streakPoints': 1}},
                   headers=admin)
    assert r.status_code == 200
    assert r.get_json()['rewardRules']['topicPassPoints'] == 10
    assert client.put('/api/lasak/staff/console/reward-rules',
                      json={'rules': {'topicPassPoints': -5}},
                      headers=admin).status_code == 400
    from lasak_increment15_models import LasakBatch
    from models import db
    with app.app_context():
        batch = LasakBatch(name='Phase9 Batch')
        db.session.add(batch)
        db.session.commit()
        batch_id = batch.id
    r = client.post('/api/lasak/staff/console/staff-batch-scopes',
                    json={'staffId': admin_id, 'batchId': batch_id},
                    headers=admin)
    assert r.status_code == 201
    r = client.post('/api/lasak/staff/console/staff-batch-scopes',
                    json={'staffId': admin_id, 'batchId': batch_id},
                    headers=admin)
    assert r.status_code == 200 and r.get_json()['created'] is False
