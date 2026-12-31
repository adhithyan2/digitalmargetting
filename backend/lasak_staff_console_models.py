"""v3 Phase 9: staff console additive models.

Topic publish configuration lives beside (not inside) LasakTopic so
existing curriculum/progress rows are untouched. Publish state here is
the v3 Draft -> Review -> Published -> Archived workflow; the legacy
topic.status student-visibility flag is only flipped on publish/archive.
"""
from datetime import datetime

from models import db

PUBLISH_STATES = ('draft', 'review', 'published', 'archived')


class LasakTopicConfig(db.Model):
    __tablename__ = 'lasak_topic_configs'
    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, unique=True, index=True)
    publish_state = db.Column(db.String(20), default='draft',
                              nullable=False)
    learn = db.Column(db.JSON, default=dict, nullable=False)
    practice = db.Column(db.JSON, default=dict, nullable=False)
    simulate = db.Column(db.JSON, default=dict, nullable=False)
    rubric = db.Column(db.JSON, default=dict, nullable=False)
    completion = db.Column(db.JSON, default=dict, nullable=False)
    critical_failures = db.Column(db.JSON, default=list, nullable=False)
    sim_type = db.Column(db.String(60))
    tutorial_targets = db.Column(db.JSON, default=list, nullable=False)
    updated_by = db.Column(db.Integer, db.ForeignKey('admin.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow,
                           nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)
    __table_args__ = (db.CheckConstraint(
        "publish_state IN ('draft','review','published','archived')",
        name='ck_lasak_topic_config_state'),)


class LasakStaffBatchScope(db.Model):
    """Which batches a staff/admin account is scoped to (admin-managed)."""
    __tablename__ = 'lasak_staff_batch_scopes'
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('admin.id'),
                         nullable=False, index=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('lasak_batches.id'),
                         nullable=False, index=True)
    created_by = db.Column(db.Integer, db.ForeignKey('admin.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow,
                           nullable=False)
    __table_args__ = (db.UniqueConstraint(
        'staff_id', 'batch_id', name='uq_lasak_staff_batch_scope'),)
