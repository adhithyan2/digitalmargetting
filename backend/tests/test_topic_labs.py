"""Tests for LASAK Topic Simulator Labs & Practice Brand (Modules 01-03)."""
import itertools

import pytest

from conftest import auth_header, isolated_test_database_uri

_counter = itertools.count(1)


@pytest.fixture(scope='session')
def labs_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def _make_student(app, name='Lab Student'):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name=name, email=f'labstudent{n}@example.test', role='student')
        s.set_password('lab-test-password')
        db.session.add(s)
        db.session.commit()
        return s.id, generate_token(s.id, 'student')


def _complete_module(client, token, module_number):
    headers = auth_header(token)
    data = client.get('/api/lasak/course/map', headers=headers).get_json()
    modules = [m for p in data['phases'] for m in p['modules']]
    target = next(m for m in modules if m['number'] == module_number)
    for topic in target['topics']:
        for step in ('learn', 'watch', 'explore', 'practice', 'challenge', 'results'):
            resp = client.post(
                f"/api/lasak/topics/{topic['id']}/steps/{step}/complete",
                json={}, headers=headers)
            assert resp.status_code == 200, resp.get_json()


def _complete_topic(client, token, module_number, topic_index):
    headers = auth_header(token)
    data = client.get('/api/lasak/course/map', headers=headers).get_json()
    modules = [m for p in data['phases'] for m in p['modules']]
    target = next(m for m in modules if m['number'] == module_number)
    topic = target['topics'][topic_index]
    for step in ('learn', 'watch', 'explore', 'practice', 'challenge', 'results'):
        resp = client.post(
            f"/api/lasak/topics/{topic['id']}/steps/{step}/complete",
            json={}, headers=headers)
        assert resp.status_code == 200, resp.get_json()


def test_seed_idempotency_and_coverage_m01_m09(app, labs_seeded):
    from lasak_labs_models import LAB_TYPES, LasakTopicLab
    from lasak_labs_service import seed_topic_labs
    from lasak_models import LasakModule

    assert labs_seeded['topicLabs'] >= 38
    with app.app_context():
        again = seed_topic_labs()
        assert again['topicLabs'] == labs_seeded['topicLabs']
        assert again['topicLabsCreated'] == 0
        assert again['topicLabsSkipped'] == 0

        # Every topic in Modules 01-09 has at least one published draft lab.
        for mod_num in (1, 2, 3, 4, 5, 6, 7, 8, 9):
            mod = LasakModule.query.filter_by(number=mod_num).first()
            assert mod is not None
            for topic in mod.topics:
                count = LasakTopicLab.query.filter_by(
                    topic_id=topic.id, status='published').count()
                assert count >= 1, f'Missing lab for M{mod_num:02d} {topic.title}'

        # All 7 lab types are represented.
        types_present = {l.lab_type for l in LasakTopicLab.query.all()}
        assert set(LAB_TYPES) == types_present
        assert all(l.content_status == 'draft' for l in LasakTopicLab.query.all())


def test_practice_brand_crud_validation_and_isolation(app, client, labs_seeded):
    _, tok_a = _make_student(app, 'Alice Brand')
    _, tok_b = _make_student(app, 'Bob Brand')

    # Anon rejected
    assert client.get('/api/lasak/practice-brand').status_code == 401
    assert client.put('/api/lasak/practice-brand', json={}).status_code == 401

    # Initially null
    assert client.get('/api/lasak/practice-brand', headers=auth_header(tok_a)).get_json()['brand'] is None

    # Missing required field fails validation
    bad = client.put('/api/lasak/practice-brand', json={'name': 'Only Name'}, headers=auth_header(tok_a))
    assert bad.status_code == 400

    # Save brand for Alice
    res = client.put('/api/lasak/practice-brand', json={
        'name': 'Kovai Roasters',
        'businessType': 'Specialty coffee cafe',
        'city': 'Coimbatore',
        'audience': 'college students and remote workers',
        'offer': 'Free pour-over with first brunch',
        'priceRange': '₹180–₹450',
    }, headers=auth_header(tok_a))
    assert res.status_code == 200
    assert res.get_json()['brand']['name'] == 'Kovai Roasters'

    # Bob still has no brand (strict per-student isolation)
    bob_brand = client.get('/api/lasak/practice-brand', headers=auth_header(tok_b)).get_json()['brand']
    assert bob_brand is None

    # Alice's brand personalizes her lab brief with zero leftover placeholders
    lab = client.get('/api/lasak/labs/m01-ecosystem-channel-builder',
                     headers=auth_header(tok_a)).get_json()['lab']
    assert 'Kovai Roasters' in lab['scenarioBrief']
    assert 'Coimbatore' in lab['scenarioBrief']
    for placeholder in ('{brand}', '{city}', '{business_type}', '{audience}', '{offer}'):
        assert placeholder not in lab['scenarioBrief']

    # Alice can edit her brand
    upd = client.put('/api/lasak/practice-brand', json={
        'name': 'Kovai Roasters Express',
        'businessType': 'Coffee kiosk',
        'city': 'Madurai',
        'audience': 'commuters',
    }, headers=auth_header(tok_a))
    assert upd.status_code == 200
    assert upd.get_json()['brand']['city'] == 'Madurai'


def test_scoring_key_never_leaked_and_authz(app, client, seeded, labs_seeded):
    _, tok_a = _make_student(app, 'Alice Auth')
    _, tok_b = _make_student(app, 'Bob Auth')

    # Unauthenticated
    assert client.get('/api/lasak/labs').status_code == 401
    assert client.get('/api/lasak/labs/m01-ecosystem-channel-builder').status_code == 401
    assert client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                       json={'submission': {}}).status_code == 401

    # Staff/admin rejected on student lab endpoints
    assert client.get('/api/lasak/labs', headers=auth_header(seeded['admin_token'])).status_code == 403
    assert client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                       json={'submission': {}},
                       headers=auth_header(seeded['faculty_token'])).status_code == 403

    # Detail response never exposes scoring_key
    resp = client.get('/api/lasak/labs/m01-ecosystem-channel-builder',
                      headers=auth_header(tok_a))
    assert resp.status_code == 200
    text = resp.get_data(as_text=True)
    assert 'scoring_key' not in text
    assert 'scoringKey' not in text

    # Alice submits an attempt; Bob cannot read Alice's attempt
    sub = client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                      json={'submission': {'buyer_model': 'b2c'}},
                      headers=auth_header(tok_a))
    assert sub.status_code == 201
    attempt_id = sub.get_json()['attempt']['id']
    assert client.get(f'/api/lasak/labs/attempts/{attempt_id}',
                      headers=auth_header(tok_a)).status_code == 200
    assert client.get(f'/api/lasak/labs/attempts/{attempt_id}',
                      headers=auth_header(tok_b)).status_code == 404
    # Admin can inspect student attempt
    assert client.get(f'/api/lasak/labs/attempts/{attempt_id}',
                      headers=auth_header(seeded['admin_token'])).status_code == 200


def test_deterministic_scoring_and_xp_improvement_delta_no_double_xp(app, client, labs_seeded):
    from lasak_service import xp_total

    sid, token = _make_student(app, 'Delta XP Student')
    headers = auth_header(token)

    partial_submission = {
        'media_map': {
            'website': 'owned',
            'search_ad': 'paid',
            'customer_review': 'paid',   # wrong
            'email_list': 'paid',        # wrong
        },
        'buyer_model': 'b2c',
        'ctr_pct': 3.0,
        'cpa_inr': 999,                  # wrong
        'ecosystem_advantage': 'free',   # wrong
    }
    perfect_submission = {
        'media_map': {
            'website': 'owned',
            'search_ad': 'paid',
            'customer_review': 'earned',
            'email_list': 'owned',
        },
        'buyer_model': 'b2c',
        'ctr_pct': 3.0,
        'cpa_inr': 300,
        'ecosystem_advantage': 'measurable',
    }

    # Client tries to spoof score, xp, and student_id — must be ignored!
    r1 = client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                     json={'submission': partial_submission, 'score': 100,
                           'xp': 99999, 'student_id': 999999},
                     headers=headers)
    assert r1.status_code == 201
    d1 = r1.get_json()
    assert d1['attempt']['studentId'] == sid
    assert 0 < d1['attempt']['score'] < 100
    assert d1['xpAwarded'] > 0
    first_score = d1['attempt']['score']
    first_xp = d1['xpAwarded']

    # Determinism: exact same submission produces exact same score & rubric,
    # and awards ZERO extra XP (no double XP).
    r2 = client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                     json={'submission': partial_submission},
                     headers=headers)
    assert r2.status_code == 201
    d2 = r2.get_json()
    assert d2['attempt']['score'] == first_score
    assert d2['attempt']['rubric'] == d1['attempt']['rubric']
    assert d2['attempt']['simulatedMetrics'] == d1['attempt']['simulatedMetrics']
    assert d2['xpAwarded'] == 0
    assert d2['xpEarnedTotal'] == first_xp

    # Lower score awards ZERO XP.
    r_low = client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                        json={'submission': {}},
                        headers=headers)
    assert r_low.status_code == 201
    assert r_low.get_json()['attempt']['score'] == 0
    assert r_low.get_json()['xpAwarded'] == 0

    # Improving to 100% awards ONLY the improvement delta!
    r3 = client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                     json={'submission': perfect_submission},
                     headers=headers)
    assert r3.status_code == 201
    d3 = r3.get_json()
    assert d3['attempt']['score'] == 100.0
    assert d3['attempt']['passed'] is True
    assert d3['xpAwarded'] == d3['xpMax'] - first_xp
    assert d3['xpEarnedTotal'] == d3['xpMax']

    # Repeating perfect submission awards 0 XP.
    r4 = client.post('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                     json={'submission': perfect_submission},
                     headers=headers)
    assert r4.get_json()['xpAwarded'] == 0

    with app.app_context():
        assert xp_total(sid) == d3['xpMax']

    # Attempt history reflects all 5 tries and bestScore 100.0.
    hist = client.get('/api/lasak/labs/m01-ecosystem-channel-builder/attempts',
                      headers=headers).get_json()
    assert len(hist['attempts']) == 5
    assert hist['bestScore'] == 100.0


def test_lock_rules_enforced_until_unlocked(app, client, labs_seeded):
    _, token = _make_student(app, 'Lock Tester')
    headers = auth_header(token)

    # Fresh student: Module 01 topic 1 lab is unlocked; Module 02/03 labs are locked.
    listing = client.get('/api/lasak/labs', headers=headers).get_json()['labs']
    by_slug = {l['slug']: l for l in listing}
    assert by_slug['m01-ecosystem-channel-builder']['locked'] is False
    assert by_slug['m01-funnel-mapper-leak-finder']['locked'] is True
    assert by_slug['m02-landing-page-fixer']['locked'] is True
    assert by_slug['m03-onpage-seo-ranking-sim']['locked'] is True

    # Direct GET / preview / POST on locked labs return 403.
    assert client.get('/api/lasak/labs/m02-landing-page-fixer', headers=headers).status_code == 403
    assert client.post('/api/lasak/labs/m02-landing-page-fixer/preview',
                       json={'inputs': {}}, headers=headers).status_code == 403
    assert client.post('/api/lasak/labs/m02-landing-page-fixer/attempts',
                       json={'submission': {}}, headers=headers).status_code == 403

    # Completing topic 1 of M01 unlocks topic 2 (Funnel Mapper).
    _complete_topic(client, token, 1, 0)
    assert client.get('/api/lasak/labs/m01-funnel-mapper-leak-finder',
                      headers=headers).status_code == 200

    # Completing all of Module 01 unlocks Module 02's first lab (Landing Page Fixer).
    _complete_module(client, token, 1)
    assert client.get('/api/lasak/labs/m02-landing-page-fixer',
                      headers=headers).status_code == 200
    assert client.get('/api/lasak/labs/m03-onpage-seo-ranking-sim',
                      headers=headers).status_code == 403


def test_seo_live_preview_and_scoring(app, client, labs_seeded):
    from lasak_labs_engine import score_submission, simulate_preview
    from lasak_labs_models import LasakTopicLab

    with app.app_context():
        lab = LasakTopicLab.query.filter_by(slug='m03-onpage-seo-ranking-sim').first()
        assert lab is not None
        weak = simulate_preview(lab, {'title_tag': 'Home', 'meta_description': '', 'url_slug': 'page?id=4'}, None)
        strong_inputs = {
            'primary_keyword': 'specialty coffee coimbatore',
            'title_tag': 'Specialty Coffee Coimbatore | Fresh Brews - BrewBox',
            'meta_description': 'Visit BrewBox Cafe for fresh specialty coffee in Coimbatore. Enjoy single-estate roasts, cozy seating and claim a free filter coffee today!',
            'url_slug': 'specialty-coffee-coimbatore',
            'h1': 'Fresh Specialty Coffee in Coimbatore',
            'faq_answer': (
                'BrewBox Cafe serves fresh single-estate specialty coffee in Coimbatore daily '
                'from 8 AM to 10 PM. Every batch is roasted in small quantities each week so '
                'students and remote workers enjoy smooth filter coffee, espresso drinks, fast '
                'Wi-Fi and transparent pricing under ₹450.'
            ),
            'geo_choice': 'original_authority',
        }
        strong = simulate_preview(lab, strong_inputs, None)
        assert strong['previewKind'] == 'seo_serp'
        assert strong['simulated'] is True
        weak_clicks = next(m['value'] for m in weak['metrics'] if m['key'] == 'est_clicks')
        strong_clicks = next(m['value'] for m in strong['metrics'] if m['key'] == 'est_clicks')
        assert strong_clicks > weak_clicks

        s1 = score_submission(lab, strong_inputs, None)
        s2 = score_submission(lab, strong_inputs, None)
        assert s1 == s2
        assert s1['score'] >= 90
        assert s1['passed'] is True


def test_demo_cohort_seeds_practice_brands(tmp_path):
    from app import create_app
    from lasak_labs_models import LasakPracticeBrand
    from lasak_service import seed_lasak
    from scripts.seed_demo_cohort import seed_demo_cohort

    uri = isolated_test_database_uri('demo_brand', f"sqlite:///{tmp_path / 'demo_brand.db'}")
    flask_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': uri,
        'AUTH_RATE_LIMIT_ENABLED': False,
    })
    with flask_app.app_context():
        seed_lasak()
        seed_demo_cohort(students=3, environ={'LASAK_DEMO_PASSWORD': 'demo-pass-123'}, out=lambda *a: None)
        assert LasakPracticeBrand.query.count() == 3
        # Idempotent re-run
        seed_demo_cohort(students=3, environ={'LASAK_DEMO_PASSWORD': 'demo-pass-123'}, out=lambda *a: None)
        assert LasakPracticeBrand.query.count() == 3


def test_migration_0011_topic_labs(tmp_path, monkeypatch):
    import os
    from alembic import command
    from alembic.config import Config as AlembicConfig
    from sqlalchemy import create_engine, inspect

    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    uri = isolated_test_database_uri('migration_0011', f"sqlite:///{tmp_path / 'mig11.db'}")
    monkeypatch.setenv('DATABASE_URL', uri)
    cfg = AlembicConfig(os.path.join(backend_dir, 'alembic.ini'))
    command.upgrade(cfg, 'head')
    engine = create_engine(uri)
    tables = set(inspect(engine).get_table_names())
    assert {'lasak_practice_brands', 'lasak_topic_labs', 'lasak_lab_attempts'} <= tables

    command.downgrade(cfg, '0010_unique_constraints')
    tables_after = set(inspect(engine).get_table_names())
    assert not ({'lasak_practice_brands', 'lasak_topic_labs', 'lasak_lab_attempts'} & tables_after)

    command.upgrade(cfg, 'head')
    assert {'lasak_practice_brands', 'lasak_topic_labs', 'lasak_lab_attempts'} <= set(
        inspect(engine).get_table_names())
    engine.dispose()


def test_all_38_labs_have_valid_scoring_keys_and_no_leftover_placeholders(app, labs_seeded):
    from lasak_labs_engine import personalize, score_submission, simulate_preview
    from lasak_labs_models import LasakTopicLab

    valid_brand = {
        'name': 'BrewBox Cafe',
        'business_type': 'Specialty cafe',
        'city': 'Coimbatore',
        'audience': 'college students and IT pros',
        'offer': 'Free filter coffee with first brunch',
        'price_range': '₹180–₹450',
    }
    placeholders = ('{brand}', '{city}', '{business_type}', '{audience}', '{offer}', '{price_range}')
    with app.app_context():
        labs = LasakTopicLab.query.order_by(LasakTopicLab.slug).all()
        assert len(labs) >= 38
        for lab in labs:
            # Rubric maxima sum to 100
            criteria = (lab.scoring_key or {}).get('criteria') or []
            assert criteria, f'{lab.slug} missing criteria'
            assert sum(c['max'] for c in criteria) == 100, f'{lab.slug} rubric does not sum to 100'
            # Every check references an existing input field (if field specified)
            field_ids = {inp['id'] for inp in (lab.inputs_schema or [])}
            for c in criteria:
                for ch in c.get('checks') or []:
                    if 'field' in ch:
                        assert ch['field'] in field_ids, f'{lab.slug}: check field {ch["field"]} not in schema'
            # No leftover placeholders after personalization in brief, tasks, or schema
            rendered = personalize(
                {'brief': lab.scenario_brief, 'tasks': lab.tasks, 'schema': lab.inputs_schema, 'ctx': lab.business_context},
                valid_brand,
            )
            blob = str(rendered)
            for ph in placeholders:
                assert ph not in blob, f'{lab.slug}: leftover {ph}'
            # Preview & empty score never crash and are deterministic
            p1 = simulate_preview(lab, {}, valid_brand)
            p2 = simulate_preview(lab, {}, valid_brand)
            assert p1 == p2 and p1['simulated'] is True
            s1 = score_submission(lab, {}, valid_brand)
            s2 = score_submission(lab, {}, valid_brand)
            assert s1 == s2 and 0.0 <= s1['score'] <= 100.0


def test_new_preview_modes_m04_m06(app, labs_seeded):
    from lasak_labs_engine import score_submission, simulate_preview
    from lasak_labs_models import LasakTopicLab

    with app.app_context():
        # 1. content_calendar (weekly mode)
        cal_lab = LasakTopicLab.query.filter_by(slug='m04-weekly-content-calendar').first()
        cal_weak = simulate_preview(cal_lab, {}, None)
        cal_strong_in = {
            'calendar_map': {
                'mon': 'blog',
                'tue': 'video_reel',
                'wed': 'infographic',
                'fri': 'case_study',
                'sun': 'offer_post',
            },
            'calendar_theme': 'Festive Week in Coimbatore — Free Filter Coffee',
            'calendar_columns': ['date', 'topic', 'format_platform', 'funnel_stage', 'owner_status'],
            'planning_benefit': 'early_buyers',
        }
        cal_strong = simulate_preview(cal_lab, cal_strong_in, None)
        assert cal_strong['previewKind'] == 'content_calendar'
        assert cal_strong['previewCard']['mode'] == 'weekly'
        assert cal_strong['simulated'] is True
        weak_reach = next(m['value'] for m in cal_weak['metrics'] if m['key'] == 'est_reach')
        strong_reach = next(m['value'] for m in cal_strong['metrics'] if m['key'] == 'est_reach')
        assert int(str(strong_reach).replace(',', '')) > int(str(weak_reach).replace(',', ''))
        assert score_submission(cal_lab, cal_strong_in, None)['score'] == 100.0

        # 2. content_calendar (pillar mode)
        pil_lab = LasakTopicLab.query.filter_by(slug='m05-content-pillar-hashtag-builder').first()
        pil_in = {
            'pillar_split': {'educational': 35, 'entertaining': 25, 'community_bts': 25, 'promotional': 15},
            'pillar_map': {
                'myth_buster': 'educational',
                'pov_joke': 'entertaining',
                'customer_spotlight': 'community_bts',
                'weekend_offer': 'promotional',
            },
            'hashtag_set': '#coffeelovers #filtercoffee #coimbatore #brewboxmoments',
            'hashtag_rule': 'unrelated_stuffing',
        }
        pil_prev = simulate_preview(pil_lab, pil_in, None)
        assert pil_prev['previewKind'] == 'content_calendar'
        assert pil_prev['previewCard']['mode'] == 'pillars'
        assert score_submission(pil_lab, pil_in, None)['score'] == 100.0

        # 3. social_reel
        reel_lab = LasakTopicLab.query.filter_by(slug='m05-reel-hook-caption-fixer').first()
        reel_weak = simulate_preview(reel_lab, {'reel_hook': 'Hi guys welcome back', 'reel_checklist': ['slow_logo_intro']}, None)
        reel_strong_in = {
            'reel_hook': 'Stop making this 1 coffee mistake in Coimbatore!',
            'reel_body': (
                'Most beginners overheat milk and lose the aroma of fresh filter coffee. '
                'Try warming the cup first, pouring slowly from height, and tasting BrewBox '
                'Cafe single-estate roasts before adding sugar.'
            ),
            'reel_cta': 'Save this tip and DM GUIDE to claim free coffee',
            'caption_text': 'Quick 30-second tip for smoother morning coffee in Coimbatore. Save this Reel before your next brew!',
            'hashtag_set': '#filtercoffee #coimbatore #brewbox #coffeetips',
            'reel_checklist': ['on_screen_captions', 'vertical_9_16', 'fast_cuts'],
            'influencer_tier': 'micro_niche',
        }
        reel_strong = simulate_preview(reel_lab, reel_strong_in, None)
        assert reel_strong['previewKind'] == 'social_reel'
        assert reel_strong['simulated'] is True
        weak_hold = int(next(m['value'] for m in reel_weak['metrics'] if m['key'] == 'hold_rate').rstrip('%'))
        strong_hold = int(next(m['value'] for m in reel_strong['metrics'] if m['key'] == 'hold_rate').rstrip('%'))
        assert strong_hold > weak_hold
        assert score_submission(reel_lab, reel_strong_in, None)['score'] == 100.0

        # 4. search_ad_preview (RSA copy + fallback match-type mode)
        rsa_lab = LasakTopicLab.query.filter_by(slug='m06-rsa-headline-copy-lab').first()
        rsa_weak = simulate_preview(rsa_lab, {'headline_1': 'Coffee'}, None)
        rsa_strong_in = {
            'headline_1': 'BrewBox Cafe | Coimbatore',
            'headline_2': 'Rated 4.9 Stars by Locals',
            'headline_3': 'Free Filter Coffee Today',
            'headline_4': 'Book Your Table Right Now',
            'display_path': 'free-coffee',
            'description_1': 'Specialty cafe in Coimbatore for students and founders. Fresh roasts and cozy Wi-Fi.',
            'description_2': 'Claim a free filter coffee with brunch this week. Book your table online today!',
            'headline_5': 'Loved by 2,000 Locals',
            'headline_6': 'Cafe Near RS Puram',
            'headline_7': 'Brunch Combos From Rs 299',
            'headline_8': 'Weekend Tables Filling Fast',
            'headline_9': 'For Students and Founders',
            'headline_10': 'Fresh Roasts, Cozy Wi-Fi',
            'description_3': 'Rated 4.9 stars by regulars for friendly service and consistent coffee quality.',
            'description_4': 'In Coimbatore today with limited weekend tables. Reserve yours before they fill up.',
            'pin_position_1': 'headline_1',
            'pin_position_2': 'headline_4',
            'sitelink_1': 'View Menu',
            'sitelink_2': 'Read Reviews',
            'callout_1': 'Free First Coffee',
            'callout_2': 'Open All Days',
            'ad_assets': ['sitelinks', 'callouts', 'call_asset', 'location_asset'],
        }
        rsa_strong = simulate_preview(rsa_lab, rsa_strong_in, None)
        assert rsa_strong['previewKind'] == 'search_ad_preview'
        assert rsa_strong['previewCard']['type'] == 'search_ad'
        assert rsa_strong['previewCard']['adStrength'] in ('Good', 'Excellent')
        weak_ctr = float(next(m['value'] for m in rsa_weak['metrics'] if m['key'] == 'est_ctr').rstrip('%'))
        strong_ctr = float(next(m['value'] for m in rsa_strong['metrics'] if m['key'] == 'est_ctr').rstrip('%'))
        assert strong_ctr > weak_ctr
        assert score_submission(rsa_lab, rsa_strong_in, None)['score'] == 100.0

        match_lab = LasakTopicLab.query.filter_by(slug='m06-search-intent-match-sorter').first()
        match_prev = simulate_preview(match_lab, {
            'match_map': {'brand_exact': 'exact', 'service_phrase': 'phrase', 'discovery_broad': 'broad', 'urgent_exact': 'exact'},
            'negative_keywords': ['free', 'jobs', 'pdf', 'salary', 'diy'],
        }, None)
        assert match_prev['previewKind'] == 'search_ad_preview'
        assert match_prev['previewCard']['negativeCount'] == 5


def test_m04_m06_authz_lock_and_xp_delta(app, client, seeded, labs_seeded):
    _, token = _make_student(app, 'M04-M06 Student')
    headers = auth_header(token)

    # Fresh student cannot access M04/M05/M06 labs yet.
    assert client.get('/api/lasak/labs/m04-content-funnel-planner', headers=headers).status_code == 403
    assert client.get('/api/lasak/labs/m05-reel-hook-caption-fixer', headers=headers).status_code == 403
    assert client.get('/api/lasak/labs/m06-bidding-budget-allocator', headers=headers).status_code == 403

    # Complete Modules 01-05 and first 3 topics of Module 06 to unlock M06 allocator lab.
    for mod in (1, 2, 3, 4, 5):
        _complete_module(client, token, mod)
    for t_idx in (0, 1, 2):
        _complete_topic(client, token, 6, t_idx)

    detail = client.get('/api/lasak/labs/m06-bidding-budget-allocator', headers=headers)
    assert detail.status_code == 200
    body = detail.get_data(as_text=True)
    assert 'scoring_key' not in body
    assert 'scoringKey' not in body
    assert detail.get_json()['lab']['businessContext']['capstonePath'] == '/simulate/google-ads'

    partial = {
        'expected_clicks': 1000,
        'expected_leads': 50,
        'expected_cpl': 400,
        'channel_split': {'high_intent_search': 25, 'brand_search': 25, 'display_remarketing': 25, 'competitor_broad': 25},
        'bidding_choice': 'immediate_troas',
        'conversion_action': 'homepage_scroll',
    }
    perfect = {
        'expected_clicks': 1000,
        'expected_leads': 50,
        'expected_cpl': 400,
        'channel_split': {'high_intent_search': 60, 'brand_search': 15, 'display_remarketing': 20, 'competitor_broad': 5},
        'bidding_choice': 'clicks_then_tcpa',
        'conversion_action': 'real_leads_calls',
    }

    r1 = client.post('/api/lasak/labs/m06-bidding-budget-allocator/attempts',
                     json={'submission': partial}, headers=headers).get_json()
    assert 0 < r1['attempt']['score'] < 100
    assert r1['xpAwarded'] > 0

    # Same attempt again = deterministic score, 0 extra XP.
    r2 = client.post('/api/lasak/labs/m06-bidding-budget-allocator/attempts',
                     json={'submission': partial}, headers=headers).get_json()
    assert r2['attempt']['score'] == r1['attempt']['score']
    assert r2['xpAwarded'] == 0

    # Improving to 100% awards only the remaining delta.
    r3 = client.post('/api/lasak/labs/m06-bidding-budget-allocator/attempts',
                     json={'submission': perfect}, headers=headers).get_json()
    assert r3['attempt']['score'] == 100.0
    assert r3['xpAwarded'] == r3['xpMax'] - r1['xpAwarded']
    assert r3['xpEarnedTotal'] == r3['xpMax']

    # Admin blocked from student attempt endpoint.
    assert client.post('/api/lasak/labs/m06-bidding-budget-allocator/attempts',
                       json={'submission': perfect},
                       headers=auth_header(seeded['admin_token'])).status_code == 403


def test_new_preview_modes_m07_m09(app, labs_seeded):
    from lasak_labs_engine import score_submission, simulate_preview
    from lasak_labs_models import LasakTopicLab

    with app.app_context():
        # 1. meta_ad_preview (creative mode)
        m_lab = LasakTopicLab.query.filter_by(slug='m07-creative-hook-copy-lab').first()
        m_weak = simulate_preview(m_lab, {'creative_format': 'logo_only', 'creative_checklist': ['long_intro']}, None)
        m_strong_in = {
            'primary_text': 'Tired of boring coffee in Coimbatore? Over 300 locals love BrewBox Cafe for fresh roasts. Claim your free filter coffee today!',
            'ad_headline': 'Free Filter Coffee With Brunch',
            'creative_format': 'ugc_video',
            'cta_button': 'Get Offer',
            'creative_checklist': ['hook_first_sec', 'clear_benefit', 'social_proof', 'readable_captions'],
            'ab_test_plan': 'one_variable',
        }
        m_strong = simulate_preview(m_lab, m_strong_in, None)
        assert m_strong['previewKind'] == 'meta_ad_preview'
        assert m_strong['previewCard']['type'] == 'meta_ad'
        assert m_strong['simulated'] is True
        weak_ctr = float(next(m['value'] for m in m_weak['metrics'] if m['key'] == 'est_ctr').rstrip('%'))
        strong_ctr = float(next(m['value'] for m in m_strong['metrics'] if m['key'] == 'est_ctr').rstrip('%'))
        assert strong_ctr > weak_ctr
        assert score_submission(m_lab, m_strong_in, None)['score'] == 100.0

        # 2. meta_ad_preview (budget allocation mode)
        mb_lab = LasakTopicLab.query.filter_by(slug='m07-budget-pixel-optimizer').first()
        mb_strong_in = {
            'meta_split': {'cold_interest': 45, 'lookalike_1pct': 30, 'retargeting': 25},
            'pixel_checks': ['base_pixel', 'lead_event', 'test_events'],
            'fatigue_fix': 'refresh_creative',
            'high_ctr_fix': 'landing_page',
            'scaling_rule': 'gradual_20',
        }
        mb_prev = simulate_preview(mb_lab, mb_strong_in, None)
        assert mb_prev['previewKind'] == 'meta_ad_preview'
        assert mb_prev['previewCard']['mode'] == 'budget'
        assert score_submission(mb_lab, mb_strong_in, None)['score'] == 100.0

        # 3. email_seq (WhatsApp + Email nurture + opt-out check)
        e_lab = LasakTopicLab.query.filter_by(slug='m08-subject-whatsapp-broadcast-lab').first()
        e_no_opt = simulate_preview(e_lab, {'whatsapp_message': 'Hi! Buy our brunch offer today at BrewBox Cafe!'}, None)
        assert e_no_opt['previewCard']['hasOptOut'] is False
        e_strong_in = {
            'email_subject': 'Hi [Name], ready for free coffee in Coimbatore?',
            'email_preheader': 'Valid this week for college students — reply with any question before you book.',
            'whatsapp_message': 'Hi [Name]! BrewBox Cafe opened weekend brunch slots in Coimbatore. Reply YES for menu & offer. Reply STOP to opt out.',
            'wa_compliance': ['optin_only', 'optout_option', 'low_freq', 'human_handoff'],
            'nurture_split': {'education': 40, 'proof_stories': 25, 'reminders_faq': 20, 'promo_offers': 15},
        }
        e_strong = simulate_preview(e_lab, e_strong_in, None)
        assert e_strong['previewKind'] == 'email_seq'
        assert e_strong['previewCard']['hasOptOut'] is True
        assert score_submission(e_lab, e_strong_in, None)['score'] == 100.0

        # 4. email_seq (deliverability metrics analyst)
        d_lab = LasakTopicLab.query.filter_by(slug='m08-deliverability-metrics-analyst').first()
        d_in = {
            'open_rate_pct': 20.0,
            'click_rate_pct': 3.0,
            'bounce_rate_pct': 10.0,
            'root_cause': 'uncleaned_old_list',
            'deliverability_fixes': ['remove_bounces', 'auth_dns', 'send_test', 'single_cta'],
        }
        assert score_submission(d_lab, d_in, None)['score'] == 100.0

        # 5. ga4_funnel (events, whitespace check, funnel, UTM & ROI/ROAS)
        ev_lab = LasakTopicLab.query.filter_by(slug='m09-ga4-event-parameter-builder').first()
        ev_bad_space = score_submission(ev_lab, {'custom_event_name': 'whatsapp click'}, None)
        ev_good = {
            'ga4_hierarchy': ['account', 'property', 'data_stream', 'key_event'],
            'event_type_map': {
                'page_view': 'automatic',
                'scroll_90': 'enhanced',
                'whatsapp_click': 'custom',
                'brochure_download': 'custom',
            },
            'key_events_pick': ['generate_lead', 'purchase', 'whatsapp_click'],
            'custom_event_name': 'whatsapp_booking_click',
            'event_param': 'button_location',
        }
        ev_good_res = score_submission(ev_lab, ev_good, None)
        assert ev_good_res['score'] == 100.0
        ev_bad_naming = next(r for r in ev_bad_space['rubric'] if r['key'] == 'naming')
        assert ev_bad_naming['percent'] < 100

        fn_lab = LasakTopicLab.query.filter_by(slug='m09-funnel-dropoff-analyst').first()
        fn_in = {
            'funnel_order': ['view_item', 'add_to_cart', 'begin_checkout', 'purchase'],
            'checkout_dropoff_pct': 80.0,
            'winning_page': 'page_b',
            'page_b_cvr_pct': 5.0,
            'fix_action': 'Show delivery fees and total pricing upfront before checkout with mobile UPI trust badges.',
        }
        fn_prev = simulate_preview(fn_lab, fn_in, None)
        assert fn_prev['previewKind'] == 'ga4_funnel'
        assert fn_prev['previewCard']['mode'] == 'funnel'
        assert score_submission(fn_lab, fn_in, None)['score'] == 100.0

        utm_lab = LasakTopicLab.query.filter_by(slug='m09-utm-roas-roi-builder').first()
        utm_bad_space = simulate_preview(utm_lab, {'utm_source': 'insta gram', 'utm_medium': 'paid_social', 'utm_campaign': 'summer_sale'}, None)
        assert utm_bad_space['previewCard']['hasSpaces'] is True
        utm_in = {
            'utm_source': 'instagram',
            'utm_medium': 'paid_social',
            'utm_campaign': 'launch_offer_2026',
            'utm_rules': ['lowercase_consistent', 'no_spaces', 'external_only'],
            'roas_x': 4.0,
            'roi_pct': 23.1,
            'analytics_split': {'acquisition_utm': 25, 'funnel_cro': 30, 'campaign_roas': 30, 'search_console': 15},
        }
        utm_prev = simulate_preview(utm_lab, utm_in, None)
        assert utm_prev['previewCard']['mode'] == 'utm'
        assert 'utm_source=instagram&utm_medium=paid_social&utm_campaign=launch_offer_2026' in utm_prev['previewCard']['utmUrl']
        assert utm_prev['previewCard']['hasSpaces'] is False
        assert score_submission(utm_lab, utm_in, None)['score'] == 100.0


def test_m07_m09_all_remaining_labs_hit_100_and_capstone_links(app, labs_seeded):
    from lasak_labs_engine import score_submission
    from lasak_labs_models import LasakTopicLab

    with app.app_context():
        cases = [
            ('m07-campaign-structure-objective', {
                'hierarchy_order': ['campaign', 'ad_set', 'ad'],
                'objective_map': {
                    'instant_form': 'leads',
                    'blog_visits': 'traffic',
                    'store_launch': 'awareness',
                    'online_orders': 'sales',
                },
                'placements': ['ig_reels', 'fb_feed', 'ig_stories'],
                'ads_manager_reason': 'Meta Ads Manager lets BrewBox Cafe pick the Leads objective, test audiences, control placements, and track cost per lead.',
            }),
            ('m07-audience-builder', {
                'audience_map': {
                    'city_interests': 'core',
                    'past_buyers': 'custom',
                    'similar_buyers': 'lookalike',
                    'abandoned_7d': 'retargeting',
                },
                'lookalike_pct': '1pct',
                'retargeting_window': '7_14d',
                'retargeting_angle': 'Still thinking about BrewBox Cafe? Rated 4.8★ by locals — book this week for a free trial coffee.',
                'adv_plus_rule': 'split_compare',
            }),
            ('m08-list-lead-magnet-checker', {
                'consent_checklist': ['explicit_optin', 'relevant_magnet', 'easy_unsub', 'clean_inactives'],
                'lead_magnet_hook': 'Free Coimbatore Coffee Starter Checklist PDF',
                'segment_1': 'First-time visitors downloading checklist',
                'segment_2': 'High-intent leads clicking offer page',
                'segment_3': 'Repeat weekend brunch regulars',
                'bought_list_rule': 'reputation_deliverability',
            }),
            ('m08-welcome-sequence-planner', {
                'sequence_order': ['deliver_guide', 'common_mistakes', 'proof_story', 'invite_event', 'offer_cta'],
                'email_subject': 'Here is your free BrewBox Cafe starter guide',
                'email_preheader': 'Open inside for 5 quick steps tailored for college students in Coimbatore.',
                'automation_trigger': 'cart_1h_24h',
                'cadence_rule': 'exit_to_customer',
            }),
            ('m09-ga4-report-reader', {
                'engagement_rate_pct': 65.0,
                'sessions_per_user': 1.5,
                'report_map': {
                    'first_channel': 'user_acquisition',
                    'session_channel': 'traffic_acquisition',
                    'entry_page': 'landing_page',
                    'pre_click_queries': 'search_console',
                },
                'gsc_ga4_fix': 'fix_above_fold_lead_magnet',
            }),
        ]
        for slug, payload in cases:
            lab = LasakTopicLab.query.filter_by(slug=slug).first()
            assert lab is not None, f'missing {slug}'
            res = score_submission(lab, payload, None)
            assert res['score'] == 100.0, f'{slug} scored {res["score"]}: {res["feedback"]}'

        # Capstone links wired properly
        assert LasakTopicLab.query.filter_by(slug='m07-budget-pixel-optimizer').first().business_context['capstonePath'] == '/simulate/meta_ads'
        assert LasakTopicLab.query.filter_by(slug='m08-deliverability-metrics-analyst').first().business_context['capstonePath'] == '/simulate/email'
        assert LasakTopicLab.query.filter_by(slug='m09-utm-roas-roi-builder').first().business_context['capstonePath'] == '/simulate/ga4'


def test_m07_m09_authz_lock_no_leak_and_xp_delta(app, client, seeded, labs_seeded):
    _, token = _make_student(app, 'M07-M09 Student')
    headers = auth_header(token)

    # Fresh student cannot access M07/M08/M09 labs yet.
    assert client.get('/api/lasak/labs/m07-campaign-structure-objective', headers=headers).status_code == 403
    assert client.get('/api/lasak/labs/m08-welcome-sequence-planner', headers=headers).status_code == 403
    assert client.get('/api/lasak/labs/m09-utm-roas-roi-builder', headers=headers).status_code == 403

    # Unlock through Module 09 topic 3 (index 3)
    for mod in (1, 2, 3, 4, 5, 6, 7, 8):
        _complete_module(client, token, mod)
    for t_idx in (0, 1, 2):
        _complete_topic(client, token, 9, t_idx)

    detail = client.get('/api/lasak/labs/m09-utm-roas-roi-builder', headers=headers)
    assert detail.status_code == 200
    body = detail.get_data(as_text=True)
    assert 'scoring_key' not in body
    assert 'scoringKey' not in body
    assert detail.get_json()['lab']['businessContext']['capstonePath'] == '/simulate/ga4'

    partial = {
        'utm_source': 'instagram',
        'utm_medium': 'paid_social',
        'utm_campaign': 'launch_offer_2026',
        'utm_rules': ['lowercase_consistent', 'no_spaces', 'external_only'],
        'roas_x': 1.0,
        'roi_pct': 0.0,
        'analytics_split': {'acquisition_utm': 25, 'funnel_cro': 25, 'campaign_roas': 25, 'search_console': 25},
    }
    perfect = {
        'utm_source': 'instagram',
        'utm_medium': 'paid_social',
        'utm_campaign': 'launch_offer_2026',
        'utm_rules': ['lowercase_consistent', 'no_spaces', 'external_only'],
        'roas_x': 4.0,
        'roi_pct': 23.1,
        'analytics_split': {'acquisition_utm': 25, 'funnel_cro': 30, 'campaign_roas': 30, 'search_console': 15},
    }

    r1 = client.post('/api/lasak/labs/m09-utm-roas-roi-builder/attempts',
                     json={'submission': partial}, headers=headers).get_json()
    assert 0 < r1['attempt']['score'] < 100
    assert r1['xpAwarded'] > 0

    r2 = client.post('/api/lasak/labs/m09-utm-roas-roi-builder/attempts',
                     json={'submission': partial}, headers=headers).get_json()
    assert r2['attempt']['score'] == r1['attempt']['score']
    assert r2['xpAwarded'] == 0

    r3 = client.post('/api/lasak/labs/m09-utm-roas-roi-builder/attempts',
                     json={'submission': perfect}, headers=headers).get_json()
    assert r3['attempt']['score'] == 100.0
    assert r3['xpAwarded'] == r3['xpMax'] - r1['xpAwarded']
    assert r3['xpEarnedTotal'] == r3['xpMax']

    assert client.post('/api/lasak/labs/m09-utm-roas-roi-builder/attempts',
                       json={'submission': perfect},
                       headers=auth_header(seeded['admin_token'])).status_code == 403

