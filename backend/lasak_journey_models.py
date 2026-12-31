"""LASAK EDU v3 Phase 2: journey assignment, topic state machine,
tutorial progress and rewards ledger models.

Additive only (migration 0016). Existing progress/XP/certificate
tables are untouched; journey state is derived/backfilled from them
by lasak_journey_service and never erases them. Rewards are a
separate append-only points/coins ledger — no payments, no spending.
"""
from datetime import datetime

from models import db

JOURNEY_STATES = ('locked', 'available', 'learning', 'learn_done',
                  'practice_done', 'simulating', 'submitted',
                  'pending_review', 'failed', 'completed')
TUTORIAL_STATUSES = ('not_started', 'in_progress', 'skipped', 'completed')


def _now():
    return datetime.utcnow()


class LasakJourneyAssignment(db.Model):
    """A course journey assigned to one student OR one batch."""
    __tablename__ = 'lasak_journey_assignments'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('lasak_courses.id'),
                          nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           index=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('lasak_batches.id'),
                         index=True)
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='active', nullable=False)
    due_date = db.Column(db.DateTime)
    assigned_by = db.Column(db.Integer, db.ForeignKey('admin.id'))
    source = db.Column(db.String(20), default='staff', nullable=False)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)
    __table_args__ = (
        db.CheckConstraint(
            '(student_id IS NULL) != (batch_id IS NULL)',
            name='ck_lasak_journey_one_target'),
        db.UniqueConstraint('student_id', 'course_id',
                            name='uq_lasak_journey_student_course'),
        db.UniqueConstraint('batch_id', 'course_id',
                            name='uq_lasak_journey_batch_course'),
    )


class LasakTopicJourneyState(db.Model):
    """Per-student per-topic v3 progression state (server-owned).

    STUDENT-SPECIFIC, not assignment-specific (owner point 2): a topic
    is mastered once by a student regardless of how many direct/batch
    assignments point at the course, so UNIQUE(student_id, topic_id)
    makes conflicting progress across assignments impossible.
    journey_assignment_id is provenance only (the effective assignment
    when last synced); it is never part of the identity.
    """
    __tablename__ = 'lasak_topic_journey_states'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    journey_assignment_id = db.Column(
        db.Integer, db.ForeignKey('lasak_journey_assignments.id'),
        index=True)
    state = db.Column(db.String(20), default='locked', nullable=False,
                      index=True)
    best_score = db.Column(db.Float)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    # Actual submission record backing the 'submitted' state (point 3):
    # type in lab_attempt|activity_attempt|assignment_submission|
    # simulation_attempt, validated to belong to student+topic/module.
    submission_type = db.Column(db.String(40))
    submission_id = db.Column(db.Integer)
    submitted_at = db.Column(db.DateTime)
    # Staff review attestation (point 4); full trail in lasak_audit_log.
    reviewed_by = db.Column(db.Integer, db.ForeignKey('admin.id'))
    reviewed_at = db.Column(db.DateTime)
    review_outcome = db.Column(db.String(20))
    review_score = db.Column(db.Float)
    review_attestation = db.Column(db.Text)
    last_transition_at = db.Column(db.DateTime, default=_now,
                                   nullable=False)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)
    __table_args__ = (
        db.UniqueConstraint('student_id', 'topic_id',
                            name='uq_lasak_topic_journey_state'),
        db.CheckConstraint(
            "state IN ('locked','available','learning','learn_done',"
            "'practice_done','simulating','submitted','pending_review',"
            "'failed','completed')",
            name='ck_lasak_topic_journey_state'),
    )


class LasakTutorialProgress(db.Model):
    __tablename__ = 'lasak_tutorial_progress'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    tutorial_key = db.Column(db.String(80), nullable=False)
    tutorial_version = db.Column(db.Integer, default=1, nullable=False)
    status = db.Column(db.String(20), default='not_started',
                       nullable=False)
    current_step = db.Column(db.Integer, default=0, nullable=False)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)
    __table_args__ = (
        db.UniqueConstraint('student_id', 'topic_id', 'tutorial_key',
                            'tutorial_version',
                            name='uq_lasak_tutorial_progress'),
        db.CheckConstraint(
            "status IN ('not_started','in_progress','skipped',"
            "'completed')", name='ck_lasak_tutorial_status'),
    )


class LasakRewardTransaction(db.Model):
    """Append-only rewards points/coins ledger, separate from XP."""
    __tablename__ = 'lasak_reward_transactions'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    amount = db.Column(db.Integer, nullable=False)
    reason_code = db.Column(db.String(60), nullable=False)
    source_type = db.Column(db.String(40))
    source_id = db.Column(db.Integer)
    idempotency_key = db.Column(db.String(160), unique=True,
                                nullable=False, index=True)
    note = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=_now, nullable=False,
                           index=True)
    __table_args__ = (
        db.CheckConstraint('amount > 0',
                           name='ck_lasak_reward_amount_positive'),)


# Append-only enforcement (point 5): reward rows can never be updated
# or deleted through the ORM; corrections would be new transactions.
from sqlalchemy import event as _sa_event


@_sa_event.listens_for(LasakRewardTransaction, 'before_update')
def _reward_no_update(mapper, connection, target):
    raise ValueError('Reward transactions are append-only')


@_sa_event.listens_for(LasakRewardTransaction, 'before_delete')
def _reward_no_delete(mapper, connection, target):
    raise ValueError('Reward transactions are append-only')


class LasakLearnProgress(db.Model):
    """v3 Phase 5: server-persisted Learn reading position per topic.

    Survives logout/device change; position is a block index into the
    deterministic learn-block list built by lasak_topic_player.
    """
    __tablename__ = 'lasak_learn_progress'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    position = db.Column(db.Integer, default=0, nullable=False)
    furthest_position = db.Column(db.Integer, default=0, nullable=False)
    total_blocks = db.Column(db.Integer, default=0, nullable=False)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)
    __table_args__ = (
        db.UniqueConstraint('student_id', 'topic_id',
                            name='uq_lasak_learn_progress'),
        db.CheckConstraint('position >= 0 AND furthest_position >= 0',
                           name='ck_lasak_learn_position'),)


class LasakPracticeDraft(db.Model):
    """v3 Phase 6: server autosave for practice workspaces.

    One draft per student/topic/workspace; payload is the student's
    own workspace state (never a score). Status flips to submitted
    only after server validation of required actions.
    """
    __tablename__ = 'lasak_practice_drafts'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    workspace_key = db.Column(db.String(80), nullable=False)
    payload = db.Column(db.JSON, default=dict, nullable=False)
    status = db.Column(db.String(20), default='draft', nullable=False)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    feedback = db.Column(db.JSON, default=dict, nullable=False)
    submitted_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)
    __table_args__ = (
        db.UniqueConstraint('student_id', 'topic_id', 'workspace_key',
                            name='uq_lasak_practice_draft'),
        db.CheckConstraint("status IN ('draft','submitted')",
                           name='ck_lasak_practice_draft_status'),
    )


class LasakSimAttempt(db.Model):
    """v3 Phase 7: full-screen simulation attempt + autosaved draft.

    One row per attempt. Draft autosaves bump `revision` (multi-tab
    version check: stale revision -> 409). Submitted attempts are
    immutable; submit is idempotent. Payload is student work only,
    never a score (evaluation is Phase 8).
    """
    __tablename__ = 'lasak_sim_attempts'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    workspace_type = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(20), default='draft', nullable=False)
    payload = db.Column(db.JSON, default=dict, nullable=False)
    revision = db.Column(db.Integer, default=1, nullable=False)
    submitted_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('draft','submitted')",
            name='ck_lasak_sim_attempt_status'),
        db.CheckConstraint('revision >= 1',
                           name='ck_lasak_sim_attempt_revision'),
    )


class LasakSimEvaluation(db.Model):
    """v3 Phase 8: one server evaluation per submitted sim attempt.

    Unique attempt_id makes submit/evaluate idempotent: re-submit
    returns the stored result, XP is awarded once (ledger key), and
    a later lower score never removes an earlier completion.
    """
    __tablename__ = 'lasak_sim_evaluations'
    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer,
                           db.ForeignKey('lasak_sim_attempts.id'),
                           nullable=False, unique=True, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    total = db.Column(db.Float, nullable=False)
    passing_score = db.Column(db.Float, nullable=False)
    outcome = db.Column(db.String(20), nullable=False)
    criteria = db.Column(db.JSON, default=list, nullable=False)
    critical_failures = db.Column(db.JSON, default=list,
                                  nullable=False)
    correct_actions = db.Column(db.JSON, default=list, nullable=False)
    mistakes = db.Column(db.JSON, default=list, nullable=False)
    improvements = db.Column(db.JSON, default=list, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    evaluation_mode = db.Column(db.String(60), nullable=False)
    xp_awarded = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    __table_args__ = (
        db.CheckConstraint(
            "outcome IN ('completed','failed','pending_review')",
            name='ck_lasak_sim_eval_outcome'),
        db.CheckConstraint('total >= 0 AND total <= 100',
                           name='ck_lasak_sim_eval_total'),
    )
