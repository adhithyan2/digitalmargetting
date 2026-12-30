"""Env-gated demo accounts + student onboarding state (Increment 20).

Demo accounts exist ONLY when LASAK_DEMO_ACCOUNTS=true (free demo
deploy). Password from LASAK_DEMO_PASSWORD, else the documented demo
default below — acceptable only because the flag is off by default and
the pilot checklist warns (never passes) while it is on. Disable the
flag (and delete the demo rows) before a real pilot.
"""
import os

from models import Admin, College, Student, db

DEMO_DEFAULT_PASSWORD = 'lasak-demo-2026'
DEMO_ACCOUNTS = [
    {'role': 'student', 'label': 'Demo Student',
     'email': 'demo.student@lasak.edu', 'name': 'Demo Student'},
    {'role': 'staff', 'label': 'Demo Staff',
     'email': 'demo.staff@lasak.edu', 'name': 'Demo Staff'},
    {'role': 'admin', 'label': 'Demo Admin',
     'email': 'demo.admin@lasak.edu', 'name': 'Demo Admin'},
]


def demo_enabled(env=None):
    env = os.environ if env is None else env
    return (env.get('LASAK_DEMO_ACCOUNTS') or '').strip().lower() in (
        'true', '1', 'yes')


DEMO_STUDENT_EMAIL = 'demo.student@lasak.edu'


def is_demo_student(student, env=None):
    """True only for the labelled demo student while demo accounts are
    enabled. That account gets every module/topic/lab/simulation
    unlocked so the whole platform can be tested end to end; normal
    students keep sequential unlocking. Turning the flag off (real
    pilot) immediately restores normal locking for this account too."""
    if student is None or not demo_enabled(env):
        return False
    email = (getattr(student, 'email', '') or '').strip().lower()
    return email == DEMO_STUDENT_EMAIL


def demo_password(env=None):
    env = os.environ if env is None else env
    return env.get('LASAK_DEMO_PASSWORD') or DEMO_DEFAULT_PASSWORD


def ensure_demo_accounts(env=None):
    """Idempotent. Creates/refreshes the three labelled demo accounts
    (password reset to env/default each seed so one-tap login always
    works on the demo deploy). No-op when the flag is off."""
    if not demo_enabled(env):
        return {'status': 'disabled'}
    password = demo_password(env)
    college = College.query.filter_by(code='LASAK').first()
    results = {}
    for acct in DEMO_ACCOUNTS:
        if acct['role'] == 'student':
            row = Student.query.filter_by(email=acct['email']).first()
            created = row is None
            if created:
                row = Student(email=acct['email'], role='student')
                db.session.add(row)
            row.name = acct['name']
            row.role = 'student'
            row.status = 'active'
            if college:
                row.college_id = college.id
                row.college_name = college.name
                row.department = row.department or 'Digital Marketing'
                row.department_name = row.department
        else:
            row = Admin.query.filter_by(email=acct['email']).first()
            created = row is None
            if created:
                row = Admin(email=acct['email'],
                            username=acct['email'].split('@')[0])
                db.session.add(row)
            row.name = acct['name']
            row.role = acct['role']
            row.is_active = True
        row.set_password(password)
        results[acct['role']] = 'created' if created else 'refreshed'
    db.session.commit()
    return {'status': 'enabled', 'accounts': results}


def onboarding_state(student):
    """4-step first-login checklist from real DB state."""
    from lasak_increment4_models import LasakSetting
    from lasak_labs_models import LasakLabAttempt, LasakPracticeBrand
    from lasak_models import LasakModule, LasakTopic, LasakTopicProgress
    from lasak_tools_models import LasakToolState

    brand = LasakPracticeBrand.query.filter_by(
        student_id=student.id).first()
    module01 = LasakModule.query.filter_by(number=1).first()
    module01_started = False
    if module01:
        topic_ids = [t.id for t in LasakTopic.query.filter_by(
            module_id=module01.id).all()]
        if topic_ids:
            module01_started = LasakTopicProgress.query.filter(
                LasakTopicProgress.student_id == student.id,
                LasakTopicProgress.topic_id.in_(topic_ids),
            ).first() is not None
    lab_done = LasakLabAttempt.query.filter_by(
        student_id=student.id).first() is not None
    tools_done = LasakToolState.query.filter_by(
        student_id=student.id).first() is not None
    dismissed_row = LasakSetting.query.filter_by(
        key=f'onboarding_dismissed:{student.id}').first()
    steps = [
        {'key': 'practice_brand', 'label': 'Set your practice brand',
         'hint': 'Pick a business you will market through the course.',
         'done': bool(brand and (brand.name or '').strip()),
         'path': '/map'},
        {'key': 'module_01', 'label': 'Open Module 01',
         'hint': 'Start Digital Marketing Fundamentals.',
         'done': module01_started,
         'path': f'/learn/{module01.id}' if module01 else '/map'},
        {'key': 'topic_lab', 'label': 'Try a topic lab',
         'hint': 'Do a real-world task simulation and earn XP.',
         'done': lab_done, 'path': '/simulations'},
        {'key': 'tools_hub', 'label': 'Visit the Tools Hub',
         'hint': 'Explore 31 simulated marketing tools; save any workspace.',
         'done': tools_done, 'path': '/tools'},
    ]
    completed = sum(1 for s in steps if s['done'])
    return {
        'steps': steps,
        'completed': completed,
        'total': len(steps),
        'allDone': completed == len(steps),
        'dismissed': bool(dismissed_row and dismissed_row.value),
    }


def dismiss_onboarding(student):
    from lasak_increment4_models import LasakSetting
    key = f'onboarding_dismissed:{student.id}'
    row = LasakSetting.query.filter_by(key=key).first()
    if row is None:
        row = LasakSetting(key=key)
        db.session.add(row)
    row.value = True
    db.session.commit()
    return onboarding_state(student)
