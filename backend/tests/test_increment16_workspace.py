"""Increment 16: simulation workspace depth, evaluation detail,
weak-skill remedial loop, dashboard recent results/next action."""
import itertools
from datetime import datetime, timedelta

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
        s = Student(name=f'Inc16 {n}', email=f'inc16-{n}@example.test',
                    role='student')
        s.set_password('inc16-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def _first_lab(client, token):
    labs = client.get('/api/lasak/labs',
                      headers=auth_header(token)).get_json()['labs']
    return next(l for l in labs if not l['locked'])


def test_lab_detail_workspace_reference_no_scoring_leak(app, client, seeded):
    _, token = _student(app)
    lab = _first_lab(client, token)
    resp = client.get(f"/api/lasak/labs/{lab['slug']}",
                      headers=auth_header(token))
    assert resp.status_code == 200
    detail = resp.get_json()['lab']
    assert 'scoring' not in str(detail).lower().replace(
        'scoring…', '') or 'scoringKey' not in str(detail)
    assert 'scoringKey' not in str(detail)
    brief = detail['workspace']['clientBrief']
    assert brief['business'] and brief['objective'] and brief['audience']
    assert detail['workspace']['taskChecklist']
    assert detail['workspace']['inputChecklist']
    ref = detail['referenceMaterial']
    assert ref['subtopics'] and ref['keyTakeaways']
    assert ref['contentStatus'] == 'draft'


def test_failed_attempt_evaluation_hints_remedial_and_time(app, client, seeded):
    _, token = _student(app)
    headers = auth_header(token)
    lab = _first_lab(client, token)
    started = (datetime.utcnow() - timedelta(minutes=6)).isoformat() + 'Z'
    resp = client.post(f"/api/lasak/labs/{lab['slug']}/attempts",
                       json={'submission': {}, 'difficulty': 'intermediate',
                             'startedAt': started},
                       headers=headers)
    assert resp.status_code == 201, resp.get_json()
    body = resp.get_json()
    attempt = body['attempt']
    assert attempt['passed'] is False
    assert attempt['durationSeconds'] >= 300
    assert attempt['startedAt']
    ev = attempt['evaluation']
    assert ev['mistakes'] and ev['improvements'] and ev['weakCriteria']
    assert all('status' in r for r in attempt['rubric'])
    assert body['hints']
    assert body['remedial'] and body['remedial'][0]['kind'] == 'retry_lab'
    assert body['remedial'][0]['difficulty'] == 'beginner'

    # Detail now carries retry hints; dashboard surfaces remedial+recent.
    detail = client.get(f"/api/lasak/labs/{lab['slug']}",
                        headers=headers).get_json()['lab']
    assert detail['hints']
    assert detail['attempts'][0]['durationSeconds'] >= 300

    dash = client.get('/api/lasak/student/dashboard',
                      headers=headers).get_json()
    assert dash['recentSimulationResults']
    assert dash['recentSimulationResults'][0]['labSlug'] == lab['slug']
    assert dash['remedialPractice']
    assert dash['nextAction']['kind'] == 'remedial_lab'

    insights = client.get('/api/lasak/student/insights',
                          headers=headers).get_json()
    assert insights['recentSimulationResults']
    assert insights['remedialPractice']


def test_future_started_at_rejected_duration(app, client, seeded):
    _, token = _student(app)
    lab = _first_lab(client, token)
    future = (datetime.utcnow() + timedelta(hours=2)).isoformat() + 'Z'
    resp = client.post(f"/api/lasak/labs/{lab['slug']}/attempts",
                       json={'submission': {}, 'startedAt': future},
                       headers=auth_header(token))
    assert resp.status_code == 201
    assert resp.get_json()['attempt']['durationSeconds'] is None
