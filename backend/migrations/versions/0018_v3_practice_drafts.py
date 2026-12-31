"""v3 Phase 6: practice workspace drafts (autosave). Additive only.

Revision ID: 0018_v3_practice_drafts
Revises: 0017_v3_learn_progress
"""
from alembic import op
import sqlalchemy as sa

revision = '0018_v3_practice_drafts'
down_revision = '0017_v3_learn_progress'
branch_labels = None
depends_on = None


def upgrade():
    if 'lasak_practice_drafts' not in sa.inspect(
            op.get_bind()).get_table_names():
        op.create_table(
            'lasak_practice_drafts',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('workspace_key', sa.String(80), nullable=False),
            sa.Column('payload', sa.JSON(), nullable=False),
            sa.Column('status', sa.String(20), nullable=False,
                      server_default='draft'),
            sa.Column('attempts', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('feedback', sa.JSON(), nullable=False),
            sa.Column('submitted_at', sa.DateTime()),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('student_id', 'topic_id',
                                'workspace_key',
                                name='uq_lasak_practice_draft'),
            sa.CheckConstraint("status IN ('draft','submitted')",
                               name='ck_lasak_practice_draft_status'))
        op.create_index('ix_lasak_practice_drafts_student_id',
                        'lasak_practice_drafts', ['student_id'])
        op.create_index('ix_lasak_practice_drafts_topic_id',
                        'lasak_practice_drafts', ['topic_id'])


def downgrade():
    if 'lasak_practice_drafts' in sa.inspect(
            op.get_bind()).get_table_names():
        op.drop_table('lasak_practice_drafts')
