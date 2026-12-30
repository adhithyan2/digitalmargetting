"""Increment 22: optimisation-challenge attempts.

Revision ID: 0015_optimisation_challenge
Revises: 0014_tool_states
"""
from alembic import op
import sqlalchemy as sa

revision = '0015_optimisation_challenge'
down_revision = '0014_tool_states'
branch_labels = None
depends_on = None


def upgrade():
    if 'lasak_optimisation_attempts' not in sa.inspect(
            op.get_bind()).get_table_names():
        op.create_table(
            'lasak_optimisation_attempts',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(),
                      sa.ForeignKey('students.id'), nullable=False),
            sa.Column('base_attempt_id', sa.Integer(),
                      sa.ForeignKey('lasak_simulation_attempts.id'),
                      nullable=False),
            sa.Column('decisions', sa.JSON()),
            sa.Column('applied_fixes', sa.JSON()),
            sa.Column('before_metrics', sa.JSON()),
            sa.Column('after_metrics', sa.JSON()),
            sa.Column('before_score', sa.Float()),
            sa.Column('after_score', sa.Float()),
            sa.Column('comparison', sa.JSON()),
            sa.Column('rubric', sa.JSON()),
            sa.Column('score', sa.Float()),
            sa.Column('xp_awarded', sa.Integer(), nullable=False,
                      server_default='0'),
            sa.Column('engine_version', sa.String(40)),
            sa.Column('created_at', sa.DateTime(), nullable=False))
        op.create_index('ix_lasak_optimisation_attempts_student_id',
                        'lasak_optimisation_attempts', ['student_id'])
        op.create_index('ix_lasak_optimisation_attempts_base_attempt_id',
                        'lasak_optimisation_attempts',
                        ['base_attempt_id'])


def downgrade():
    op.drop_table('lasak_optimisation_attempts')
