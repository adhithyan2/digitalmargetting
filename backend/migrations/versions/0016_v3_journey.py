"""v3 Phase 2: journey assignments, topic states, tutorial progress,
rewards ledger. Additive only; no existing table altered.

Revision ID: 0016_v3_journey
Revises: 0015_optimisation_challenge
"""
from alembic import op
import sqlalchemy as sa

revision = '0016_v3_journey'
down_revision = '0015_optimisation_challenge'
branch_labels = None
depends_on = None


def _tables():
    return sa.inspect(op.get_bind()).get_table_names()


def upgrade():
    tables = _tables()
    if 'lasak_journey_assignments' not in tables:
        op.create_table(
            'lasak_journey_assignments',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('course_id', sa.Integer(),
                      sa.ForeignKey('lasak_courses.id'), nullable=False),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id')),
            sa.Column('batch_id', sa.Integer(),
                      sa.ForeignKey('lasak_batches.id')),
            sa.Column('title', sa.String(200), nullable=False),
            sa.Column('status', sa.String(20), nullable=False,
                      server_default='active'),
            sa.Column('due_date', sa.DateTime()),
            sa.Column('assigned_by', sa.Integer(),
                      sa.ForeignKey('admin.id')),
            sa.Column('source', sa.String(20), nullable=False,
                      server_default='staff'),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.CheckConstraint('(student_id IS NULL) != '
                               '(batch_id IS NULL)',
                               name='ck_lasak_journey_one_target'),
            sa.UniqueConstraint('student_id', 'course_id',
                                name='uq_lasak_journey_student_course'),
            sa.UniqueConstraint('batch_id', 'course_id',
                                name='uq_lasak_journey_batch_course'))
        for col in ('course_id', 'student_id', 'batch_id'):
            op.create_index(f'ix_lasak_journey_assignments_{col}',
                            'lasak_journey_assignments', [col])
    if 'lasak_topic_journey_states' not in tables:
        op.create_table(
            'lasak_topic_journey_states',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('journey_assignment_id', sa.Integer(),
                      sa.ForeignKey('lasak_journey_assignments.id')),
            sa.Column('state', sa.String(20), nullable=False,
                      server_default='locked'),
            sa.Column('best_score', sa.Float()),
            sa.Column('attempts', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('submission_type', sa.String(40)),
            sa.Column('submission_id', sa.Integer()),
            sa.Column('submitted_at', sa.DateTime()),
            sa.Column('reviewed_by', sa.Integer(),
                      sa.ForeignKey('admin.id')),
            sa.Column('reviewed_at', sa.DateTime()),
            sa.Column('review_outcome', sa.String(20)),
            sa.Column('review_score', sa.Float()),
            sa.Column('review_attestation', sa.Text()),
            sa.Column('last_transition_at', sa.DateTime(),
                      nullable=False),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('student_id', 'topic_id',
                                name='uq_lasak_topic_journey_state'),
            sa.CheckConstraint(
                "state IN ('locked','available','learning','learn_done',"
                "'practice_done','simulating','submitted',"
                "'pending_review','failed','completed')",
                name='ck_lasak_topic_journey_state'))
        for col in ('student_id', 'topic_id', 'journey_assignment_id',
                    'state'):
            op.create_index(f'ix_lasak_topic_journey_states_{col}',
                            'lasak_topic_journey_states', [col])
    if 'lasak_tutorial_progress' not in tables:
        op.create_table(
            'lasak_tutorial_progress',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('tutorial_key', sa.String(80), nullable=False),
            sa.Column('tutorial_version', sa.Integer(), nullable=False,
                      server_default='1'),
            sa.Column('status', sa.String(20), nullable=False,
                      server_default='not_started'),
            sa.Column('current_step', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('attempts', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('completed_at', sa.DateTime()),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('student_id', 'topic_id',
                                'tutorial_key', 'tutorial_version',
                                name='uq_lasak_tutorial_progress'),
            sa.CheckConstraint(
                "status IN ('not_started','in_progress','skipped',"
                "'completed')", name='ck_lasak_tutorial_status'))
        for col in ('student_id', 'topic_id'):
            op.create_index(f'ix_lasak_tutorial_progress_{col}',
                            'lasak_tutorial_progress', [col])
    if 'lasak_reward_transactions' not in tables:
        op.create_table(
            'lasak_reward_transactions',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('amount', sa.Integer(), nullable=False),
            sa.Column('reason_code', sa.String(60), nullable=False),
            sa.Column('source_type', sa.String(40)),
            sa.Column('source_id', sa.Integer()),
            sa.Column('idempotency_key', sa.String(160), nullable=False),
            sa.Column('note', sa.String(300)),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('idempotency_key',
                                name='uq_lasak_reward_idempotency'),
            sa.CheckConstraint('amount > 0',
                               name='ck_lasak_reward_amount_positive'))
        for col in ('student_id', 'idempotency_key', 'created_at'):
            op.create_index(f'ix_lasak_reward_transactions_{col}',
                            'lasak_reward_transactions', [col])


def downgrade():
    # Drops only Phase 2 tables; existing records untouched.
    for table in ('lasak_reward_transactions', 'lasak_tutorial_progress',
                  'lasak_topic_journey_states',
                  'lasak_journey_assignments'):
        if table in _tables():
            op.drop_table(table)
