"""LASAK EDU v3 Phase 5: topic player (Learn -> Practice -> Simulate).

Learn blocks are built deterministically from the existing guide-aligned
seeded lesson content (concept/key_points/example/body) plus the guide
module data. Nothing is invented: a section with no source material is
returned in ``missingMaterial`` for staff instead of being fabricated.
Content stays labelled draft until trainer verification.
"""
from datetime import datetime

from lasak_journey_models import LasakLearnProgress
from lasak_journey_service import (JourneyError, get_topic_state,
                                   student_assignments, transition)
from lasak_models import LasakLesson
from models import db

_RANK = {'locked': 0, 'available': 1, 'learning': 2, 'learn_done': 3,
         'practice_done': 4, 'simulating': 5, 'submitted': 6,
         'pending_review': 6, 'failed': 5, 'completed': 7}

# Module simulations that already exist (honest links, Phase 7 builds
# the full-screen simulator; until then Simulate opens these / labs).
MODULE_SIM = {6: ('/simulate/google-ads', 'Google Ads simulator')}


def owned_assignment(student, assignment_id):
    for row in student_assignments(student):
        if row.id == assignment_id:
            return row
    return None


def _guide(topic):
    try:
        from lasak_content.guide_alignment import GUIDE_MODULES
        return GUIDE_MODULES.get(topic.module.number) or {}
    except Exception:
        return {}


def _paragraphs(text, limit=6):
    parts = [p.strip() for p in str(text or '').split('\n\n')
             if p.strip()]
    return parts[:limit]


def learn_blocks(topic):
    """Deterministic ordered blocks + missing-material flags."""
    lessons = {l.kind: l for l in LasakLesson.query.filter_by(
        topic_id=topic.id, status='published').all()}
    learn = lessons.get('learn')
    guide = _guide(topic)
    blocks, missing = [], []

    def add(kind, title, body, items=None, source='lesson'):
        if body or items:
            blocks.append({'id': f'{kind}-{len(blocks)}', 'type': kind,
                           'title': title, 'body': body or '',
                           'items': items or [], 'source': source})
        else:
            missing.append(kind)

    add('introduction', 'Introduction',
        topic.description or (learn.concept if learn else None))
    add('objectives', 'What you will learn', None,
        list(topic.objectives or []), 'topic')
    add('concepts', 'Key concepts',
        learn.concept if learn else None,
        list(learn.key_points or []) if learn else [])
    steps = _paragraphs(learn.body_md if learn else None)
    # body_md appends guide material; keep the topic's own part first.
    add('step_by_step', 'Step by step', '\n\n'.join(steps[:3]))
    add('example', 'Worked example', learn.example if learn else None)
    explore = lessons.get('explore')
    add('use_case', 'Real-world use case',
        (explore.concept or explore.body_md) if explore else None)
    add('guide', 'From your student guide', None,
        list(guide.get('subtopics') or []), 'guide')
    add('ai_connection', 'AI agent connection',
        guide.get('ai_connection'), source='guide')
    add('takeaways', 'Key takeaways', None,
        list(guide.get('takeaways') or [])
        or (list(learn.key_points or [])[-3:] if learn else []),
        'guide')
    if not (learn and learn.video_url):
        missing.append('video')
    return blocks, missing


def _labs(student, topic):
    from lasak_labs_models import LasakLabAttempt, LasakTopicLab
    labs = (LasakTopicLab.query.filter_by(topic_id=topic.id)
            .order_by(LasakTopicLab.order_index).all())
    out = []
    for lab in labs:
        best = (db.session.query(db.func.max(LasakLabAttempt.score))
                .filter_by(student_id=student.id, lab_id=lab.id)
                .scalar())
        attempts = LasakLabAttempt.query.filter_by(
            student_id=student.id, lab_id=lab.id).count()
        out.append({'slug': lab.slug, 'title': lab.title,
                    'href': f'/labs/{lab.slug}',
                    'estimatedMinutes': lab.estimated_minutes,
                    'attempts': attempts, 'bestScore': best,
                    'passed': bool(best is not None
                                   and best >= lab.passing_score)})
    return out


def _progress_row(student, topic, total):
    row = LasakLearnProgress.query.filter_by(
        student_id=student.id, topic_id=topic.id).first()
    if row is None:
        row = LasakLearnProgress(student_id=student.id, topic_id=topic.id,
                                 total_blocks=total)
        db.session.add(row)
        db.session.flush()
    elif row.total_blocks != total:
        row.total_blocks = total
        row.position = min(row.position, max(total - 1, 0))
        row.furthest_position = min(row.furthest_position,
                                    max(total - 1, 0))
    return row


def _full_screen_sim(topic):
    from lasak_simulator import workspace_for_topic
    return workspace_for_topic(topic) is not None


def player_payload(student, assignment, topic):
    state = get_topic_state(student, topic)
    if state is None:
        raise JourneyError('Topic not in journey', 404)
    if state.state == 'locked':
        raise JourneyError(
            'Topic is locked; complete the previous topic first', 403)
    blocks, missing = learn_blocks(topic)
    prog = _progress_row(student, topic, len(blocks))
    rank = _RANK.get(state.state, 0)
    labs = _labs(student, topic)
    sim = MODULE_SIM.get(topic.module.number)
    sections = {
        'learn': {'status': 'completed' if rank >= 3 else 'open'},
        'practice': {
            'status': ('completed' if rank >= 4 else
                       'open' if rank >= 3 else 'locked'),
            'lockedReason': None if rank >= 3 else
            'Finish Learn first to open Practice.',
            'labs': labs,
            'keywordPractice': topic.module.number == 3
            and 'keyword' in topic.title.lower(),
            'missingMaterial': [] if labs else ['practice_lab']},
        'simulate': {
            'status': ('completed' if state.state == 'completed' else
                       'open' if rank >= 4 else 'locked'),
            'lockedReason': None if rank >= 4 else
            'Finish Practice first to open Simulate.',
            'href': sim[0] if sim else (labs[0]['href'] if labs else None),
            'label': sim[1] if sim else
            (labs[0]['title'] if labs else None),
            'fullScreen': _full_screen_sim(topic),
            'note': ('Full-screen simulation workspace for this '
                     'topic.' if _full_screen_sim(topic) else
                     'Full-screen simulation for this topic is not '
                     'yet available; this opens the existing '
                     'workspace.')},
    }
    return {
        'assignmentId': assignment.id,
        'topic': {'id': topic.id, 'title': topic.title,
                  'description': topic.description,
                  'moduleId': topic.module_id,
                  'moduleCode': topic.module.code,
                  'moduleTitle': topic.module.title,
                  'estimatedMinutes': topic.estimated_minutes,
                  'xpReward': topic.xp_reward,
                  'passingScore': topic.passing_score,
                  'contentStatus': topic.content_status,
                  'sourceReference': 'Student Learning Guide '
                  '(DIGITAL_MARKETING_WITH_AGENT_AI_GUIDE), Module '
                  f'{topic.module.code}'},
        'state': state.state, 'bestScore': state.best_score,
        'sections': sections,
        'learn': {'blocks': blocks, 'missingMaterial': missing,
                  'position': prog.position,
                  'furthestPosition': prog.furthest_position,
                  'totalBlocks': len(blocks),
                  'completedAt': prog.completed_at.isoformat()
                  if prog.completed_at else None},
    }


def save_learn_position(student, topic, position):
    state = get_topic_state(student, topic)
    if state is None:
        raise JourneyError('Topic not in journey', 404)
    if state.state == 'locked':
        raise JourneyError('Topic is locked', 403)
    blocks, _ = learn_blocks(topic)
    if not isinstance(position, int) or isinstance(position, bool) \
            or position < 0 or position >= max(len(blocks), 1):
        raise JourneyError('position out of range', 400)
    if state.state == 'available':
        transition(student, topic, 'start_learn')
    prog = _progress_row(student, topic, len(blocks))
    prog.position = position
    prog.furthest_position = max(prog.furthest_position, position)
    db.session.commit()
    return prog


def complete_learn(student, topic):
    blocks, _ = learn_blocks(topic)
    prog = _progress_row(student, topic, len(blocks))
    if prog.furthest_position < len(blocks) - 1:
        raise JourneyError(
            'Read to the last Learn block before finishing Learn', 409)
    row = transition(student, topic, 'complete_learn')
    prog.completed_at = prog.completed_at or datetime.utcnow()
    db.session.commit()
    return row


def complete_practice(student, topic):
    """Practice completes only with a real lab attempt on record."""
    from lasak_journey_models import LasakPracticeDraft
    kw = LasakPracticeDraft.query.filter_by(
        student_id=student.id, topic_id=topic.id,
        workspace_key='keyword-research', status='submitted').first()
    if kw is not None:
        return transition(student, topic, 'complete_practice')
    labs = _labs(student, topic)
    if not labs:
        raise JourneyError(
            'No practice lab is configured for this topic yet; '
            'flagged for staff', 409)
    if not any(lab['attempts'] for lab in labs):
        raise JourneyError(
            'Do the practice workspace first; no attempt is recorded '
            'yet', 409)
    return transition(student, topic, 'complete_practice')
