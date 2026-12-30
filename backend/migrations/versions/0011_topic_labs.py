"""Add topic simulator labs and practice brand tables.

Revision ID: 0011_topic_labs
Revises: 0010_unique_constraints
Create Date: 2026-12-30
"""
from alembic import op
import sqlalchemy as sa

revision = '0011_topic_labs'
down_revision = '0010_unique_constraints'
branch_labels = None
depends_on = None


def _table_exists(name):
    return name in sa.inspect(op.get_bind()).get_table_names()


def upgrade():
    if not _table_exists('lasak_practice_brands'):
        op.create_table(
            'lasak_practice_brands',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('name', sa.String(length=120), nullable=False),
            sa.Column('business_type', sa.String(length=80), nullable=False),
            sa.Column('city', sa.String(length=80), nullable=False),
            sa.Column('audience', sa.String(length=240), nullable=False),
            sa.Column('offer', sa.String(length=200), nullable=True),
            sa.Column('price_range', sa.String(length=80), nullable=True),
            sa.Column('description', sa.Text(), nullable=True),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
        )
        op.create_index('ix_lasak_practice_brands_student_id',
                        'lasak_practice_brands', ['student_id'], unique=True)

    if not _table_exists('lasak_topic_labs'):
        op.create_table(
            'lasak_topic_labs',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('slug', sa.String(length=120), nullable=False),
            sa.Column('module_id', sa.Integer(),
                      sa.ForeignKey('lasak_modules.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('order_index', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('title', sa.String(length=200), nullable=False),
            sa.Column('lab_type', sa.String(length=30), nullable=False),
            sa.Column('estimated_minutes', sa.Integer(), nullable=False,
                      server_default='8'),
            sa.Column('scenario_brief', sa.Text(), nullable=False),
            sa.Column('business_context', sa.JSON(), nullable=True),
            sa.Column('guide_subtopics', sa.JSON(), nullable=True),
            sa.Column('student_task_ref', sa.String(length=200), nullable=True),
            sa.Column('tasks', sa.JSON(), nullable=True),
            sa.Column('inputs_schema', sa.JSON(), nullable=True),
            sa.Column('scoring_key', sa.JSON(), nullable=True),
            sa.Column('preview_mode', sa.String(length=40), nullable=True,
                      server_default='metrics'),
            sa.Column('passing_score', sa.Integer(), nullable=False,
                      server_default='70'),
            sa.Column('xp_reward', sa.Integer(), nullable=False,
                      server_default='50'),
            sa.Column('engine_key', sa.String(length=80), nullable=False,
                      server_default='rubric_v1'),
            sa.Column('status', sa.String(length=20), nullable=False,
                      server_default='published'),
            sa.Column('content_status', sa.String(length=30), nullable=False,
                      server_default='draft'),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
        )
        op.create_index('ix_lasak_topic_labs_slug', 'lasak_topic_labs',
                        ['slug'], unique=True)
        op.create_index('ix_lasak_topic_labs_module_id', 'lasak_topic_labs',
                        ['module_id'])
        op.create_index('ix_lasak_topic_labs_topic_id', 'lasak_topic_labs',
                        ['topic_id'])
        op.create_index('ix_lasak_topic_labs_lab_type', 'lasak_topic_labs',
                        ['lab_type'])

    if not _table_exists('lasak_lab_attempts'):
        op.create_table(
            'lasak_lab_attempts',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('lab_id', sa.Integer(),
                      sa.ForeignKey('lasak_topic_labs.id'), nullable=False),
            sa.Column('submission', sa.JSON(), nullable=True),
            sa.Column('score', sa.Float(), nullable=False, server_default='0'),
            sa.Column('passed', sa.Boolean(), nullable=False,
                      server_default=sa.false()),
            sa.Column('rubric', sa.JSON(), nullable=True),
            sa.Column('simulated_metrics', sa.JSON(), nullable=True),
            sa.Column('feedback', sa.JSON(), nullable=True),
            sa.Column('xp_awarded', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('engine_version', sa.String(length=40), nullable=False,
                      server_default='topic-lab-v1'),
            sa.Column('submitted_at', sa.DateTime(), nullable=False),
        )
        op.create_index('ix_lasak_lab_attempts_student_id',
                        'lasak_lab_attempts', ['student_id'])
        op.create_index('ix_lasak_lab_attempts_lab_id',
                        'lasak_lab_attempts', ['lab_id'])
        op.create_index('ix_lasak_lab_attempts_submitted_at',
                        'lasak_lab_attempts', ['submitted_at'])


def downgrade():
    if _table_exists('lasak_lab_attempts'):
        op.drop_table('lasak_lab_attempts')
    if _table_exists('lasak_topic_labs'):
        op.drop_table('lasak_topic_labs')
    if _table_exists('lasak_practice_brands'):
        op.drop_table('lasak_practice_brands')
