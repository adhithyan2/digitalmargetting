"""LASAK EDU v3 Phase 7: full-screen simulation engine (shell side).

Plugin contract: each workspace type registers here with its brief,
deliverables and draft schema; the frontend registry mirrors it with
a Workspace component. Unbuilt types are 'not_available' — staff see
them as such and they cannot be published/started. Keyword Research
is the first complete module (master prompt sample: Coimbatore
bakery). Evaluation/scoring is Phase 8: submit records the attempt
and lands the topic in 'submitted' with this attempt as the
submission reference; no score is invented here.
"""
import os
from datetime import datetime, timedelta

from lasak_evaluation import (evaluate_generic_payload,
                              evaluate_keyword_payload,
                              missing_deliverables)
from lasak_sim_types import TYPES as GENERIC_TYPES
from lasak_sim_types import brief_for, public_fields, type_for_topic
from lasak_journey_models import LasakSimAttempt, LasakSimEvaluation
from lasak_journey_service import JourneyError, get_topic_state, transition
from lasak_keyword_practice import (INTENTS, PAGES, is_keyword_topic,
                                    search_keywords)
from models import db

# type -> registry entry. `match(topic)` decides applicability.
REGISTRY = {
    'keyword-research': {
        'type': 'keyword-research',
        'title': 'Keyword Research Simulation',
        'status': 'available',
        'match': is_keyword_topic,
        'brief': {
            'business': 'Sweet Crumb Bakery, Coimbatore '
                        '(fictional client)',
            'scenario': 'Sweet Crumb Bakery wants better Google '
                        'visibility for cake orders in Coimbatore. '
                        'Describe the business and audience, research '
                        'keywords, analyse intent, select primary and '
                        'secondary keywords, map them to pages and '
                        'write your strategy.',
            'deliverables': [
                'Business and audience description',
                'Primary keyword with search intent, mapped to a page',
                'Up to 3 secondary keywords with intent + page',
                'Written keyword strategy'],
            'dataLabel': 'Simulated data — fictional volume & '
                         'difficulty, not live Google data.'},
        'draftFields': ('businessDescription', 'audience', 'query',
                        'searched', 'primaryKeyword', 'primaryIntent',
                        'secondaryKeywords', 'mappedPage', 'strategy'),
    },
}
# Phase 12: every remaining type is built (config-driven generic
# workspaces); nothing is planned/not-available any more.
for _key, _def in GENERIC_TYPES.items():
    REGISTRY[_key] = {
        'type': _key, 'title': _def['title'], 'status': 'available',
        'match': (lambda k: lambda topic: type_for_topic(topic) == k)(_key),
        'brief': None,  # per-topic brief via brief_for()
        'draftFields': tuple(f['id'] for f in _def['fields']),
        'generic': _def,
    }
PLANNED_TYPES = ()


def registry_payload():
    rows = [{'type': e['type'], 'title': e['title'],
             'status': e['status']} for e in REGISTRY.values()]
    rows += [{'type': t, 'title': t.replace('-', ' ').title(),
              'status': 'not_available'} for t in PLANNED_TYPES]
    return {'simulators': rows}


def workspace_for_topic(topic):
    for entry in REGISTRY.values():
        if entry['status'] == 'available' and entry['match'](topic):
            return entry
    return None


def _require_sim_open(student, topic):
    entry = workspace_for_topic(topic)
    if entry is None:
        raise JourneyError(
            'Simulation workspace not yet available for this topic; '
            'flagged for staff', 404)
    state = get_topic_state(student, topic)
    if state is None or state.state == 'locked':
        raise JourneyError('Topic is locked; complete the previous '
                           'topic first', 403)
    if state.state in ('available', 'learning', 'learn_done'):
        raise JourneyError('Finish Learn and Practice first to open '
                           'Simulate', 403)
    return entry, state


def _max_attempts():
    return int(os.environ.get('LASAK_SIM_MAX_ATTEMPTS', '10'))


def _cooldown_minutes():
    return int(os.environ.get('LASAK_SIM_COOLDOWN_MINUTES', '0'))


def result_payload(student, topic, attempt):
    ev = LasakSimEvaluation.query.filter_by(
        attempt_id=attempt.id).first()
    if ev is None:
        return None
    submitted = LasakSimAttempt.query.filter_by(
        student_id=student.id, topic_id=topic.id,
        status='submitted').count()
    can_retry = ev.outcome == 'failed' and submitted < _max_attempts()
    return {
        'outcome': ev.outcome, 'total': ev.total,
        'passingScore': ev.passing_score, 'criteria': ev.criteria,
        'criticalFailures': ev.critical_failures,
        'correctActions': ev.correct_actions,
        'mistakes': ev.mistakes, 'improvements': ev.improvements,
        'xpAwarded': ev.xp_awarded,
        'evaluationMode': ev.evaluation_mode,
        'confidence': ev.confidence,
        'attemptLimit': {'attempts': submitted,
                         'maxAttempts': _max_attempts(),
                         'canRetry': can_retry},
        'remedial': ({'message': 'Revisit Practice, fix the '
                      'mistakes above, then retry the simulation.',
                      'label': 'Back to Practice',
                      'href': '/assignments'}
                     if ev.outcome == 'failed' else None),
    }


def attempt_payload(attempt, topic, state=None, student=None):
    entry = REGISTRY[attempt.workspace_type]
    return {
        'attemptId': attempt.id, 'topicId': topic.id,
        'topicTitle': topic.title, 'moduleNumber': topic.module.number,
        'workspaceType': attempt.workspace_type,
        'title': entry['title'],
        'brief': entry['brief'] or brief_for(attempt.workspace_type,
                                             topic),
        'fields': (public_fields(entry['generic'])
                   if entry.get('generic') else []),
        'intents': list(INTENTS), 'pages': PAGES,
        'status': attempt.status, 'draft': attempt.payload or {},
        'revision': attempt.revision,
        'topicState': state.state if state else None,
        'submittedAt': attempt.submitted_at.isoformat()
        if attempt.submitted_at else None,
        'evaluation': ('pending_review' if attempt.status ==
                       'submitted' and result_payload(
                           student, topic, attempt) and
                       result_payload(student, topic, attempt)
                       ['outcome'] == 'pending_review'
                       else 'evaluated' if attempt.status ==
                       'submitted' else None),
        'result': (result_payload(student, topic, attempt)
                   if student is not None else None),
        'evaluationNote': ('Submitted — pending staff review. No '
                           'score is invented while review is '
                           'pending.'
                           if attempt.status == 'submitted' and
                           student is not None and
                           result_payload(student, topic, attempt)
                           and result_payload(student, topic,
                                              attempt)['outcome']
                           == 'pending_review' else None),
    }


def start_attempt(student, topic):
    """Resume the open draft if any, else create; enter simulating."""
    entry, state = _require_sim_open(student, topic)
    attempt = (LasakSimAttempt.query
               .filter_by(student_id=student.id, topic_id=topic.id,
                          workspace_type=entry['type'], status='draft')
               .order_by(LasakSimAttempt.id.desc()).first())
    if attempt is None and state.state in ('submitted',
                                           'pending_review'):
        # Re-opening shows the submitted attempt (immutable, pending
        # evaluation) instead of erroring.
        done = (LasakSimAttempt.query
                .filter_by(student_id=student.id, topic_id=topic.id,
                           workspace_type=entry['type'],
                           status='submitted')
                .order_by(LasakSimAttempt.id.desc()).first())
        if done is not None:
            return attempt_payload(done, topic, state, student)
        raise JourneyError('Already submitted; awaiting evaluation',
                           409)
    if attempt is None:
        submitted_rows = (LasakSimAttempt.query.filter_by(
            student_id=student.id, topic_id=topic.id,
            status='submitted')
            .order_by(LasakSimAttempt.id.desc()).all())
        if len(submitted_rows) >= _max_attempts():
            raise JourneyError(
                f'Attempt limit reached ({_max_attempts()}); '
                'ask staff to review your work', 409)
        if submitted_rows and _cooldown_minutes() > 0:
            last = submitted_rows[0].submitted_at
            if last and datetime.utcnow() < last + timedelta(
                    minutes=_cooldown_minutes()):
                raise JourneyError(
                    'Retry cooldown active; revisit Practice first',
                    409)
        attempt = LasakSimAttempt(student_id=student.id,
                                  topic_id=topic.id,
                                  workspace_type=entry['type'],
                                  payload={})
        db.session.add(attempt)
        db.session.commit()
    if state.state in ('practice_done', 'failed'):
        state = transition(student, topic, 'start_simulate')
    return attempt_payload(attempt, topic, state, student)


def _own_attempt(student, topic, attempt_id):
    attempt = LasakSimAttempt.query.get(attempt_id)
    if attempt is None or attempt.student_id != student.id \
            or attempt.topic_id != topic.id:
        raise JourneyError('Simulation attempt not found', 404)
    return attempt


def get_attempt(student, topic, attempt_id):
    _require_sim_open(student, topic)
    attempt = _own_attempt(student, topic, attempt_id)
    return attempt_payload(attempt, topic,
                           get_topic_state(student, topic), student)


def _clean(entry, payload):
    if not isinstance(payload, dict):
        raise JourneyError('draft must be an object', 400)
    clean = {}
    for field in entry['draftFields']:
        if payload.get(field) is not None:
            clean[field] = payload[field]
    if entry.get('generic'):
        for f in entry['generic']['fields']:
            v = clean.get(f['id'])
            if v is None:
                continue
            if f['kind'] == 'select' and v not in {
                    o['value'] for o in f['options']}:
                raise JourneyError(f"Invalid option for {f['label']}",
                                   400)
            if f['kind'] == 'number':
                try:
                    clean[f['id']] = float(v)
                except (TypeError, ValueError):
                    raise JourneyError(f"{f['label']} must be a number",
                                       400)
            elif f['kind'] in ('text', 'textarea'):
                clean[f['id']] = str(v)[:4000]
        return clean
    secs = clean.get('secondaryKeywords')
    if secs is not None:
        if not isinstance(secs, list) or len(secs) > 3:
            raise JourneyError(
                'secondaryKeywords must be a list of at most 3', 400)
        clean['secondaryKeywords'] = [
            {k: s.get(k) for k in ('keyword', 'intent', 'mappedPage')
             if isinstance(s, dict) and s.get(k) is not None}
            for s in secs]
    return clean


def save_attempt(student, topic, attempt_id, payload, revision):
    entry, _state = _require_sim_open(student, topic)
    attempt = _own_attempt(student, topic, attempt_id)
    if attempt.status == 'submitted':
        raise JourneyError('Submitted attempt is immutable', 409)
    if revision is not None and int(revision) != attempt.revision:
        raise JourneyError(
            'Draft changed in another tab; reload to get the '
            'latest version', 409)
    attempt.payload = _clean(entry, payload)
    attempt.revision += 1
    db.session.commit()
    return {'attemptId': attempt.id, 'revision': attempt.revision,
            'status': attempt.status,
            'savedAt': datetime.utcnow().isoformat()}


def submit_attempt(student, topic, attempt_id, payload=None,
                   revision=None):
    entry, state = _require_sim_open(student, topic)
    attempt = _own_attempt(student, topic, attempt_id)
    if attempt.status == 'submitted':
        # Idempotent: stored result, no double XP/transition.
        return attempt_payload(attempt, topic, state, student)
    if payload is not None:
        save_attempt(student, topic, attempt_id, payload, revision)
        attempt = _own_attempt(student, topic, attempt_id)
    draft = attempt.payload or {}
    if entry.get('generic'):
        missing = missing_deliverables(entry['generic'], draft)
        if missing:
            raise JourneyError('Deliverables incomplete: '
                               + '; '.join(missing), 409)
        result = evaluate_generic_payload(
            entry['generic'], draft,
            passing_score=topic.passing_score or 70)
        return _finish_submit(student, topic, attempt, state, result)
    missing = []
    if len(str(draft.get('businessDescription') or '').strip()) < 20:
        missing.append('business description (20+ characters)')
    if len(str(draft.get('audience') or '').strip()) < 10:
        missing.append('audience description (10+ characters)')
    if not draft.get('primaryKeyword'):
        missing.append('primary keyword')
    if draft.get('primaryIntent') not in INTENTS:
        missing.append('primary keyword intent')
    if draft.get('mappedPage') not in {p['id'] for p in PAGES}:
        missing.append('page mapping for primary keyword')
    if len(str(draft.get('strategy') or '').strip()) < 40:
        missing.append('written strategy (40+ characters)')
    if missing:
        raise JourneyError('Deliverables incomplete: '
                           + '; '.join(missing), 409)
    # Phase 8: evaluate transactionally with the submission.
    result = evaluate_keyword_payload(
        draft, passing_score=topic.passing_score or 70)
    return _finish_submit(student, topic, attempt, state, result)


def _finish_submit(student, topic, attempt, state, result):
    attempt.status = 'submitted'
    attempt.submitted_at = datetime.utcnow()
    db.session.flush()
    ev = LasakSimEvaluation(
        attempt_id=attempt.id, student_id=student.id,
        topic_id=topic.id, total=result['total'],
        passing_score=result['passingScore'],
        outcome=result['outcome'], criteria=result['criteria'],
        critical_failures=result['criticalFailures'],
        correct_actions=result['correctActions'],
        mistakes=result['mistakes'],
        improvements=result['improvements'],
        confidence=result['confidence'],
        evaluation_mode=result['evaluationMode'], xp_awarded=0)
    db.session.add(ev)
    db.session.flush()
    was_completed = state.state == 'completed'
    if state.state == 'simulating':
        # transition() commits; evaluation row flushes with it.
        state = transition(student, topic, 'submit',
                           submission={'type': 'sim_attempt',
                                       'id': attempt.id})
    # Outcome state: completed / failed / pending_review. A later
    # lower score never removes an earlier completion.
    if not was_completed:
        state.state = result['outcome']
    state.best_score = max(state.best_score or 0, result['total'])
    if result['outcome'] == 'completed':
        from lasak_service import award_xp, _sync_student_counters
        amount, _txn = award_xp(
            student, topic.xp_reward or 50, 'sim_mastery',
            'sim_attempt', attempt.id,
            f'v3-sim-mastery:{student.id}:{topic.id}')
        ev.xp_awarded = amount
        # Phase 11: auto-earn rewards if admin configured rules.
        # Default rules are disabled/zero -> no award. Idempotent
        # per student+topic; XP ledger stays separate.
        try:
            from lasak_increment4_models import LasakSetting
            from lasak_journey_service import award_reward, JourneyError
            row = LasakSetting.query.filter_by(
                key='rewards_earn_rules').first()
            rules = row.value if row and isinstance(row.value, dict) else {}
            if rules.get('enabled'):
                stars = 3 if result['total'] >= 90 else 2 if result['total'] >= 80 else 1
                points = int(rules.get('topicPassPoints') or 0) + int(rules.get('starPoints') or 0) * stars
                if points > 0:
                    award_reward(student, points, 'topic_mastery',
                                 f'v3-reward-mastery:{student.id}:{topic.id}',
                                 'sim_attempt', attempt.id,
                                 f'Topic mastery: {topic.title}')
        except Exception:
            pass  # rewards never block evaluation/XP
        db.session.flush()
        _sync_student_counters(student)
    db.session.commit()
    # Refresh so next-topic unlock reflects completion.
    from lasak_journey_service import sync_topic_states
    sync_topic_states(student)
    db.session.commit()
    state = get_topic_state(student, topic)
    return attempt_payload(attempt, topic, state, student)

def sim_search(student, topic, query):
    _require_sim_open(student, topic)
    # Reuse the Phase 6 simulated dataset; practice gate differs, so
    # call the dataset directly through search on a practice-open
    # state is not guaranteed — do the lookup here instead.
    from lasak_keyword_practice import DATASET
    q = str(query or '').strip().lower()
    if len(q) < 3:
        raise JourneyError('Enter at least 3 characters to research, '
                           'e.g. "cake".', 400)
    results = [{'keyword': k, 'volume': v, 'difficulty': d,
                'tail': 'long-tail' if len(k.split()) >= 4
                else 'short-tail'}
               for k, v, d, _i in DATASET if q in k]
    results.sort(key=lambda r: -r['volume'])
    return {'query': q, 'results': results,
            'dataLabel': 'Simulated data — fictional volume & '
                         'difficulty.'}
