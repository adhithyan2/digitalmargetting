"""LASAK v3 Phase 9 staff/admin console APIs.

Staff publish a topic without code: configure Learn/Practice/Simulate,
rubric, completion, passing score and critical failures; the publish
gate refuses missing sections, unbuilt simulator types and tutorial
steps pointing at targets that do not exist in the workspace.
Admin: users/roles, staff-batch scope, reward earn-rule config (stored
only, auto-earn not wired), integration status, audit log.
"""
import os

from flask import Blueprint, jsonify, request
from sqlalchemy import func

from authz import (current_identity, current_role, current_user_id,
                   is_admin_role, is_staff_role)
from lasak_evaluation import DEFAULT_WEIGHTS
from lasak_increment15_models import LasakBatch
from lasak_increment4_models import LasakAuditLog, LasakSetting, audit
from lasak_journey_models import LasakTopicJourneyState
from lasak_keyword_practice import TUTORIAL_STEPS, is_keyword_topic
from lasak_labs_models import LasakTopicLab
from lasak_models import LasakModule, LasakTopic
from lasak_simulator import PLANNED_TYPES, REGISTRY, workspace_for_topic
from lasak_staff_console_models import (PUBLISH_STATES, LasakStaffBatchScope,
                                        LasakTopicConfig)
from lasak_topic_player import learn_blocks
from models import Admin, Student, db

lasak_staff_console_bp = Blueprint('lasak_staff_console', __name__)

KNOWN_TUTORIAL_TARGETS = {s['targetId'] for s in TUTORIAL_STEPS}
DEFAULT_REWARD_RULES = {'enabled': False, 'topicPassPoints': 0,
                        'starPoints': 0, 'streakPoints': 0}
_TRANSITIONS = {'draft': {'review', 'archived'},
                'review': {'draft', 'published', 'archived'},
                'published': {'archived', 'draft'},
                'archived': {'draft'}}


def _staff():
    if current_identity() is None:
        return jsonify({'error': 'Authentication required'}), 401
    if not is_staff_role(current_role()):
        return jsonify({'error': 'Staff account required'}), 403
    return None


def _admin():
    err = _staff()
    if err:
        return err
    if not is_admin_role(current_role()):
        return jsonify({'error': 'Admin account required'}), 403
    return None


def _actor_id():
    uid = current_user_id()
    return uid if Admin.query.get(uid) is not None else None


def _config(topic, create=False):
    row = LasakTopicConfig.query.filter_by(topic_id=topic.id).first()
    if row is None and create:
        row = LasakTopicConfig(
            topic_id=topic.id,
            publish_state='published' if topic.status == 'published'
            else 'draft')
        db.session.add(row)
        db.session.flush()
    return row


def _defaults(topic):
    """Sensible config derived from existing content (never invented
    scores): keyword topic gets its real sim/tutorial targets."""
    sim = workspace_for_topic(topic)
    return {
        'learn': {'source': 'guide-aligned lesson'},
        'practice': {'workspace': 'keyword-research'
                     if is_keyword_topic(topic) else 'topic-lab'},
        'simulate': {'workspace': sim['type'] if sim else None},
        'rubric': {'weights': dict(DEFAULT_WEIGHTS)},
        'completion': {'masteryScore': topic.passing_score,
                       'requireNoCriticalFailure': True},
        'criticalFailures': (['missing_primary',
                              'wrong_primary_intent']
                             if is_keyword_topic(topic) else
                             [f['id'] for f in
                              (sim.get('generic') or {}).get(
                                  'fields', []) if f['critical']]
                             if sim else []),
        'simType': sim['type'] if sim else None,
        'tutorialTargets': sorted(KNOWN_TUTORIAL_TARGETS)
        if is_keyword_topic(topic) else [],
    }


def gate(topic, cfg):
    """Publish gate: list of missing requirements (empty = ready)."""
    missing = []
    data = _defaults(topic)
    if cfg is not None:
        for key, col in (('learn', cfg.learn), ('practice', cfg.practice),
                         ('simulate', cfg.simulate),
                         ('rubric', cfg.rubric),
                         ('completion', cfg.completion)):
            if col:
                data[key] = col
        if cfg.critical_failures:
            data['criticalFailures'] = cfg.critical_failures
        if cfg.sim_type:
            data['simType'] = cfg.sim_type
        if cfg.tutorial_targets:
            data['tutorialTargets'] = cfg.tutorial_targets
    # Learn lessons removed from student flow (owner 2026-12-31);
    # learn config/content kept for tutor/staff but never blocks
    # publishing.
    labs = LasakTopicLab.query.filter_by(topic_id=topic.id).count()
    if not data['practice'] or (not labs
                                and not is_keyword_topic(topic)):
        missing.append('practice workspace')
    sim_type = data['simType']
    if not data['simulate'] or not sim_type:
        missing.append('simulate workspace')
    elif sim_type in PLANNED_TYPES or sim_type not in REGISTRY:
        missing.append(f'simulator type "{sim_type}" is not yet available')
    weights = (data['rubric'] or {}).get('weights') or {}
    if not weights or abs(sum(weights.values()) - 100) > 0.01:
        missing.append('rubric weights totalling 100')
    if not data['completion'] or not data['completion'].get(
            'masteryScore'):
        missing.append('completion rule (mastery score)')
    if not topic.passing_score:
        missing.append('passing score')
    if not data['criticalFailures']:
        missing.append('critical failures')
    unknown = [t for t in data['tutorialTargets']
               if t not in KNOWN_TUTORIAL_TARGETS]
    if unknown:
        missing.append('tutorial target(s) not in workspace: '
                       + ', '.join(unknown))
    return missing, data


def _topic_payload(topic):
    cfg = _config(topic)
    missing, data = gate(topic, cfg)
    return {
        'id': topic.id, 'title': topic.title,
        'moduleCode': f"{topic.module.number:02d}",
        'moduleTitle': topic.module.title,
        'orderIndex': topic.order_index, 'status': topic.status,
        'publishState': cfg.publish_state if cfg else (
            'published' if topic.status == 'published' else 'draft'),
        'passingScore': topic.passing_score,
        'gate': {'ready': not missing, 'missing': missing},
        'config': data,
    }


def _reward_rules():
    row = LasakSetting.query.filter_by(key='rewards_earn_rules').first()
    rules = dict(DEFAULT_REWARD_RULES)
    if row and isinstance(row.value, dict):
        rules.update(row.value)
    return rules


def _integrations():
    def status(env, label):
        return {'name': label,
                'status': 'configured' if os.environ.get(env)
                else 'not_configured',
                'detail': f'{env} set' if os.environ.get(env)
                else f'{env} not set (honest status, no fake connection)'}
    return [status('GROQ_API_KEY', 'AI tutor / qualitative grading'),
            status('SMTP_HOST', 'Email (SMTP)'),
            status('S3_BUCKET', 'File storage (S3)'),
            status('REDIS_URL', 'Redis'),
            {'name': 'Database',
             'status': 'configured',
             'detail': db.engine.dialect.name}]


@lasak_staff_console_bp.route('/staff/console/overview', methods=['GET'])
def console_overview():
    err = _staff()
    if err:
        return err
    topics = (LasakTopic.query.join(LasakModule)
              .order_by(LasakModule.number, LasakTopic.order_index)
              .all())
    by_state = dict(db.session.query(
        LasakTopicJourneyState.state,
        func.count(LasakTopicJourneyState.id))
        .group_by(LasakTopicJourneyState.state).all())
    pending = (LasakTopicJourneyState.query
               .filter(LasakTopicJourneyState.state.in_(
                   ('pending_review', 'submitted')))
               .order_by(LasakTopicJourneyState.updated_at.desc())
               .limit(50).all())
    students = {s.id: s for s in Student.query.all()}
    topic_by_id = {t.id: t for t in topics}
    users = ([{'id': a.id, 'name': a.name or a.username,
               'email': a.email, 'role': a.role, 'kind': 'staff'}
              for a in Admin.query.order_by(Admin.id).all()]
             + [{'id': s.id, 'name': s.name, 'email': s.email,
                 'role': s.role, 'kind': 'student'}
                for s in Student.query.order_by(Student.id)
                .limit(200).all()])
    return jsonify({
        'topics': [_topic_payload(t) for t in topics],
        'progress': {
            'byState': by_state,
            'pendingReviews': [{
                'studentId': r.student_id,
                'studentName': students[r.student_id].name
                if r.student_id in students else None,
                'topicId': r.topic_id,
                'topicTitle': topic_by_id[r.topic_id].title
                if r.topic_id in topic_by_id else None,
                'state': r.state, 'bestScore': r.best_score}
                for r in pending]},
        'batches': [{'id': b.id, 'name': b.name}
                    for b in LasakBatch.query.order_by(
                        LasakBatch.id).all()],
        'students': [{'id': s.id, 'name': s.name, 'email': s.email}
                     for s in students.values()],
        'rewardRules': _reward_rules(),
        'integrations': _integrations(),
        'audit': [{'id': a.id, 'actorId': a.actor_id,
                   'actorRole': a.actor_role, 'action': a.action,
                   'entityType': a.entity_type,
                   'entityId': a.entity_id,
                   'createdAt': a.created_at.isoformat()
                   if a.created_at else None}
                  for a in LasakAuditLog.query.order_by(
                      LasakAuditLog.id.desc()).limit(50).all()],
        'users': users,
        'staffBatchScopes': [{'staffId': s.staff_id,
                              'batchId': s.batch_id}
                             for s in LasakStaffBatchScope.query.all()],
        'simulatorTypes': [{'type': t, 'status': 'available'}
                           for t in REGISTRY]
        + [{'type': t, 'status': 'not_available'}
           for t in PLANNED_TYPES],
    })


@lasak_staff_console_bp.route(
    '/staff/console/topics/<int:topic_id>/config', methods=['PUT'])
def console_topic_config(topic_id):
    err = _staff()
    if err:
        return err
    topic = LasakTopic.query.get(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    data = request.get_json(silent=True) or {}
    cfg = _config(topic, create=True)
    for key, col in (('learn', 'learn'), ('practice', 'practice'),
                     ('simulate', 'simulate'), ('rubric', 'rubric'),
                     ('completion', 'completion')):
        if isinstance(data.get(key), dict):
            setattr(cfg, col, data[key])
    if isinstance(data.get('criticalFailures'), list):
        cfg.critical_failures = [str(x)[:80]
                                 for x in data['criticalFailures']]
    if 'simType' in data:
        cfg.sim_type = (str(data['simType'])[:60]
                        if data['simType'] else None)
    if isinstance(data.get('tutorialTargets'), list):
        cfg.tutorial_targets = [str(x)[:80]
                                for x in data['tutorialTargets']]
    if data.get('passingScore') is not None:
        try:
            score = int(data['passingScore'])
        except (TypeError, ValueError):
            return jsonify({'error': 'passingScore must be a number'}), 400
        if not 1 <= score <= 100:
            return jsonify({'error': 'passingScore must be 1-100'}), 400
        topic.passing_score = score
    cfg.updated_by = _actor_id()
    audit(_actor_id(), current_role(), 'console.topic.config',
          'topic', topic.id, {'simType': cfg.sim_type})
    db.session.commit()
    return jsonify(_topic_payload(topic))


@lasak_staff_console_bp.route(
    '/staff/console/topics/<int:topic_id>/transition', methods=['POST'])
def console_topic_transition(topic_id):
    err = _staff()
    if err:
        return err
    topic = LasakTopic.query.get(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    to = (request.get_json(silent=True) or {}).get('to')
    if to not in PUBLISH_STATES:
        return jsonify({'error': f'to must be one of {PUBLISH_STATES}'}), 400
    cfg = _config(topic, create=True)
    if to != cfg.publish_state and to not in _TRANSITIONS.get(
            cfg.publish_state, set()):
        return jsonify({'error': f'Cannot move {cfg.publish_state} '
                                 f'-> {to}'}), 409
    if to == 'published':
        missing, _ = gate(topic, cfg)
        if missing:
            db.session.rollback()
            return jsonify({'error': 'Publish gate failed',
                            'missing': missing}), 409
        topic.status = 'published'
    elif to == 'archived':
        topic.status = 'archived'
    cfg.publish_state = to
    cfg.updated_by = _actor_id()
    audit(_actor_id(), current_role(), 'console.topic.transition',
          'topic', topic.id, {'to': to})
    db.session.commit()
    return jsonify(_topic_payload(topic))


@lasak_staff_console_bp.route(
    '/staff/console/topics/<int:topic_id>/preview', methods=['GET'])
def console_topic_preview(topic_id):
    """Preview as student: same Learn blocks + section config the
    student player shows, without touching any student progress."""
    err = _staff()
    if err:
        return err
    topic = LasakTopic.query.get(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    blocks, missing = learn_blocks(topic)
    _missing, data = gate(topic, _config(topic))
    return jsonify({
        'previewAs': 'student',
        'topic': {'id': topic.id, 'title': topic.title,
                  'moduleCode': f"{topic.module.number:02d}"},
        'learnBlocks': blocks, 'missingMaterial': missing,
        'practice': data['practice'], 'simulate': data['simulate'],
        'rubric': data['rubric'], 'completion': data['completion'],
        'passingScore': topic.passing_score,
        'criticalFailures': data['criticalFailures']})


@lasak_staff_console_bp.route(
    '/staff/console/topics/<int:topic_id>/move', methods=['POST'])
def console_topic_move(topic_id):
    err = _staff()
    if err:
        return err
    topic = LasakTopic.query.get(topic_id)
    if topic is None:
        return jsonify({'error': 'Topic not found'}), 404
    direction = (request.get_json(silent=True) or {}).get('direction')
    if direction not in ('up', 'down'):
        return jsonify({'error': 'direction must be up or down'}), 400
    siblings = (LasakTopic.query.filter_by(module_id=topic.module_id)
                .order_by(LasakTopic.order_index).all())
    idx = [t.id for t in siblings].index(topic.id)
    swap = idx - 1 if direction == 'up' else idx + 1
    if not 0 <= swap < len(siblings):
        return jsonify({'error': 'Already at the '
                                 f"{'top' if direction == 'up' else 'bottom'}"
                                 ' of its module'}), 409
    other = siblings[swap]
    a, b = topic.order_index, other.order_index
    topic.order_index = -1  # dodge unique(module, order) mid-swap
    db.session.flush()
    other.order_index = a
    db.session.flush()
    topic.order_index = b
    audit(_actor_id(), current_role(), 'console.topic.move',
          'topic', topic.id, {'direction': direction})
    db.session.commit()
    return jsonify(_topic_payload(topic))


@lasak_staff_console_bp.route('/staff/console/reward-rules',
                              methods=['PUT'])
def console_reward_rules():
    err = _admin()
    if err:
        return err
    rules_in = (request.get_json(silent=True) or {}).get('rules') or {}
    rules = dict(DEFAULT_REWARD_RULES)
    for key in ('topicPassPoints', 'starPoints', 'streakPoints'):
        try:
            value = int(rules_in.get(key, 0))
        except (TypeError, ValueError):
            return jsonify({'error': f'{key} must be a number'}), 400
        if value < 0:
            return jsonify({'error': f'{key} cannot be negative'}), 400
        rules[key] = value
    rules['enabled'] = bool(rules_in.get('enabled'))
    row = LasakSetting.query.filter_by(key='rewards_earn_rules').first()
    if row is None:
        row = LasakSetting(key='rewards_earn_rules')
        db.session.add(row)
    row.value = rules
    row.updated_by = _actor_id()
    audit(_actor_id(), current_role(), 'console.reward_rules',
          'setting', None, rules)
    db.session.commit()
    return jsonify({'rewardRules': rules,
                    'note': 'Stored config only; automatic earning is '
                            'not wired yet and no points were awarded.'})


@lasak_staff_console_bp.route('/staff/console/staff-batch-scopes',
                              methods=['POST'])
def console_staff_batch_scope():
    err = _admin()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    staff_id = data.get('staffId') or data.get('staff_id')
    batch_id = data.get('batchId') or data.get('batch_id')
    if Admin.query.get(staff_id or -1) is None:
        return jsonify({'error': 'Staff account not found'}), 404
    if LasakBatch.query.get(batch_id or -1) is None:
        return jsonify({'error': 'Batch not found'}), 404
    row = LasakStaffBatchScope.query.filter_by(
        staff_id=staff_id, batch_id=batch_id).first()
    created = row is None
    if created:
        row = LasakStaffBatchScope(staff_id=staff_id, batch_id=batch_id,
                                   created_by=_actor_id())
        db.session.add(row)
        audit(_actor_id(), current_role(), 'console.staff_batch_scope',
              'batch', batch_id, {'staffId': staff_id})
        db.session.commit()
    return jsonify({'staffId': staff_id, 'batchId': batch_id,
                    'created': created}), (201 if created else 200)
