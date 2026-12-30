"""Increment 15 v2: staff assistant, materials, batches, topic
management, assignment fields, lab difficulty + drafts."""
import io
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
        s = Student(name=f'V2 Student {n}',
                    email=f'v2student{n}@example.test', role='student')
        s.set_password('v2-test-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def _staff(app, role='staff'):
    from models import Admin, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        a = Admin(username=f'v2staff{n}', name=f'V2 Staff {n}', email=f'v2staff{n}@example.test',
                  role=role)
        a.set_password('v2-test-password')
        db.session.add(a)
        db.session.commit()
        return a.id, generate_token(a.id, role)


def test_staff_assistant_authz_and_insights(app, client, seeded):
    sid, stok = _student(app)
    assert client.get('/api/lasak/staff-assistant/insights',
                      headers=auth_header(stok)).status_code == 403
    assert client.get('/api/lasak/staff-assistant/insights'
                      ).status_code == 401
    _aid, atok = _staff(app, role='admin')
    resp = client.get('/api/lasak/staff-assistant/insights',
                      headers=auth_header(atok))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['source'] == 'deterministic-platform-data'
    chat = client.post('/api/lasak/staff-assistant/chat',
                       json={'question': 'who is struggling?'},
                       headers=auth_header(atok))
    assert chat.status_code == 200 and chat.get_json()['answer']


def test_recommendation_flow_never_auto_assigns(app, client, seeded):
    sid, stok = _student(app)
    _aid, atok = _staff(app, role='admin')
    # Seed a failed lab attempt so the student is struggling.
    from lasak_labs_models import LasakLabAttempt, LasakTopicLab
    from models import db
    with app.app_context():
        lab = LasakTopicLab.query.first()
        for score in (30.0, 40.0):
            db.session.add(LasakLabAttempt(
                student_id=sid, lab_id=lab.id, score=score,
                passed=False, rubric=[{'criterion': 'Accuracy',
                                       'score': 30}]))
        db.session.commit()
    resp = client.post('/api/lasak/staff-assistant/recommendations',
                       json={}, headers=auth_header(atok))
    assert resp.status_code == 201
    created = [r for r in resp.get_json()['created']
               if r['studentId'] == sid]
    assert created and created[0]['status'] == 'draft'
    rec_id = created[0]['id']
    # Assign before approve is refused.
    resp = client.patch(
        f'/api/lasak/staff-assistant/recommendations/{rec_id}',
        json={'action': 'assign'}, headers=auth_header(atok))
    assert resp.status_code == 409
    resp = client.patch(
        f'/api/lasak/staff-assistant/recommendations/{rec_id}',
        json={'action': 'approve', 'title': 'Edited remedial title'},
        headers=auth_header(atok))
    assert resp.get_json()['recommendation']['status'] == 'approved'
    resp = client.patch(
        f'/api/lasak/staff-assistant/recommendations/{rec_id}',
        json={'action': 'assign'}, headers=auth_header(atok))
    rec = resp.get_json()['recommendation']
    assert rec['status'] == 'assigned' and rec['assignmentId']


def test_material_upload_extract_approve_publish(app, client, seeded):
    _aid, atok = _staff(app, role='admin')
    _sid, stok = _student(app)
    payload = {'file': (io.BytesIO(
        b'Search Engine Basics\nCrawling and indexing explained.\n'
        b'Keyword Research\nIntent matters.\n'), 'notes.txt')}
    assert client.post('/api/lasak/staff/materials', data=payload,
                       content_type='multipart/form-data',
                       headers=auth_header(stok)).status_code == 403
    payload = {'file': (io.BytesIO(
        b'Search Engine Basics\nCrawling and indexing explained.\n'
        b'Keyword Research\nIntent matters.\n'), 'notes.txt')}
    resp = client.post('/api/lasak/staff/materials', data=payload,
                       content_type='multipart/form-data',
                       headers=auth_header(atok))
    assert resp.status_code == 201, resp.get_json()
    material = resp.get_json()['material']
    assert material['status'] == 'draft'
    assert material['extractedChars'] > 0
    bad = {'file': (io.BytesIO(b'x'), 'evil.exe')}
    assert client.post('/api/lasak/staff/materials', data=bad,
                       content_type='multipart/form-data',
                       headers=auth_header(atok)).status_code == 400
    mid = material['id']
    assert client.patch(f'/api/lasak/staff/materials/{mid}',
                        json={'action': 'publish'},
                        headers=auth_header(atok)).status_code == 409
    client.patch(f'/api/lasak/staff/materials/{mid}',
                 json={'action': 'approve'}, headers=auth_header(atok))
    resp = client.patch(f'/api/lasak/staff/materials/{mid}',
                        json={'action': 'publish'},
                        headers=auth_header(atok))
    assert resp.get_json()['material']['status'] == 'published'


def test_batches_topic_management_assignment_fields(app, client, seeded):
    sid, _stok = _student(app)
    _aid, atok = _staff(app, role='admin')
    resp = client.post('/api/lasak/staff/batches',
                       json={'name': 'Batch A'}, headers=auth_header(atok))
    assert resp.status_code == 201
    batch_id = resp.get_json()['batch']['id']
    from lasak_models import LasakModule, LasakTopic
    with app.app_context():
        topic = LasakTopic.query.first()
        module_id = LasakModule.query.first().id
        topic_id = topic.id
    resp = client.patch(f'/api/lasak/staff/batches/{batch_id}',
                        json={'student_ids': [sid],
                              'topic_ids': [topic_id]},
                        headers=auth_header(atok))
    batch = resp.get_json()['batch']
    assert batch['studentIds'] == [sid] and batch['topicIds'] == [topic_id]
    resp = client.patch(f'/api/lasak/staff/topics/{topic_id}',
                        json={'status': 'published', 'passing_score': 80,
                              'simulation_enabled': False,
                              'unlock_override': True},
                        headers=auth_header(atok))
    topic = resp.get_json()['topic']
    assert topic['passingScore'] == 80
    assert topic['simulationEnabled'] is False
    assert topic['unlockOverride'] is True
    # restore for other tests
    client.patch(f'/api/lasak/staff/topics/{topic_id}',
                 json={'simulation_enabled': True},
                 headers=auth_header(atok))
    resp = client.post('/api/lasak/staff/assignments', json={
        'module_id': module_id, 'title': 'Remedial SEO task',
        'difficulty': 'advanced', 'assignment_type': 'remedial',
        'deadline': '2027-01-15T10:00:00',
        'deliverables': ['Audit doc', 'Fix list']},
        headers=auth_header(atok))
    assert resp.status_code == 201, resp.get_json()
    a = resp.get_json()['assignment']
    assert a['difficulty'] == 'advanced'
    assert a['assignmentType'] == 'remedial'
    assert a['deliverables'] == ['Audit doc', 'Fix list']


def test_lab_draft_and_difficulty(app, client, seeded):
    sid, stok = _student(app)
    slug = 'm01-ecosystem-channel-builder'
    resp = client.put(f'/api/lasak/labs/{slug}/draft',
                      json={'answers': {'ctr_pct': '3'},
                            'difficulty': 'advanced'},
                      headers=auth_header(stok))
    assert resp.status_code == 200, resp.get_json()
    resp = client.get(f'/api/lasak/labs/{slug}/draft',
                      headers=auth_header(stok))
    assert resp.get_json()['draft']['answers'] == {'ctr_pct': '3'}
    # Difficulty changes pass threshold + XP ceiling server-side.
    from lasak_labs_models import LasakTopicLab
    from lasak_labs_service import submit_lab_attempt
    from models import Student
    with app.app_context():
        lab = LasakTopicLab.query.filter_by(slug=slug).first()
        student = Student.query.get(sid)
        result = submit_lab_attempt(student, lab, {},
                                    difficulty='professional')
        assert result['passThreshold'] == 90
        assert result['xpMax'] == round(lab.xp_reward * 1.5)
        assert result['attempt']['score'] < 90
