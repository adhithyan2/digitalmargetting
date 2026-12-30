"""Increment 15 v2: batches, AI recommendations, materials, lab
drafts, assignment/topic/lab difficulty fields.

Revision ID: 0012_increment15_v2
Revises: 0011_topic_labs
"""
from alembic import op
import sqlalchemy as sa

revision = '0012_increment15_v2'
down_revision = '0011_topic_labs'
branch_labels = None
depends_on = None


def _tables():
    return sa.inspect(op.get_bind()).get_table_names()


def _cols(table):
    return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}


def upgrade():
    tables = _tables()
    if 'lasak_batches' not in tables:
        op.create_table(
            'lasak_batches',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('name', sa.String(160), nullable=False),
            sa.Column('description', sa.Text()),
            sa.Column('created_by', sa.Integer(),
                      sa.ForeignKey('admin.id')),
            sa.Column('status', sa.String(20), nullable=False,
                      server_default='active'),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False))
    if 'lasak_batch_students' not in tables:
        op.create_table(
            'lasak_batch_students',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('batch_id', sa.Integer(),
                      sa.ForeignKey('lasak_batches.id'), nullable=False),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('batch_id', 'student_id',
                                name='uq_lasak_batch_student'))
    if 'lasak_batch_topics' not in tables:
        op.create_table(
            'lasak_batch_topics',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('batch_id', sa.Integer(),
                      sa.ForeignKey('lasak_batches.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'), nullable=False),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('batch_id', 'topic_id',
                                name='uq_lasak_batch_topic'))
    if 'lasak_ai_recommendations' not in tables:
        op.create_table(
            'lasak_ai_recommendations',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id')),
            sa.Column('module_id', sa.Integer(),
                      sa.ForeignKey('lasak_modules.id')),
            sa.Column('title', sa.String(200), nullable=False),
            sa.Column('instructions', sa.Text()),
            sa.Column('difficulty', sa.String(20), nullable=False,
                      server_default='beginner'),
            sa.Column('reason', sa.Text()),
            sa.Column('source', sa.String(40), nullable=False,
                      server_default='deterministic'),
            sa.Column('status', sa.String(20), nullable=False,
                      server_default='draft'),
            sa.Column('assignment_id', sa.Integer(),
                      sa.ForeignKey('lasak_assignments.id')),
            sa.Column('reviewed_by', sa.Integer(),
                      sa.ForeignKey('admin.id')),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False))
    if 'lasak_course_materials' not in tables:
        op.create_table(
            'lasak_course_materials',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('uploaded_by', sa.Integer(),
                      sa.ForeignKey('admin.id'), nullable=False),
            sa.Column('filename', sa.String(255), nullable=False),
            sa.Column('storage_key', sa.String(500), nullable=False),
            sa.Column('content_type', sa.String(120)),
            sa.Column('file_size', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('extracted_text', sa.Text()),
            sa.Column('draft_topics', sa.JSON()),
            sa.Column('suggested', sa.JSON()),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id')),
            sa.Column('status', sa.String(20), nullable=False,
                      server_default='draft'),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False))
    if 'lasak_lab_drafts' not in tables:
        op.create_table(
            'lasak_lab_drafts',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('lab_id', sa.Integer(),
                      sa.ForeignKey('lasak_topic_labs.id'),
                      nullable=False),
            sa.Column('answers', sa.JSON()),
            sa.Column('difficulty', sa.String(20), nullable=False,
                      server_default='intermediate'),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('student_id', 'lab_id',
                                name='uq_lasak_lab_draft'))
    cols = _cols('lasak_topics')
    if 'passing_score' not in cols:
        op.add_column('lasak_topics', sa.Column(
            'passing_score', sa.Integer(), nullable=False,
            server_default='70'))
    if 'simulation_enabled' not in cols:
        op.add_column('lasak_topics', sa.Column(
            'simulation_enabled', sa.Boolean(), nullable=False,
            server_default=sa.true()))
    if 'unlock_override' not in cols:
        op.add_column('lasak_topics', sa.Column(
            'unlock_override', sa.Boolean(), nullable=False,
            server_default=sa.false()))
    cols = _cols('lasak_assignments')
    if 'difficulty' not in cols:
        op.add_column('lasak_assignments', sa.Column(
            'difficulty', sa.String(20), nullable=False,
            server_default='intermediate'))
    if 'deliverables' not in cols:
        op.add_column('lasak_assignments',
                      sa.Column('deliverables', sa.JSON()))
    if 'assignment_type' not in cols:
        op.add_column('lasak_assignments', sa.Column(
            'assignment_type', sa.String(20), nullable=False,
            server_default='topic'))
    cols = _cols('lasak_lab_attempts')
    if 'difficulty' not in cols:
        op.add_column('lasak_lab_attempts', sa.Column(
            'difficulty', sa.String(20), nullable=False,
            server_default='intermediate'))


def downgrade():
    for table in ('lasak_lab_drafts', 'lasak_course_materials',
                  'lasak_ai_recommendations', 'lasak_batch_topics',
                  'lasak_batch_students', 'lasak_batches'):
        if table in _tables():
            op.drop_table(table)
