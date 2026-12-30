"""LASAK Increment 17 pilot-readiness APIs.

- GET /admin/pilot-checklist — platform admin only. Honest live
  status: DB dialect/persistence, storage backend, AI configured,
  SMTP configured, content verified %, lesson videos, backups,
  admin/student/staff counts. Booleans/counts only, never secrets.
- POST /trainer/modules/<id>/bulk-verify {action: verify|publish,
  note?} — trainer/platform-admin. verify: draft->verified for every
  content item in the module; publish: verified->published (draft
  items are skipped, never auto-verified+published in one step).
  Version snapshot per changed item + one audit row.
Trainer summary counts + CSV/JSON export already exist
(GET /trainer/progress, GET /trainer/export, Increment 8).
"""
import os
from datetime import datetime

from flask import Blueprint, jsonify, request
from sqlalchemy import inspect as sa_inspect

from authz import current_identity, current_role, current_user_id, \
    is_admin_role
from lasak_activity_models import LasakActivity, LasakActivityQuestion, \
    LasakAssignment
from lasak_demo import demo_enabled
from lasak_email import email_notifications_enabled, smtp_configured
from lasak_models import LasakLesson, LasakModule, LasakTopic
from models import Admin, Student, db
from routes.lasak_increment8 import _KINDS, _actor_id, _audit, \
    _context, _error, _record_version, _snapshot, _trainer_or_error, \
    _verification_counts

lasak_increment17_bp = Blueprint('lasak_increment17', __name__)


def _admin_or_error():
    if current_identity() is None:
        return _error('Authentication required', 401)
    if not is_admin_role(current_role()):
        return _error('Admin access required', 403)
    admin = Admin.query.get(current_user_id())
    if admin is not None and admin.is_active is False:
        return _error('Account is inactive', 403)
    return None


def _content_rows():
    return (LasakLesson.query.all() + LasakActivity.query.all()
            + LasakActivityQuestion.query.all()
            + LasakAssignment.query.all())


@lasak_increment17_bp.route('/admin/pilot-checklist', methods=['GET'])
def pilot_checklist():
    err = _admin_or_error()
    if err:
        return err
    dialect = db.engine.dialect.name
    db_url = str(db.engine.url)
    ephemeral_sqlite = dialect == 'sqlite' and (
        '/tmp/' in db_url or ':memory:' in db_url)
    storage = (os.environ.get('STORAGE_BACKEND') or 'local').lower()
    ai_configured = bool((os.environ.get('GROQ_API_KEY') or '').strip())
    smtp = smtp_configured()
    counts = _verification_counts(_content_rows())
    watch_lessons = LasakLesson.query.filter_by(kind='watch').all()
    videos = sum(1 for lesson in watch_lessons
                 if (lesson.video_url or '').strip())
    backup_dir = os.environ.get('LASAK_BACKUP_DIR') or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'backups')
    archives = []
    if os.path.isdir(backup_dir):
        archives = sorted(
            (f for f in os.listdir(backup_dir)
             if f.startswith('lasak-')),
            reverse=True)
    admins = Admin.query.filter(
        Admin.role.in_(['admin', 'superadmin'])).count()
    checks = [
        {'key': 'database', 'label': 'Database',
         'status': 'warn' if ephemeral_sqlite else 'pass',
         'detail': f'{dialect}'
                   + (' on ephemeral storage — data resets on '
                      'restart; use Postgres for a real pilot'
                      if ephemeral_sqlite else '')},
        {'key': 'storage', 'label': 'Upload storage',
         'status': 'pass' if storage == 's3' else 'warn',
         'detail': storage + ('' if storage == 's3' else
                              ' disk — uploads lost on redeploy '
                              'unless the disk is persistent')},
        {'key': 'ai', 'label': 'AI tutor configured',
         'status': 'pass' if ai_configured else 'warn',
         'detail': 'GROQ_API_KEY set' if ai_configured else
                   'GROQ_API_KEY not set — tutor shows '
                   'not-configured, labs still work'},
        {'key': 'smtp', 'label': 'SMTP email',
         'status': 'pass' if smtp else 'warn',
         'detail': ('configured; notification emails '
                    + ('on' if email_notifications_enabled()
                       else 'off (LASAK_EMAIL_NOTIFICATIONS)'))
                   if smtp else
                   'not configured — password reset links are '
                   'logged only, no notification emails'},
        {'key': 'content', 'label': 'Content verified',
         'status': 'pass' if counts['percentVerified'] >= 100
                   else 'warn',
         'detail': f"{counts['percentVerified']}% verified or "
                   f"published ({counts['verifiedOrPublished']}/"
                   f"{counts['total']}); remainder is draft "
                   'pending trainer verification'},
        {'key': 'videos', 'label': 'Lesson videos',
         'status': 'pass' if watch_lessons
                   and videos == len(watch_lessons) else 'warn',
         'detail': f'{videos}/{len(watch_lessons)} watch lessons '
                   'have a video'},
        {'key': 'backups', 'label': 'Backups',
         'status': 'pass' if archives else 'warn',
         'detail': f'{len(archives)} archive(s)'
                   + (f', latest {archives[0]}' if archives else
                      ' — create one from Admin → Backups')},
        {'key': 'demo_accounts', 'label': 'Demo accounts disabled',
         'status': 'warn' if demo_enabled()
                   else 'pass',
         'detail': 'LASAK_DEMO_ACCOUNTS is ON — one-tap demo '
                   'student/staff/admin login is enabled; disable it '
                   'and delete demo rows before a real pilot'
                   if demo_enabled()
                   else 'LASAK_DEMO_ACCOUNTS off'},
        {'key': 'admin', 'label': 'Platform admin exists',
         'status': 'pass' if admins else 'fail',
         'detail': f'{admins} admin account(s); bootstrap via '
                   'LASAK_ADMIN_EMAIL/PASSWORD on seed'},
    ]
    return jsonify({
        'simulated': False,
        'generatedAt': datetime.utcnow().isoformat(),
        'database': {'dialect': dialect,
                     'ephemeral': ephemeral_sqlite},
        'storageBackend': storage,
        'aiConfigured': ai_configured,
        'smtpConfigured': smtp,
        'emailNotificationsEnabled': email_notifications_enabled(),
        'content': counts,
        'videos': {'withVideo': videos,
                   'watchLessons': len(watch_lessons)},
        'backups': {'archives': len(archives),
                    'latest': archives[0] if archives else None},
        'people': {
            'admins': admins,
            'staff': Admin.query.filter(
                Admin.role.notin_(['admin', 'superadmin'])).count(),
            'students': Student.query.count(),
        },
        'modules': LasakModule.query.count(),
        'topics': LasakTopic.query.count(),
        'checks': checks,
        'ready': all(c['status'] != 'fail' for c in checks),
    })


@lasak_increment17_bp.route(
    '/trainer/modules/<int:module_id>/bulk-verify', methods=['POST'])
def trainer_bulk_verify(module_id):
    admin, _is_admin, err = _trainer_or_error()
    if err:
        return err
    module = LasakModule.query.get(module_id)
    if not module:
        return _error('Module not found', 404)
    data = request.get_json(silent=True) or {}
    action = data.get('action') or 'verify'
    if action not in ('verify', 'publish'):
        return _error('action must be verify or publish', 400)
    note = data.get('note')
    if note is not None and (not isinstance(note, str)
                             or len(note) > 2000):
        return _error('note must be text up to 2000 characters', 400)
    source, target = (('draft', 'verified') if action == 'verify'
                      else ('verified', 'published'))
    topics = {t.id: t for t in LasakTopic.query.all()}
    modules = {m.id: m for m in LasakModule.query.all()}
    activities = {a.id: a for a in LasakActivity.query.all()}
    changed, skipped = {}, 0
    for kind, (model, _entity) in _KINDS.items():
        changed[kind] = 0
        for row in model.query.order_by(model.id).all():
            row_module, _t, _a = _context(kind, row, topics, modules,
                                          activities)
            if not row_module or row_module.id != module_id:
                continue
            if row.content_status != source:
                skipped += 1
                continue
            before = _snapshot(kind, row)
            row.content_status = target
            if action == 'publish' and hasattr(row, 'status'):
                row.status = 'published'
            if row.verified_by is None:
                row.verified_by = _actor_id(admin)
                row.verified_at = datetime.utcnow()
            if note:
                row.verification_note = note.strip()
            if hasattr(row, 'updated_at'):
                row.updated_at = datetime.utcnow()
            _record_version(kind, row, before, _actor_id(admin),
                            note or f'bulk {action}: {source} -> '
                                    f'{target} (module '
                                    f'{module.code})')
            changed[kind] += 1
    total_changed = sum(changed.values())
    _audit(admin, f'trainer.module.bulk_{action}', 'lasak_module',
           module.id, {'moduleCode': module.code, 'changed': changed,
                       'totalChanged': total_changed,
                       'skipped': skipped, 'note': note})
    db.session.commit()
    return jsonify({
        'simulated': False, 'moduleId': module.id,
        'moduleCode': module.code, 'action': action,
        'changed': changed, 'totalChanged': total_changed,
        'skipped': skipped,
    })
