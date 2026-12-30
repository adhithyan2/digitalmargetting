"""LASAK Increment 20: demo accounts + onboarding APIs.

- GET /demo-config — public; tells the login page whether one-tap demo
  role buttons may show. Never returns any password.
- POST /demo-login {role} — only when LASAK_DEMO_ACCOUNTS=true; issues
  a normal JWT for the seeded demo account of that role.
- POST /student/onboarding/dismiss — student only; persists dismissal.
"""
from flask import Blueprint, jsonify, request

from authz import current_identity, current_role, current_user_id
from lasak_demo import DEMO_ACCOUNTS, demo_enabled, dismiss_onboarding
from models import Admin, Student
from ratelimit import rate_limit_auth

lasak_increment20_bp = Blueprint('lasak_increment20', __name__)


@lasak_increment20_bp.route('/demo-config', methods=['GET'])
def demo_config():
    enabled = demo_enabled()
    return jsonify({
        'demoEnabled': enabled,
        'accounts': [
            {'role': a['role'], 'label': a['label'], 'email': a['email']}
            for a in DEMO_ACCOUNTS
        ] if enabled else [],
        'studentAllUnlocked': enabled,
        'note': ('Demo accounts for trying LASAK EDU. The demo '
                 'student has all 18 modules, topics, labs and '
                 'simulations unlocked for testing. Disable '
                 'LASAK_DEMO_ACCOUNTS before a real pilot.'
                 if enabled else None),
    })


@lasak_increment20_bp.route('/demo-login', methods=['POST'])
@rate_limit_auth
def demo_login():
    if not demo_enabled():
        return jsonify({'error': 'Demo accounts are not enabled'}), 403
    role = (request.get_json(silent=True) or {}).get('role')
    acct = next((a for a in DEMO_ACCOUNTS if a['role'] == role), None)
    if acct is None:
        return jsonify({'error': 'role must be student, staff or admin'}), 400
    from routes.auth import generate_token
    if role == 'student':
        row = Student.query.filter_by(email=acct['email']).first()
        if row is None:
            return jsonify({'error': 'Demo student not seeded yet'}), 503
        return jsonify({
            'message': 'Demo login successful', 'demo': True,
            'token': generate_token(row.id, 'student'),
            'user': {'id': row.id, 'name': row.name,
                     'email': row.email, 'role': 'student'},
        })
    row = Admin.query.filter_by(email=acct['email']).first()
    if row is None or row.is_active is False:
        return jsonify({'error': 'Demo account not seeded yet'}), 503
    return jsonify({
        'message': 'Demo login successful', 'demo': True,
        'token': generate_token(row.id, role),
        'user': {'id': row.id, 'name': row.name, 'email': row.email,
                 'role': role, 'username': row.username},
    })


@lasak_increment20_bp.route('/student/onboarding/dismiss',
                            methods=['POST'])
def onboarding_dismiss():
    if current_identity() is None:
        return jsonify({'error': 'Authentication required'}), 401
    if current_role() != 'student':
        return jsonify({'error': 'Student account required'}), 403
    student = Student.query.get(current_user_id())
    if student is None:
        return jsonify({'error': 'Student not found'}), 404
    return jsonify({'onboarding': dismiss_onboarding(student)})
