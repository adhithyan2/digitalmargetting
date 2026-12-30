"""LASAK EDU Topic Simulator Labs & Practice Brand APIs.

Identity comes strictly from the JWT. Clients can never supply student_id,
score, or xp. ``scoring_key`` is never exposed in any API response.
"""
from flask import Blueprint, jsonify, request

from authz import (
    ADMIN_ROLES,
    STAFF_ROLES,
    current_identity,
    current_role,
    current_user_id,
    is_admin_role,
)
from lasak_activity_models import LasakStaffStudentAssignment
from lasak_labs_engine import SIM_LABEL, simulate_preview
from lasak_labs_models import LasakLabAttempt, LasakTopicLab
from lasak_labs_service import (
    attempt_to_dict,
    brand_to_dict,
    get_student_brand,
    lab_detail_dict,
    lab_lock_state,
    lab_summary_dict,
    resolve_lab,
    submit_lab_attempt,
    upsert_student_brand,
)
from lasak_models import LasakModule, LasakTopic
from lasak_service import compute_states, ensure_enrolment, get_course
from models import Admin, Student, db

lasak_labs_bp = Blueprint('lasak_labs', __name__)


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


def _staff_or_error():
    if current_identity() is None:
        return None, False, _error('Authentication required', 401)
    role = current_role()
    if role not in STAFF_ROLES and role not in ADMIN_ROLES:
        return None, False, _error('Staff access required', 403)
    admin = Admin.query.get(current_user_id())
    if not admin:
        return None, False, _error('Staff account not found', 403)
    if admin.is_active is False:
        return None, False, _error('Account is inactive', 403)
    return admin, is_admin_role(role), None


def _can_access_student(admin, is_platform_admin, student_id):
    if is_platform_admin:
        return True
    return LasakStaffStudentAssignment.query.filter_by(
        staff_id=admin.id, student_id=student_id).first() is not None


# ----------------------------------------------------------- practice brand
@lasak_labs_bp.route('/practice-brand', methods=['GET'])
def get_practice_brand():
    student, err = _student_or_error()
    if err:
        return err
    brand = get_student_brand(student.id)
    return jsonify({
        'simulated': False,
        'brand': brand_to_dict(brand),
    })


@lasak_labs_bp.route('/practice-brand', methods=['PUT'])
def put_practice_brand():
    student, err = _student_or_error()
    if err:
        return err
    data = request.get_json(silent=True)
    try:
        brand = upsert_student_brand(student, data)
    except ValueError as exc:
        db.session.rollback()
        return _error(str(exc), 400)
    return jsonify({
        'simulated': False,
        'brand': brand_to_dict(brand),
    })


# --------------------------------------------------------------- list labs
@lasak_labs_bp.route('/labs', methods=['GET'])
def list_labs():
    student, err = _student_or_error()
    if err:
        return err
    course = get_course()
    if course:
        ensure_enrolment(student, course)
        module_states, topic_states = compute_states(student, course)
    else:
        module_states, topic_states = {}, {}

    query = (LasakTopicLab.query
             .filter_by(status='published')
             .join(LasakModule, LasakTopicLab.module_id == LasakModule.id)
             .join(LasakTopic, LasakTopicLab.topic_id == LasakTopic.id))

    module_id = request.args.get('moduleId') or request.args.get('module_id')
    if module_id and str(module_id).isdigit():
        query = query.filter(LasakTopicLab.module_id == int(module_id))
    module_number = request.args.get('moduleNumber') or request.args.get('module_number')
    if module_number and str(module_number).isdigit():
        query = query.filter(LasakModule.number == int(module_number))
    topic_id = request.args.get('topicId') or request.args.get('topic_id')
    if topic_id and str(topic_id).isdigit():
        query = query.filter(LasakTopicLab.topic_id == int(topic_id))
    lab_type = request.args.get('labType') or request.args.get('lab_type')
    if lab_type:
        query = query.filter(LasakTopicLab.lab_type == lab_type.strip().lower())

    labs = query.order_by(
        LasakModule.number,
        LasakTopic.order_index,
        LasakTopicLab.order_index,
        LasakTopicLab.id,
    ).all()
    brand = get_student_brand(student.id)

    items = []
    for lab in labs:
        m_locked = module_states.get(lab.module_id) == 'locked'
        t_locked = topic_states.get(lab.topic_id) == 'locked'
        locked = bool(course and (m_locked or t_locked))
        msg = (
            'Complete the previous module to unlock this lab.' if m_locked
            else 'Complete the previous topic to unlock this lab.' if t_locked
            else None
        )
        items.append(lab_summary_dict(lab, student, brand=brand,
                                      locked=locked, lock_message=msg))
    return jsonify({
        'simulated': True,
        'label': SIM_LABEL,
        'brand': brand_to_dict(brand),
        'labs': items,
    })


@lasak_labs_bp.route('/topics/<int:topic_id>/labs', methods=['GET'])
def list_topic_labs(topic_id):
    student, err = _student_or_error()
    if err:
        return err
    topic = LasakTopic.query.get(topic_id)
    if not topic or topic.status != 'published':
        return _error('Topic not found', 404)
    course = get_course()
    locked = False
    msg = None
    if course:
        module_states, topic_states = compute_states(student, course)
        if module_states.get(topic.module_id) == 'locked':
            locked, msg = True, 'Complete the previous module to unlock this lab.'
        elif topic_states.get(topic.id) == 'locked':
            locked, msg = True, 'Complete the previous topic to unlock this lab.'
    labs = (LasakTopicLab.query
            .filter_by(topic_id=topic.id, status='published')
            .order_by(LasakTopicLab.order_index, LasakTopicLab.id).all())
    brand = get_student_brand(student.id)
    return jsonify({
        'simulated': True,
        'label': SIM_LABEL,
        'labs': [lab_summary_dict(l, student, brand=brand, topic=topic,
                                  locked=locked, lock_message=msg)
                 for l in labs],
    })


# -------------------------------------------------------------- get / play
@lasak_labs_bp.route('/labs/<identifier>', methods=['GET'])
def get_lab(identifier):
    student, err = _student_or_error()
    if err:
        return err
    lab = resolve_lab(identifier)
    if not lab:
        return _error('Lab not found', 404)
    locked, msg = lab_lock_state(student, lab)
    if locked:
        return _error(msg or 'Lab is locked.', 403)
    brand = get_student_brand(student.id)
    return jsonify({
        'simulated': True,
        'label': SIM_LABEL,
        'lab': lab_detail_dict(lab, student, brand=brand, locked=False),
    })


@lasak_labs_bp.route('/labs/<identifier>/preview', methods=['POST'])
def preview_lab(identifier):
    student, err = _student_or_error()
    if err:
        return err
    lab = resolve_lab(identifier)
    if not lab:
        return _error('Lab not found', 404)
    locked, msg = lab_lock_state(student, lab)
    if locked:
        return _error(msg or 'Lab is locked.', 403)
    data = request.get_json(silent=True) or {}
    inputs = data.get('inputs')
    if inputs is None:
        inputs = data.get('submission')
    if not isinstance(inputs, dict):
        return _error('inputs object is required', 400)
    brand = get_student_brand(student.id)
    return jsonify(simulate_preview(lab, inputs, brand=brand))


@lasak_labs_bp.route('/labs/<identifier>/attempts', methods=['POST'])
def post_lab_attempt(identifier):
    student, err = _student_or_error()
    if err:
        return err
    lab = resolve_lab(identifier)
    if not lab:
        return _error('Lab not found', 404)
    locked, msg = lab_lock_state(student, lab)
    if locked:
        return _error(msg or 'Lab is locked.', 403)
    data = request.get_json(silent=True) or {}
    submission = data.get('submission')
    if submission is None:
        submission = data.get('inputs')
    if not isinstance(submission, dict):
        return _error('submission object is required', 400)
    # Deliberately ignore any client-sent score/xp/student_id.
    topic = LasakTopic.query.get(lab.topic_id)
    if topic is not None and not getattr(topic, 'simulation_enabled', True):
        return _error('Simulation is currently unavailable for this topic.', 403)
    result = submit_lab_attempt(
        student, lab, submission,
        difficulty=str(data.get('difficulty') or 'intermediate'),
        started_at=data.get('startedAt') or data.get('started_at'))
    return jsonify(result), 201


@lasak_labs_bp.route('/labs/<identifier>/attempts', methods=['GET'])
def list_lab_attempts(identifier):
    student, err = _student_or_error()
    if err:
        return err
    lab = resolve_lab(identifier)
    if not lab:
        return _error('Lab not found', 404)
    attempts = (LasakLabAttempt.query
                .filter_by(student_id=student.id, lab_id=lab.id)
                .order_by(LasakLabAttempt.submitted_at.desc(),
                          LasakLabAttempt.id.desc()).all())
    best = max((a.score for a in attempts), default=None)
    return jsonify({
        'simulated': True,
        'label': SIM_LABEL,
        'bestScore': round(float(best), 1) if best is not None else None,
        'attempts': [attempt_to_dict(a) for a in attempts],
    })


@lasak_labs_bp.route('/labs/attempts/<int:attempt_id>', methods=['GET'])
def get_lab_attempt(attempt_id):
    attempt = LasakLabAttempt.query.get(attempt_id)
    if not attempt:
        return _error('Lab attempt not found', 404)
    if current_role() == 'student':
        student, err = _student_or_error()
        if err:
            return err
        if attempt.student_id != student.id:
            return _error('Lab attempt not found', 404)
    else:
        admin, is_platform, err = _staff_or_error()
        if err:
            return err
        if not _can_access_student(admin, is_platform, attempt.student_id):
            return _error('Student is not assigned to you', 403)
    return jsonify({
        'simulated': True,
        'label': SIM_LABEL,
        'attempt': attempt_to_dict(attempt),
    })
