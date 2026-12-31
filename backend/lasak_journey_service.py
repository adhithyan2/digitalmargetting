"""LASAK EDU v3 Phase 2 journey service (backend-authoritative).

Derives/backfills v3 topic states from existing LasakTopicProgress +
compute_states locking without erasing anything; guarded transitions;
rewards ledger (separate from XP). Demo all-unlocked stays flag-gated
via lasak_demo.is_demo_student inside compute_states.
"""
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from lasak_journey_models import (LasakJourneyAssignment,
                                  LasakRewardTransaction,
                                  LasakTopicJourneyState,
                                  LasakTutorialProgress)
from lasak_models import LasakPhase, LasakTopic, LasakTopicProgress
from lasak_service import compute_states, ensure_enrolment, get_course, ordered_modules, xp_total
from models import Student, db

# action -> (allowed_from, to_state)
TRANSITIONS = {
    'start_learn': ({'available', 'learning'}, 'learning'),
    'complete_learn': ({'learning', 'available'}, 'learn_done'),
    # Owner change 2026-12-31: Learn lessons removed from student
    # flow; Practice opens directly from available.
    'complete_practice': ({'available', 'learning', 'learn_done'},
                          'practice_done'),
    'start_simulate': ({'practice_done', 'failed', 'simulating'},
                       'simulating'),
    'submit': ({'simulating'}, 'submitted'),
    'retry': ({'failed'}, 'simulating'),
}
REVIEW_OUTCOMES = {'completed', 'failed', 'pending_review'}


class JourneyError(Exception):
    def __init__(self, message, status=409):
        super().__init__(message)
        self.message, self.status = message, status


def _batch_ids(student):
    from lasak_increment15_models import LasakBatchStudent
    return [b.batch_id for b in LasakBatchStudent.query.filter_by(
        student_id=student.id).all()]


def student_assignments(student):
    """All assignments reaching the student: direct + via any batch."""
    batch_ids = _batch_ids(student)
    q = LasakJourneyAssignment.query.filter(
        (LasakJourneyAssignment.student_id == student.id) |
        (LasakJourneyAssignment.batch_id.in_(batch_ids or [-1])))
    return q.order_by(LasakJourneyAssignment.id).all()


def resolve_effective_assignment(student, course=None):
    """Deterministic effective assignment for a course (point 1).

    Direct vs batch: a staff-created DIRECT assignment overrides any
    batch assignment (it is the more specific instruction for this
    student). Among batch assignments (student in several batches):
    earliest due_date first (no due date last), then lowest id.
    The auto-created 'default' direct assignment is only a fallback
    when no staff direct and no batch assignment exists, so it never
    shadows a real batch due date. Archived/completed assignments
    are ignored. Returns None if nothing applies.
    """
    course = course or get_course()
    if course is None:
        return None
    rows = [r for r in student_assignments(student)
            if r.course_id == course.id and r.status == 'active']
    staff_direct = [r for r in rows if r.student_id == student.id
                    and r.source != 'default']
    if staff_direct:
        return min(staff_direct, key=lambda r: r.id)
    batch = [r for r in rows if r.batch_id is not None]
    if batch:
        return min(batch, key=lambda r: (r.due_date is None,
                                         r.due_date, r.id))
    default = [r for r in rows if r.student_id == student.id]
    return min(default, key=lambda r: r.id) if default else None


def ensure_default_assignment(student, course=None):
    """Idempotent fallback assignment; only created if no effective
    (staff-direct or batch) assignment already covers the student."""
    course = course or get_course()
    if course is None:
        raise JourneyError('Course not seeded', 503)
    ensure_enrolment(student, course)
    effective = resolve_effective_assignment(student, course)
    if effective is not None:
        return effective
    row = LasakJourneyAssignment(
        course_id=course.id, student_id=student.id,
        title=course.title, source='default')
    db.session.add(row)
    db.session.flush()
    return row


def _derive_state(topic_state, prog):
    """Map legacy progress to v3 state. Never downgrades completed."""
    if prog is not None and prog.state == 'completed':
        return 'completed'
    if topic_state == 'locked':
        return 'locked'
    steps = set(prog.steps_completed or []) if prog else set()
    if 'challenge' in steps or 'results' in steps:
        return 'practice_done'
    if 'practice' in steps:
        return 'practice_done'
    if steps & {'learn', 'watch', 'explore'}:
        return 'learn_done'
    return 'available'


_RANK = {'locked': 0, 'available': 1, 'learning': 2, 'learn_done': 3,
         'practice_done': 4, 'simulating': 5, 'submitted': 6,
         'pending_review': 6, 'failed': 5, 'completed': 7}


def sync_topic_states(student, course=None, assignment=None):
    """Create/refresh journey state rows for all published topics.

    Refresh only moves state forward (or locked<->available from
    locking changes before any work); in-flight states
    (simulating/submitted/pending_review/failed/completed) are kept.
    Caller commits.
    """
    course = course or get_course()
    # State identity is student+topic (point 2); assignment is only
    # provenance, always the deterministic effective assignment.
    assignment = (resolve_effective_assignment(student, course)
                  or assignment
                  or ensure_default_assignment(student, course))
    _, topic_states = compute_states(student, course)
    prog = {p.topic_id: p for p in LasakTopicProgress.query.filter_by(
        student_id=student.id).all()}
    existing = {s.topic_id: s for s in
                LasakTopicJourneyState.query.filter_by(
                    student_id=student.id).all()}
    out = {}
    prev_completed = True  # first topic is never journey-locked
    for module in ordered_modules(course):
        for topic in module.topics:
            if topic.status != 'published':
                continue
            derived = _derive_state(topic_states.get(topic.id, 'locked'),
                                    prog.get(topic.id))
            # Phase 8: completing a topic unlocks the next one in the
            # journey even before legacy progress catches up.
            if derived == 'locked' and prev_completed:
                derived = 'available'
            row = existing.get(topic.id)
            if row is None:
                row = LasakTopicJourneyState(
                    student_id=student.id, topic_id=topic.id,
                    journey_assignment_id=assignment.id, state=derived,
                    best_score=(prog[topic.id].best_score
                                if topic.id in prog else None),
                    attempts=(prog[topic.id].attempts
                              if topic.id in prog else 0))
                db.session.add(row)
            else:
                row.journey_assignment_id = assignment.id
                if derived == 'completed' and row.state != 'completed':
                    row.state = 'completed'
                    row.last_transition_at = datetime.utcnow()
                elif row.state in ('locked', 'available') and \
                        derived in ('locked', 'available', 'learn_done',
                                    'practice_done'):
                    if row.state != derived:
                        row.state = derived
                        row.last_transition_at = datetime.utcnow()
                if topic.id in prog and prog[topic.id].best_score is not None:
                    if row.best_score is None or \
                            prog[topic.id].best_score > row.best_score:
                        row.best_score = prog[topic.id].best_score
            out[topic.id] = row
            prev_completed = row.state == 'completed'
    db.session.flush()
    return out


def get_topic_state(student, topic):
    sync_topic_states(student)
    return LasakTopicJourneyState.query.filter_by(
        student_id=student.id, topic_id=topic.id).first()


SUBMISSION_TYPES = ('lab_attempt', 'activity_attempt',
                    'assignment_submission', 'simulation_attempt',
                    'sim_attempt')


def validate_submission_ref(student, topic, ref):
    """Validate an actual submission record belongs to student+topic.

    Returns (type, id, server_score_or_None). No ref / wrong owner /
    wrong topic -> JourneyError; 'submitted' is never set without one.
    """
    if not isinstance(ref, dict) or not ref.get('type') \
            or not ref.get('id'):
        raise JourneyError(
            'submit requires submission {type, id} referencing an '
            'actual lab/activity/assignment/simulation record', 400)
    stype = ref['type']
    try:
        sid = int(ref['id'])
    except (TypeError, ValueError):
        raise JourneyError('submission id must be an integer', 400)
    if stype == 'lab_attempt':
        from lasak_labs_models import LasakLabAttempt, LasakTopicLab
        row = LasakLabAttempt.query.get(sid)
        lab = LasakTopicLab.query.get(row.lab_id) if row else None
        if row is None or row.student_id != student.id \
                or lab is None or lab.topic_id != topic.id:
            raise JourneyError('Lab attempt not found for this '
                               'student/topic', 404)
        return stype, sid, row.score
    if stype == 'activity_attempt':
        from lasak_activity_models import (LasakActivity,
                                           LasakActivityAttempt)
        row = LasakActivityAttempt.query.get(sid)
        act = LasakActivity.query.get(row.activity_id) if row else None
        if row is None or row.student_id != student.id \
                or act is None or act.topic_id != topic.id:
            raise JourneyError('Activity attempt not found for this '
                               'student/topic', 404)
        return stype, sid, float(row.score_percent)
    if stype == 'assignment_submission':
        from lasak_activity_models import (LasakAssignment,
                                           LasakAssignmentSubmission)
        row = LasakAssignmentSubmission.query.get(sid)
        asg = LasakAssignment.query.get(row.assignment_id) if row else None
        # Assignments are module-scoped in existing schema.
        if row is None or row.student_id != student.id \
                or asg is None or asg.module_id != topic.module_id:
            raise JourneyError('Assignment submission not found for '
                               'this student/module', 404)
        return stype, sid, (float(row.marks)
                            if row.marks is not None else None)
    if stype == 'simulation_attempt':
        from lasak_activity_models import LasakSimulationAttempt
        row = LasakSimulationAttempt.query.get(sid)
        if row is None or row.student_id != student.id \
                or row.status == 'draft' or row.submitted_at is None:
            raise JourneyError('Submitted simulation attempt not '
                               'found for this student', 404)
        return stype, sid, row.score
    if stype == 'sim_attempt':
        from lasak_journey_models import LasakSimAttempt
        row = LasakSimAttempt.query.get(sid)
        if row is None or row.student_id != student.id \
                or row.topic_id != topic.id \
                or row.status != 'submitted' \
                or row.submitted_at is None:
            raise JourneyError('Submitted simulation attempt not '
                               'found for this student/topic', 404)
        from lasak_journey_models import LasakSimEvaluation
        ev = LasakSimEvaluation.query.filter_by(attempt_id=sid).first()
        return stype, sid, (ev.total if ev else None)
    raise JourneyError(f'submission type must be one of '
                       f'{SUBMISSION_TYPES}', 400)


def transition(student, topic, action, submission=None):
    if action not in TRANSITIONS:
        raise JourneyError(
            f'action must be one of {sorted(TRANSITIONS)}', 400)
    row = get_topic_state(student, topic)
    if row is None:
        raise JourneyError('Topic not in journey', 404)
    allowed, target = TRANSITIONS[action]
    if row.state == 'locked':
        raise JourneyError('Topic is locked; complete the previous '
                           'topic first', 403)
    if row.state == 'completed':
        raise JourneyError('Topic already completed', 409)
    if row.state not in allowed:
        raise JourneyError(
            f'Cannot {action} from state {row.state}', 409)
    if action == 'submit':
        stype, sid, server_score = validate_submission_ref(
            student, topic, submission)
        row.submission_type, row.submission_id = stype, sid
        row.submitted_at = datetime.utcnow()
        row.reviewed_by = row.reviewed_at = None
        row.review_outcome = row.review_score = None
        row.review_attestation = None
        if server_score is not None:
            row.best_score = max(row.best_score or 0, float(server_score))
        row.attempts = (row.attempts or 0) + 1
    row.state = target
    row.last_transition_at = datetime.utcnow()
    db.session.commit()
    return row


def staff_review(student, topic, outcome, score=None, actor_id=None,
                 actor_role=None, attestation=None):
    """Pass-gated review with audit trail (point 4).

    'completed' requires a server-known score >= topic.passing_score:
    either the score recorded on the linked submission record, or a
    staff-entered score WITH a written attestation. Staff identity,
    outcome, score and attestation go to lasak_audit_log and onto the
    state row. Below-passing can never complete.
    """
    if outcome not in REVIEW_OUTCOMES:
        raise JourneyError(
            f'outcome must be one of {sorted(REVIEW_OUTCOMES)}', 400)
    row = get_topic_state(student, topic)
    if row is None:
        raise JourneyError('Topic not in journey', 404)
    if row.state not in ('submitted', 'simulating', 'pending_review'):
        raise JourneyError(
            f'Cannot review from state {row.state}; submission '
            'required first', 409)
    if row.state in ('submitted', 'pending_review') \
            and not row.submission_id:
        raise JourneyError('No submission record linked; cannot '
                           'review an unrecorded submission', 409)
    passing = topic.passing_score or 70
    effective_score = score
    if effective_score is None and row.submission_id:
        _, _, effective_score = validate_submission_ref(
            student, topic, {'type': row.submission_type,
                             'id': row.submission_id})
    if outcome == 'completed':
        if effective_score is None:
            raise JourneyError(
                'Completing requires a score from the submission '
                'record or a staff score with attestation', 409)
        if float(effective_score) < passing:
            raise JourneyError(
                f'Score {effective_score} below passing {passing}; '
                'cannot complete (pass-gated)', 409)
        if score is not None and not (attestation or '').strip():
            raise JourneyError(
                'Staff-entered score requires a written attestation',
                400)
    from lasak_increment4_models import audit
    from models import Admin
    audit_actor = actor_id if (actor_id is not None and
                               Admin.query.get(actor_id)) else None
    audit(audit_actor, actor_role, 'journey.topic.review',
          'lasak_topic', topic.id,
          {'student_id': student.id, 'outcome': outcome,
           'score': (float(effective_score)
                     if effective_score is not None else None),
           'passing_score': passing,
           'submission_type': row.submission_type,
           'submission_id': row.submission_id,
           'attestation': attestation,
           'actor_id_claimed': actor_id})
    row.state = outcome
    row.reviewed_by = audit_actor
    row.reviewed_at = datetime.utcnow()
    row.review_outcome = outcome
    row.review_score = (float(effective_score)
                        if effective_score is not None else None)
    row.review_attestation = attestation
    if effective_score is not None:
        row.best_score = max(row.best_score or 0,
                             float(effective_score))
    row.last_transition_at = datetime.utcnow()
    db.session.commit()
    return row


def assignment_payload(student, assignment, course=None):
    course = course or get_course()
    states = sync_topic_states(student, course, assignment)
    topics = [t for m in ordered_modules(course) for t in m.topics
              if t.status == 'published']
    completed = sum(1 for t in topics
                    if states.get(t.id) and
                    states[t.id].state == 'completed')
    current = next((t for t in topics if states.get(t.id) and
                    states[t.id].state not in ('locked', 'completed')),
                   None)
    return {
        'id': assignment.id, 'courseId': assignment.course_id,
        'title': assignment.title, 'status': assignment.status,
        'dueDate': (assignment.due_date.isoformat()
                    if assignment.due_date else None),
        'source': assignment.source,
        'target': ('batch' if assignment.batch_id else 'student'),
        'progress': {'completedTopics': completed,
                     'totalTopics': len(topics),
                     'percent': (round(completed * 100 / len(topics))
                                 if topics else 0)},
        'currentTopic': ({'id': current.id, 'title': current.title,
                          'state': states[current.id].state}
                         if current else None),
    }


def map_payload(student, assignment):
    course = get_course()
    states = sync_topic_states(student, course, assignment)
    prog = {p.topic_id: p for p in LasakTopicProgress.query.filter_by(
        student_id=student.id).all()}
    ordered_topics = [t for m in ordered_modules(course)
                      for t in m.topics if t.status == 'published']
    previous_title = {t.id: (ordered_topics[i - 1].title if i else None)
                      for i, t in enumerate(ordered_topics)}
    phases = []
    for phase in LasakPhase.query.filter_by(
            course_id=course.id).order_by(LasakPhase.order_index).all():
        modules = []
        for module in sorted(phase.modules, key=lambda m: m.number):
            if module.status != 'published':
                continue
            topics = []
            for topic in module.topics:
                if topic.status != 'published':
                    continue
                st = states.get(topic.id)
                p = prog.get(topic.id)
                topics.append({
                    'id': topic.id, 'slug': topic.slug,
                    'title': topic.title,
                    'state': st.state if st else 'locked',
                    'xpReward': topic.xp_reward,
                    'estimatedMinutes': topic.estimated_minutes,
                    'stars': p.stars if p else 0,
                    'bestScore': (st.best_score if st else None),
                    'passingScore': topic.passing_score,
                    'lockedRequirement': (
                        f'Complete “{previous_title[topic.id]}” first'
                        if previous_title.get(topic.id) else
                        'Complete the previous topic first'),
                    'sections': ['practice', 'simulate'],
                })
            modules.append({'id': module.id, 'number': module.number,
                            'code': module.code, 'title': module.title,
                            'subtitle': module.subtitle,
                            'description': module.description,
                            'topics': topics})
        phases.append({'id': phase.id, 'title': phase.title,
                       'modules': modules})
    # Module-level world-map aggregation (owner video reference):
    # automated from topic states — completed = every topic completed,
    # current = first incomplete module with an unlocked topic, locked
    # = every topic locked, otherwise available (demo all-unlocked
    # stays navigable but honestly labelled). Stars from average best
    # score of completed topics.
    flat_modules = [m for ph in phases for m in ph['modules']]
    current_module_id = None
    for index, module in enumerate(flat_modules):
        topics = module['topics']
        done = [t for t in topics if t['state'] == 'completed']
        module['completedTopics'] = len(done)
        module['totalTopics'] = len(topics)
        module['xpReward'] = sum(t['xpReward'] for t in topics)
        module['estimatedMinutes'] = sum(
            t['estimatedMinutes'] or 0 for t in topics)
        scores = [t['bestScore'] for t in done
                  if t['bestScore'] is not None]
        avg = sum(scores) / len(scores) if scores else None
        module['averageScore'] = (round(avg, 1) if avg is not None
                                  else None)
        module['stars'] = (3 if avg is not None and avg >= 90 else
                           2 if avg is not None and avg >= 80 else
                           1 if done else 0)
        if topics and len(done) == len(topics):
            module['state'] = 'completed'
        elif topics and all(t['state'] == 'locked' for t in topics):
            module['state'] = 'locked'
        elif current_module_id is None:
            module['state'] = 'current'
            current_module_id = module['id']
        else:
            module['state'] = 'available'
        previous = flat_modules[index - 1] if index else None
        module['lockedRequirement'] = (
            f'Complete Module {previous["code"]} — '
            f'{previous["title"]} first' if previous else
            'Complete the previous module first')
        current_topic = next(
            (t for t in topics if t['state'] not in
             ('locked', 'completed')), None)
        module['currentTopicId'] = (current_topic['id']
                                    if current_topic else None)
    payload = assignment_payload(student, assignment, course)
    payload['phases'] = phases
    payload['currentModuleId'] = current_module_id
    payload['rewards'] = {'balance': reward_balance(student.id),
                          'unit': 'points'}
    payload['xp'] = xp_total(student.id)  # separate from rewards
    return payload


def upsert_tutorial_progress(student, topic, data):
    key = (data.get('tutorialKey') or 'default')[:80]
    try:
        version = int(data.get('tutorialVersion') or 1)
        step = int(data.get('currentStep') or 0)
    except (TypeError, ValueError):
        raise JourneyError('tutorialVersion/currentStep must be '
                           'integers', 400)
    status = data.get('status') or 'in_progress'
    from lasak_journey_models import TUTORIAL_STATUSES
    if status not in TUTORIAL_STATUSES:
        raise JourneyError(f'status must be one of {TUTORIAL_STATUSES}',
                           400)
    row = LasakTutorialProgress.query.filter_by(
        student_id=student.id, topic_id=topic.id, tutorial_key=key,
        tutorial_version=version).first()
    if row is None:
        row = LasakTutorialProgress(
            student_id=student.id, topic_id=topic.id,
            tutorial_key=key, tutorial_version=version)
        db.session.add(row)
    if row.status == 'completed' and status != 'completed' \
            and not data.get('replay'):
        pass  # completed tutorials are not reopened by stale clients
    else:
        row.status = status
    row.current_step = max(0, step)
    row.attempts = (row.attempts or 0) + (1 if status == 'in_progress'
                                           else 0)
    if status == 'completed' and row.completed_at is None:
        row.completed_at = datetime.utcnow()
    db.session.commit()
    return row


def tutorial_payload(row):
    if row is None:
        return {'status': 'not_started', 'currentStep': 0,
                'tutorialKey': 'default', 'tutorialVersion': 1}
    return {'id': row.id, 'topicId': row.topic_id,
            'tutorialKey': row.tutorial_key,
            'tutorialVersion': row.tutorial_version,
            'status': row.status, 'currentStep': row.current_step,
            'attempts': row.attempts,
            'completedAt': (row.completed_at.isoformat()
                            if row.completed_at else None)}


def reward_balance(student_id):
    total = (db.session.query(func.coalesce(
        func.sum(LasakRewardTransaction.amount), 0)).filter(
        LasakRewardTransaction.student_id == student_id).scalar())
    return int(total or 0)


def award_reward(student, amount, reason_code, idempotency_key,
                 source_type=None, source_id=None, note=None):
    """Earn-only, idempotent. Returns (awarded, txn)."""
    if isinstance(amount, bool) or int(amount) != amount:
        raise JourneyError('Reward amount must be a whole number', 400)
    amount = int(amount)
    if amount <= 0:
        raise JourneyError('Reward amount must be positive '
                           '(no spending/payments in Phase 2)', 400)
    if not idempotency_key:
        raise JourneyError('idempotency_key required', 400)
    existing = LasakRewardTransaction.query.filter_by(
        idempotency_key=idempotency_key).first()
    if existing:
        if existing.student_id != student.id \
                or existing.amount != amount:
            raise JourneyError(
                'idempotency_key already used for a different '
                'award', 409)
        return 0, existing  # duplicate award prevented (point 5)
    txn = LasakRewardTransaction(
        student_id=student.id, amount=amount, reason_code=reason_code,
        source_type=source_type, source_id=source_id,
        idempotency_key=idempotency_key, note=note)
    db.session.add(txn)
    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return 0, LasakRewardTransaction.query.filter_by(
            idempotency_key=idempotency_key).first()
    return amount, txn


def rewards_payload(student):
    history = (LasakRewardTransaction.query.filter_by(
        student_id=student.id)
        .order_by(LasakRewardTransaction.id.desc()).limit(100).all())
    return {
        'balance': reward_balance(student.id),
        'unit': 'points',
        'xp': xp_total(student.id),  # separate, read-only
        'history': [{'id': t.id, 'amount': t.amount,
                     'reasonCode': t.reason_code,
                     'sourceType': t.source_type,
                     'sourceId': t.source_id, 'note': t.note,
                     'createdAt': t.created_at.isoformat()}
                    for t in history],
    }


def ensure_default_assignments_for_existing_students():
    """Seed helper: idempotent default journey for every student."""
    course = get_course()
    if course is None:
        return 0
    count = 0
    for student in Student.query.all():
        before = LasakJourneyAssignment.query.filter_by(
            student_id=student.id, course_id=course.id).first()
        ensure_default_assignment(student, course)
        count += 0 if before else 1
    db.session.commit()
    return count
