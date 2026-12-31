"""LASAK EDU v3 Phase 2: journey models/APIs, guards, rewards,
migration safety. Additive only; XP/certificates preserved."""
import itertools
import os
import sqlite3
import subprocess
import sys

import pytest

from conftest import auth_header

_counter = itertools.count(1)
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope='session')
def journey_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def make_student(app, email=None):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name='Journey Student',
                    email=email or f'journey{n}@example.test',
                    role='student')
        s.set_password('journey-test-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def make_lab_attempt(app, sid, topic_id, score=85):
    from lasak_labs_models import LasakLabAttempt, LasakTopicLab
    from models import db
    with app.app_context():
        lab = LasakTopicLab.query.filter_by(topic_id=topic_id).first()
        if lab is None:
            from lasak_models import LasakTopic
            topic = LasakTopic.query.get(topic_id)
            lab = LasakTopicLab(
                slug=f'journey-test-lab-{topic_id}',
                module_id=topic.module_id, topic_id=topic_id,
                title='Journey test lab', lab_type='builder',
                scenario_brief='test', tasks=[], inputs_schema=[],
                scoring_key={})
            db.session.add(lab)
            db.session.flush()
        att = LasakLabAttempt(student_id=sid, lab_id=lab.id,
                              submission={}, score=score,
                              passed=score >= 70)
        db.session.add(att)
        db.session.commit()
        return att.id


def staff_token(app):
    from models import Admin, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        a = Admin(username=f'jstaff{n}', email=f'jstaff{n}@example.test',
                  role='staff')
        a.set_password('staff-test-password')
        db.session.add(a)
        db.session.commit()
        return a.id, generate_token(a.id, 'staff')


def topics(app):
    from lasak_models import LasakModule, LasakTopic
    with app.app_context():
        mods = LasakModule.query.order_by(LasakModule.number).all()
        first = sorted(mods[0].topics, key=lambda t: t.order_index)
        return [t.id for t in first]


def test_assignments_default_idempotent_and_map_states(
        app, client, journey_seeded):
    sid, token = make_student(app)
    r1 = client.get('/api/lasak/journey/assignments',
                    headers=auth_header(token))
    assert r1.status_code == 200, r1.get_json()
    rows = r1.get_json()['assignments']
    assert len(rows) == 1
    assert rows[0]['progress']['totalTopics'] == 63
    assert rows[0]['progress']['completedTopics'] == 0
    assert rows[0]['currentTopic']['state'] == 'available'
    r2 = client.get('/api/lasak/journey/assignments',
                    headers=auth_header(token))
    assert len(r2.get_json()['assignments']) == 1  # idempotent
    aid = rows[0]['id']
    m = client.get(f'/api/lasak/journey/assignments/{aid}/map',
                   headers=auth_header(token))
    assert m.status_code == 200
    phases = m.get_json()['assignment']['phases']
    assert len(phases) == 4
    t0 = phases[0]['modules'][0]['topics'][0]
    t1 = phases[0]['modules'][0]['topics'][1]
    assert t0['state'] == 'available'
    assert t1['state'] == 'locked'
    assert t0['sections'] == ['learn', 'practice', 'simulate']


def test_cross_student_and_auth_permissions(app, client, journey_seeded):
    _, token_a = make_student(app)
    _, token_b = make_student(app)
    aid = client.get('/api/lasak/journey/assignments',
                     headers=auth_header(token_a)
                     ).get_json()['assignments'][0]['id']
    # B cannot read A's assignment map
    r = client.get(f'/api/lasak/journey/assignments/{aid}/map',
                   headers=auth_header(token_b))
    assert r.status_code == 404
    # unauthenticated
    assert client.get('/api/lasak/journey/assignments').status_code == 401
    assert client.get('/api/lasak/rewards/balance').status_code == 401
    # student cannot staff-assign / award / review
    t0 = topics(app)[0]
    assert client.post('/api/lasak/staff/journey/assignments',
                       json={'student_id': 1},
                       headers=auth_header(token_a)).status_code == 403
    assert client.post('/api/lasak/staff/rewards/award',
                       json={'student_id': 1, 'amount': 5,
                             'idempotency_key': 'x1'},
                       headers=auth_header(token_a)).status_code == 403
    assert client.post(f'/api/lasak/staff/journey/topics/{t0}/review',
                       json={'student_id': 1, 'outcome': 'completed'},
                       headers=auth_header(token_a)).status_code == 403


def test_transition_guards_pass_gated_and_no_client_score(
        app, client, journey_seeded):
    sid, token = make_student(app)
    _, staff = staff_token(app)
    t0, t1 = topics(app)[:2]
    h = auth_header(token)
    # locked topic cannot start
    r = client.post(f'/api/lasak/journey/topics/{t1}/transition',
                    json={'action': 'start_learn'}, headers=h)
    assert r.status_code == 403
    # cannot skip learn/practice
    r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': 'start_simulate'}, headers=h)
    assert r.status_code == 409
    # client score rejected
    r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': 'start_learn', 'score': 100},
                    headers=h)
    assert r.status_code == 400
    for action, state in [('start_learn', 'learning'),
                          ('complete_learn', 'learn_done'),
                          ('complete_practice', 'practice_done'),
                          ('start_simulate', 'simulating')]:
        r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                        json={'action': action}, headers=h)
        assert r.status_code == 200, (action, r.get_json())
        assert r.get_json()['state'] == state
    # submit without an actual submission record is refused (point 3)
    r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': 'submit'}, headers=h)
    assert r.status_code == 400
    att_id = make_lab_attempt(app, sid, t0, score=50)
    r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': 'submit',
                          'submission': {'type': 'lab_attempt',
                                         'id': att_id}}, headers=h)
    assert r.status_code == 200 and r.get_json()['state'] == 'submitted'
    assert r.get_json()['submission'] == {'type': 'lab_attempt',
                                          'id': att_id}
    # staff review below passing cannot complete
    r = client.post(f'/api/lasak/staff/journey/topics/{t0}/review',
                    json={'student_id': sid, 'outcome': 'completed',
                          'score': 50}, headers=auth_header(staff))
    assert r.status_code == 409
    r = client.post(f'/api/lasak/staff/journey/topics/{t0}/review',
                    json={'student_id': sid, 'outcome': 'failed',
                          'score': 50}, headers=auth_header(staff))
    assert r.get_json()['state'] == 'failed'
    # retry -> submit (new attempt) -> pass completes; terminal after
    assert client.post(f'/api/lasak/journey/topics/{t0}/transition',
                       json={'action': 'retry'},
                       headers=h).status_code == 200
    att2 = make_lab_attempt(app, sid, t0, score=85)
    assert client.post(
        f'/api/lasak/journey/topics/{t0}/transition',
        json={'action': 'submit',
              'submission': {'type': 'lab_attempt', 'id': att2}},
        headers=h).status_code == 200
    # staff score without attestation refused; submission score used
    r = client.post(f'/api/lasak/staff/journey/topics/{t0}/review',
                    json={'student_id': sid, 'outcome': 'completed',
                          'score': 85}, headers=auth_header(staff))
    assert r.status_code == 400
    r = client.post(f'/api/lasak/staff/journey/topics/{t0}/review',
                    json={'student_id': sid, 'outcome': 'completed'},
                    headers=auth_header(staff))
    assert r.get_json()['state'] == 'completed'
    r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': 'start_learn'}, headers=h)
    assert r.status_code == 409


def test_backfill_from_existing_progress_preserved(
        app, client, journey_seeded):
    from lasak_models import LasakTopicProgress, LasakXpTransaction
    from models import db
    sid, token = make_student(app)
    t0, t1 = topics(app)[:2]
    with app.app_context():
        db.session.add(LasakTopicProgress(
            student_id=sid, topic_id=t0, state='completed',
            steps_completed=['learn', 'watch', 'explore', 'practice',
                             'challenge', 'results'],
            best_score=90, stars=3, attempts=2))
        db.session.add(LasakTopicProgress(
            student_id=sid, topic_id=t1, state='current',
            steps_completed=['learn'], best_score=40, attempts=1))
        db.session.add(LasakXpTransaction(
            student_id=sid, amount=123, reason_code='test',
            idempotency_key=f'journey-backfill-{sid}'))
        db.session.commit()
    h = auth_header(token)
    s0 = client.get(f'/api/lasak/journey/topics/{t0}/state',
                    headers=h).get_json()
    s1 = client.get(f'/api/lasak/journey/topics/{t1}/state',
                    headers=h).get_json()
    assert s0['state'] == 'completed' and s0['bestScore'] == 90
    assert s1['state'] == 'learn_done'
    with app.app_context():  # legacy rows untouched
        assert LasakTopicProgress.query.filter_by(
            student_id=sid).count() == 2
        assert LasakXpTransaction.query.filter_by(
            student_id=sid).count() == 1


def test_tutorial_progress_own_only(app, client, journey_seeded):
    _, token = make_student(app)
    _, other = make_student(app)
    t0 = topics(app)[0]
    h = auth_header(token)
    r = client.put(f'/api/lasak/journey/topics/{t0}/tutorial-progress',
                   json={'tutorialKey': 'kw', 'status': 'in_progress',
                         'currentStep': 3}, headers=h)
    assert r.get_json()['tutorial']['currentStep'] == 3
    r = client.put(f'/api/lasak/journey/topics/{t0}/tutorial-progress',
                   json={'tutorialKey': 'kw', 'status': 'completed',
                         'currentStep': 8}, headers=h)
    assert r.get_json()['tutorial']['status'] == 'completed'
    assert r.get_json()['tutorial']['completedAt']
    # other student sees own (empty) progress, not this one
    r = client.get(f'/api/lasak/journey/topics/{t0}/tutorial-progress',
                   headers=auth_header(other))
    assert r.get_json()['tutorial']['status'] == 'not_started'


def test_rewards_idempotent_separate_from_xp(app, client,
                                             journey_seeded):
    from lasak_models import LasakXpTransaction
    from models import db
    sid, token = make_student(app)
    _, staff = staff_token(app)
    with app.app_context():
        db.session.add(LasakXpTransaction(
            student_id=sid, amount=500, reason_code='test',
            idempotency_key=f'journey-xp-{sid}'))
        db.session.commit()
    body = {'student_id': sid, 'amount': 25,
            'reason_code': 'topic_pass',
            'idempotency_key': f'reward-{sid}-1'}
    r = client.post('/api/lasak/staff/rewards/award', json=body,
                    headers=auth_header(staff))
    assert r.status_code == 200 and r.get_json()['awarded'] == 25
    assert r.get_json()['balance'] == 25
    assert r.get_json()['xp'] == 500  # separate
    r = client.post('/api/lasak/staff/rewards/award', json=body,
                    headers=auth_header(staff))
    assert r.get_json()['awarded'] == 0  # idempotent
    assert r.get_json()['balance'] == 25
    # negative / spending rejected
    r = client.post('/api/lasak/staff/rewards/award',
                    json={**body, 'amount': -5,
                          'idempotency_key': f'reward-{sid}-2'},
                    headers=auth_header(staff))
    assert r.status_code == 400
    bal = client.get('/api/lasak/rewards/balance',
                     headers=auth_header(token)).get_json()
    assert bal['balance'] == 25 and bal['xp'] == 500
    assert len(bal['history']) == 1
    with app.app_context():  # XP ledger untouched by rewards
        assert LasakXpTransaction.query.filter_by(
            student_id=sid).count() == 1


def test_staff_assign_batch_and_student(app, client, journey_seeded):
    from lasak_increment15_models import LasakBatch, LasakBatchStudent
    from models import db
    sid, token = make_student(app)
    _, staff = staff_token(app)
    with app.app_context():
        batch = LasakBatch(name=f'Journey Batch {sid}')
        db.session.add(batch)
        db.session.flush()
        db.session.add(LasakBatchStudent(batch_id=batch.id,
                                         student_id=sid))
        db.session.commit()
        batch_id = batch.id
    r = client.post('/api/lasak/staff/journey/assignments',
                    json={'batch_id': batch_id,
                          'due_date': '2027-01-31'},
                    headers=auth_header(staff))
    assert r.status_code in (200, 201), r.get_json()
    rows = client.get('/api/lasak/journey/assignments',
                      headers=auth_header(token)
                      ).get_json()['assignments']
    assert any(r['target'] == 'batch' and
               r['dueDate'].startswith('2027-01-31') for r in rows)
    # exactly one target enforced
    r = client.post('/api/lasak/staff/journey/assignments',
                    json={'student_id': sid, 'batch_id': batch_id},
                    headers=auth_header(staff))
    assert r.status_code == 400


def test_demo_unlock_flag_gated_in_journey(app, client, journey_seeded,
                                           monkeypatch):
    from lasak_demo import ensure_demo_accounts
    from models import Student
    from routes.auth import generate_token
    monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'true')
    with app.app_context():
        ensure_demo_accounts()
        demo = Student.query.filter_by(
            email='demo.student@lasak.edu').first()
        token = generate_token(demo.id, 'student')
    rows = client.get('/api/lasak/journey/assignments',
                      headers=auth_header(token)).get_json()
    aid = rows['assignments'][0]['id']
    m = client.get(f'/api/lasak/journey/assignments/{aid}/map',
                   headers=auth_header(token)).get_json()
    states = [t['state'] for p in m['assignment']['phases']
              for mod in p['modules'] for t in mod['topics']]
    assert 'locked' not in states
    # flag off: normal locking restored for same account
    monkeypatch.setenv('LASAK_DEMO_ACCOUNTS', 'false')
    _, token2 = make_student(app)
    rows = client.get('/api/lasak/journey/assignments',
                      headers=auth_header(token2)).get_json()
    aid = rows['assignments'][0]['id']
    m = client.get(f'/api/lasak/journey/assignments/{aid}/map',
                   headers=auth_header(token2)).get_json()
    states = [t['state'] for p in m['assignment']['phases']
              for mod in p['modules'] for t in mod['topics']]
    assert 'locked' in states


def test_migration_0016_preserves_existing_records(tmp_path):
    """Upgrade a 0015 DB with student/XP/certificate rows to head."""
    db_file = tmp_path / 'mig.db'
    env = {**os.environ, 'DATABASE_URL': f'sqlite:///{db_file}',
           'SECRET_KEY': 'test', 'JWT_SECRET_KEY': 'test',
           'GROQ_API_KEY': 'test-dummy'}

    def alembic(*args):
        r = subprocess.run([sys.executable, '-m', 'alembic', *args],
                           cwd=BACKEND, env=env, capture_output=True,
                           text=True, timeout=300)
        assert r.returncode == 0, r.stdout + r.stderr
        return r

    alembic('upgrade', '0015_optimisation_challenge')
    con = sqlite3.connect(db_file)
    cols = {r[1] for r in con.execute('PRAGMA table_info(students)')}
    assert 'lasak_journey_assignments' not in {
        r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
    # minimal pre-existing records (only NOT NULL cols without defaults
    # are discovered dynamically to stay schema-true)
    def insert(table, values):
        info = con.execute(f'PRAGMA table_info({table})').fetchall()
        row = {}
        for _, name, typ, notnull, dflt, pk in info:
            if name in values:
                row[name] = values[name]
            elif notnull and dflt is None and not pk:
                row[name] = ('2026-01-01 00:00:00' if 'DATE' in typ
                             else 0 if 'INT' in typ else 'x')
        keys = ','.join(row)
        con.execute(f'INSERT INTO {table} ({keys}) VALUES '
                    f'({",".join("?" * len(row))})', list(row.values()))
        return con.execute('SELECT last_insert_rowid()').fetchone()[0]

    sid = insert('students', {'name': 'Mig Student',
                              'email': 'mig@example.test'})
    cid = insert('lasak_courses', {'slug': 'mig-course',
                                   'title': 'Mig Course'})
    insert('lasak_xp_transactions',
           {'student_id': sid, 'amount': 777, 'reason_code': 'keep',
            'idempotency_key': 'mig-xp-1'})
    insert('lasak_certificates',
           {'student_id': sid, 'course_id': cid, 'code': 'MIG-CERT-1',
            'status': 'issued'})
    con.commit()
    con.close()

    alembic('upgrade', 'head')
    con = sqlite3.connect(db_file)
    tables = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    assert {'lasak_journey_assignments', 'lasak_topic_journey_states',
            'lasak_tutorial_progress',
            'lasak_reward_transactions'} <= tables
    assert con.execute('SELECT amount FROM lasak_xp_transactions '
                       'WHERE idempotency_key=?',
                       ('mig-xp-1',)).fetchone()[0] == 777
    assert con.execute('SELECT code FROM lasak_certificates'
                       ).fetchone()[0] == 'MIG-CERT-1'
    assert con.execute('SELECT email FROM students WHERE id=?',
                       (sid,)).fetchone()[0] == 'mig@example.test'
    assert con.execute('SELECT version_num FROM alembic_version'
                       ).fetchone()[0] == '0021_v3_staff_console'
    con.close()
    # downgrade drops only new tables, records survive; re-upgrade ok
    alembic('downgrade', '0015_optimisation_challenge')
    con = sqlite3.connect(db_file)
    assert con.execute('SELECT COUNT(*) FROM lasak_xp_transactions'
                       ).fetchone()[0] == 1
    con.close()
    alembic('upgrade', 'head')


def test_effective_assignment_direct_over_batch(app, client,
                                                journey_seeded):
    """Point 1: staff-direct > batch (earliest due) > default."""
    from lasak_increment15_models import LasakBatch, LasakBatchStudent
    from models import db
    sid, token = make_student(app)
    _, staff = staff_token(app)
    h, sh = auth_header(token), auth_header(staff)
    batch_ids = []
    with app.app_context():
        for name in ('Eff Batch A', 'Eff Batch B'):
            b = LasakBatch(name=f'{name} {sid}')
            db.session.add(b)
            db.session.flush()
            db.session.add(LasakBatchStudent(batch_id=b.id,
                                             student_id=sid))
            batch_ids.append(b.id)
        db.session.commit()
    # two batch assignments: earliest due date wins deterministically
    client.post('/api/lasak/staff/journey/assignments',
                json={'batch_id': batch_ids[0],
                      'due_date': '2027-06-01'}, headers=sh)
    r = client.post('/api/lasak/staff/journey/assignments',
                    json={'batch_id': batch_ids[1],
                          'due_date': '2027-03-01'}, headers=sh)
    early_batch_assignment = r.get_json()['id']
    payload = client.get('/api/lasak/journey/assignments',
                         headers=h).get_json()
    assert payload['effectiveAssignmentId'] == early_batch_assignment
    assert not any(a['source'] == 'default'
                   for a in payload['assignments'])
    # staff direct overrides batch
    r = client.post('/api/lasak/staff/journey/assignments',
                    json={'student_id': sid, 'due_date': '2027-09-01'},
                    headers=sh)
    direct_id = r.get_json()['id']
    payload = client.get('/api/lasak/journey/assignments',
                         headers=h).get_json()
    assert payload['effectiveAssignmentId'] == direct_id
    eff = [a for a in payload['assignments'] if a['isEffective']]
    assert len(eff) == 1 and eff[0]['id'] == direct_id


def test_state_student_specific_across_assignments(app, client,
                                                   journey_seeded):
    """Point 2: one state row per student+topic however many
    assignments reach the student; progress cannot conflict."""
    from lasak_journey_models import LasakTopicJourneyState
    from models import db
    sid, token = make_student(app)
    _, staff = staff_token(app)
    t0 = topics(app)[0]
    client.get('/api/lasak/journey/assignments',
               headers=auth_header(token))
    client.post('/api/lasak/staff/journey/assignments',
                json={'student_id': sid}, headers=auth_header(staff))
    client.post(f'/api/lasak/journey/topics/{t0}/transition',
                json={'action': 'start_learn'},
                headers=auth_header(token))
    with app.app_context():
        rows = LasakTopicJourneyState.query.filter_by(
            student_id=sid, topic_id=t0).all()
        assert len(rows) == 1 and rows[0].state == 'learning'


def test_submit_ref_ownership_and_review_audit(app, client,
                                               journey_seeded):
    """Points 3+4: wrong-owner ref refused; review audited."""
    from lasak_increment4_models import LasakAuditLog
    from models import db
    sid, token = make_student(app)
    other_sid, _ = make_student(app)
    staff_id, staff = staff_token(app)
    t0 = topics(app)[0]
    h = auth_header(token)
    for action in ('start_learn', 'complete_learn',
                   'complete_practice', 'start_simulate'):
        client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': action}, headers=h)
    foreign = make_lab_attempt(app, other_sid, t0, score=90)
    r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': 'submit',
                          'submission': {'type': 'lab_attempt',
                                         'id': foreign}}, headers=h)
    assert r.status_code == 404
    mine = make_lab_attempt(app, sid, t0, score=88)
    r = client.post(f'/api/lasak/journey/topics/{t0}/transition',
                    json={'action': 'submit',
                          'submission': {'type': 'lab_attempt',
                                         'id': mine}}, headers=h)
    assert r.status_code == 200
    r = client.post(f'/api/lasak/staff/journey/topics/{t0}/review',
                    json={'student_id': sid, 'outcome': 'completed',
                          'score': 88,
                          'attestation': 'Checked lab attempt '
                                         'against rubric.'},
                    headers=auth_header(staff))
    assert r.status_code == 200, r.get_json()
    assert r.get_json()['review']['reviewedBy'] == staff_id
    with app.app_context():
        rows = LasakAuditLog.query.filter_by(
            action='journey.topic.review', entity_id=t0).all()
        mine_rows = [x for x in rows
                     if (x.details or {}).get('student_id') == sid]
        assert len(mine_rows) == 1
        d = mine_rows[0].details
        assert mine_rows[0].actor_id == staff_id
        assert d['outcome'] == 'completed' and d['score'] == 88
        assert d['submission_id'] == mine and d['attestation']


def test_rewards_append_only_and_key_conflict(app, client,
                                              journey_seeded):
    """Point 5: no update/delete, key reuse conflict, never negative."""
    import pytest as _pytest
    from lasak_journey_models import LasakRewardTransaction
    from models import db
    sid, token = make_student(app)
    other_sid, _ = make_student(app)
    _, staff = staff_token(app)
    sh = auth_header(staff)
    body = {'student_id': sid, 'amount': 10,
            'idempotency_key': f'append-{sid}'}
    assert client.post('/api/lasak/staff/rewards/award', json=body,
                       headers=sh).get_json()['balance'] == 10
    # same key, different student/amount -> conflict, no award
    r = client.post('/api/lasak/staff/rewards/award',
                    json={**body, 'student_id': other_sid}, headers=sh)
    assert r.status_code == 409
    r = client.post('/api/lasak/staff/rewards/award',
                    json={**body, 'amount': 99}, headers=sh)
    assert r.status_code == 409
    with app.app_context():
        txn = LasakRewardTransaction.query.filter_by(
            idempotency_key=f'append-{sid}').first()
        txn.amount = 1000
        with _pytest.raises(ValueError):
            db.session.flush()
        db.session.rollback()
        txn = LasakRewardTransaction.query.filter_by(
            idempotency_key=f'append-{sid}').first()
        db.session.delete(txn)
        with _pytest.raises(ValueError):
            db.session.flush()
        db.session.rollback()
        assert LasakRewardTransaction.query.filter_by(
            student_id=sid).count() == 1
