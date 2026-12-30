"""Env-based first-admin bootstrap (Increment 17).

Runs from seed_lasak(). Creates a platform admin ONLY when both
LASAK_ADMIN_EMAIL and LASAK_ADMIN_PASSWORD are set (no default
password ever). Idempotent: an existing account with that email is
left untouched (password never overwritten); its role is reported.
The result dict never contains the password.
"""
import os
import re

from models import Admin, db

MIN_PASSWORD_LEN = 8


def ensure_first_admin(env=None):
    env = os.environ if env is None else env
    email = (env.get('LASAK_ADMIN_EMAIL') or '').strip().lower()
    password = env.get('LASAK_ADMIN_PASSWORD') or ''
    if not email and not password:
        return {'status': 'not_configured'}
    if not email or not password:
        return {'status': 'skipped',
                'reason': 'LASAK_ADMIN_EMAIL and LASAK_ADMIN_PASSWORD '
                          'must both be set'}
    if len(password) < MIN_PASSWORD_LEN:
        return {'status': 'skipped',
                'reason': f'LASAK_ADMIN_PASSWORD must be at least '
                          f'{MIN_PASSWORD_LEN} characters'}
    existing = Admin.query.filter_by(email=email).first()
    if existing:
        return {'status': 'exists', 'email': email,
                'role': existing.role}
    username = re.sub(r'[^a-z0-9_.-]+', '-',
                      email.split('@')[0])[:40] or 'lasak-admin'
    base, suffix = username, 1
    while Admin.query.filter_by(username=username).first():
        suffix += 1
        username = f'{base}-{suffix}'[:50]
    admin = Admin(username=username, email=email, role='admin',
                  name=(env.get('LASAK_ADMIN_NAME') or 'LASAK Admin'),
                  is_active=True)
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()
    return {'status': 'created', 'email': email, 'role': 'admin',
            'username': username}
