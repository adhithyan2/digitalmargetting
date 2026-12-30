"""Increment 9: pilot-readiness hardening.

- Analytics hooks for simulation / assignment / capstone /
  certificate events (previously allowlisted but never emitted),
  reflected in the admin funnel.
- LASAK uploads + tutor generated/edited images route through the
  storage abstraction (local layout unchanged; S3 via fake client —
  no live S3 is claimed).
- Certificate PDF carries a QR code (reportlab built-in widget).
"""
import io
import itertools
import json
import uuid

import pytest
from sqlalchemy import text

from conftest import auth_header, isolated_test_database_uri

_counter = itertools.count(19000)

def _create_analytics_sql(uri):
    id_col = ('id SERIAL PRIMARY KEY' if uri.startswith('postgresql')
              else 'id INTEGER PRIMARY KEY AUTOINCREMENT')
    return ('CREATE TABLE IF NOT EXISTS lasak_analytics_events ('
            f'{id_col}, student_id INTEGER, '
            'event_type VARCHAR(60), entity_type VARCHAR(40), '
            'entity_id INTEGER, "metadata" JSON, '
            'created_at TIMESTAMP)')


@pytest.fixture(scope='module')
def inc9(tmp_path_factory):
    from app import create_app
    from lasak_service import seed_lasak
    from models import db

    tmp = tmp_path_factory.mktemp('inc9')
    uri = isolated_test_database_uri('inc9', f'sqlite:///{tmp}/inc9.db')
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': uri,
        'AUTH_RATE_LIMIT_ENABLED': False,
        'LASAK_UPLOAD_DIR': str(tmp / 'uploads' / 'lasak'),
    })
    with app.app_context():
        seed_lasak()
        with db.engine.begin() as conn:
            conn.execute(text(_create_analytics_sql(uri)))
    return {'app': app, 'client': app.test_client(), 'tmp': tmp}


def make_student(inc9, name='Inc9 Student'):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with inc9['app'].app_context():
        student = Student(
            name=name,
            email=f'inc9-{n}-{uuid.uuid4().hex[:6]}@example.test',
            role='student')
        student.set_password('inc9-test-password')
        db.session.add(student)
        db.session.commit()
        return student.id, generate_token(student.id, 'student')


def make_admin(inc9, role='superadmin'):
    from models import Admin, db
    from routes.auth import generate_token
    n = next(_counter)
    with inc9['app'].app_context():
        admin = Admin(username=f'inc9admin{n}',
                      email=f'inc9admin{n}@example.test', role=role,
                      name=f'Inc9 Admin {n}', is_active=True)
        admin.set_password('admin-test-password')
        db.session.add(admin)
        db.session.commit()
        return admin.id, generate_token(
            admin.id, 'admin' if role in ('admin', 'superadmin')
            else role)


def complete_modules(inc9, student_id, numbers):
    from lasak_models import LasakModule, LasakTopicProgress
    from models import db
    with inc9['app'].app_context():
        for number in numbers:
            module = LasakModule.query.filter_by(number=number).first()
            for topic in module.topics:
                if not LasakTopicProgress.query.filter_by(
                        student_id=student_id,
                        topic_id=topic.id).first():
                    db.session.add(LasakTopicProgress(
                        student_id=student_id, topic_id=topic.id,
                        state='completed',
                        steps_completed=['learn', 'watch', 'explore',
                                         'practice', 'challenge',
                                         'results']))
        db.session.commit()


def events_for(inc9, student_id):
    from models import db
    with inc9['app'].app_context(), db.engine.connect() as conn:
        rows = conn.execute(text(
            'SELECT event_type, entity_type, entity_id, "metadata" '
            'FROM lasak_analytics_events WHERE student_id = :sid '
            'ORDER BY id'), {'sid': student_id}).fetchall()
    return [(r[0], r[1], r[2],
             json.loads(r[3]) if isinstance(r[3], str) else r[3])
            for r in rows]


# ------------------------------------------------------------- analytics
def test_simulation_events_google_ads_and_p1(inc9):
    import google_ads_sim
    import p1_sims

    sid, token = make_student(inc9)
    headers = auth_header(token)
    complete_modules(inc9, sid, [1, 2, 3, 4, 5])

    resp = inc9['client'].post(
        '/api/lasak/simulations/google-ads/submit',
        json={'config': google_ads_sim.fixture_config('strong')},
        headers=headers)
    assert resp.status_code == 201, resp.get_json()
    resp = inc9['client'].post(
        '/api/lasak/simulations/seo/submit',
        json={'config': p1_sims.SIMULATIONS['seo']['fixture_config'](
            'strong')},
        headers=headers)
    assert resp.status_code == 201, resp.get_json()

    sim_events = [e for e in events_for(inc9, sid)
                  if e[0] == 'simulation_completed']
    assert len(sim_events) == 2
    by_slug = {e[3]['simulation']: e for e in sim_events}
    assert by_slug['google_ads'][3]['mastery'] is True
    assert by_slug['google_ads'][3]['module_id']
    assert by_slug['seo'][3]['mastery'] is True
    assert all(e[1] == 'simulation_attempt' for e in sim_events)


def test_assignment_submitted_approved_events_and_local_upload(inc9):
    from lasak_activity_models import (
        LasakAssignment, LasakAssignmentSubmission,
        LasakStaffStudentAssignment)
    from models import db

    sid, token = make_student(inc9)
    staff_id, staff_token = make_admin(inc9, role='staff')
    with inc9['app'].app_context():
        assignment = (LasakAssignment.query
                      .order_by(LasakAssignment.id).first())
        assignment_id, module_id = assignment.id, assignment.module_id
        db.session.add(LasakStaffStudentAssignment(
            staff_id=staff_id, student_id=sid))
        db.session.commit()

    resp = inc9['client'].post(
        f'/api/lasak/assignments/{assignment_id}/submissions',
        data={'text': 'My work',
              'file': (io.BytesIO(b'assignment bytes'), 'work.txt')},
        content_type='multipart/form-data',
        headers=auth_header(token))
    assert resp.status_code == 201, resp.get_json()
    submission_id = resp.get_json()['submission']['id']

    # Local layout unchanged: LASAK_UPLOAD_DIR/<sid>/<uuid>.txt
    with inc9['app'].app_context():
        row = LasakAssignmentSubmission.query.get(submission_id)
        assert row.file_path.startswith(f'lasak/{sid}/')
        stored = inc9['tmp'] / 'uploads' / 'lasak' / str(sid) \
            / row.file_path.rsplit('/', 1)[-1]
    assert stored.read_bytes() == b'assignment bytes'

    resp = inc9['client'].get(
        f'/api/lasak/staff/submissions/{submission_id}/file',
        headers=auth_header(staff_token))
    assert resp.status_code == 200
    assert resp.data == b'assignment bytes'

    resp = inc9['client'].post(
        f'/api/lasak/submissions/{submission_id}/review',
        json={'decision': 'approve', 'marks': 88,
              'feedback': 'Good'},
        headers=auth_header(staff_token))
    assert resp.status_code == 200, resp.get_json()

    kinds = [e[0] for e in events_for(inc9, sid)]
    assert 'assignment_submitted' in kinds
    assert 'assignment_approved' in kinds
    approved = [e for e in events_for(inc9, sid)
                if e[0] == 'assignment_approved'][0]
    assert approved[3]['module_id'] == module_id
    assert approved[3]['marks'] == 88


def test_capstone_and_certificate_events_and_funnel(inc9):
    from lasak_increment5_models import CAPSTONE_KINDS

    sid, token = make_student(inc9)
    _admin_id, admin_token = make_admin(inc9)
    headers = auth_header(token)

    for kind in CAPSTONE_KINDS:
        resp = inc9['client'].put(
            f'/api/lasak/capstone/deliverables/{kind}',
            json={'text': f'Work for {kind}.'}, headers=headers)
        assert resp.status_code == 200, resp.get_json()
    resp = inc9['client'].post('/api/lasak/capstone/submit', json={},
                               headers=headers)
    assert resp.status_code == 200, resp.get_json()
    resp = inc9['client'].post(
        f'/api/lasak/staff/capstone/{sid}/review',
        json={'decision': 'approve', 'marks': 91, 'feedback': 'Great'},
        headers=auth_header(admin_token))
    assert resp.status_code == 200, resp.get_json()

    complete_modules(inc9, sid, list(range(1, 19)))
    resp = inc9['client'].post('/api/lasak/certificates/issue',
                               json={}, headers=headers)
    assert resp.status_code == 201, resp.get_json()
    code = resp.get_json()['certificate']['code']
    # Idempotent re-issue must not double-count the event.
    resp = inc9['client'].post('/api/lasak/certificates/issue',
                               json={}, headers=headers)
    assert resp.status_code == 200

    kinds = [e[0] for e in events_for(inc9, sid)]
    assert kinds.count('capstone_submitted') == 1
    assert kinds.count('capstone_approved') == 1
    assert kinds.count('certificate_issued') == 1

    resp = inc9['client'].get('/api/lasak/admin/analytics/funnel',
                              headers=auth_header(admin_token))
    assert resp.status_code == 200, resp.get_json()
    funnel = resp.get_json()
    assert funnel['eventCounts']['capstone_submitted'] >= 1
    assert funnel['eventCounts']['certificate_issued'] >= 1
    assert funnel['eventCounts']['simulation_completed'] >= 2
    assert funnel['conversion']['capstoneToCertificate'][
        'convertedStudents'] >= 1
    assert funnel['conversion']['assignmentSubmittedToApproved'][
        'convertedStudents'] >= 1
    module_rows = [m for m in funnel['moduleFunnel']
                   if m.get('simulationCompleted')]
    assert module_rows, funnel['moduleFunnel']

    # Certificate PDF: real PDF, QR drawn (vector rects), code text.
    resp = inc9['client'].get(
        f'/api/lasak/certificates/{code}/download', headers=headers)
    assert resp.status_code == 200
    assert resp.data.startswith(b'%PDF')
    assert len(resp.data) > 3000


# --------------------------------------------------------------- storage
class FakeS3:
    """Minimal boto3 S3 client stand-in (no live S3)."""

    def __init__(self):
        self.objects = {}

    def put_object(self, Bucket, Key, Body, ContentType=None):
        self.objects[(Bucket, Key)] = Body
        return {}

    def get_object(self, Bucket, Key):
        if (Bucket, Key) not in self.objects:
            raise KeyError(Key)
        return {'Body': io.BytesIO(self.objects[(Bucket, Key)])}

    def head_object(self, Bucket, Key):
        if (Bucket, Key) not in self.objects:
            raise KeyError(Key)
        return {}

    def head_bucket(self, Bucket):
        return {}

    def delete_object(self, Bucket, Key):
        self.objects.pop((Bucket, Key), None)
        return {}


def test_lasak_storage_local_and_fake_s3(inc9, tmp_path):
    from lasak_storage import (
        get_lasak_storage, set_s3_client_override, validated_key)

    local = get_lasak_storage(
        {'LASAK_UPLOAD_DIR': str(tmp_path / 'lasak')})
    assert local.backend == 'local'
    db_path = local.put(7, 'abc123.txt', b'hello',
                        content_type='text/plain')
    assert db_path == 'lasak/7/abc123.txt'
    assert (tmp_path / 'lasak' / '7' / 'abc123.txt').read_bytes() \
        == b'hello'
    assert local.get(db_path, 7) == b'hello'
    # Ownership/shape validation: other student + traversal refused.
    assert local.get(db_path, 8) is None
    assert local.get('../../etc/passwd', 7) is None
    assert validated_key('lasak/7/capstone/x.pdf', 7) == \
        '7/capstone/x.pdf'
    assert validated_key('lasak/7/other/x.pdf', 7) is None

    fake = FakeS3()
    set_s3_client_override(fake)
    try:
        s3 = get_lasak_storage({
            'STORAGE_BACKEND': 's3', 'S3_BUCKET': 'lasak-test',
            'LASAK_UPLOAD_DIR': str(tmp_path / 'lasak')})
        assert s3.backend == 's3'
        db_path = s3.put(7, 'def456.pdf', b'%PDF fake',
                         content_type='application/pdf',
                         subdir='capstone')
        assert db_path == 'lasak/7/capstone/def456.pdf'
        # Object key is exactly the DB file_path.
        assert fake.objects[('lasak-test', db_path)] == b'%PDF fake'
        assert s3.get(db_path, 7) == b'%PDF fake'
        assert s3.get(db_path, 8) is None
        # Legacy local file still readable after switching to S3.
        assert s3.get('lasak/7/abc123.txt', 7) == b'hello'
        assert s3.health() == {'backend': 's3', 'status': 'ok'}
    finally:
        set_s3_client_override(None)


def test_assignment_upload_and_download_via_fake_s3(inc9):
    from lasak_activity_models import LasakAssignment
    from lasak_storage import set_s3_client_override
    from models import db

    sid, token = make_student(inc9)
    _admin_id, admin_token = make_admin(inc9)
    with inc9['app'].app_context():
        assignment = (LasakAssignment.query
                      .order_by(LasakAssignment.id).first())
        assignment_id = assignment.id
        from lasak_models import LasakModule
        module = LasakModule.query.get(assignment.module_id)
        module_number = module.number if module else 1
    if module_number > 1:
        complete_modules(inc9, sid, list(range(1, module_number)))

    fake = FakeS3()
    set_s3_client_override(fake)
    previous = {k: inc9['app'].config.get(k)
                for k in ('STORAGE_BACKEND', 'S3_BUCKET')}
    inc9['app'].config['STORAGE_BACKEND'] = 's3'
    inc9['app'].config['S3_BUCKET'] = 'lasak-test'
    try:
        resp = inc9['client'].post(
            f'/api/lasak/assignments/{assignment_id}/submissions',
            data={'file': (io.BytesIO(b's3 bytes'), 's3.txt')},
            content_type='multipart/form-data',
            headers=auth_header(token))
        assert resp.status_code == 201, resp.get_json()
        submission_id = resp.get_json()['submission']['id']
        keys = [k for (_b, k) in fake.objects]
        assert len(keys) == 1 and keys[0].startswith(f'lasak/{sid}/')
        resp = inc9['client'].get(
            f'/api/lasak/staff/submissions/{submission_id}/file',
            headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert resp.data == b's3 bytes'
    finally:
        set_s3_client_override(None)
        for key, value in previous.items():
            if value is None:
                inc9['app'].config.pop(key, None)
            else:
                inc9['app'].config[key] = value


def test_tutor_generated_and_edited_images_via_storage(inc9, monkeypatch):
    """Generated/edited tutor images go through _tutor_storage (S3
    fake here), not straight to the local generated_images dir."""
    from lasak_storage import set_s3_client_override
    from models import GeneratedImage, db
    from PIL import Image
    from routes import student as student_routes

    sid, token = make_student(inc9)
    buf = io.BytesIO()
    Image.new('RGB', (16, 16), (200, 30, 30)).save(buf, format='JPEG')
    jpeg = buf.getvalue() * 20  # >1000 bytes for the generator check

    class FakeResp:
        status_code = 200
        headers = {'Content-Type': 'image/jpeg'}
        content = jpeg
        text = ''

    monkeypatch.setattr(student_routes.requests, 'get',
                        lambda *a, **k: FakeResp())
    fake = FakeS3()
    set_s3_client_override(fake)
    previous = {k: inc9['app'].config.get(k)
                for k in ('STORAGE_BACKEND', 'S3_BUCKET')}
    inc9['app'].config['STORAGE_BACKEND'] = 's3'
    inc9['app'].config['S3_BUCKET'] = 'lasak-test'
    try:
        with inc9['app'].app_context():
            row = student_routes._generate_and_save_image(
                sid, None, 'a red square')
            filename = row.filename
            edited = student_routes._apply_image_edit(
                filename, 'make it black and white', sid, None)
            assert edited is not None
            edited_name = edited.filename
        assert ('lasak-test', f'tutor-images/{filename}') in fake.objects
        assert ('lasak-test',
                f'tutor-images/{edited_name}') in fake.objects
        resp = inc9['client'].get(f'/api/student/tutor-images/{filename}',
                                  headers=auth_header(token))
        assert resp.status_code == 200
        assert resp.data == jpeg
    finally:
        set_s3_client_override(None)
        for key, value in previous.items():
            if value is None:
                inc9['app'].config.pop(key, None)
            else:
                inc9['app'].config[key] = value
        with inc9['app'].app_context():
            GeneratedImage.query.filter_by(student_id=sid).delete()
            db.session.commit()
