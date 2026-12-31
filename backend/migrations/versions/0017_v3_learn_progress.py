"""v3 Phase 5: learn progress (resume position). Additive only.

Revision ID: 0017_v3_learn_progress
Revises: 0016_v3_journey
"""
from alembic import op
import sqlalchemy as sa

revision = '0017_v3_learn_progress'
down_revision = '0016_v3_journey'
branch_labels = None
depends_on = None


def upgrade():
    if 'lasak_learn_progress' not in sa.inspect(
            op.get_bind()).get_table_names():
        op.create_table(
            'lasak_learn_progress',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('position', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('furthest_position', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('total_blocks', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('completed_at', sa.DateTime()),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('student_id', 'topic_id',
                                name='uq_lasak_learn_progress'),
            sa.CheckConstraint(
                'position >= 0 AND furthest_position >= 0',
                name='ck_lasak_learn_position'))
        op.create_index('ix_lasak_learn_progress_student_id',
                        'lasak_learn_progress', ['student_id'])
        op.create_index('ix_lasak_learn_progress_topic_id',
                        'lasak_learn_progress', ['topic_id'])


def downgrade():
    if 'lasak_learn_progress' in sa.inspect(
            op.get_bind()).get_table_names():
        op.drop_table('lasak_learn_progress')
