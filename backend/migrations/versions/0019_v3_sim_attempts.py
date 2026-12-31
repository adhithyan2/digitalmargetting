"""v3 Phase 7: full-screen simulation attempts. Additive only.

Revision ID: 0019_v3_sim_attempts
Revises: 0018_v3_practice_drafts
"""
from alembic import op
import sqlalchemy as sa

revision = '0019_v3_sim_attempts'
down_revision = '0018_v3_practice_drafts'
branch_labels = None
depends_on = None


def upgrade():
    if 'lasak_sim_attempts' not in sa.inspect(
            op.get_bind()).get_table_names():
        op.create_table(
            'lasak_sim_attempts',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('workspace_type', sa.String(80), nullable=False),
            sa.Column('status', sa.String(20), nullable=False,
                      server_default='draft'),
            sa.Column('payload', sa.JSON(), nullable=False),
            sa.Column('revision', sa.Integer(), nullable=False,
                      server_default='1'),
            sa.Column('submitted_at', sa.DateTime()),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.CheckConstraint("status IN ('draft','submitted')",
                               name='ck_lasak_sim_attempt_status'),
            sa.CheckConstraint('revision >= 1',
                               name='ck_lasak_sim_attempt_revision'))
        op.create_index('ix_lasak_sim_attempts_student_id',
                        'lasak_sim_attempts', ['student_id'])
        op.create_index('ix_lasak_sim_attempts_topic_id',
                        'lasak_sim_attempts', ['topic_id'])


def downgrade():
    op.drop_table('lasak_sim_attempts')
