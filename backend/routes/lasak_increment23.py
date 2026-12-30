"""Increment 23: landing-page message-match cross-check (M02/M06),
Module 01 10-stage business-strategy lab scoring, and simulation
registry honesty API. Concepts ported from the team simulator
(SANJEEVNATHCP/project-1 M01/M02 + registry implementation_status);
original LASAK implementations. Deterministic, simulated, draft
content pending trainer verification."""
from flask import Blueprint, jsonify, request

from authz import current_identity, current_role
from lasak_team_ports import evaluate_m01_strategy, evaluate_message_match

lasak_increment23_bp = Blueprint('lasak_increment23', __name__)


def _auth_error(student_only=False):
    if current_identity() is None:
        return jsonify({'error': 'Authentication required'}), 401
    if student_only and current_role() != 'student':
        return jsonify({'error': 'Student account required'}), 403
    return None


def _run(fn):
    err = _auth_error(student_only=True)
    if err:
        return err
    data = request.get_json(silent=True) or {}
    try:
        return jsonify(fn(data))
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


@lasak_increment23_bp.route('/simulations/message-match', methods=['POST'])
def message_match():
    return _run(evaluate_message_match)


@lasak_increment23_bp.route('/simulations/m01-strategy', methods=['POST'])
def m01_strategy():
    return _run(evaluate_m01_strategy)


def build_simulation_registry():
    """Honest inventory: every module simulation, topic lab and tool
    with playable/draft status. Playable = implemented and usable now;
    content remains draft pending trainer verification, and the AI
    tutor is draft until a live AI key is configured."""
    from lasak_labs_service import _load_lab_definitions
    from lasak_tools_registry import TOOLS
    from p1_sims import SIMULATIONS

    entries = [{
        'key': 'google-ads', 'name': 'Google Ads Campaign Simulator',
        'kind': 'module-simulation', 'moduleNumber': 6,
        'href': '/simulate/google-ads', 'status': 'playable',
        'contentStatus': 'draft',
        'note': 'Includes budget scenarios, search terms, message '
                'match and optimisation challenge.',
    }]
    for slug, sim in SIMULATIONS.items():
        entries.append({
            'key': slug, 'name': sim.get('title') or slug,
            'kind': 'module-simulation',
            'moduleNumber': sim.get('module_number'),
            'href': f'/simulate/{slug}', 'status': 'playable',
            'contentStatus': 'draft',
            'note': 'Deterministic simulated metrics.',
        })
    entries.append({
        'key': 'm01-strategy-lab',
        'name': 'Module 01 Business Strategy Lab (10 stages)',
        'kind': 'module-simulation', 'moduleNumber': 1,
        'href': '/simulations#m01-strategy', 'status': 'playable',
        'contentStatus': 'draft',
        'note': 'Audience, offer, channels, budget and KPI stages.',
    })
    entries.append({
        'key': 'message-match-checker',
        'name': 'Landing Page Message-Match Checker',
        'kind': 'module-simulation', 'moduleNumber': 2,
        'href': '/simulate/google-ads', 'status': 'playable',
        'contentStatus': 'draft',
        'note': 'Ad keywords/headlines vs landing headline/offer/CTA.',
    })
    for lab in _load_lab_definitions():
        entries.append({
            'key': lab['slug'], 'name': lab['title'],
            'kind': 'topic-lab', 'moduleNumber': lab['module_number'],
            'href': f"/labs/{lab['slug']}", 'status': 'playable',
            'contentStatus': 'draft',
            'note': lab.get('topic_title') or '',
        })
    for tool in TOOLS:
        entries.append({
            'key': tool['key'], 'name': tool['name'], 'kind': 'tool',
            'moduleNumber': tool['modules'][0] if tool['modules'] else None,
            'href': tool['href'], 'status': 'playable',
            'contentStatus': 'draft', 'note': tool['blurb'],
        })
    entries.append({
        'key': 'ai-tutor-live', 'name': 'AI Tutor (live AI answers)',
        'kind': 'ai', 'moduleNumber': 10, 'href': '/tutor',
        'status': 'draft', 'contentStatus': 'draft',
        'note': 'Needs a live AI API key/budget; deterministic staff '
                'assistant works without one.',
    })
    entries.append({
        'key': 'lesson-videos', 'name': 'Lesson videos',
        'kind': 'content', 'moduleNumber': None, 'href': '/map',
        'status': 'draft', 'contentStatus': 'draft',
        'note': 'No real videos yet; trainer to record or curate.',
    })
    summary = {
        'total': len(entries),
        'playable': sum(1 for e in entries if e['status'] == 'playable'),
        'draft': sum(1 for e in entries if e['status'] == 'draft'),
        'moduleSimulations': sum(
            1 for e in entries if e['kind'] == 'module-simulation'),
        'topicLabs': sum(1 for e in entries if e['kind'] == 'topic-lab'),
        'tools': sum(1 for e in entries if e['kind'] == 'tool'),
    }
    return {'simulated': True, 'summary': summary, 'entries': entries,
            'note': 'Playable = usable now with simulated data. All '
                    'course/lab content is draft pending trainer '
                    'verification.'}


@lasak_increment23_bp.route('/simulation-registry', methods=['GET'])
def simulation_registry():
    err = _auth_error()
    if err:
        return err
    return jsonify(build_simulation_registry())
