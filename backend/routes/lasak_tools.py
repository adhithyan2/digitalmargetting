"""Tools Hub APIs (Increment 18): 31-tool registry + per-student
simulated workspace state. Student-only state; no XP here (scored
tasks live in labs/simulations via the existing ledger)."""
import json

from flask import Blueprint, jsonify, request

from authz import current_identity, current_role, current_user_id
from lasak_tools_models import LasakToolState
from lasak_tools_registry import PHASES, TOOLS, TOOL_KEYS
from models import Student, db

lasak_tools_bp = Blueprint('lasak_tools', __name__)
MAX_STATE_BYTES = 64 * 1024


def _error(message, status=400):
    return jsonify({'error': message}), status


def _student_or_error():
    if current_identity() is None:
        return None, _error('Authentication required', 401)
    if current_role() != 'student':
        return None, _error('Student account required', 403)
    student = Student.query.get(current_user_id())
    if not student or (student.role or 'student') != 'student':
        return None, _error('Student not found', 404)
    return student, None


@lasak_tools_bp.route('/tools', methods=['GET'])
def list_tools():
    if current_identity() is None:
        return _error('Authentication required', 401)
    return jsonify({
        'simulated': True,
        'tools': TOOLS,
        'phases': [{'number': n, 'title': t} for n, t, _ in PHASES],
        'counts': {
            'total': len(TOOLS),
            'reused': sum(1 for t in TOOLS if t['kind'] == 'reused'),
            'new': sum(1 for t in TOOLS if t['kind'] == 'new'),
        },
    })


@lasak_tools_bp.route('/tools/<tool_key>/state', methods=['GET'])
def get_tool_state(tool_key):
    student, err = _student_or_error()
    if err:
        return err
    if tool_key not in TOOL_KEYS:
        return _error('Unknown tool', 404)
    row = LasakToolState.query.filter_by(
        student_id=student.id, tool_key=tool_key).first()
    return jsonify({'simulated': True, 'toolKey': tool_key,
                    'state': row.state if row else None,
                    'updatedAt': row.updated_at.isoformat()
                    if row else None})


@lasak_tools_bp.route('/tools/<tool_key>/state', methods=['PUT'])
def put_tool_state(tool_key):
    student, err = _student_or_error()
    if err:
        return err
    if tool_key not in TOOL_KEYS:
        return _error('Unknown tool', 404)
    data = request.get_json(silent=True) or {}
    state = data.get('state')
    if not isinstance(state, dict):
        return _error('state must be an object', 400)
    if len(json.dumps(state)) > MAX_STATE_BYTES:
        return _error('state too large (64 KB max)', 400)
    row = LasakToolState.query.filter_by(
        student_id=student.id, tool_key=tool_key).first()
    if row is None:
        row = LasakToolState(student_id=student.id, tool_key=tool_key)
        db.session.add(row)
    row.state = state
    db.session.commit()
    return jsonify({'simulated': True, 'toolKey': tool_key,
                    'state': row.state,
                    'updatedAt': row.updated_at.isoformat()})
