"""Increment 10: capstone deliverable file download authz matrix.

Owner student, assigned staff, and platform admin can download;
other students, unassigned staff, and anonymous callers cannot.
"""
import io
import uuid

from conftest import auth_header


def _student(app):
    from models import Student, db
    from routes.auth import generate_token
    with app.app_context():
        s = Student(name='Cap DL',
                    email=f'capdl-{uuid.uuid4().hex[:8]}@example.test',
                    role='student')
        s.set_password('capdl-test-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def _staff(app, role='staff'):
    from models import Admin, db
    from routes.auth import generate_token
    n = uuid.uuid4().hex[:8]
    with app.app_context():
        a = Admin(username=f'capdl{n}', email=f'capdl{n}@example.test',
                  role=role, name='Cap DL Staff', is_active=True)
        a.set_password('staff-test-password')
        db.session.add(a)
        db.session.commit()
        token_role = 'admin' if role in ('admin', 'superadmin') else role
        return a.id, generate_token(a.id, token_role)


def test_capstone_file_download_authz(app, client, tmp_path,
                                      monkeypatch):
    monkeypatch.setitem(app.config, 'LASAK_UPLOAD_DIR',
                        str(tmp_path / 'uploads'))
    sid, token = _student(app)
    _other_id, other_token = _student(app)
    staff_id, staff_token = _staff(app)
    _un_id, unassigned_token = _staff(app)
    _admin_id, admin_token = _staff(app, role='admin')

    from lasak_activity_models import LasakStaffStudentAssignment
    from models import db
    with app.app_context():
        db.session.add(LasakStaffStudentAssignment(
            staff_id=staff_id, student_id=sid))
        db.session.commit()

    headers = auth_header(token)
    kind = 'final_presentation'
    own = f'/api/lasak/capstone/deliverables/{kind}/file'
    staff_url = (f'/api/lasak/staff/capstone/{sid}'
                 f'/deliverables/{kind}/file')

    # No file yet -> 404 for owner; anonymous -> 401.
    assert client.get(own).status_code == 401
    assert client.get(own, headers=headers).status_code == 404
    assert client.get(staff_url).status_code == 401

    resp = client.post(
        f'/api/lasak/capstone/deliverables/{kind}/upload',
        data={'file': (io.BytesIO(b'%PDF-1.4 capstone-bytes'),
                       'slides.pdf')},
        content_type='multipart/form-data', headers=headers)
    assert resp.status_code == 201, resp.get_json()

    # Owner downloads exact bytes with original filename.
    resp = client.get(own, headers=headers)
    assert resp.status_code == 200
    assert resp.data == b'%PDF-1.4 capstone-bytes'
    assert 'slides.pdf' in resp.headers.get(
        'Content-Disposition', '')

    # Other student cannot use the staff route; staff role required.
    assert client.get(staff_url,
                      headers=auth_header(other_token)
                      ).status_code == 403
    # Unassigned staff blocked, assigned staff + platform admin OK.
    assert client.get(staff_url,
                      headers=auth_header(unassigned_token)
                      ).status_code == 403
    for tok in (staff_token, admin_token):
        resp = client.get(staff_url, headers=auth_header(tok))
        assert resp.status_code == 200
        assert resp.data == b'%PDF-1.4 capstone-bytes'

    # Unknown kind and kind with no file -> 404 (owner + staff).
    assert client.get('/api/lasak/capstone/deliverables/nope/file',
                      headers=headers).status_code == 404
    assert client.get(
        '/api/lasak/capstone/deliverables/business_audience/file',
        headers=headers).status_code == 404
    assert client.get(
        f'/api/lasak/staff/capstone/{sid}/deliverables/nope/file',
        headers=auth_header(staff_token)).status_code == 404
