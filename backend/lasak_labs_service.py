"""Service layer for Topic Simulator Labs and Practice Brands.

Handles:
- Idempotent seeding of ``LasakTopicLab`` rows from ``lasak_content/labs_01_03.py``
  (plus future modules 04–18).
- Per-student Practice Brand CRUD helpers.
- Public serializers (strictly NEVER exposing ``scoring_key``).
- Server-authoritative lab attempt submission with **improvement-delta XP**:
  students earn ``round(lab.xp_reward * score / 100)`` cumulatively via the
  append-only ``lasak_xp_transactions`` ledger. Retrying at the same or lower
  score awards 0 XP; improving from 60% to 90% awards only the delta.
"""
from datetime import datetime, timedelta

from sqlalchemy import func

from lasak_labs_engine import (
    DEFAULT_BRAND,
    SIM_LABEL,
    brand_context,
    personalize,
    score_submission,
    simulate_preview,
)
from lasak_labs_models import LasakLabAttempt, LasakPracticeBrand, LasakTopicLab
from lasak_models import LasakModule, LasakTopic, LasakXpTransaction
from lasak_service import (
    _sync_student_counters,
    award_xp,
    compute_states,
    ensure_enrolment,
    get_course,
)
from models import db

LAB_XP_REASON = 'topic_lab_xp'
LAB_XP_SOURCE_TYPE = 'topic_lab'


def _load_lab_definitions():
    from lasak_content.labs_01_03 import LABS_01_03
    from lasak_content.labs_04_06 import LABS_04_06
    from lasak_content.labs_07_09 import LABS_07_09
    from lasak_content.labs_10_12 import LABS_10_12
    from lasak_content.labs_13_15 import LABS_13_15
    from lasak_content.labs_16_18 import LABS_16_18
    return (list(LABS_01_03) + list(LABS_04_06) + list(LABS_07_09)
            + list(LABS_10_12) + list(LABS_13_15) + list(LABS_16_18))


def seed_topic_labs():
    """Idempotently upsert draft topic labs. Safe to run repeatedly.

    Trainer-verified labs (content_status != 'draft') are left untouched.
    """
    defs = _load_lab_definitions()
    created = 0
    updated = 0
    skipped_missing = 0

    for item in defs:
        module = LasakModule.query.filter_by(
            number=item['module_number']).order_by(LasakModule.id).first()
        if not module:
            skipped_missing += 1
            continue
        topic = LasakTopic.query.filter_by(
            module_id=module.id, title=item['topic_title']).first()
        if not topic:
            skipped_missing += 1
            continue

        lab = LasakTopicLab.query.filter_by(slug=item['slug']).first()
        if lab is None:
            lab = LasakTopicLab(
                slug=item['slug'],
                module_id=module.id,
                topic_id=topic.id,
                order_index=int(item.get('order_index', 0)),
                title=item['title'],
                lab_type=item['lab_type'],
                estimated_minutes=int(item.get('estimated_minutes', 8)),
                scenario_brief=item['scenario_brief'],
                business_context=item.get('business_context') or {},
                guide_subtopics=item.get('guide_subtopics') or [],
                student_task_ref=item.get('student_task_ref'),
                tasks=item.get('tasks') or [],
                inputs_schema=item.get('inputs_schema') or [],
                scoring_key=item.get('scoring_key') or {},
                preview_mode=item.get('preview_mode') or 'metrics',
                passing_score=int(item.get('passing_score', 70)),
                xp_reward=int(item.get('xp_reward', 50)),
                engine_key=item.get('engine_key') or 'rubric_v1',
                status='published',
                content_status='draft',
            )
            db.session.add(lab)
            created += 1
        elif lab.content_status == 'draft':
            lab.module_id = module.id
            lab.topic_id = topic.id
            lab.order_index = int(item.get('order_index', 0))
            lab.title = item['title']
            lab.lab_type = item['lab_type']
            lab.estimated_minutes = int(item.get('estimated_minutes', 8))
            lab.scenario_brief = item['scenario_brief']
            lab.business_context = item.get('business_context') or {}
            lab.guide_subtopics = item.get('guide_subtopics') or []
            lab.student_task_ref = item.get('student_task_ref')
            lab.tasks = item.get('tasks') or []
            lab.inputs_schema = item.get('inputs_schema') or []
            lab.scoring_key = item.get('scoring_key') or {}
            lab.preview_mode = item.get('preview_mode') or 'metrics'
            lab.passing_score = int(item.get('passing_score', 70))
            lab.xp_reward = int(item.get('xp_reward', 50))
            lab.engine_key = item.get('engine_key') or 'rubric_v1'
            lab.updated_at = datetime.utcnow()
            updated += 1

    db.session.commit()
    return {
        'topicLabs': LasakTopicLab.query.count(),
        'topicLabsCreated': created,
        'topicLabsUpdated': updated,
        'topicLabsSkipped': skipped_missing,
    }


def get_student_brand(student_id):
    return LasakPracticeBrand.query.filter_by(student_id=student_id).first()


def brand_to_dict(brand):
    if brand is None:
        return None
    return {
        'id': brand.id,
        'name': brand.name,
        'businessType': brand.business_type,
        'city': brand.city,
        'audience': brand.audience,
        'offer': brand.offer or '',
        'priceRange': brand.price_range or '',
        'description': brand.description or '',
        'updatedAt': brand.updated_at.isoformat() if brand.updated_at else None,
    }


def upsert_student_brand(student, payload):
    """Validate and save the current student's practice brand."""
    if not isinstance(payload, dict):
        raise ValueError('JSON body is required')

    def _clean(key, alt=None, required=False, max_len=120):
        raw = payload.get(key)
        if raw is None and alt:
            raw = payload.get(alt)
        val = raw.strip() if isinstance(raw, str) else ''
        if required and not val:
            raise ValueError(f'{key} is required')
        if len(val) > max_len:
            raise ValueError(f'{key} must be at most {max_len} characters')
        return val

    name = _clean('name', required=True, max_len=120)
    business_type = _clean('businessType', 'business_type', required=True, max_len=80)
    city = _clean('city', required=True, max_len=80)
    audience = _clean('audience', required=True, max_len=240)
    offer = _clean('offer', required=False, max_len=200) or None
    price_range = _clean('priceRange', 'price_range', required=False, max_len=80) or None
    description = _clean('description', required=False, max_len=1000) or None

    brand = get_student_brand(student.id)
    if brand is None:
        brand = LasakPracticeBrand(
            student_id=student.id,
            name=name,
            business_type=business_type,
            city=city,
            audience=audience,
            offer=offer,
            price_range=price_range,
            description=description,
        )
        db.session.add(brand)
    else:
        brand.name = name
        brand.business_type = business_type
        brand.city = city
        brand.audience = audience
        brand.offer = offer
        brand.price_range = price_range
        brand.description = description
        brand.updated_at = datetime.utcnow()
    db.session.commit()
    return brand


def xp_earned_for_lab(student_id, lab_id):
    """Ledger-authoritative total XP earned so far for this student/lab."""
    total = (db.session.query(func.coalesce(func.sum(LasakXpTransaction.amount), 0))
             .filter(
                 LasakXpTransaction.student_id == student_id,
                 LasakXpTransaction.source_type == LAB_XP_SOURCE_TYPE,
                 LasakXpTransaction.source_id == lab_id,
             ).scalar())
    return int(total or 0)


def lab_lock_state(student, lab):
    """Return (locked: bool, lock_message: str | None) matching topic/module rules."""
    course = get_course()
    if not course:
        return False, None
    ensure_enrolment(student, course)
    module_states, topic_states = compute_states(student, course)
    if module_states.get(lab.module_id) == 'locked':
        return True, 'Complete the previous module to unlock this lab.'
    if topic_states.get(lab.topic_id) == 'locked':
        return True, 'Complete the previous topic to unlock this lab.'
    return False, None


def _lab_stats_for_student(student_id, lab_id):
    attempts = (LasakLabAttempt.query
                .filter_by(student_id=student_id, lab_id=lab_id)
                .order_by(LasakLabAttempt.submitted_at.desc(),
                          LasakLabAttempt.id.desc()).all())
    best = max((a.score for a in attempts), default=None)
    passed = any(bool(a.passed) for a in attempts)
    return {
        'attempts': attempts,
        'attemptsCount': len(attempts),
        'bestScore': round(float(best), 1) if best is not None else None,
        'completed': passed,
        'xpEarned': xp_earned_for_lab(student_id, lab_id),
    }


def lab_summary_dict(lab, student, brand=None, module=None, topic=None,
                     locked=False, lock_message=None):
    module = module or LasakModule.query.get(lab.module_id)
    topic = topic or LasakTopic.query.get(lab.topic_id)
    stats = _lab_stats_for_student(student.id, lab.id)
    return {
        'id': lab.id,
        'slug': lab.slug,
        'moduleId': lab.module_id,
        'moduleNumber': module.number if module else None,
        'moduleCode': module.code if module else None,
        'moduleTitle': module.title if module else None,
        'topicId': lab.topic_id,
        'topicTitle': topic.title if topic else None,
        'title': lab.title,
        'labType': lab.lab_type,
        'estimatedMinutes': lab.estimated_minutes,
        'passingScore': lab.passing_score,
        'xpReward': lab.xp_reward,
        'xpEarned': stats['xpEarned'],
        'attemptsCount': stats['attemptsCount'],
        'bestScore': stats['bestScore'],
        'completed': stats['completed'],
        'passed': stats['completed'],
        'locked': bool(locked),
        'lockMessage': lock_message if locked else None,
        'guideSubtopics': lab.guide_subtopics or [],
        'studentTaskRef': lab.student_task_ref,
        'contentStatus': lab.content_status,
        'simulated': True,
        'label': SIM_LABEL,
    }


def _evaluation_of(attempt):
    ev = getattr(attempt, 'evaluation', None)
    if isinstance(ev, dict) and ev:
        return ev
    rubric = attempt.rubric or []
    return {
        'correctActions': [
            {'criterion': r.get('label'), 'detail': r.get('feedback')}
            for r in rubric if (r.get('percent') or 0) >= 80],
        'mistakes': [
            {'criterion': r.get('label'), 'explanation': r.get('feedback')}
            for r in rubric if (r.get('percent') or 0) < 50],
        'improvements': [
            {'criterion': r.get('label'), 'suggestion': r.get('feedback')}
            for r in rubric if (r.get('percent') or 0) < 80][:5],
        'weakCriteria': [
            {'key': r.get('key'), 'label': r.get('label'),
             'percent': r.get('percent')}
            for r in rubric if (r.get('percent') or 0) < 70],
    }


def attempt_to_dict(attempt):
    return {
        'id': attempt.id,
        'labId': attempt.lab_id,
        'studentId': attempt.student_id,
        'submission': attempt.submission or {},
        'score': round(float(attempt.score or 0.0), 1),
        'passed': bool(attempt.passed),
        'rubric': attempt.rubric or [],
        'simulatedMetrics': attempt.simulated_metrics or {},
        'feedback': attempt.feedback or [],
        'xpAwarded': int(attempt.xp_awarded or 0),
        'difficulty': getattr(attempt, 'difficulty', None) or 'intermediate',
        'evaluation': _evaluation_of(attempt),
        'startedAt': (attempt.started_at.isoformat()
                      if getattr(attempt, 'started_at', None) else None),
        'durationSeconds': getattr(attempt, 'duration_seconds', None),
        'engineVersion': attempt.engine_version,
        'simulated': True,
        'label': SIM_LABEL,
        'submittedAt': attempt.submitted_at.isoformat() if attempt.submitted_at else None,
    }


def lab_detail_dict(lab, student, brand=None, locked=False, lock_message=None):
    """Public lab payload for the player page. NEVER includes scoring_key."""
    summary = lab_summary_dict(lab, student, brand=brand, locked=locked,
                               lock_message=lock_message)
    ctx = brand_context(brand)
    stats = _lab_stats_for_student(student.id, lab.id)
    default_inputs = {}
    for inp in (lab.inputs_schema or []):
        if inp.get('type') == 'allocation' and isinstance(inp.get('defaults'), dict):
            default_inputs[inp['id']] = dict(inp['defaults'])
        elif inp.get('type') == 'ordering' and isinstance(inp.get('items'), list):
            default_inputs[inp['id']] = [i['id'] for i in inp['items']]
        elif inp.get('type') in ('multi_choice', 'checklist'):
            default_inputs[inp['id']] = []
        elif inp.get('type') == 'mapping':
            default_inputs[inp['id']] = {}

    preview_seed = stats['attempts'][0].submission if stats['attempts'] else default_inputs
    summary.update({
        'scenarioBrief': personalize(lab.scenario_brief, ctx),
        'businessContext': personalize(lab.business_context or {}, ctx),
        'tasks': personalize(lab.tasks or [], ctx),
        'inputsSchema': personalize(lab.inputs_schema or [], ctx),
        'defaultInputs': default_inputs,
        'previewMode': lab.preview_mode or 'metrics',
        'practiceBrand': brand_to_dict(brand) or {
            **brand_to_dict_from_ctx(ctx),
            'isDefault': True,
        },
        'initialPreview': simulate_preview(lab, preview_seed, brand),
        'attempts': [attempt_to_dict(a) for a in stats['attempts'][:10]],
        'workspace': workspace_dict(lab, brand, ctx),
        'referenceMaterial': reference_material_dict(lab),
        'hints': retry_hints(stats['attempts']),
        'remedial': remedial_for_lab(student, lab, stats),
    })
    return summary


def brand_to_dict_from_ctx(ctx):
    return {
        'id': None,
        'name': ctx['name'],
        'businessType': ctx['business_type'],
        'city': ctx['city'],
        'audience': ctx['audience'],
        'offer': ctx.get('offer') or '',
        'priceRange': ctx.get('price_range') or '',
        'description': '',
        'isDefault': True,
    }


def resolve_lab(identifier):
    """Look up a published lab by numeric id or string slug."""
    raw = str(identifier or '').strip()
    if raw.isdigit():
        lab = LasakTopicLab.query.filter_by(id=int(raw), status='published').first()
        if lab:
            return lab
    return LasakTopicLab.query.filter_by(slug=raw, status='published').first()


def submit_lab_attempt(student, lab, submission, difficulty='intermediate', started_at=None):
    """Score server-side, persist attempt, award improvement-delta XP only."""
    brand = get_student_brand(student.id)
    clean_submission = submission if isinstance(submission, dict) else {}
    scored = score_submission(lab, clean_submission, brand=brand)
    from lasak_increment15_models import DIFFICULTIES, DIFFICULTY_PASS, DIFFICULTY_XP
    if difficulty not in DIFFICULTIES:
        difficulty = 'intermediate'
    scored['passed'] = scored['score'] >= DIFFICULTY_PASS[difficulty]
    scored['difficulty'] = difficulty
    scored['passThreshold'] = DIFFICULTY_PASS[difficulty]

    # Ledger-authoritative improvement-delta XP (no double XP on retry/race).
    max_xp = max(0, int(round(int(lab.xp_reward or 0) * DIFFICULTY_XP[difficulty])))
    target_xp = int(round(max_xp * min(100.0, max(0.0, scored['score'])) / 100.0))
    prev_xp = xp_earned_for_lab(student.id, lab.id)
    delta_xp = max(0, target_xp - prev_xp)
    awarded = 0
    if delta_xp > 0:
        # Idempotency key keyed by the new cumulative XP ceiling so two
        # concurrent identical submits cannot both award the same delta.
        key = f'xp:student:{student.id}:lab:{lab.id}:ceiling:{target_xp}'
        awarded, _ = award_xp(
            student,
            delta_xp,
            LAB_XP_REASON,
            LAB_XP_SOURCE_TYPE,
            lab.id,
            key,
        )

    attempt = LasakLabAttempt(
        student_id=student.id,
        lab_id=lab.id,
        submission=clean_submission,
        score=scored['score'],
        passed=scored['passed'],
        rubric=scored['rubric'],
        simulated_metrics=scored['simulatedMetrics'],
        feedback=scored['feedback'],
        xp_awarded=awarded,
        evaluation=scored.get('evaluation') or {},
        started_at=_parse_started_at(started_at),
        duration_seconds=_duration_seconds(started_at),
        difficulty=difficulty,
        engine_version=scored['engineVersion'],
        submitted_at=datetime.utcnow(),
    )
    db.session.add(attempt)
    db.session.flush()
    xp_total_after, level_after = _sync_student_counters(student)
    db.session.commit()

    stats = _lab_stats_for_student(student.id, lab.id)
    return {
        'attempt': attempt_to_dict(attempt),
        'xpAwarded': awarded,
        'xpEarnedTotal': stats['xpEarned'],
        'xpMax': max_xp,
        'xpTotal': xp_total_after,
        'level': level_after,
        'bestScore': stats['bestScore'],
        'attemptsCount': stats['attemptsCount'],
        'completed': stats['completed'],
        'difficulty': difficulty,
        'passThreshold': DIFFICULTY_PASS[difficulty],
        'hints': retry_hints([attempt]) if not scored['passed'] else [],
        'remedial': (remedial_for_lab(student, lab)
                     if not scored['passed'] else []),
        'simulated': True,
        'label': SIM_LABEL,
    }


# ------------------------------------------------------- Increment 16
def _parse_started_at(value):
    """Client-reported start time, sanity-clamped (never trusted for
    scoring/XP; only shown as attempt duration)."""
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except ValueError:
        return None
    if parsed.tzinfo is not None:
        parsed = parsed.replace(tzinfo=None) - (
            parsed.utcoffset() or timedelta(0))
    now = datetime.utcnow()
    if parsed > now or parsed < now - timedelta(hours=4):
        return None
    return parsed


def _duration_seconds(started_at):
    parsed = _parse_started_at(started_at)
    if not parsed:
        return None
    return max(0, int((datetime.utcnow() - parsed).total_seconds()))


def workspace_dict(lab, brand=None, ctx=None):
    """Client brief + task checklist for the simulation workspace."""
    ctx = ctx or brand_context(brand)
    module = LasakModule.query.get(lab.module_id)
    topic = LasakTopic.query.get(lab.topic_id)
    objective = (lab.business_context or {}).get('objective') or (
        lab.student_task_ref or
        f"Complete the {topic.title if topic else 'topic'} tasks for "
        f"{ctx['name']} and submit for rubric evaluation.")
    return {
        'clientBrief': {
            'business': ctx['name'],
            'businessType': ctx['business_type'],
            'city': ctx['city'],
            'audience': ctx['audience'],
            'offer': ctx.get('offer') or '',
            'objective': personalize(objective, ctx),
            'moduleTitle': module.title if module else None,
            'topicTitle': topic.title if topic else None,
            'estimatedMinutes': lab.estimated_minutes,
            'passingScore': lab.passing_score,
        },
        'taskChecklist': [
            {'index': i, 'label': personalize(task, ctx)}
            for i, task in enumerate(lab.tasks or [])],
        'inputChecklist': [
            {'id': inp.get('id'), 'label': inp.get('label') or inp.get('id'),
             'type': inp.get('type')}
            for inp in (lab.inputs_schema or [])],
    }


def reference_material_dict(lab):
    """Guide reference for this lab's module (draft, trainer-pending)."""
    module = LasakModule.query.get(lab.module_id)
    guide = {}
    if module:
        try:
            from lasak_content.guide_alignment import GUIDE_MODULES
            guide = GUIDE_MODULES.get(module.number) or {}
        except Exception:
            guide = {}
    task = guide.get('student_task') or ''
    return {
        'moduleTitle': guide.get('title') or (module.title if module else None),
        'subtopics': lab.guide_subtopics or guide.get('subtopics') or [],
        'keyTakeaways': guide.get('takeaways') or [],
        'aiAgentConnection': guide.get('ai_connection') or '',
        'studentTask': task[:700],
        'contentStatus': 'draft',
        'label': 'Guide reference (draft, pending trainer verification)',
    }


def retry_hints(attempts):
    """Weak-criteria hints after a low/failed attempt (no answers)."""
    if not attempts:
        return []
    latest = attempts[0]
    if latest.passed:
        return []
    ev = _evaluation_of(latest)
    hints = []
    for item in (ev.get('improvements') or [])[:3]:
        hints.append({
            'criterion': item.get('criterion'),
            'hint': item.get('suggestion'),
        })
    if not hints:
        for tip in (latest.feedback or [])[:3]:
            hints.append({'criterion': None, 'hint': tip})
    return hints


def remedial_for_lab(student, lab, stats=None):
    """Remedial loop after a failed/low lab: retry easier + sibling lab."""
    stats = stats or _lab_stats_for_student(student.id, lab.id)
    if not stats['attempts'] or stats['completed']:
        return []
    latest = stats['attempts'][0]
    if latest.passed:
        return []
    weak = _evaluation_of(latest).get('weakCriteria') or []
    weak_label = weak[0]['label'] if weak else None
    out = [{
        'kind': 'retry_lab',
        'labSlug': lab.slug,
        'title': f"Retry: {lab.title}",
        'path': f'/labs/{lab.slug}',
        'difficulty': 'beginner',
        'reason': (f"Your last score was {round(float(latest.score), 1)}%. "
                   + (f"Weakest area: {weak_label}. " if weak_label else '')
                   + 'Retry at Beginner difficulty using the hints, then '
                     'step back up.'),
    }]
    siblings = (LasakTopicLab.query
                .filter(LasakTopicLab.module_id == lab.module_id,
                        LasakTopicLab.id != lab.id,
                        LasakTopicLab.status == 'published')
                .order_by(LasakTopicLab.order_index, LasakTopicLab.id)
                .all())
    for sib in siblings:
        sib_stats = _lab_stats_for_student(student.id, sib.id)
        if not sib_stats['completed']:
            out.append({
                'kind': 'practice_lab',
                'labSlug': sib.slug,
                'title': sib.title,
                'path': f'/labs/{sib.slug}',
                'difficulty': 'beginner',
                'reason': ('Related practice in the same module to build '
                           'the weak skill before retrying.'),
            })
            break
    return out


def remedial_recommendations(student, limit=3):
    """Dashboard remedial practice from failed/low lab attempts."""
    attempts = (LasakLabAttempt.query.filter_by(student_id=student.id)
                .order_by(LasakLabAttempt.submitted_at.desc(),
                          LasakLabAttempt.id.desc()).all())
    seen_labs = set()
    out = []
    for attempt in attempts:
        if attempt.lab_id in seen_labs:
            continue
        seen_labs.add(attempt.lab_id)
        lab = LasakTopicLab.query.get(attempt.lab_id)
        if not lab or lab.status != 'published':
            continue
        recs = remedial_for_lab(student, lab)
        if recs:
            rec = dict(recs[0])
            rec['lastScore'] = round(float(attempt.score or 0), 1)
            rec['weakCriteria'] = (
                _evaluation_of(attempt).get('weakCriteria') or [])[:2]
            out.append(rec)
        if len(out) >= limit:
            break
    return out


def recent_simulation_results(student, limit=5):
    attempts = (LasakLabAttempt.query.filter_by(student_id=student.id)
                .order_by(LasakLabAttempt.submitted_at.desc(),
                          LasakLabAttempt.id.desc()).limit(limit).all())
    out = []
    for attempt in attempts:
        lab = LasakTopicLab.query.get(attempt.lab_id)
        if not lab:
            continue
        module = LasakModule.query.get(lab.module_id)
        out.append({
            'attemptId': attempt.id,
            'labSlug': lab.slug,
            'labTitle': lab.title,
            'moduleCode': module.code if module else None,
            'score': round(float(attempt.score or 0), 1),
            'passed': bool(attempt.passed),
            'xpAwarded': int(attempt.xp_awarded or 0),
            'difficulty': getattr(attempt, 'difficulty', None),
            'durationSeconds': getattr(attempt, 'duration_seconds', None),
            'submittedAt': (attempt.submitted_at.isoformat()
                            if attempt.submitted_at else None),
            'path': f'/labs/{lab.slug}',
            'simulated': True,
            'label': SIM_LABEL,
        })
    return out
