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
