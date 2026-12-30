"""Optional SMTP email (Increment 17).

Disabled gracefully when SMTP_HOST is unset: send_email returns
{'sent': False, 'reason': 'smtp_not_configured'} and never raises.
Notification emails additionally require LASAK_EMAIL_NOTIFICATIONS=true
so configuring SMTP for password reset does not silently start
emailing every in-app notification.
"""
import os
import smtplib
from email.message import EmailMessage


def smtp_configured(env=None):
    env = os.environ if env is None else env
    return bool((env.get('SMTP_HOST') or '').strip())


def email_notifications_enabled(env=None):
    env = os.environ if env is None else env
    return smtp_configured(env) and str(
        env.get('LASAK_EMAIL_NOTIFICATIONS') or '').strip().lower() \
        in ('1', 'true', 'yes', 'on')


def send_email(to, subject, body, env=None, smtp_factory=None):
    """Send one plain-text email. Returns {sent, reason?}; never raises."""
    env = os.environ if env is None else env
    if not smtp_configured(env):
        return {'sent': False, 'reason': 'smtp_not_configured'}
    if not to:
        return {'sent': False, 'reason': 'no_recipient'}
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = env.get('SMTP_FROM') or 'no-reply@lasak-edu.local'
    msg['To'] = to
    msg.set_content(body)
    factory = smtp_factory or smtplib.SMTP
    try:
        port = int(env.get('SMTP_PORT') or 587)
        with factory(env['SMTP_HOST'].strip(), port, timeout=20) as server:
            user = (env.get('SMTP_USERNAME') or '').strip()
            if user:
                server.starttls()
                server.login(user, env.get('SMTP_PASSWORD') or '')
            server.send_message(msg)
    except Exception as exc:  # email must never break the caller
        return {'sent': False, 'reason': f'smtp_error: {exc}'}
    return {'sent': True}


def email_student_notification(student, title, message, env=None,
                               smtp_factory=None):
    if not email_notifications_enabled(env):
        return {'sent': False, 'reason': 'email_notifications_disabled'}
    return send_email(
        getattr(student, 'email', None),
        f'LASAK EDU: {title}',
        f'Hello {getattr(student, "name", "student")},\n\n{message}\n\n'
        '— LASAK EDU',
        env=env, smtp_factory=smtp_factory)
