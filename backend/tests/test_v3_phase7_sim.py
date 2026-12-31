"""LASAK EDU v3 Phase 7: full-screen simulation attempts."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)
GOOD = {
    'businessDescription': 'Sweet Crumb Bakery sells custom cakes '
                           'in Coimbatore for birthdays and weddings.',
    'audience': 'Families and offices ordering cakes in Coimbatore.',
    'query': 'cake', 'searched': True,
    'primaryKeyword': 'birthday cake order online coimbatore',
    'primaryIntent': 'transactional', 'mappedPage': 'order-online',
    'secondaryKeywords': [
        {'keyword': 'best bakery in coimbatore', 'intent': 'commercial',
         'mappedPage': 'cakes-menu'}],
    'strategy': 'Target transactional long-tail keywords first for '
                'orders, support with commercial comparison pages, '
                'and review simulated volume monthly.'}


@pytest.fixture(scope='session')
def phase7_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def setup_student(app, client, state='practice_done'):
    from lasak_journey_models import LasakTopicJourneyState
    from lasak_models import LasakModule, LasakTopic
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name='Sim Student', email=f'sim{n}@example.test',
                    role='student')
        s.set_password('sim-test-password')
        db.session.add(s)
        db.session.commit()
        sid, token = s.id, generate_token(s.id, 'student')
        module = LasakModule.query.filter_by(number=3).first()
        topic = (LasakTopic.query.filter_by(module_id=module.id)
                 .filter(LasakTopic.title.ilike('%keyword%')).first())
        other = (LasakTopic.query.filter_by(module_id=module.id)
                 .filter(~LasakTopic.title.ilike('%keyword%')).first())
        topic_id, other_id = topic.id, other.id
    h = auth_header(token)
    client.get('/api/lasak/journey/assignments', headers=h)
    client.get(f'/api/lasak/journey/topics/{topic_id}/state', headers=h)
    with app.app_context():
        row = LasakTopicJourneyState.query.filter_by(
            student_id=sid, topic_id=topic_id).first()
        row.state = state
        db.session.commit()
    return sid, h, topic_id, other_id


def test_start_gating_and_resume(app, client, phase7_seeded):
    sid, h, topic_id, other_id = setup_student(app, client,
                                               state='learn_done')
    r = client.post(f'/api/lasak/journey/topics/{topic_id}/sim/start',
                    headers=h)
    assert r.status_code == 403  # practice not done
    sid, h, topic_id, other_id = setup_student(app, client)
    r = client.post(f'/api/lasak/journey/topics/{other_id}/sim/start',
                    headers=h)
    # Phase 12: other M03 topic now has an on-page/audit workspace;
    # still gated until Learn+Practice done for that topic.
    assert r.status_code == 403
    payload = client.post(
        f'/api/lasak/journey/topics/{topic_id}/sim/start',
        headers=h).get_json()
    assert payload['workspaceType'] == 'keyword-research'
    assert payload['topicState'] == 'simulating'
    assert 'Simulated' in payload['brief']['dataLabel']
    again = client.post(
        f'/api/lasak/journey/topics/{topic_id}/sim/start',
        headers=h).get_json()
    assert again['attemptId'] == payload['attemptId']  # resume draft


def test_autosave_revision_submit_idempotent_immutable(
        app, client, phase7_seeded):
    sid, h, topic_id, _ = setup_student(app, client)
    start = client.post(
        f'/api/lasak/journey/topics/{topic_id}/sim/start',
        headers=h).get_json()
    aid, rev = start['attemptId'], start['revision']
    base = f'/api/lasak/journey/topics/{topic_id}/sim/attempts/{aid}'
    saved = client.put(base + '/draft', headers=h,
                       json={'draft': GOOD, 'revision': rev})
    assert saved.status_code == 200
    new_rev = saved.get_json()['revision']
    stale = client.put(base + '/draft', headers=h,
                       json={'draft': GOOD, 'revision': rev})
    assert stale.status_code == 409  # multi-tab version check
    got = client.get(base, headers=h).get_json()
    assert got['draft']['primaryKeyword'] == GOOD['primaryKeyword']
    assert got['revision'] == new_rev
    # Incomplete submit rejected with deliverables list.
    sid2, h2, topic_id2, _ = setup_student(app, client)
    s2 = client.post(f'/api/lasak/journey/topics/{topic_id2}/sim/start',
                     headers=h2).get_json()
    bad = client.post(
        f"/api/lasak/journey/topics/{topic_id2}/sim/attempts/"
        f"{s2['attemptId']}/submit", headers=h2, json={'draft': {}})
    assert bad.status_code == 409
    # Cross-student attempt hidden.
    assert client.get(base, headers=h2).status_code == 404
    done = client.post(base + '/submit', headers=h,
                       json={'draft': GOOD, 'revision': new_rev})
    assert done.status_code == 200
    body = done.get_json()
    assert body['status'] == 'submitted'
    # Phase 8: submit evaluates immediately (GOOD payload passes).
    assert body['topicState'] == 'completed'
    assert body['evaluation'] == 'evaluated'
    assert body['result']['outcome'] == 'completed'
    again = client.post(base + '/submit', headers=h, json={})
    assert again.status_code == 200  # idempotent
    assert again.get_json()['attemptId'] == aid
    imm = client.put(base + '/draft', headers=h,
                     json={'draft': GOOD,
                           'revision': body['revision']})
    assert imm.status_code == 409  # immutable
    # Journey state carries the sim_attempt submission reference.
    from lasak_journey_models import LasakTopicJourneyState
    with app.app_context():
        row = LasakTopicJourneyState.query.filter_by(
            student_id=sid, topic_id=topic_id).first()
        assert row.submission_type == 'sim_attempt'
        assert row.submission_id == aid


def test_search_and_staff_registry(app, client, phase7_seeded):
    sid, h, topic_id, _ = setup_student(app, client)
    r = client.post(f'/api/lasak/journey/topics/{topic_id}/sim/search',
                    headers=h, json={'query': 'cake'})
    assert r.status_code == 200
    results = r.get_json()['results']
    assert results and all('intent' not in x for x in results)
    assert client.get('/api/lasak/staff/simulator-registry',
                      headers=h).status_code == 403
