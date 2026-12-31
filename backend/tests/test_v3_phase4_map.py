"""LASAK EDU v3 Phase 4: journey map payload + enrolment race fix."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def phase4_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def make_student(app):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name='Map Student',
                    email=f'map{n}@example.test', role='student')
        s.set_password('map-test-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def test_ensure_enrolment_idempotent_under_race(app, phase4_seeded):
    """Parallel first-load inserts must not raise / duplicate."""
    from lasak_models import LasakEnrolment
    from lasak_service import ensure_enrolment, get_course
    from models import Student, db
    sid, _ = make_student(app)
    with app.app_context():
        student = Student.query.get(sid)
        course = get_course()
        # Simulate the race loser: another request already inserted
        # the row after our existence check would have run.
        db.session.add(LasakEnrolment(student_id=sid,
                                      course_id=course.id))
        db.session.commit()
        first = ensure_enrolment(student, course)
        second = ensure_enrolment(student, course)
        assert first.id == second.id
        assert LasakEnrolment.query.filter_by(
            student_id=sid, course_id=course.id).count() == 1
        db.session.commit()


def test_ensure_enrolment_creates_once(app, phase4_seeded):
    from lasak_models import LasakEnrolment
    from lasak_service import ensure_enrolment, get_course
    from models import Student, db
    sid, _ = make_student(app)
    with app.app_context():
        student = Student.query.get(sid)
        course = get_course()
        a = ensure_enrolment(student, course)
        b = ensure_enrolment(student, course)
        assert a.id == b.id
        assert LasakEnrolment.query.filter_by(
            student_id=sid, course_id=course.id).count() == 1
        db.session.commit()


def test_map_payload_levels_rewards_locked_requirement(
        app, client, phase4_seeded):
    sid, token = make_student(app)
    r = client.get('/api/lasak/journey/assignments',
                   headers=auth_header(token))
    assert r.status_code == 200
    aid = r.get_json()['effectiveAssignmentId']
    r = client.get(f'/api/lasak/journey/assignments/{aid}/map',
                   headers=auth_header(token))
    assert r.status_code == 200
    assignment = r.get_json()['assignment']
    topics = [t for ph in assignment['phases']
              for m in ph['modules'] for t in m['topics']]
    assert len(assignment['phases']) == 4
    assert len(topics) == 63
    assert topics[0]['state'] in ('available', 'learning',
                                  'learn_done', 'practice_done')
    locked = [t for t in topics if t['state'] == 'locked']
    assert locked and all(t['lockedRequirement'] for t in locked)
    assert 'Complete' in locked[0]['lockedRequirement']
    assert assignment['rewards'] == {'balance': 0, 'unit': 'points'}
    assert assignment['xp'] == 0
    assert assignment['currentTopic']['id'] == topics[0]['id']


def _map_modules(client, token):
    r = client.get('/api/lasak/journey/assignments',
                   headers=auth_header(token))
    aid = r.get_json()['effectiveAssignmentId']
    r = client.get(f'/api/lasak/journey/assignments/{aid}/map',
                   headers=auth_header(token))
    assert r.status_code == 200
    assignment = r.get_json()['assignment']
    modules = [m for ph in assignment['phases'] for m in ph['modules']]
    return assignment, modules


def test_module_map_aggregation_current_locked(app, client,
                                               phase4_seeded):
    _sid, token = make_student(app)
    assignment, modules = _map_modules(client, token)
    assert len(modules) == 18
    assert modules[0]['state'] == 'current'
    assert assignment['currentModuleId'] == modules[0]['id']
    assert all(m['state'] == 'locked' for m in modules[1:])
    assert 'Module 01' in modules[1]['lockedRequirement']
    assert modules[0]['completedTopics'] == 0
    assert modules[0]['totalTopics'] == len(modules[0]['topics']) > 0
    assert modules[0]['xpReward'] > 0
    assert modules[0]['estimatedMinutes'] > 0


def test_module_map_automates_completion_and_unlock(
        app, client, phase4_seeded):
    sid, token = make_student(app)
    _a, modules = _map_modules(client, token)
    from lasak_journey_models import LasakTopicJourneyState
    from models import db
    with app.app_context():
        for topic in modules[0]['topics']:
            row = LasakTopicJourneyState.query.filter_by(
                student_id=sid, topic_id=topic['id']).first()
            row.state = 'completed'
            row.best_score = 92
        db.session.commit()
    assignment, modules = _map_modules(client, token)
    assert modules[0]['state'] == 'completed'
    assert modules[0]['stars'] == 3
    assert modules[0]['completedTopics'] == modules[0]['totalTopics']
    assert modules[1]['state'] == 'current'
    assert assignment['currentModuleId'] == modules[1]['id']


def test_module_map_demo_available_not_locked(app, client,
                                              phase4_seeded, monkeypatch):
    monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'true')
    from models import Student, db
    from routes.auth import generate_token
    with app.app_context():
        demo = Student.query.filter_by(
            email='demo.student@lasak.edu').first()
        if demo is None:
            demo = Student(name='Demo Student',
                           email='demo.student@lasak.edu',
                           role='student')
            demo.set_password('demo-test-password')
            db.session.add(demo)
            db.session.commit()
        token = generate_token(demo.id, 'student')
    _a, modules = _map_modules(client, token)
    assert modules[0]['state'] in ('current', 'completed')
    assert not any(m['state'] == 'locked' for m in modules)
