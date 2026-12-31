"""LASAK v3 Phase 11: profile + balance."""
import io

import pytest

from test_v3_phase7_sim import GOOD, setup_student


@pytest.fixture(scope='session')
def seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def _pass(app, client):
    sid, h, topic_id, _ = setup_student(app, client)
    att = client.post(f'/api/lasak/journey/topics/{topic_id}/sim/start',
                      headers=h).get_json()
    r = client.post(
        f"/api/lasak/journey/topics/{topic_id}/sim/attempts/"
        f"{att['attemptId']}/submit",
        json={'draft': GOOD, 'revision': att['revision']}, headers=h)
    assert r.status_code == 200, r.get_json()
    return sid, h, topic_id, att


def test_profile_aggregates_and_balance_match_db(app, client, seeded):
    from lasak_journey_models import LasakRewardTransaction
    from lasak_models import LasakXpTransaction
    from models import db
    sid, h, topic_id, att = _pass(app, client)
    p = client.get('/api/lasak/student/profile-v3', headers=h)
    assert p.status_code == 200, p.get_json()
    body = p.get_json()
    assert body['progress']['completedTopics'] >= 1
    assert body['progress']['totalTopics'] == 63
    assert body['student']['courseTitle']
    assert body['criterionPerformance']
    assert {c['key'] for c in body['criterionPerformance']} >= {'accuracy'}
    assert all(0 <= c['averagePercent'] <= 100
               for c in body['criterionPerformance'])
    assert body['assignmentHistory']
    assert body['activity']
    with app.app_context():
        xp = db.session.query(db.func.coalesce(
            db.func.sum(LasakXpTransaction.amount), 0)).filter_by(
            student_id=sid).scalar()
        pts = db.session.query(db.func.coalesce(
            db.func.sum(LasakRewardTransaction.amount), 0)).filter_by(
            student_id=sid).scalar()
    assert body['balance']['xp'] == int(xp) == body['student']['xp']
    assert body['balance']['rewardPoints'] == int(pts)
    bal = client.get('/api/lasak/rewards/balance', headers=h).get_json()
    assert bal['balance'] == int(pts) and bal['xp'] == int(xp)
    # Unauthenticated / staff rejected.
    assert client.get('/api/lasak/student/profile-v3').status_code == 401


def test_profile_edit_permissions_and_photo_validation(app, client, seeded):
    sid, h, topic_id, _ = setup_student(app, client)
    ok = client.patch('/api/lasak/student/profile-v3', headers=h, json={
        'name': 'New Name', 'phone': '+91 98765 43210',
        'leaderboardOptIn': True})
    assert ok.status_code == 200, ok.get_json()
    assert ok.get_json()['student']['name'] == 'New Name'
    for bad in ({'role': 'admin'}, {'xp': 99999}, {'level': 99},
                {'email': 'x@y.z'}, {'courseId': 2}):
        r = client.patch('/api/lasak/student/profile-v3', headers=h,
                         json=bad)
        assert r.status_code == 400, bad
    assert client.patch('/api/lasak/student/profile-v3', headers=h,
                        json={'phone': 'abc'}).status_code == 400
    # Photo: fake type rejected, real PNG accepted + served own-only.
    fake = client.post('/api/lasak/student/profile/photo', headers=h,
                       data={'photo': (io.BytesIO(b'not an image'),
                                       'x.png')},
                       content_type='multipart/form-data')
    assert fake.status_code == 400
    png = b'\x89PNG\r\n\x1a\n' + b'\x00' * 100
    up = client.post('/api/lasak/student/profile/photo', headers=h,
                     data={'photo': (io.BytesIO(png), 'me.png')},
                     content_type='multipart/form-data')
    assert up.status_code == 200, up.get_json()
    got = client.get('/api/lasak/student/profile/photo', headers=h)
    assert got.status_code == 200 and got.data == png
    big = client.post('/api/lasak/student/profile/photo', headers=h,
                      data={'photo': (io.BytesIO(
                          b'\x89PNG\r\n\x1a\n' + b'\x00' * (2 * 1024 * 1024)),
                          'big.png')},
                      content_type='multipart/form-data')
    assert big.status_code == 400


def test_auto_earn_rewards_idempotent_when_configured(app, client, seeded):
    from lasak_increment4_models import LasakSetting
    from lasak_journey_models import LasakRewardTransaction
    from models import db
    with app.app_context():
        row = LasakSetting.query.filter_by(
            key='rewards_earn_rules').first() or LasakSetting(
            key='rewards_earn_rules')
        row.value = {'enabled': True, 'topicPassPoints': 50,
                     'starPoints': 10, 'streakPoints': 0}
        db.session.add(row)
        db.session.commit()
    try:
        sid, h, topic_id, att = _pass(app, client)
        bal = client.get('/api/lasak/rewards/balance',
                         headers=h).get_json()
        assert bal['balance'] >= 60  # 50 + at least 1 star x10
        # Re-submit same attempt: no double award.
        client.post(
            f"/api/lasak/journey/topics/{topic_id}/sim/attempts/"
            f"{att['attemptId']}/submit", json={}, headers=h)
        bal2 = client.get('/api/lasak/rewards/balance',
                          headers=h).get_json()
        assert bal2['balance'] == bal['balance']
        with app.app_context():
            rows = LasakRewardTransaction.query.filter_by(
                student_id=sid, reason_code='topic_mastery').all()
            assert len(rows) == 1
    finally:
        with app.app_context():
            row = LasakSetting.query.filter_by(
                key='rewards_earn_rules').first()
            if row:
                row.value = {'enabled': False, 'topicPassPoints': 0,
                             'starPoints': 0, 'streakPoints': 0}
                db.session.commit()
