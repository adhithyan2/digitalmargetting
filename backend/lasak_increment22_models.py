"""Increment 22: optimisation-challenge attempts (Module 06 loop).

One row per challenge submission: the student's decisions + written
reasons, before/after metrics and campaign scores, the comparison and
reasoning rubric, and XP awarded (improvement-delta only, via ledger).
"""
from datetime import datetime

from models import db


class LasakOptimisationAttempt(db.Model):
    __tablename__ = 'lasak_optimisation_attempts'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    base_attempt_id = db.Column(
        db.Integer, db.ForeignKey('lasak_simulation_attempts.id'),
        nullable=False, index=True)
    decisions = db.Column(db.JSON, default=list)
    applied_fixes = db.Column(db.JSON, default=list)
    before_metrics = db.Column(db.JSON)
    after_metrics = db.Column(db.JSON)
    before_score = db.Column(db.Float)
    after_score = db.Column(db.Float)
    comparison = db.Column(db.JSON)
    rubric = db.Column(db.JSON)
    score = db.Column(db.Float)  # reasoning rubric score /100
    xp_awarded = db.Column(db.Integer, default=0, nullable=False)
    engine_version = db.Column(db.String(40))
    created_at = db.Column(db.DateTime, default=datetime.utcnow,
                           nullable=False)
