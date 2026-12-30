"""Increment 18: per-student tool workspace state.

Revision ID: 0014_tool_states
Revises: 0013_increment16_workspace
"""
from alembic import op
import sqlalchemy as sa

revision = '0014_tool_states'
down_revision = '0013_increment16_workspace'
branch_labels = None
depends_on = None


def upgrade():
    if 'lasak_tool_states' not in sa.inspect(
            op.get_bind()).get_table_names():
        op.create_table(
            'lasak_tool_states',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('tool_key', sa.String(60), nullable=False),
            sa.Column('state', sa.JSON()),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('student_id', 'tool_key',
                                name='uq_lasak_tool_state'))
        op.create_index('ix_lasak_tool_states_student_id',
                        'lasak_tool_states', ['student_id'])


def downgrade():
    op.drop_table('lasak_tool_states')
