"""Guide alignment: seeded content covers the supplied Student
Learning Guide (Modules 01-18) — titles, subtopics, AI Agent
Connection, Key Takeaways, Student Task. Draft until trainer verifies.
"""
import pytest

GUIDE_TITLES = {
    1: 'Digital Marketing Fundamentals',
    2: 'Website & Landing Page Marketing',
    3: 'Search Engine Optimization (SEO)',
    4: 'Content Marketing',
    5: 'Social Media Marketing',
    6: 'Google Ads & Paid Search',
    7: 'Meta Ads & Social Media Advertising',
    8: 'Email, WhatsApp & Lead Marketing',
    9: 'GA4 & Marketing Analytics',
    10: 'AI Fundamentals for Marketers',
    11: 'Prompt Engineering for Marketing',
    12: 'AI Agent Fundamentals',
    13: 'AI Agents for Digital Marketing',
    14: 'AI Agent Workflow Automation',
    15: 'AI Agent for Marketing Analytics & Reporting',
    16: 'AI Agent for CRM & Lead Management',
    17: 'AI Agent Security & Responsible Automation',
    18: 'Final Capstone: AI-Powered Digital Marketing Agent',
}


@pytest.fixture(scope='session')
def seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def test_guide_data_complete():
    from lasak_content.guide_alignment import GUIDE_MODULES
    assert sorted(GUIDE_MODULES) == list(range(1, 19))
    assert sum(len(g['subtopics']) for g in GUIDE_MODULES.values()) == 210
    for number, guide in GUIDE_MODULES.items():
        assert guide['title'] == GUIDE_TITLES[number]
        assert guide['subtopics'] and guide['takeaways']
        assert len(guide['ai_connection']) > 100
        assert 'Scenario:' in guide['student_task']


def test_seed_module_titles_match_guide(app, seeded):
    from lasak_models import LasakModule
    with app.app_context():
        modules = {m.number: m for m in LasakModule.query.all()
                   if 1 <= m.number <= 18}
        assert sorted(modules) == list(range(1, 19))
        for number, title in GUIDE_TITLES.items():
            assert modules[number].title == title


def test_every_learn_lesson_covers_guide_module(app, seeded):
    from lasak_content.guide_alignment import GUIDE_MODULES
    from lasak_models import LasakLesson, LasakModule, LasakTopic
    with app.app_context():
        modules = {m.id: m.number for m in LasakModule.query.all()}
        topics = {t.id: t for t in LasakTopic.query.all()}
        learn = LasakLesson.query.filter_by(kind='learn').all()
        assert len(learn) == 63
        for lesson in learn:
            number = modules[topics[lesson.topic_id].module_id]
            guide = GUIDE_MODULES[number]
            body = lesson.body_md or ''
            assert 'From the Student Learning Guide' in body
            assert guide['subtopics'][0] in body
            assert guide['subtopics'][-1] in body
            assert 'AI Agent Connection' in body
            assert 'Guide key takeaways' in body
            assert 'Student Task (practice brand)' in body
            assert lesson.content_status == 'draft'


def test_assignments_include_guide_student_task(app, seeded):
    from lasak_activity_models import LasakAssignment
    with app.app_context():
        assignments = LasakAssignment.query.all()
        assert len(assignments) >= 18
        with_task = [a for a in assignments
                     if 'Guide Student Task' in (a.instructions or '')]
        assert len(with_task) >= 18
        assert all(a.content_status == 'draft' for a in with_task)
