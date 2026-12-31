"""v3 Phase 9: staff console topic config + staff-batch scope. Additive.

Revision ID: 0021_v3_staff_console
Revises: 0020_v3_sim_evaluations
"""
from alembic import op
import sqlalchemy as sa

revision = '0021_v3_staff_console'
down_revision = '0020_v3_sim_evaluations'
branch_labels = None
depends_on = None


def upgrade():
    tables = sa.inspect(op.get_bind()).get_table_names()
    if 'lasak_topic_configs' not in tables:
        op.create_table(
            'lasak_topic_configs',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('topic_id', sa.Integer(),
                      sa.ForeignKey('lasak_topics.id'),
                      nullable=False, unique=True),
            sa.Column('publish_state', sa.String(20), nullable=False,
                      server_default='draft'),
            sa.Column('learn', sa.JSON(), nullable=False),
            sa.Column('practice', sa.JSON(), nullable=False),
            sa.Column('simulate', sa.JSON(), nullable=False),
            sa.Column('rubric', sa.JSON(), nullable=False),
            sa.Column('completion', sa.JSON(), nullable=False),
            sa.Column('critical_failures', sa.JSON(), nullable=False),
            sa.Column('sim_type', sa.String(60)),
            sa.Column('tutorial_targets', sa.JSON(), nullable=False),
            sa.Column('updated_by', sa.Integer(),
                      sa.ForeignKey('admin.id')),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
            sa.CheckConstraint(
                "publish_state IN "
                "('draft','review','published','archived')",
                name='ck_lasak_topic_config_state'))
        op.create_index('ix_lasak_topic_configs_topic_id',
                        'lasak_topic_configs', ['topic_id'])
    if 'lasak_staff_batch_scopes' not in tables:
        op.create_table(
            'lasak_staff_batch_scopes',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('staff_id', sa.Integer(),
                      sa.ForeignKey('admin.id'), nullable=False),
            sa.Column('batch_id', sa.Integer(),
                      sa.ForeignKey('lasak_batches.id'), nullable=False),
            sa.Column('created_by', sa.Integer(),
                      sa.ForeignKey('admin.id')),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.UniqueConstraint('staff_id', 'batch_id',
                                name='uq_lasak_staff_batch_scope'))
        for col in ('staff_id', 'batch_id'):
            op.create_index(f'ix_lasak_staff_batch_scopes_{col}',
                            'lasak_staff_batch_scopes', [col])


def downgrade():
    for table in ('lasak_staff_batch_scopes', 'lasak_topic_configs'):
        if table in sa.inspect(op.get_bind()).get_table_names():
            op.drop_table(table)
