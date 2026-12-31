"""v3 Phase 8: simulation evaluations. Additive only.

Revision ID: 0020_v3_sim_evaluations
Revises: 0019_v3_sim_attempts
"""
from alembic import op
import sqlalchemy as sa

revision = '0020_v3_sim_evaluations'
down_revision = '0019_v3_sim_attempts'
branch_labels = None
depends_on = None


def upgrade():
    if 'lasak_sim_evaluations' not in sa.inspect(
            op.get_bind()).get_table_names():
        op.create_table(
            'lasak_sim_evaluations',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('attempt_id', sa.Integer(),
                      sa.ForeignKey('lasak_sim_attempts.id'),
                      nullable=False, unique=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('total', sa.Float(), nullable=False),
            sa.Column('passing_score', sa.Float(), nullable=False),
            sa.Column('outcome', sa.String(20), nullable=False),
            sa.Column('criteria', sa.JSON(), nullable=False),
            sa.Column('critical_failures', sa.JSON(), nullable=False),
            sa.Column('correct_actions', sa.JSON(), nullable=False),
            sa.Column('mistakes', sa.JSON(), nullable=False),
            sa.Column('improvements', sa.JSON(), nullable=False),
            sa.Column('confidence', sa.Float(), nullable=False),
            sa.Column('evaluation_mode', sa.String(60),
                      nullable=False),
            sa.Column('xp_awarded', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.CheckConstraint(
                "outcome IN ('completed','failed','pending_review')",
                name='ck_lasak_sim_eval_outcome'),
            sa.CheckConstraint('total >= 0 AND total <= 100',
                               name='ck_lasak_sim_eval_total'))
        for col in ('attempt_id', 'student_id', 'topic_id'):
            op.create_index(f'ix_lasak_sim_evaluations_{col}',
                            'lasak_sim_evaluations', [col])


def downgrade():
    op.drop_table('lasak_sim_evaluations')
