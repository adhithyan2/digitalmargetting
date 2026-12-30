"""Increment 22: full optimisation-challenge loop (Module 06).

Diagnose a submitted Google Ads attempt (server-side, from stored
metrics/config — never client-supplied numbers), accept fix decisions
with written reasons, apply the fixes, re-simulate, persist the
before/after comparison + reasoning rubric, and award improvement-
delta XP only (ledger ceiling key; retries cannot farm XP).

Concept ported from the team simulator (SANJEEVNATHCP/project-1).
Student-only, deterministic, simulated.
"""
import json

from flask import Blueprint, jsonify, request
from sqlalchemy import func

import google_ads_sim
from authz import current_identity, current_role, current_user_id
from lasak_activity_models import LasakSimulationAttempt
from lasak_increment22_models import LasakOptimisationAttempt
from lasak_optimisation import (
    MAX_XP, apply_fixes, compare_metrics, diagnose_attempt,
    score_reasoning, validate_decisions,
)
from lasak_service import award_xp, _sync_student_counters
from models import Student, db

lasak_increment22_bp = Blueprint('lasak_increment22', __name__)

XP_REASON = 'optimisation_challenge_reasoning'
XP_SOURCE_TYPE = 'optimisation_challenge'


def _student_or_error():
    if current_identity() is None:
        return None, (jsonify({'error': 'Authentication required'}), 401)
    if current_role() != 'student':
        return None, (jsonify({'error': 'Student account required'}), 403)
    student = Student.query.get(current_user_id())
    if not student or (student.role or 'student') != 'student':
        return None, (jsonify({'error': 'Student not found'}), 404)
    return student, None


def _base_attempt(student, attempt_id):
    return LasakSimulationAttempt.query.filter_by(
        id=attempt_id, student_id=student.id,
        simulation='google_ads').first()


def _attempt_dict(row):
    return {
        'id': row.id,
        'baseAttemptId': row.base_attempt_id,
        'decisions': row.decisions or [],
        'appliedFixes': row.applied_fixes or [],
        'beforeMetrics': row.before_metrics,
        'afterMetrics': row.after_metrics,
        'beforeScore': row.before_score,
        'afterScore': row.after_score,
        'comparison': row.comparison,
        'rubric': row.rubric,
        'score': row.score,
        'xpAwarded': row.xp_awarded,
        'simulated': True,
        'createdAt': row.created_at.isoformat() if row.created_at else None,
    }


def _jsonable(value):
    return json.loads(json.dumps(value, default=str))


@lasak_increment22_bp.route(
    '/simulations/google-ads/attempts/<int:attempt_id>/'
    'optimisation-challenge', methods=['GET'])
def optimisation_challenge_state(attempt_id):
    """Diagnosis + history for one submitted attempt."""
    student, err = _student_or_error()
    if err:
        return err
    base = _base_attempt(student, attempt_id)
    if not base:
        return jsonify({'error': 'Simulation attempt not found'}), 404
    if base.status != 'submitted':
        return jsonify({'error': 'Submit the simulation first, then '
                                 'take the optimisation challenge'}), 409
    metrics = (base.result or {}).get('metrics') or {}
    diagnosis = diagnose_attempt(metrics, base.config or {})
    history = (LasakOptimisationAttempt.query
               .filter_by(student_id=student.id, base_attempt_id=base.id)
               .order_by(LasakOptimisationAttempt.created_at.desc())
               .all())
    best = max((h.score or 0 for h in history), default=None)
    return jsonify({
        'simulated': True,
        'baseAttemptId': base.id,
        'beforeMetrics': metrics,
        'beforeScore': base.score,
        'diagnosis': diagnosis,
        'history': [_attempt_dict(h) for h in history],
        'bestScore': best,
        'maxXp': MAX_XP,
    })


@lasak_increment22_bp.route(
    '/simulations/google-ads/attempts/<int:attempt_id>/'
    'optimisation-challenge', methods=['POST'])
def optimisation_challenge_submit(attempt_id):
    student, err = _student_or_error()
    if err:
        return err
    base = _base_attempt(student, attempt_id)
    if not base:
        return jsonify({'error': 'Simulation attempt not found'}), 404
    if base.status != 'submitted':
        return jsonify({'error': 'Submit the simulation first, then '
                                 'take the optimisation challenge'}), 409
    data = request.get_json(silent=True) or {}
    before_metrics = (base.result or {}).get('metrics') or {}
    diagnosis = diagnose_attempt(before_metrics, base.config or {})
    try:
        decisions = validate_decisions(data.get('decisions'),
                                       diagnosis['problems'])
        new_config, applied = apply_fixes(base.config or {}, decisions)
        result = google_ads_sim.simulate_campaign(new_config)
        rubric_campaign = google_ads_sim.score_campaign(
            new_config, result)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400

    after_metrics = result.get('metrics') or {}
    after_score = rubric_campaign.get('total',
                                      rubric_campaign.get('score'))
    comparison = compare_metrics(before_metrics, after_metrics,
                                 base.score, after_score)
    reasoning = score_reasoning(diagnosis['problems'], decisions,
                                base.config or {}, new_config)

    # Improvement-delta XP: cumulative ceiling across all of the
    # student's optimisation challenges, keyed in the ledger so a
    # retry (or concurrent duplicate) can never double-award.
    target_xp = int(round(MAX_XP * min(100.0, max(0.0,
                                                   reasoning['score']))
                          / 100.0))
    prev_xp = (db.session.query(
        func.coalesce(func.sum(LasakOptimisationAttempt.xp_awarded), 0))
        .filter(LasakOptimisationAttempt.student_id == student.id)
        .scalar()) or 0
    delta_xp = max(0, target_xp - int(prev_xp))
    awarded = 0
    if delta_xp > 0:
        awarded, _ = award_xp(
            student, delta_xp, XP_REASON, XP_SOURCE_TYPE, base.id,
            f'xp:student:{student.id}:optimisation:ceiling:{target_xp}')

    row = LasakOptimisationAttempt(
        student_id=student.id,
        base_attempt_id=base.id,
        decisions=_jsonable(decisions),
        applied_fixes=applied,
        before_metrics=_jsonable(before_metrics),
        after_metrics=_jsonable(after_metrics),
        before_score=base.score,
        after_score=after_score,
        comparison=_jsonable(comparison),
        rubric=_jsonable(reasoning),
        score=reasoning['score'],
        xp_awarded=awarded,
        engine_version=google_ads_sim.ENGINE_VERSION,
    )
    db.session.add(row)
    db.session.flush()
    _sync_student_counters(student)
    db.session.commit()

    history = (LasakOptimisationAttempt.query
               .filter_by(student_id=student.id, base_attempt_id=base.id)
               .order_by(LasakOptimisationAttempt.created_at.desc())
               .all())
    return jsonify({
        'simulated': True,
        'attempt': _attempt_dict(row),
        'diagnosis': diagnosis,
        'xpAwarded': awarded,
        'xpEarnedTotal': int(prev_xp) + awarded,
        'maxXp': MAX_XP,
        'history': [_attempt_dict(h) for h in history],
    }), 201


@lasak_increment22_bp.route(
    '/simulations/google-ads/optimisation-challenges', methods=['GET'])
def optimisation_challenge_history():
    student, err = _student_or_error()
    if err:
        return err
    rows = (LasakOptimisationAttempt.query
            .filter_by(student_id=student.id)
            .order_by(LasakOptimisationAttempt.created_at.desc())
            .limit(50).all())
    return jsonify({'simulated': True,
                    'attempts': [_attempt_dict(r) for r in rows],
                    'bestScore': max((r.score or 0 for r in rows),
                                     default=None),
                    'maxXp': MAX_XP})
