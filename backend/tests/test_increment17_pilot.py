"""Increment 17: branding, admin bootstrap, trainer bulk verify,
pilot checklist, optional SMTP email."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def _admin(app, role='admin'):
    from models import Admin, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        a = Admin(username=f'inc17-{n}', email=f'inc17-{n}@example.test',
                  role=role, name=f'Inc17 {n}', is_active=True)
        a.set_password('inc17-password')
        db.session.add(a)
        db.session.commit()
        return a.id, generate_token(a.id, role)


def test_health_branding(client):
    body = client.get('/api/health').get_json()
    assert body['message'] == 'LASAK EDU API is running'


def test_admin_bootstrap_env_only_idempotent(app, seeded):
    from lasak_admin_bootstrap import ensure_first_admin
    from models import Admin
    with app.app_context():
        assert ensure_first_admin({})['status'] == 'not_configured'
        assert ensure_first_admin(
            {'LASAK_ADMIN_EMAIL': 'boss@example.test'})['status'] \
            == 'skipped'
        env = {'LASAK_ADMIN_EMAIL': 'Boss@Example.test',
               'LASAK_ADMIN_PASSWORD': 'long-enough-password'}
        first = ensure_first_admin(env)
        assert first['status'] == 'created'
        assert 'password' not in str(first).lower() or \
            'long-enough' not in str(first)
        again = ensure_first_admin(
            {**env, 'LASAK_ADMIN_PASSWORD': 'different-password-1'})
        assert again['status'] == 'exists'
        admin = Admin.query.filter_by(
            email='boss@example.test').one()
        assert admin.role == 'admin'
        assert admin.check_password('long-enough-password')
        assert not admin.check_password('different-password-1')


def test_pilot_checklist_admin_only(app, client, seeded):
    _, token = _admin(app)
    resp = client.get('/api/lasak/admin/pilot-checklist',
                      headers=auth_header(token))
    assert resp.status_code == 200, resp.get_json()
    body = resp.get_json()
    keys = {c['key'] for c in body['checks']}
    assert {'database', 'storage', 'ai', 'smtp', 'content',
            'videos', 'backups', 'admin'} <= keys
    assert body['content']['total'] > 0
    assert 'percentVerified' in body['content']
    assert body['videos']['watchLessons'] > 0
    assert 'GROQ' not in str(body) or 'GROQ_API_KEY set' in str(body)
    assert client.get('/api/lasak/admin/pilot-checklist').status_code \
        == 401


def test_bulk_verify_then_publish_with_audit(app, client, seeded):
    from lasak_increment4_models import LasakAuditLog
    from lasak_models import LasakModule
    _, token = _admin(app)
    headers = auth_header(token)
    with app.app_context():
        module_id = LasakModule.query.order_by(
            LasakModule.number).first().id
    resp = client.post(
        f'/api/lasak/trainer/modules/{module_id}/bulk-verify',
        json={'action': 'verify'}, headers=headers)
    assert resp.status_code == 200, resp.get_json()
    assert resp.get_json()['totalChanged'] > 0
    # Idempotent second verify changes nothing.
    again = client.post(
        f'/api/lasak/trainer/modules/{module_id}/bulk-verify',
        json={'action': 'verify'}, headers=headers)
    assert again.get_json()['totalChanged'] == 0
    pub = client.post(
        f'/api/lasak/trainer/modules/{module_id}/bulk-verify',
        json={'action': 'publish'}, headers=headers)
    assert pub.get_json()['totalChanged'] > 0
    bad = client.post(
        f'/api/lasak/trainer/modules/{module_id}/bulk-verify',
        json={'action': 'delete'}, headers=headers)
    assert bad.status_code == 400
    with app.app_context():
        actions = [r.action for r in LasakAuditLog.query.filter(
            LasakAuditLog.action.like('trainer.module.bulk_%')).all()]
    assert 'trainer.module.bulk_verify' in actions
    assert 'trainer.module.bulk_publish' in actions


def test_smtp_disabled_gracefully_and_fake_send():
    from lasak_email import email_notifications_enabled, send_email
    assert send_email('a@example.test', 'Hi', 'Body', env={}) == {
        'sent': False, 'reason': 'smtp_not_configured'}
    assert not email_notifications_enabled({'SMTP_HOST': 'mail.test'})

    sent = {}

    class FakeSMTP:
        def __init__(self, host, port, timeout=None):
            sent['host'], sent['port'] = host, port

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def starttls(self):
            sent['tls'] = True

        def login(self, user, password):
            sent['user'] = user

        def send_message(self, msg):
            sent['subject'] = msg['Subject']
            sent['to'] = msg['To']

    env = {'SMTP_HOST': 'mail.test', 'SMTP_PORT': '2525',
           'SMTP_USERNAME': 'mailer', 'SMTP_PASSWORD': 'x',
           'SMTP_FROM': 'no-reply@lasak.test'}
    assert send_email('a@example.test', 'Hello', 'Body', env=env,
                      smtp_factory=FakeSMTP) == {'sent': True}
    assert sent == {'host': 'mail.test', 'port': 2525, 'tls': True,
                    'user': 'mailer', 'subject': 'Hello',
                    'to': 'a@example.test'}
