"""LASAK v3 Phase 11: student profile + balance truth.

Profile aggregates real DB state only. Students may edit display
name, phone, preferences and photo; role/course/scores/XP are
read-only and rejected server-side if sent. Photo validated by
magic bytes + size, stored via upload storage, served own-only.
"""
import re
from collections import defaultdict

from flask import Blueprint, Response, jsonify, request

from authz import current_identity, current_role, current_user_id
from lasak_evaluation import LABELS
from lasak_increment5_models import LasakCertificate
from lasak_journey_models import (LasakRewardTransaction,
                                  LasakSimEvaluation,
                                  LasakTopicJourneyState)
from lasak_journey_service import (assignment_payload,
                                   ensure_default_assignment,
                                   resolve_effective_assignment,
                                   reward_balance, student_assignments)
from lasak_models import (LasakBadge, LasakStudentBadge, LasakTopic,
                          LasakXpTransaction)
from lasak_service import get_course, ordered_modules
from lasak_storage import get_lasak_storage
from models import Student, db

lasak_profile_bp = Blueprint('lasak_profile', __name__)
MAX_PHOTO = 2 * 1024 * 1024
_MAGIC = [(b'\x89PNG\r\n\x1a\n', 'png', 'image/png'),
          (b'\xff\xd8\xff', 'jpg', 'image/jpeg'),
          (b'RIFF', 'webp', 'image/webp')]  # + WEBP at offset 8
_READONLY = {'role', 'xp', 'xpPoints', 'xp_points', 'level', 'coins',
             'course', 'courseId', 'email', 'score', 'scores',
             'studentId', 'id', 'status'}


def _student():
    if current_identity() is None:
        return None, (jsonify({'error': 'Authentication required'}), 401)
    if current_role() != 'student':
        return None, (jsonify({'error': 'Student account required'}), 403)
    s = Student.query.get(current_user_id())
    if s is None:
        return None, (jsonify({'error': 'Student not found'}), 404)
    return s, None


def profile_payload(student):
    ensure_default_assignment(student)
    course = get_course()
    modules = ordered_modules(course) if course else []
    topics = [t for m in modules for t in m.topics
              if t.status == 'published']
    states = {r.topic_id: r for r in LasakTopicJourneyState.query
              .filter_by(student_id=student.id).all()}
    completed = [t for t in topics
                 if states.get(t.id) and states[t.id].state == 'completed']
    completed_modules = sum(
        1 for m in modules if m.topics and all(
            states.get(t.id) and states[t.id].state == 'completed'
            for t in m.topics if t.status == 'published'))
    xp = int(db.session.query(db.func.coalesce(
        db.func.sum(LasakXpTransaction.amount), 0)).filter(
        LasakXpTransaction.student_id == student.id).scalar() or 0)
    badges = (db.session.query(LasakBadge)
              .join(LasakStudentBadge,
                    LasakStudentBadge.badge_id == LasakBadge.id)
              .filter(LasakStudentBadge.student_id == student.id).all())
    certs = (LasakCertificate.query.filter_by(student_id=student.id)
             .order_by(LasakCertificate.id.desc()).all())
    # Criterion performance from real evaluations.
    agg = defaultdict(list)
    evals = (LasakSimEvaluation.query.filter_by(student_id=student.id)
             .order_by(LasakSimEvaluation.id.desc()).all())
    for ev in evals:
        for c in ev.criteria or []:
            if isinstance(c, dict) and c.get('key'):
                agg[c['key']].append(float(c.get('percent') or 0))
    criterion = [{'key': k, 'label': LABELS.get(k, k),
                  'averagePercent': round(sum(v) / len(v), 1),
                  'attempts': len(v)}
                 for k, v in sorted(agg.items())]
    effective = resolve_effective_assignment(student, course)
    history = []
    for a in student_assignments(student):
        p = assignment_payload(student, a, course)
        history.append({
            'id': a.id, 'title': a.title, 'status': a.status,
            'dueDate': p['dueDate'], 'source': a.source,
            'target': p['target'],
            'completedTopics': p['progress']['completedTopics'],
            'totalTopics': p['progress']['totalTopics'],
            'isEffective': bool(effective and effective.id == a.id),
            'createdAt': a.created_at.isoformat() if a.created_at else None})
    activity = []
    for t in (LasakXpTransaction.query.filter_by(student_id=student.id)
              .order_by(LasakXpTransaction.id.desc()).limit(10).all()):
        activity.append({'id': f'xp-{t.id}', 'type': 'xp',
                         'label': f'+{t.amount} XP',
                         'detail': t.reason_code or 'XP earned',
                         'at': t.created_at.isoformat()
                         if t.created_at else None})
    for ev in evals[:10]:
        topic = LasakTopic.query.get(ev.topic_id)
        activity.append({'id': f'ev-{ev.id}', 'type': 'simulation',
                         'label': f'Simulation {ev.outcome}: '
                                  f'{round(ev.total, 1)}',
                         'detail': topic.title if topic else 'Topic',
                         'at': ev.created_at.isoformat()
                         if getattr(ev, 'created_at', None) else None})
    activity.sort(key=lambda x: x['at'] or '', reverse=True)
    return {
        'student': {
            'id': student.id, 'name': student.name,
            'email': student.email, 'phone': student.phone_number,
            'photoUrl': ('/api/lasak/student/profile/photo'
                         if student.avatar_url else None),
            'level': student.level, 'xp': xp,
            'streakDays': student.streak_days or 0,
            'role': student.role,
            'courseTitle': course.title if course else None,
            'collegeName': student.college_name,
            'department': student.department_name or student.department},
        'progress': {
            'completedTopics': len(completed),
            'totalTopics': len(topics),
            'percent': round(100 * len(completed) / len(topics))
            if topics else 0,
            'completedModules': completed_modules,
            'totalModules': len(modules)},
        'achievements': [{'id': b.id, 'name': getattr(b, 'name', ''),
                          'description': getattr(b, 'description', '')}
                         for b in badges],
        'certificates': [{'id': c.id, 'code': c.code,
                          'courseTitle': c.course_title,
                          'status': c.status,
                          'issuedAt': c.issued_at.isoformat()
                          if c.issued_at else None} for c in certs],
        'criterionPerformance': criterion,
        'assignmentHistory': history,
        'activity': activity[:15],
        'preferences': {'leaderboardOptIn': bool(student.leaderboard_opt_in)},
        'balance': {'xp': xp, 'rewardPoints': reward_balance(student.id)},
    }


@lasak_profile_bp.route('/student/profile-v3', methods=['GET'])
def get_profile_v3():
    student, err = _student()
    if err:
        return err
    return jsonify(profile_payload(student))


@lasak_profile_bp.route('/student/profile-v3', methods=['PATCH'])
def patch_profile_v3():
    student, err = _student()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    bad = _READONLY & set(data)
    if bad:
        return jsonify({'error': 'Read-only fields cannot be changed: '
                        + ', '.join(sorted(bad))}), 400
    if 'name' in data:
        name = str(data['name'] or '').strip()
        if not (2 <= len(name) <= 100):
            return jsonify({'error': 'Display name must be 2-100 '
                            'characters'}), 400
        student.name = name
    if 'phone' in data:
        phone = str(data['phone'] or '').strip()
        if phone and not re.fullmatch(r'[+0-9][0-9 \-]{6,19}', phone):
            return jsonify({'error': 'Enter a valid phone number'}), 400
        student.phone_number = phone or None
    if 'leaderboardOptIn' in data:
        student.leaderboard_opt_in = bool(data['leaderboardOptIn'])
    db.session.commit()
    return jsonify(profile_payload(student))


@lasak_profile_bp.route('/student/profile/photo', methods=['POST'])
def upload_photo():
    student, err = _student()
    if err:
        return err
    f = request.files.get('photo')
    if f is None:
        return jsonify({'error': 'Choose a photo file'}), 400
    data = f.read(MAX_PHOTO + 1)
    if len(data) > MAX_PHOTO:
        return jsonify({'error': 'Photo must be 2 MB or smaller'}), 400
    kind = None
    for magic, ext, ctype in _MAGIC:
        if data.startswith(magic) and (
                ext != 'webp' or data[8:12] == b'WEBP'):
            kind = (ext, ctype)
            break
    if kind is None:
        return jsonify({'error': 'Photo must be PNG, JPEG or WebP'}), 400
    path = get_lasak_storage().put(student.id, f'profile.{kind[0]}',
                                   data, content_type=kind[1])
    student.avatar_url = path
    db.session.commit()
    return jsonify({'photoUrl': '/api/lasak/student/profile/photo'})


@lasak_profile_bp.route('/student/profile/photo', methods=['GET'])
def get_photo():
    student, err = _student()
    if err:
        return err
    if not student.avatar_url:
        return jsonify({'error': 'No photo'}), 404
    data = get_lasak_storage().get(student.avatar_url, student.id)
    if data is None:
        return jsonify({'error': 'Photo not found'}), 404
    ctype = ('image/png' if student.avatar_url.endswith('.png')
             else 'image/webp' if student.avatar_url.endswith('.webp')
             else 'image/jpeg')
    return Response(data, mimetype=ctype)
