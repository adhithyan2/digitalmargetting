"""Increment 16: lab attempt evaluation detail + time tracking.

Revision ID: 0013_increment16_workspace
Revises: 0012_increment15_v2
"""
from alembic import op
import sqlalchemy as sa

revision = '0013_increment16_workspace'
down_revision = '0012_increment15_v2'
branch_labels = None
depends_on = None


def upgrade():
    cols = {c['name'] for c in sa.inspect(op.get_bind()).get_columns(
        'lasak_lab_attempts')}
    if 'evaluation' not in cols:
        op.add_column('lasak_lab_attempts',
                      sa.Column('evaluation', sa.JSON(), nullable=True))
    if 'started_at' not in cols:
        op.add_column('lasak_lab_attempts',
                      sa.Column('started_at', sa.DateTime(), nullable=True))
    if 'duration_seconds' not in cols:
        op.add_column('lasak_lab_attempts',
                      sa.Column('duration_seconds', sa.Integer(),
                                nullable=True))


def downgrade():
    for col in ('duration_seconds', 'started_at', 'evaluation'):
        op.drop_column('lasak_lab_attempts', col)
