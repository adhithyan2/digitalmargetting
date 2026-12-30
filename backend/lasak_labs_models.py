"""LASAK Topic Simulator Labs models (chunk 1: practice brand + lab engine).

Tables are namespaced ``lasak_*`` and registered on ``models.db.metadata``
by importing this module in ``app.create_app`` and ``migrations/env.py``.
Migration ``0011_topic_labs`` manages the same schema for Alembic.

Security notes:
- ``LasakTopicLab.scoring_key`` is server-only and MUST NEVER be exposed
  by public serializers before submission.
- ``LasakPracticeBrand`` is strictly scoped per student (unique student_id).
- ``LasakLabAttempt`` scores are always computed server-side; client scores,
  XP values, and student ids are ignored.
"""
from datetime import datetime

from models import db

LAB_TYPES = (
    'builder',
    'allocator',
    'editor',
    'writer',
    'analyst',
    'planner',
    'checker',
)


def _now():
    return datetime.utcnow()


class LasakPracticeBrand(db.Model):
    """Student's ongoing practice brand carried across labs (Modules 01-18)."""
    __tablename__ = 'lasak_practice_brands'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    business_type = db.Column(db.String(80), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    audience = db.Column(db.String(240), nullable=False)
    offer = db.Column(db.String(200))
    price_range = db.Column(db.String(80))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)


class LasakTopicLab(db.Model):
    """Reusable hands-on topic simulator lab definition.

    ``inputs_schema`` describes interactive controls shown in the UI.
    ``scoring_key`` holds server-only rubric rules and expected answers.
    """
    __tablename__ = 'lasak_topic_labs'
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(120), unique=True, nullable=False, index=True)
    module_id = db.Column(db.Integer, db.ForeignKey('lasak_modules.id'),
                          nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('lasak_topics.id'),
                         nullable=False, index=True)
    order_index = db.Column(db.Integer, default=0, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    lab_type = db.Column(db.String(30), nullable=False, index=True)
    estimated_minutes = db.Column(db.Integer, default=8, nullable=False)
    scenario_brief = db.Column(db.Text, nullable=False)
    business_context = db.Column(db.JSON, default=dict)
    guide_subtopics = db.Column(db.JSON, default=list)
    student_task_ref = db.Column(db.String(200))
    tasks = db.Column(db.JSON, default=list)
    inputs_schema = db.Column(db.JSON, default=list)
    scoring_key = db.Column(db.JSON, default=dict)
    preview_mode = db.Column(db.String(40), default='metrics')
    passing_score = db.Column(db.Integer, default=70, nullable=False)
    xp_reward = db.Column(db.Integer, default=50, nullable=False)
    engine_key = db.Column(db.String(80), default='rubric_v1', nullable=False)
    status = db.Column(db.String(20), default='published', nullable=False)
    content_status = db.Column(db.String(30), default='draft', nullable=False)
    created_at = db.Column(db.DateTime, default=_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now,
                           nullable=False)


class LasakLabAttempt(db.Model):
    """Persisted student attempt at a topic simulator lab."""
    __tablename__ = 'lasak_lab_attempts'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    lab_id = db.Column(db.Integer, db.ForeignKey('lasak_topic_labs.id'),
                       nullable=False, index=True)
    submission = db.Column(db.JSON, default=dict)
    score = db.Column(db.Float, default=0.0, nullable=False)
    passed = db.Column(db.Boolean, default=False, nullable=False)
    rubric = db.Column(db.JSON, default=list)
    simulated_metrics = db.Column(db.JSON, default=dict)
    feedback = db.Column(db.JSON, default=list)
    xp_awarded = db.Column(db.Integer, default=0, nullable=False)
    evaluation = db.Column(db.JSON, default=dict)
    started_at = db.Column(db.DateTime)
    duration_seconds = db.Column(db.Integer)
    difficulty = db.Column(db.String(20), default='intermediate', nullable=False)
    engine_version = db.Column(db.String(40), default='topic-lab-v1',
                               nullable=False)
    submitted_at = db.Column(db.DateTime, default=_now, nullable=False,
                             index=True)
