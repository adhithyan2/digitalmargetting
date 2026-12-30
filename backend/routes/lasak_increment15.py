"""Increment 15 APIs (Master Prompt v2): AI Staff Assistant
(deterministic, real DB data), course materials, batches, staff topic
management, assignment fields, lab save-progress drafts.

Staff approve/edit/reject/assign: AI never auto-assigns or publishes.
"""
import io
import os
import re
import uuid
from collections import Counter, defaultdict

from flask import Blueprint, current_app, jsonify, request

from authz import ADMIN_ROLES, STAFF_ROLES, current_identity, current_role, current_user_id, is_admin_role
from lasak_activity_models import LasakAssignment, LasakStaffStudentAssignment
from lasak_increment15_models import (
    ASSIGNMENT_TYPES, DIFFICULTIES, LasakAiRecommendation, LasakBatch,
    LasakBatchStudent, LasakBatchTopic, LasakCourseMaterial, LasakLabDraft,
)
from lasak_labs_models import LasakLabAttempt, LasakTopicLab
from lasak_models import LasakModule, LasakTopic, LasakTopicProgress
from lasak_storage import get_lasak_storage
from models import Admin, Student, db

lasak_increment15_bp = Blueprint('lasak_increment15', __name__)
MAX_MATERIAL_BYTES = 10 * 1024 * 1024
ALLOWED_EXT = {'.pdf', '.txt', '.md', '.docx'}


def _err(msg, status=400):
    return jsonify({'error': msg}), status


def _staff():
    if current_identity() is None:
        return None, False, _err('Authentication required', 401)
    role = current_role()
    if role not in STAFF_ROLES and role not in ADMIN_ROLES:
        return None, False, _err('Staff access required', 403)
    admin = Admin.query.get(current_user_id())
    if not admin or admin.is_active is False:
        return None, False, _err('Staff account not found', 403)
    return admin, is_admin_role(role), None


def _student():
    if current_identity() is None:
        return None, _err('Authentication required', 401)
    if current_role() != 'student':
        return None, _err('Student account required', 403)
    student = Student.query.get(current_user_id())
    if not student:
        return None, _err('Student not found', 404)
    return student, None


def _visible_student_ids(admin, is_platform):
    if is_platform:
        return None  # all
    return {r.student_id for r in LasakStaffStudentAssignment.query
            .filter_by(staff_id=admin.id).all()}


# ---------------------------------------------------------- staff insights
def _insights(admin, is_platform):
    visible = _visible_student_ids(admin, is_platform)
    attempts = LasakLabAttempt.query.all()
    if visible is not None:
        attempts = [a for a in attempts if a.student_id in visible]
    by_student = defaultdict(list)
    by_lab = defaultdict(list)
    mistakes = Counter()
    for a in attempts:
        by_student[a.student_id].append(a)
        by_lab[a.lab_id].append(a)
        for item in (a.rubric or []):
            if isinstance(item, dict) and item.get('score', 100) < 70:
                mistakes[item.get('criterion') or item.get('label')
                         or 'rubric criterion'] += 1
    students = {s.id: s for s in Student.query.all()
                if (s.role or 'student') == 'student'}
    struggling = []
    for sid, rows in by_student.items():
        avg = sum(r.score for r in rows) / len(rows)
        fails = sum(1 for r in rows if not r.passed)
        if avg < 70 or fails >= 2:
            s = students.get(sid)
            struggling.append({
                'studentId': sid,
                'name': getattr(s, 'name', None) or f'Student {sid}',
                'attempts': len(rows), 'averageScore': round(avg, 1),
                'failedAttempts': fails,
                'needsPractice': True,
            })
    struggling.sort(key=lambda x: x['averageScore'])
    labs = {l.id: l for l in LasakTopicLab.query.all()}
    topic_rows = []
    for lab_id, rows in by_lab.items():
        lab = labs.get(lab_id)
        topic_rows.append({
            'labId': lab_id, 'labTitle': lab.title if lab else str(lab_id),
            'topicId': lab.topic_id if lab else None,
            'attempts': len(rows),
            'successRate': round(100 * sum(1 for r in rows if r.passed)
                                 / len(rows), 1),
            'averageScore': round(sum(r.score for r in rows)
                                  / len(rows), 1),
        })
    topic_rows.sort(key=lambda x: x['successRate'])
    return {
        'source': 'deterministic-platform-data',
        'label': 'Computed from real platform attempts; no AI key needed.',
        'totalAttempts': len(attempts),
        'strugglingStudents': struggling[:20],
        'lowestSuccessLabs': topic_rows[:10],
        'commonMistakes': [{'criterion': k, 'count': v}
                           for k, v in mistakes.most_common(10)],
    }


@lasak_increment15_bp.route('/staff-assistant/insights', methods=['GET'])
def staff_insights():
    admin, is_platform, err = _staff()
    if err:
        return err
    return jsonify(_insights(admin, is_platform))


@lasak_increment15_bp.route('/staff-assistant/chat', methods=['POST'])
def staff_chat():
    admin, is_platform, err = _staff()
    if err:
        return err
    q = str((request.get_json(silent=True) or {}).get('question')
            or '').lower()
    data = _insights(admin, is_platform)
    if 'struggl' in q or 'practice' in q or 'attention' in q:
        rows = data['strugglingStudents']
        answer = ('Students needing practice: ' + (', '.join(
            f"{r['name']} (avg {r['averageScore']}%, "
            f"{r['failedAttempts']} failed)" for r in rows[:5])
            or 'none from current attempts.'))
    elif 'mistake' in q or 'common' in q:
        answer = 'Common mistakes: ' + (', '.join(
            f"{m['criterion']} x{m['count']}"
            for m in data['commonMistakes'][:5]) or 'none recorded yet.')
    elif 'topic' in q or 'lowest' in q or 'lab' in q:
        answer = 'Lowest success labs: ' + (', '.join(
            f"{r['labTitle']} ({r['successRate']}% pass)"
            for r in data['lowestSuccessLabs'][:5])
            or 'no lab attempts yet.')
    else:
        answer = (f"Platform data: {data['totalAttempts']} lab attempts, "
                  f"{len(data['strugglingStudents'])} students needing "
                  "practice. Ask about struggling students, lowest topic "
                  "success, or common mistakes.")
    return jsonify({'answer': answer, 'source': data['source'],
                    'label': data['label'], 'insights': data})


def _rec_dict(r):
    return {'id': r.id, 'studentId': r.student_id, 'topicId': r.topic_id,
            'moduleId': r.module_id, 'title': r.title,
            'instructions': r.instructions, 'difficulty': r.difficulty,
            'reason': r.reason, 'source': r.source, 'status': r.status,
            'assignmentId': r.assignment_id}


@lasak_increment15_bp.route('/staff-assistant/recommendations',
                            methods=['GET', 'POST'])
def recommendations():
    admin, is_platform, err = _staff()
    if err:
        return err
    if request.method == 'GET':
        rows = LasakAiRecommendation.query.order_by(
            LasakAiRecommendation.id.desc()).all()
        visible = _visible_student_ids(admin, is_platform)
        if visible is not None:
            rows = [r for r in rows if r.student_id in visible]
        return jsonify({'recommendations': [_rec_dict(r) for r in rows]})
    # Generate remedial drafts from struggling data (never auto-assign).
    data = _insights(admin, is_platform)
    created = []
    for row in data['strugglingStudents'][:10]:
        worst = (LasakLabAttempt.query
                 .filter_by(student_id=row['studentId'], passed=False)
                 .order_by(LasakLabAttempt.score).first())
        lab = LasakTopicLab.query.get(worst.lab_id) if worst else None
        rec = LasakAiRecommendation(
            student_id=row['studentId'],
            topic_id=lab.topic_id if lab else None,
            module_id=lab.module_id if lab else None,
            title=f"Remedial practice: {lab.title if lab else 'core skills'}",
            instructions=('Retry the linked topic lab at Beginner '
                          'difficulty, review the rubric feedback, then '
                          'submit a short reflection on what changed.'),
            difficulty='beginner',
            reason=(f"Average lab score {row['averageScore']}% with "
                    f"{row['failedAttempts']} failed attempts."),
            status='draft')
        db.session.add(rec)
        created.append(rec)
    db.session.commit()
    return jsonify({'created': [_rec_dict(r) for r in created],
                    'note': 'Drafts only — staff must approve and assign.'}), 201


@lasak_increment15_bp.route(
    '/staff-assistant/recommendations/<int:rec_id>', methods=['PATCH'])
def update_recommendation(rec_id):
    admin, is_platform, err = _staff()
    if err:
        return err
    rec = LasakAiRecommendation.query.get(rec_id)
    if not rec:
        return _err('Recommendation not found', 404)
    visible = _visible_student_ids(admin, is_platform)
    if visible is not None and rec.student_id not in visible:
        return _err('Student is not assigned to you', 403)
    data = request.get_json(silent=True) or {}
    action = data.get('action')
    if data.get('title'):
        rec.title = str(data['title'])[:200]
    if data.get('instructions'):
        rec.instructions = str(data['instructions'])
    if data.get('difficulty') in DIFFICULTIES:
        rec.difficulty = data['difficulty']
    if action == 'approve':
        if rec.status != 'draft':
            return _err('Only draft recommendations can be approved', 409)
        rec.status = 'approved'
        rec.reviewed_by = admin.id
    elif action == 'reject':
        rec.status = 'rejected'
        rec.reviewed_by = admin.id
    elif action == 'assign':
        if rec.status != 'approved':
            return _err('Approve before assigning', 409)
        if not rec.module_id:
            return _err('Recommendation has no module to assign in', 400)
        assignment = LasakAssignment(
            module_id=rec.module_id, title=rec.title,
            instructions=rec.instructions, xp_reward=50,
            difficulty=rec.difficulty, assignment_type='remedial',
            deliverables=['Lab retry score', 'Short reflection'],
            rubric=[{'criterion': 'Completion', 'points': 100,
                     'description': 'Remedial work completed'}],
            status='published', content_status='draft',
            seed_key=f'remedial:rec:{rec.id}')
        db.session.add(assignment)
        db.session.flush()
        rec.assignment_id = assignment.id
        rec.status = 'assigned'
    elif action not in (None, 'edit'):
        return _err('Unknown action', 400)
    db.session.commit()
    return jsonify({'recommendation': _rec_dict(rec)})


# --------------------------------------------------------- course materials
def _extract_text(filename, data):
    ext = os.path.splitext(filename)[1].lower()
    if ext in ('.txt', '.md'):
        return data.decode('utf-8', errors='ignore')
    if ext == '.pdf':
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data))
            return '\n'.join((p.extract_text() or '')
                             for p in reader.pages)
        except Exception:
            return ''
    if ext == '.docx':
        try:
            import docx
            doc = docx.Document(io.BytesIO(data))
            return '\n'.join(p.text for p in doc.paragraphs)
        except Exception:
            return ''
    return ''


def _material_dict(m):
    return {'id': m.id, 'filename': m.filename, 'fileSize': m.file_size,
            'status': m.status, 'topicId': m.topic_id,
            'draftTopics': m.draft_topics or [],
            'suggested': m.suggested or {},
            'extractedChars': len(m.extracted_text or '')}


@lasak_increment15_bp.route('/staff/materials', methods=['GET', 'POST'])
def materials():
    admin, is_platform, err = _staff()
    if err:
        return err
    if request.method == 'GET':
        rows = LasakCourseMaterial.query.order_by(
            LasakCourseMaterial.id.desc()).all()
        return jsonify({'materials': [_material_dict(m) for m in rows]})
    upload = request.files.get('file')
    if not upload or not upload.filename:
        return _err('file is required', 400)
    ext = os.path.splitext(upload.filename)[1].lower()
    if ext not in ALLOWED_EXT:
        return _err(f'Only {sorted(ALLOWED_EXT)} files are allowed', 400)
    data = upload.read()
    if len(data) > MAX_MATERIAL_BYTES:
        return _err('File exceeds 10 MB limit', 400)
    text = _extract_text(upload.filename, data)
    headings = [ln.strip() for ln in text.splitlines()
                if 3 < len(ln.strip()) < 90
                and (ln.strip().istitle() or ln.strip().isupper())][:12]
    topics = [{'title': h, 'objectives': [f'Explain {h.lower()}'],
               'status': 'draft'} for h in headings[:8]]
    stored = get_lasak_storage(current_app.config).put(
        admin.id, f'{uuid.uuid4().hex}{ext}', data,
        content_type=upload.mimetype, subdir='materials')
    material = LasakCourseMaterial(
        uploaded_by=admin.id, filename=upload.filename[:255],
        storage_key=stored, content_type=upload.mimetype,
        file_size=len(data), extracted_text=text[:200000],
        draft_topics=topics,
        suggested={
            'simulation': 'Topic lab draft from extracted headings '
                          '(staff review required)',
            'assignment': 'Practice-brand task draft from material '
                          '(staff review required)',
            'extraction': 'ok' if text else 'no text extracted',
        },
        topic_id=request.form.get('topic_id', type=int),
        status='draft')
    db.session.add(material)
    db.session.commit()
    return jsonify({'material': _material_dict(material),
                    'note': 'Draft only — approve before publish.'}), 201


@lasak_increment15_bp.route('/staff/materials/<int:material_id>',
                            methods=['PATCH'])
def update_material(material_id):
    admin, is_platform, err = _staff()
    if err:
        return err
    material = LasakCourseMaterial.query.get(material_id)
    if not material:
        return _err('Material not found', 404)
    data = request.get_json(silent=True) or {}
    if data.get('topic_id') is not None:
        material.topic_id = int(data['topic_id'])
    action = data.get('action')
    if action == 'approve':
        material.status = 'approved'
    elif action == 'publish':
        if material.status != 'approved':
            return _err('Approve before publish', 409)
        material.status = 'published'
    elif action == 'reject':
        material.status = 'rejected'
    elif action not in (None, 'edit'):
        return _err('Unknown action', 400)
    db.session.commit()
    return jsonify({'material': _material_dict(material)})


# ------------------------------------------------------------------- batches
def _batch_dict(b):
    return {'id': b.id, 'name': b.name, 'description': b.description,
            'status': b.status,
            'studentIds': [r.student_id for r in
                           LasakBatchStudent.query.filter_by(
                               batch_id=b.id).all()],
            'topicIds': [r.topic_id for r in
                         LasakBatchTopic.query.filter_by(
                             batch_id=b.id).all()]}


@lasak_increment15_bp.route('/staff/batches', methods=['GET', 'POST'])
def batches():
    admin, is_platform, err = _staff()
    if err:
        return err
    if request.method == 'GET':
        return jsonify({'batches': [_batch_dict(b) for b in
                                    LasakBatch.query.all()]})
    data = request.get_json(silent=True) or {}
    if not str(data.get('name') or '').strip():
        return _err('name is required', 400)
    batch = LasakBatch(name=str(data['name'])[:160],
                       description=data.get('description'),
                       created_by=admin.id)
    db.session.add(batch)
    db.session.commit()
    return jsonify({'batch': _batch_dict(batch)}), 201


@lasak_increment15_bp.route('/staff/batches/<int:batch_id>',
                            methods=['PATCH', 'DELETE'])
def update_batch(batch_id):
    admin, is_platform, err = _staff()
    if err:
        return err
    batch = LasakBatch.query.get(batch_id)
    if not batch:
        return _err('Batch not found', 404)
    if request.method == 'DELETE':
        LasakBatchStudent.query.filter_by(batch_id=batch.id).delete()
        LasakBatchTopic.query.filter_by(batch_id=batch.id).delete()
        db.session.delete(batch)
        db.session.commit()
        return jsonify({'deleted': True})
    data = request.get_json(silent=True) or {}
    if data.get('name'):
        batch.name = str(data['name'])[:160]
    if data.get('description') is not None:
        batch.description = data['description']
    if data.get('status') in ('active', 'closed'):
        batch.status = data['status']
    for sid in data.get('student_ids') or []:
        if not LasakBatchStudent.query.filter_by(
                batch_id=batch.id, student_id=int(sid)).first():
            db.session.add(LasakBatchStudent(
                batch_id=batch.id, student_id=int(sid)))
    for tid in data.get('topic_ids') or []:
        if not LasakBatchTopic.query.filter_by(
                batch_id=batch.id, topic_id=int(tid)).first():
            db.session.add(LasakBatchTopic(
                batch_id=batch.id, topic_id=int(tid)))
    db.session.commit()
    return jsonify({'batch': _batch_dict(batch)})


# ------------------------------------------------------- staff topic control
@lasak_increment15_bp.route('/staff/topics/<int:topic_id>',
                            methods=['PATCH'])
def update_topic(topic_id):
    admin, is_platform, err = _staff()
    if err:
        return err
    topic = LasakTopic.query.get(topic_id)
    if not topic:
        return _err('Topic not found', 404)
    data = request.get_json(silent=True) or {}
    if data.get('status') in ('published', 'closed', 'draft'):
        topic.status = data['status']
    if data.get('passing_score') is not None:
        topic.passing_score = max(0, min(100, int(data['passing_score'])))
    if data.get('simulation_enabled') is not None:
        topic.simulation_enabled = bool(data['simulation_enabled'])
    if data.get('unlock_override') is not None:
        topic.unlock_override = bool(data['unlock_override'])
    if data.get('title'):
        topic.title = str(data['title'])[:200]
    db.session.commit()
    return jsonify({'topic': {
        'id': topic.id, 'title': topic.title, 'status': topic.status,
        'passingScore': topic.passing_score,
        'simulationEnabled': topic.simulation_enabled,
        'unlockOverride': topic.unlock_override}})


# ------------------------------------------------------------ assignment fields
@lasak_increment15_bp.route('/staff/assignments', methods=['POST'])
def create_assignment():
    admin, is_platform, err = _staff()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    module = LasakModule.query.get(data.get('module_id') or 0)
    if not module or not str(data.get('title') or '').strip():
        return _err('module_id and title are required', 400)
    difficulty = data.get('difficulty') or 'intermediate'
    atype = data.get('assignment_type') or 'staff'
    if difficulty not in DIFFICULTIES or atype not in ASSIGNMENT_TYPES:
        return _err('Invalid difficulty or assignment_type', 400)
    from datetime import datetime
    due = None
    if data.get('deadline'):
        try:
            due = datetime.fromisoformat(
                str(data['deadline']).replace('Z', '+00:00')
            ).replace(tzinfo=None)
        except ValueError:
            return _err('deadline must be ISO date/time', 400)
    assignment = LasakAssignment(
        module_id=module.id, title=str(data['title'])[:200],
        instructions=data.get('instructions'),
        difficulty=difficulty, assignment_type=atype, due_at=due,
        deliverables=data.get('deliverables') or [],
        rubric=data.get('rubric') or [
            {'criterion': 'Completion', 'points': 100,
             'description': 'All deliverables submitted'}],
        xp_reward=int(data.get('xp_reward') or 50),
        status='published', content_status='draft')
    db.session.add(assignment)
    db.session.commit()
    return jsonify({'assignment': {
        'id': assignment.id, 'title': assignment.title,
        'difficulty': assignment.difficulty,
        'assignmentType': assignment.assignment_type,
        'deadline': assignment.due_at.isoformat()
        if assignment.due_at else None,
        'deliverables': assignment.deliverables}}), 201


# --------------------------------------------------------------- lab drafts
@lasak_increment15_bp.route('/labs/<identifier>/draft',
                            methods=['GET', 'PUT', 'DELETE'])
def lab_draft(identifier):
    student, err = _student()
    if err:
        return err
    from lasak_labs_service import resolve_lab
    lab = resolve_lab(identifier)
    if not lab:
        return _err('Lab not found', 404)
    draft = LasakLabDraft.query.filter_by(
        student_id=student.id, lab_id=lab.id).first()
    if request.method == 'GET':
        return jsonify({'draft': None if not draft else {
            'answers': draft.answers or {},
            'difficulty': draft.difficulty,
            'updatedAt': draft.updated_at.isoformat()}})
    if request.method == 'DELETE':
        if draft:
            db.session.delete(draft)
            db.session.commit()
        return jsonify({'deleted': True})
    data = request.get_json(silent=True) or {}
    answers = data.get('answers')
    if not isinstance(answers, dict):
        return _err('answers object is required', 400)
    difficulty = data.get('difficulty') or 'intermediate'
    if difficulty not in DIFFICULTIES:
        return _err('Invalid difficulty', 400)
    if draft is None:
        draft = LasakLabDraft(student_id=student.id, lab_id=lab.id)
        db.session.add(draft)
    draft.answers = answers
    draft.difficulty = difficulty
    db.session.commit()
    return jsonify({'draft': {'answers': draft.answers,
                              'difficulty': draft.difficulty,
                              'updatedAt': draft.updated_at.isoformat()}})
