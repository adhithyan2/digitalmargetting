"""LASAK EDU v3 Phase 2 journey/rewards APIs (backend only).

Student endpoints are own-data only (identity from JWT). Staff/admin
assign journeys, review submissions and award rewards. No client
score is accepted from students; no reward spending/payments.
"""
from datetime import datetime

from flask import Blueprint, jsonify, request

from authz import current_identity, current_role, current_user_id, is_staff_role
from lasak_journey_models import LasakJourneyAssignment, LasakTutorialProgress
from lasak_journey_service import (JourneyError, assignment_payload,
                                   award_reward, ensure_default_assignment,
                                   get_topic_state, map_payload,
                                   resolve_effective_assignment,
                                   rewards_payload, staff_review,
                                   student_assignments, sync_topic_states,
                                   transition, tutorial_payload,
                                   upsert_tutorial_progress)
from lasak_models import LasakTopic
from lasak_service import get_course
from models import Student, db

lasak_journey_bp = Blueprint('lasak_journey', __name__)


def _student():
    if current_identity() is None:
        return None, (jsonify({'error': 'Authentication required'}), 401)
    if current_role() != 'student':
        return None, (jsonify({'error': 'Student account required'}), 403)
    student = Student.query.get(current_user_id())
    if student is None:
        return None, (jsonify({'error': 'Student not found'}), 404)
    return student, None


def _staff():
    if current_identity() is None:
        return (jsonify({'error': 'Authentication required'}), 401)
    if not is_staff_role(current_role()):
        return (jsonify({'error': 'Staff account required'}), 403)
    return None


def _topic(topic_id):
    topic = LasakTopic.query.get(topic_id)
    if topic is None or topic.status != 'published':
        return None
    return topic


@lasak_journey_bp.route('/journey/assignments', methods=['GET'])
def journey_assignments():
    student, err = _student()
    if err:
        return err
    ensure_default_assignment(student)
    rows = student_assignments(student)
    effective = resolve_effective_assignment(student)
    payload = [assignment_payload(student, r) for r in rows]
    for item in payload:
        item['isEffective'] = bool(effective
                                   and item['id'] == effective.id)
    db.session.commit()
    return jsonify({'assignments': payload,
                    'effectiveAssignmentId': (effective.id
                                              if effective else None)})


@lasak_journey_bp.route('/journey/assignments/<int:assignment_id>/map',
                        methods=['GET'])
def journey_map(assignment_id):
    student, err = _student()
    if err:
        return err
    ensure_default_assignment(student)
    owned = {r.id: r for r in student_assignments(student)}
    assignment = owned.get(assignment_id)
    if assignment is None:
        return jsonify({'error': 'Assignment not found'}), 404
    payload = map_payload(student, assignment)
    db.session.commit()
    return jsonify({'assignment': payload})


@lasak_journey_bp.route('/journey/topics/<int:topic_id>/state',
                        methods=['GET'])
def journey_topic_state(topic_id):
    student, err = _student()
    if err:
        return err
    topic = _topic(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    row = get_topic_state(student, topic)
    db.session.commit()
    return jsonify({'topicId': topic.id, 'state': row.state,
                    'bestScore': row.best_score,
                    'attempts': row.attempts,
                    'passingScore': topic.passing_score,
                    'submission': ({'type': row.submission_type,
                                    'id': row.submission_id}
                                   if row.submission_id else None),
                    'sections': ['learn', 'practice', 'simulate']})


@lasak_journey_bp.route('/journey/topics/<int:topic_id>/transition',
                        methods=['POST'])
def journey_transition(topic_id):
    student, err = _student()
    if err:
        return err
    topic = _topic(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    data = request.get_json(silent=True) or {}
    if 'score' in data:
        return jsonify({'error': 'Students cannot submit scores; '
                                 'evaluation is server-side'}), 400
    try:
        row = transition(student, topic, data.get('action'),
                         submission=data.get('submission'))
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    return jsonify({'topicId': topic.id, 'state': row.state,
                    'attempts': row.attempts,
                    'submission': ({'type': row.submission_type,
                                    'id': row.submission_id}
                                   if row.submission_id else None)})


@lasak_journey_bp.route(
    '/journey/topics/<int:topic_id>/tutorial-progress',
    methods=['GET', 'PUT'])
def journey_tutorial(topic_id):
    student, err = _student()
    if err:
        return err
    topic = _topic(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    if request.method == 'GET':
        row = (LasakTutorialProgress.query.filter_by(
            student_id=student.id, topic_id=topic.id)
            .order_by(LasakTutorialProgress.id.desc()).first())
        return jsonify({'tutorial': tutorial_payload(row)})
    try:
        row = upsert_tutorial_progress(
            student, topic, request.get_json(silent=True) or {})
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    return jsonify({'tutorial': tutorial_payload(row)})


@lasak_journey_bp.route('/rewards/balance', methods=['GET'])
def rewards_balance():
    student, err = _student()
    if err:
        return err
    return jsonify(rewards_payload(student))


@lasak_journey_bp.route('/staff/journey/assignments', methods=['POST'])
def staff_assign_journey():
    err = _staff()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    student_id = data.get('student_id') or data.get('studentId')
    batch_id = data.get('batch_id') or data.get('batchId')
    if bool(student_id) == bool(batch_id):
        return jsonify({'error': 'Provide exactly one of student_id '
                                 'or batch_id'}), 400
    course = get_course()
    if course is None:
        return jsonify({'error': 'Course not seeded'}), 503
    if student_id and Student.query.get(student_id) is None:
        return jsonify({'error': 'Student not found'}), 404
    if batch_id:
        from lasak_increment15_models import LasakBatch
        if LasakBatch.query.get(batch_id) is None:
            return jsonify({'error': 'Batch not found'}), 404
    due = None
    data.setdefault('due_date', data.get('dueDate'))
    if data.get('due_date'):
        try:
            due = datetime.fromisoformat(
                str(data['due_date']).replace('Z', '+00:00')
            ).replace(tzinfo=None)
        except ValueError:
            return jsonify({'error': 'due_date must be ISO date'}), 400
    row = LasakJourneyAssignment.query.filter_by(
        course_id=course.id, student_id=student_id or None,
        batch_id=batch_id or None).first()
    created = row is None
    if created:
        row = LasakJourneyAssignment(
            course_id=course.id, student_id=student_id or None,
            batch_id=batch_id or None,
            title=data.get('title') or course.title, source='staff')
        db.session.add(row)
    if data.get('title'):
        row.title = data['title'][:200]
    if due is not None:
        row.due_date = due
    row.status = 'active'
    # assigned_by references admin.id; staff tokens are admin rows in
    # this platform (demo staff/admin), faculty ids may not exist.
    from models import Admin
    if Admin.query.get(current_user_id()) is not None:
        row.assigned_by = current_user_id()
    db.session.commit()
    return jsonify({'id': row.id, 'created': created,
                    'studentId': row.student_id,
                    'batchId': row.batch_id,
                    'dueDate': row.due_date.isoformat()
                    if row.due_date else None}), (201 if created else 200)


@lasak_journey_bp.route('/staff/journey/topics/<int:topic_id>/review',
                        methods=['POST'])
def staff_review_topic(topic_id):
    err = _staff()
    if err:
        return err
    topic = _topic(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    data = request.get_json(silent=True) or {}
    student = Student.query.get(data.get('student_id')
                                or data.get('studentId') or -1)
    if student is None:
        return jsonify({'error': 'Student not found'}), 404
    try:
        row = staff_review(student, topic, data.get('outcome'),
                           data.get('score'),
                           actor_id=current_user_id(),
                           actor_role=current_role(),
                           attestation=data.get('attestation'))
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    return jsonify({'topicId': topic.id, 'studentId': student.id,
                    'state': row.state, 'bestScore': row.best_score,
                    'review': {'outcome': row.review_outcome,
                               'score': row.review_score,
                               'reviewedBy': row.reviewed_by,
                               'attestation': row.review_attestation}})


@lasak_journey_bp.route('/staff/rewards/award', methods=['POST'])
def staff_award_reward():
    err = _staff()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    student = Student.query.get(data.get('student_id') or -1)
    if student is None:
        return jsonify({'error': 'Student not found'}), 404
    try:
        awarded, txn = award_reward(
            student, data.get('amount') or 0,
            data.get('reason_code') or 'staff_award',
            data.get('idempotency_key'),
            source_type='staff', note=data.get('note'))
    except (JourneyError, TypeError, ValueError) as exc:
        db.session.rollback()
        msg = getattr(exc, 'message', 'amount must be a positive integer')
        return jsonify({'error': msg}), getattr(exc, 'status', 400)
    db.session.commit()
    payload = rewards_payload(student)
    payload.update({'awarded': awarded, 'transactionId': txn.id})
    return jsonify(payload)


# --- v3 Phase 5: topic player -------------------------------------------
from lasak_topic_player import (complete_learn, complete_practice,
                                owned_assignment, player_payload,
                                save_learn_position)


def _player_context(assignment_id, topic_id):
    student, err = _student()
    if err:
        return None, None, None, err
    assignment = owned_assignment(student, assignment_id)
    if assignment is None:
        return None, None, None, (
            jsonify({'error': 'Assignment not found'}), 404)
    topic = _topic(topic_id)
    if topic is None:
        return None, None, None, (
            jsonify({'error': 'Topic not found'}), 404)
    return student, assignment, topic, None


@lasak_journey_bp.route(
    '/journey/assignments/<int:assignment_id>/topics/<int:topic_id>',
    methods=['GET'])
def journey_topic_player(assignment_id, topic_id):
    student, assignment, topic, err = _player_context(
        assignment_id, topic_id)
    if err:
        return err
    try:
        payload = player_payload(student, assignment, topic)
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    db.session.commit()
    return jsonify(payload)


@lasak_journey_bp.route(
    '/journey/assignments/<int:assignment_id>/topics/<int:topic_id>'
    '/learn-progress', methods=['PUT'])
def journey_learn_progress(assignment_id, topic_id):
    student, assignment, topic, err = _player_context(
        assignment_id, topic_id)
    if err:
        return err
    data = request.get_json(silent=True) or {}
    try:
        prog = save_learn_position(student, topic, data.get('position'))
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    return jsonify({'position': prog.position,
                    'furthestPosition': prog.furthest_position,
                    'totalBlocks': prog.total_blocks})


@lasak_journey_bp.route(
    '/journey/assignments/<int:assignment_id>/topics/<int:topic_id>'
    '/complete-learn', methods=['POST'])
def journey_complete_learn(assignment_id, topic_id):
    student, assignment, topic, err = _player_context(
        assignment_id, topic_id)
    if err:
        return err
    try:
        row = complete_learn(student, topic)
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    return jsonify({'topicId': topic.id, 'state': row.state})


@lasak_journey_bp.route(
    '/journey/assignments/<int:assignment_id>/topics/<int:topic_id>'
    '/complete-practice', methods=['POST'])
def journey_complete_practice(assignment_id, topic_id):
    student, assignment, topic, err = _player_context(
        assignment_id, topic_id)
    if err:
        return err
    try:
        row = complete_practice(student, topic)
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    return jsonify({'topicId': topic.id, 'state': row.state})


# --- v3 Phase 6: Keyword Research practice + tutorial config ----------
from lasak_keyword_practice import (config_payload, save_draft,
                                   search_keywords, submit_mapping)


def _keyword(fn, assignment_id, topic_id, *args):
    student, assignment, topic, err = _player_context(
        assignment_id, topic_id)
    if err:
        return err
    try:
        payload = fn(student, topic, *args)
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    db.session.commit()
    return jsonify(payload)


_KW = ('/journey/assignments/<int:assignment_id>/topics'
       '/<int:topic_id>/keyword-practice')


@lasak_journey_bp.route(_KW, methods=['GET'])
def journey_keyword_practice(assignment_id, topic_id):
    return _keyword(config_payload, assignment_id, topic_id)


@lasak_journey_bp.route(_KW + '/search', methods=['POST'])
def journey_keyword_search(assignment_id, topic_id):
    data = request.get_json(silent=True) or {}
    return _keyword(search_keywords, assignment_id, topic_id,
                    data.get('query'))


@lasak_journey_bp.route(_KW + '/draft', methods=['PUT'])
def journey_keyword_draft(assignment_id, topic_id):
    data = request.get_json(silent=True) or {}
    return _keyword(save_draft, assignment_id, topic_id,
                    data.get('draft') or data)


@lasak_journey_bp.route(_KW + '/submit', methods=['POST'])
def journey_keyword_submit(assignment_id, topic_id):
    data = request.get_json(silent=True) or {}
    return _keyword(submit_mapping, assignment_id, topic_id,
                    data.get('draft'))


# --- v3 Phase 7: full-screen simulation attempts ----------------------
from lasak_simulator import (get_attempt, registry_payload, save_attempt,
                             sim_search, start_attempt, submit_attempt)


def _sim(fn, topic_id, *args):
    student, err = _student()
    if err:
        return err
    topic = _topic(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    try:
        payload = fn(student, topic, *args)
    except JourneyError as exc:
        db.session.rollback()
        return jsonify({'error': exc.message}), exc.status
    db.session.commit()
    return jsonify(payload)


@lasak_journey_bp.route('/journey/topics/<int:topic_id>/sim/start',
                        methods=['POST'])
def journey_sim_start(topic_id):
    return _sim(start_attempt, topic_id)


@lasak_journey_bp.route(
    '/journey/topics/<int:topic_id>/sim/attempts/<int:attempt_id>',
    methods=['GET'])
def journey_sim_attempt(topic_id, attempt_id):
    return _sim(get_attempt, topic_id, attempt_id)


@lasak_journey_bp.route(
    '/journey/topics/<int:topic_id>/sim/attempts/<int:attempt_id>'
    '/draft', methods=['PUT'])
def journey_sim_draft(topic_id, attempt_id):
    data = request.get_json(silent=True) or {}
    return _sim(save_attempt, topic_id, attempt_id,
                data.get('draft') or {}, data.get('revision'))


@lasak_journey_bp.route(
    '/journey/topics/<int:topic_id>/sim/attempts/<int:attempt_id>'
    '/submit', methods=['POST'])
def journey_sim_submit(topic_id, attempt_id):
    data = request.get_json(silent=True) or {}
    return _sim(submit_attempt, topic_id, attempt_id,
                data.get('draft'), data.get('revision'))


@lasak_journey_bp.route('/journey/topics/<int:topic_id>/sim/search',
                        methods=['POST'])
def journey_sim_search(topic_id):
    data = request.get_json(silent=True) or {}
    return _sim(sim_search, topic_id, data.get('query'))


@lasak_journey_bp.route('/staff/simulator-registry', methods=['GET'])
def staff_simulator_registry():
    err = _staff()
    if err:
        return err
    return jsonify(registry_payload())
