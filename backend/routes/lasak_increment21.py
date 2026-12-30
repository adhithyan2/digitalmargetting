"""Increment 21: team-simulator concept ports (budget scenarios,
optimisation diagnosis, search-terms) for Module 06. Student-only,
deterministic, simulated. Credit: SANJEEVNATHCP/project-1."""
from flask import Blueprint, jsonify, request

from authz import current_identity, current_role
from lasak_team_ports import (calculate_budget_scenarios, diagnose_campaign,
                              simulate_search_terms)

lasak_increment21_bp = Blueprint('lasak_increment21', __name__)


def _student_error():
    if current_identity() is None:
        return jsonify({'error': 'Authentication required'}), 401
    if current_role() != 'student':
        return jsonify({'error': 'Student account required'}), 403
    return None


def _run(fn):
    err = _student_error()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    try:
        return jsonify(fn(data))
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


@lasak_increment21_bp.route(
    '/simulations/google-ads/budget-calculator', methods=['POST'])
def budget_calculator():
    return _run(calculate_budget_scenarios)


@lasak_increment21_bp.route(
    '/simulations/google-ads/optimisation-diagnosis', methods=['POST'])
def optimisation_diagnosis():
    return _run(lambda d: diagnose_campaign(d.get('metrics'),
                                            d.get('summary')))


@lasak_increment21_bp.route(
    '/simulations/google-ads/search-terms', methods=['POST'])
def search_terms():
    return _run(lambda d: simulate_search_terms(
        d.get('keywords'), d.get('negativeKeywords'),
        d.get('brandTerm') or 'cotton t shirts'))
