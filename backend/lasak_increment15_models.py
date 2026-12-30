"""Increment 15 (Master Prompt v2): batches, AI staff recommendations,
course materials, lab drafts. Draft/approval states keep staff in
control: AI recommendations and extracted material never auto-publish
or auto-assign."""
from datetime import datetime

from models import db

DIFFICULTIES = ('beginner', 'intermediate', 'advanced', 'professional')
DIFFICULTY_PASS = {'beginner': 60, 'intermediate': 70,
                   'advanced': 80, 'professional': 90}
DIFFICULTY_XP = {'beginner': 0.8, 'intermediate': 1.0,
                 'advanced': 1.25, 'professional': 1.5}
ASSIGNMENT_TYPES = ('staff', 'ai', 'remedial', 'topic', 'project')


def _now():
    return datetime.utcnow()


class LasakBatch(db.Model):
    __tablename__ = 'lasak_batches'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('admin.id'))
    status = db.Column(db.String(20), default='active', nullable=False)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)


class LasakBatchStudent(db.Model):
    __tablename__ = 'lasak_batch_students'
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('lasak_batches.id'),
                         nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    __table_args__ = (db.UniqueConstraint(
        'batch_id', 'student_id', name='uq_lasak_batch_student'),)


class LasakBatchTopic(db.Model):
    __tablename__ = 'lasak_batch_topics'
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('lasak_batches.id'),
                         nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    __table_args__ = (db.UniqueConstraint(
        'batch_id', 'topic_id', name='uq_lasak_batch_topic'),)


class LasakAiRecommendation(db.Model):
    """Deterministic remedial-assignment draft. Status flow:
    draft -> approved -> assigned, or draft -> rejected. Staff must
    approve; nothing is assigned automatically."""
    __tablename__ = 'lasak_ai_recommendations'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         index=True)
    module_id = db.Column(db.Integer, db.ForeignKey('lasak_modules.id'),
                          index=True)
    title = db.Column(db.String(200), nullable=False)
    instructions = db.Column(db.Text)
    difficulty = db.Column(db.String(20), default='beginner',
                           nullable=False)
    reason = db.Column(db.Text)
    source = db.Column(db.String(40), default='deterministic',
                       nullable=False)
    status = db.Column(db.String(20), default='draft', nullable=False,
                       index=True)
    assignment_id = db.Column(
        db.Integer, db.ForeignKey('lasak_assignments.id'))
    reviewed_by = db.Column(db.Integer, db.ForeignKey('admin.id'))
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)


class LasakCourseMaterial(db.Model):
    __tablename__ = 'lasak_course_materials'
    id = db.Column(db.Integer, primary_key=True)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('admin.id'),
                            nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    storage_key = db.Column(db.String(500), nullable=False)
    content_type = db.Column(db.String(120))
    file_size = db.Column(db.Integer, default=0, nullable=False)
    extracted_text = db.Column(db.Text)
    draft_topics = db.Column(db.JSON, default=list)
    suggested = db.Column(db.JSON, default=dict)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         index=True)
    status = db.Column(db.String(20), default='draft', nullable=False,
                       index=True)  # draft|approved|published|rejected
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)


class LasakLabDraft(db.Model):
    """Save-progress draft so a student can resume a lab."""
    __tablename__ = 'lasak_lab_drafts'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    lab_id = db.Column(db.Integer, db.ForeignKey('lasak_topic_labs.id'),
                       nullable=False, index=True)
    answers = db.Column(db.JSON, default=dict)
    difficulty = db.Column(db.String(20), default='intermediate',
                           nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)
    __table_args__ = (db.UniqueConstraint(
        'student_id', 'lab_id', name='uq_lasak_lab_draft'),)
