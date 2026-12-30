"""Per-student simulated tool workspace state (Increment 18)."""
from datetime import datetime

from models import db


class LasakToolState(db.Model):
    __tablename__ = 'lasak_tool_states'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'),
                           nullable=False, index=True)
    tool_key = db.Column(db.String(60), nullable=False, index=True)
    state = db.Column(db.JSON, default=dict)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)
    __table_args__ = (db.UniqueConstraint(
        'student_id', 'tool_key', name='uq_lasak_tool_state'),)
