"""LASAK EDU v3 Phase 6: tutorial engine config + Keyword Research
practice (simulated dataset, autosave draft, server-verified
completion even when tutorial skipped)."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def phase6_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def make_student(app):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name='Keyword Student',
                    email=f'kw{n}@example.test', role='student')
        s.set_password('kw-test-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def keyword_topic(app):
    from lasak_models import LasakModule, LasakTopic
    with app.app_context():
        module = LasakModule.query.filter_by(number=3).first()
        topic = (LasakTopic.query.filter_by(module_id=module.id)
                 .filter(LasakTopic.title.ilike('%keyword%')).first())
        other = (LasakTopic.query.filter_by(module_id=module.id)
                 .filter(~LasakTopic.title.ilike('%keyword%')).first())
        return topic.id, other.id


def setup_student(app, client, state='learn_done'):
    sid, token = make_student(app)
    h = auth_header(token)
    aid = client.get('/api/lasak/journey/assignments',
                     headers=h).get_json()['assignments'][0]['id']
    topic_id, other_id = keyword_topic(app)
    # Materialise journey states, then set the keyword topic state.
    client.get(f'/api/lasak/journey/topics/{topic_id}/state', headers=h)
    from lasak_journey_models import LasakTopicJourneyState
    from models import db
    with app.app_context():
        row = LasakTopicJourneyState.query.filter_by(
            student_id=sid, topic_id=topic_id).first()
        row.state = state
        db.session.commit()
    base = (f'/api/lasak/journey/assignments/{aid}/topics/{topic_id}'
            '/keyword-practice')
    return sid, h, aid, topic_id, other_id, base


GOOD = {'query': 'cake', 'searched': True,
        'primaryKeyword': 'birthday cake order online coimbatore',
        'intent': 'transactional', 'mappedPage': 'order-online'}


def test_config_tutorial_steps_and_gating(app, client, phase6_seeded):
    sid, h, aid, topic_id, other_id, base = setup_student(app, client)
    payload = client.get(base, headers=h).get_json()
    assert payload['workspaceKey'] == 'keyword-research'
    assert 'Simulated' in payload['scenario']['dataLabel']
    steps = payload['tutorial']['steps']
    assert [s['id'] for s in steps] == [
        'kw-01', 'kw-02', 'kw-03', 'kw-04', 'kw-05', 'kw-06', 'kw-07']
    assert steps[0]['targetId'] == 'keyword-search-input'
    assert payload['tutorial']['hintAfterFails'] == 2
    assert payload['tutorial']['hintAfterIdleSeconds'] == 20
    assert payload['tutorial']['status'] == 'not_started'
    # Non-keyword topic: not configured.
    other = (f'/api/lasak/journey/assignments/{aid}/topics/{other_id}'
             '/keyword-practice')
    assert client.get(other, headers=h).status_code == 404
    assert client.get(base).status_code == 401


def test_locked_blocked_practice_opens_without_learn(app, client,
                                             phase6_seeded):
    _, h, _, _, _, base = setup_student(app, client, state='locked')
    assert client.get(base, headers=h).status_code == 403
    # No Learn gate: practice opens from available/learning too.
    _, h2, _, _, _, base2 = setup_student(app, client, state='learning')
    assert client.get(base2, headers=h2).status_code == 200


def test_search_simulated_no_intent_leak(app, client, phase6_seeded):
    _, h, _, _, _, base = setup_student(app, client)
    r = client.post(f'{base}/search', headers=h, json={'query': 'ca'})
    assert r.status_code == 400
    payload = client.post(f'{base}/search', headers=h,
                          json={'query': 'cake'}).get_json()
    assert payload['results']
    assert 'Simulated' in payload['dataLabel']
    for row in payload['results']:
        assert 'intent' not in row  # answer key stays server-side
        assert row['volume'] > 0 and 0 <= row['difficulty'] <= 100


def test_draft_autosave_feedback_and_submit(app, client,
                                            phase6_seeded):
    sid, h, aid, topic_id, _, base = setup_student(app, client)
    # Wrong intent -> specific feedback, submit refused.
    bad = dict(GOOD, intent='informational')
    res = client.put(f'{base}/draft', headers=h,
                     json={'draft': bad}).get_json()
    assert res['requiredComplete'] is False
    assert 'transactional' in res['feedback']['intent']
    assert client.post(f'{base}/submit', headers=h,
                       json={'draft': bad}).status_code == 409
    # Draft persisted server-side (reload sees it).
    payload = client.get(base, headers=h).get_json()
    assert payload['draft']['primaryKeyword'] == GOOD['primaryKeyword']
    assert payload['attempts'] == 1
    # Skip tutorial, then complete required actions: still completes.
    client.put(f'/api/lasak/journey/topics/{topic_id}/tutorial-progress',
               headers=h, json={'tutorialKey': 'keyword-research-practice',
                                'tutorialVersion': 1, 'status': 'skipped',
                                'currentStep': 2})
    res = client.post(f'{base}/submit', headers=h,
                      json={'draft': GOOD}).get_json()
    assert res['status'] == 'submitted'
    assert res['topicState'] == 'practice_done'
    # Unlimited retries: re-submit idempotent, attempts keep counting.
    res2 = client.post(f'{base}/submit', headers=h,
                       json={'draft': GOOD}).get_json()
    assert res2['attempts'] == res['attempts'] + 1
    # Tutorial status persisted per student/topic/version.
    tut = client.get(base, headers=h).get_json()['tutorial']
    assert tut['status'] == 'skipped'


def test_tutorial_completed_not_autoshown_and_replay(app, client,
                                                     phase6_seeded):
    _, h, _, topic_id, _, base = setup_student(app, client)
    url = f'/api/lasak/journey/topics/{topic_id}/tutorial-progress'
    body = {'tutorialKey': 'keyword-research-practice',
            'tutorialVersion': 1}
    client.put(url, headers=h, json={**body, 'status': 'completed',
                                     'currentStep': 6})
    assert client.get(base, headers=h).get_json(
    )['tutorial']['status'] == 'completed'
    # Stale client cannot reopen; explicit replay can.
    client.put(url, headers=h, json={**body, 'status': 'in_progress',
                                     'currentStep': 0})
    assert client.get(base, headers=h).get_json(
    )['tutorial']['status'] == 'completed'
    client.put(url, headers=h, json={**body, 'status': 'in_progress',
                                     'currentStep': 0, 'replay': True})
    assert client.get(base, headers=h).get_json(
    )['tutorial']['status'] == 'in_progress'
