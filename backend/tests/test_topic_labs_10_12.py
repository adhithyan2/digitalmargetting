"""Tests for LASAK Topic Simulator Labs — Modules 10-12."""
import itertools

import pytest

from conftest import auth_header

_counter = itertools.count(1)

EXPECTED_M10_M12_SLUGS = {
    'm10-ai-tool-picker-scorecard',
    'm10-ai-output-fact-checker',
    'm10-fact-check-copy-brief-lab',
    'm11-prompt-anatomy-builder',
    'm11-prompt-template-library-lab',
    'm11-prompt-fixer-refiner',
    'm12-agent-vs-automation-designer',
    'm12-agent-workflow-mapper',
    'm12-human-approval-planner',
}

PERFECT_SUBMISSIONS = {
    'm10-ai-tool-picker-scorecard': {
        'job_ai_map': {
            'spam_bidding': 'ml_predictive',
            'review_summary': 'text_llm',
            'poster_feedback': 'multimodal',
            'final_price_claim': 'human_approval',
            'caption_drafts': 'text_llm',
        },
        'trial_order': ['define_job', 'shortlist', 'trial_same', 'score_decide'],
        'net_hours_saved': 4,
        'tool_choice': 'option_a_safe',
        'responsible_checklist': ['approved_list', 'strip_pii', 'check_export', 'human_check'],
    },
    'm10-ai-output-fact-checker': {
        'claim_verdicts': {
            'journal_stat': 'hallucinated',
            'discount_omit': 'misleading',
            'city_hours': 'supported',
            'competitor_fine': 'unsupported',
            'cures_issue': 'unsupported',
        },
        'true_growth_pct': 30,
        'verify_method': 'primary_triangulate',
        'team_ai_rules': (
            '1. At BrewBox Cafe, fact-check every statistic with a primary source link before publishing. '
            '2. Protect customer privacy: never paste phone numbers or personal data into unapproved AI tools. '
            '3. Require human review and approval for every customer-facing draft.'
        ),
    },
    'm10-fact-check-copy-brief-lab': {
        'workflow_order': ['extract_claims', 'rank_risk', 'verify_sources', 'log_verdicts'],
        'claim_action_map': {
            'verified_hours': 'keep_logged',
            'missing_min_spend': 'rewrite_context',
            'fake_testimonial': 'cut_claim',
            'competitor_fraud': 'escalate_legal',
        },
        'creative_brief': (
            'Create a 4:5 (1080x1350) Instagram poster brief for BrewBox Cafe in Coimbatore. '
            'Ensure high contrast, readable mobile text, clean visual layout, and headline under 8 words. '
            'Highlight our free filter coffee offer with a clear Book Now CTA.'
        ),
        'challenge_net_min': 75,
    },
    'm11-prompt-anatomy-builder': {
        'pattern_map': {
            'ten_angles': 'brainstorm',
            'blog_to_reel': 'transform',
            'pull_objections': 'extract',
            'compress_report': 'summarise',
            'score_ad': 'critique',
        },
        'prompt_role': 'Act as a senior performance copywriter for local cafe brands.',
        'prompt_context': (
            'BrewBox Cafe is a specialty cafe in Coimbatore serving college students. '
            'Verified offer: Free filter coffee with first brunch combo.'
        ),
        'prompt_task_format': 'Write 3 Instagram ad variations formatted as a table with columns: Hook, Caption, CTA.',
        'prompt_constraints': (
            'Each headline max 40 characters. Use only provided facts; do not invent discounts or claims. '
            'Flag missing info instead of guessing.'
        ),
        'few_shot_why': 'shows_standard',
    },
    'm11-prompt-template-library-lab': {
        'template_body': (
            'Act as an email marketer. Write a campaign email for {{product}} targeting {{target_group}} '
            'using only {{offer_facts}} in a {{tone}} tone for {{channel}}. '
            'Output as a table with columns: Subject, Preview, Body, CTA. '
            'Flag missing facts instead of inventing discounts.'
        ),
        'doc_map': {
            'owner': 'who_maintains',
            'version': 'trace_history',
            'failure_modes': 'warn_errors',
            'example_output': 'show_bar',
        },
        'library_checklist': ['named_vars', 'forbidden_notes', 'house_default', 'single_home'],
        'monthly_net_min': 280,
        'empty_var_rule': 'stop_flag',
    },
    'm11-prompt-fixer-refiner': {
        'weak_flaws': ['no_audience', 'no_format', 'no_constraints', 'vague_goal'],
        'upgraded_prompt': (
            'Act as a performance marketer. Write 3 Google Search ads for BrewBox Cafe in Coimbatore. '
            'Output as a table with Headline max 30 chars, Description max 90 chars, and CTA. '
            'Use only provided facts; do not invent discounts or claim "No. 1" or "best".'
        ),
        'ab_test_order': ['pick_inputs', 'run_both', 'score_blind', 'bump_version'],
        'rubric_criteria': ['factual_accuracy', 'brand_tone', 'format_compliance', 'claim_safety'],
        'payback_batches': 4,
    },
    'm12-agent-vs-automation-designer': {
        'system_map': {
            'qna_prompt': 'chatbot',
            'same_welcome': 'automation',
            'reschedule_goal': 'agent',
            'monday_csv': 'automation',
            'review_helper': 'agent',
        },
        'agent_loop_order': ['perceive', 'decide', 'act', 'check'],
        'agent_card_brief': (
            'Goal: Draft polite Google review replies for BrewBox Cafe using our FAQ knowledge base '
            'and brand-tone memory. Output under 80 words in the review queue. '
            'Never promise refunds or discounts; escalate 1-3 star complaints to the manager.'
        ),
        'autonomy_level': 'level_1_draft',
        'weekly_net_hours': 4,
    },
    'm12-agent-workflow-mapper': {
        'blueprint_map': {
            'new_review_event': 'trigger',
            'rating_and_text': 'input',
            'policy_faq_doc': 'knowledge',
            'draft_api': 'tool',
            'mgr_click': 'approval',
        },
        'failure_map': {
            'missing_input': 'stop_escalate',
            'stale_price': 'block_stale',
            'tool_error': 'retry_then_escalate',
            'malformed_row': 'reject_flag_source',
        },
        'workflow_rule': (
            'IF rating is 4-5 stars, draft a warm thank-you reply for BrewBox Cafe and queue for approval; '
            'ELSE (1-3 stars), draft a calm apology and alert the store manager immediately.'
        ),
        'tool_permissions': ['read_reviews', 'read_faq', 'draft_reply', 'notify_manager'],
        'workflow_net_min': 195,
    },
    'm12-human-approval-planner': {
        'oversight_map': {
            'internal_tag': 'auto_spot',
            'caption_draft': 'auto_spot',
            'customer_email': 'draft_approval',
            'big_refund': 'manager_escalation',
            'health_claim': 'manager_escalation',
        },
        'oversight_split': {
            'exception_approvals': 50,
            'quality_spot_checks': 20,
            'log_error_review': 15,
            'knowledge_freshness': 15,
        },
        'monitoring_plan': (
            'Every Friday, the BrewBox Cafe marketing manager reviews the action audit log, '
            'error alerts, and override rate. Any refund above ₹1,000 or 2 repeated factual errors '
            'triggers a pause via the kill switch until fixed.'
        ),
        'rubber_stamp_read': 'rubber_stamping',
        'queue_checklist': ['show_draft', 'show_inputs', 'show_rule', 'reject_reason'],
    },
}


@pytest.fixture(scope='session')
def labs_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def _make_student(app, name='M10-12 Student'):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        s = Student(name=name, email=f'm1012student{n}@example.test', role='student')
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


def test_seed_idempotency_and_full_coverage_m10_m12(app, labs_seeded):
    from lasak_labs_models import LAB_TYPES, LasakTopicLab
    from lasak_labs_service import seed_topic_labs
    from lasak_models import LasakModule

    with app.app_context():
        again = seed_topic_labs()
        assert again['topicLabsCreated'] == 0
        assert again['topicLabsSkipped'] == 0

        found = LasakTopicLab.query.filter(
            LasakTopicLab.slug.in_(EXPECTED_M10_M12_SLUGS)
        ).all()
        assert {l.slug for l in found} == EXPECTED_M10_M12_SLUGS
        assert all(l.status == 'published' for l in found)
        assert all(l.content_status == 'draft' for l in found)

        # Every topic in Modules 10-12 has at least one published draft lab.
        for mod_num in (10, 11, 12):
            mod = LasakModule.query.filter_by(number=mod_num).first()
            assert mod is not None
            for topic in mod.topics:
                count = LasakTopicLab.query.filter_by(
                    topic_id=topic.id, status='published').count()
                assert count >= 1, f'Missing lab for M{mod_num:02d} {topic.title}'

        # Modules 10-12 alone represent all 7 lab types.
        types_present = {l.lab_type for l in found}
        assert types_present == set(LAB_TYPES)


def test_schema_rubric_placeholders_and_determinism_m10_m12(app, labs_seeded):
    from lasak_labs_engine import personalize, score_submission, simulate_preview
    from lasak_labs_models import LasakTopicLab

    valid_brand = {
        'name': 'BrewBox Cafe',
        'business_type': 'Specialty cafe',
        'city': 'Coimbatore',
        'audience': 'college students and remote workers',
        'offer': 'Free filter coffee with first brunch combo',
        'price_range': '₹180–₹450',
    }
    placeholders = ('{brand}', '{city}', '{business_type}', '{audience}', '{offer}', '{price_range}')

    with app.app_context():
        labs = LasakTopicLab.query.filter(
            LasakTopicLab.slug.in_(EXPECTED_M10_M12_SLUGS)
        ).order_by(LasakTopicLab.slug).all()
        assert len(labs) == 9

        for lab in labs:
            criteria = (lab.scoring_key or {}).get('criteria') or []
            assert criteria, f'{lab.slug} missing criteria'
            assert sum(c['max'] for c in criteria) == 100, f'{lab.slug} rubric sum != 100'

            field_ids = {inp['id'] for inp in (lab.inputs_schema or [])}
            assert field_ids, f'{lab.slug} missing inputs_schema'
            for c in criteria:
                for ch in c.get('checks') or []:
                    if 'field' in ch:
                        assert ch['field'] in field_ids, f'{lab.slug}: {ch["field"]} not in schema'
                    for f in ch.get('fields') or []:
                        assert f in field_ids, f'{lab.slug}: {f} not in schema'

            # Personalize brief/tasks/schema/context — zero leftover brand placeholders
            rendered = personalize(
                {
                    'brief': lab.scenario_brief,
                    'tasks': lab.tasks,
                    'schema': lab.inputs_schema,
                    'ctx': lab.business_context,
                },
                valid_brand,
            )
            blob = str(rendered)
            for ph in placeholders:
                assert ph not in blob, f'{lab.slug}: leftover {ph}'

            # Template variable lab preserves double-brace {{product}} / {{offer_facts}}
            if lab.slug == 'm11-prompt-template-library-lab':
                assert '{{product}}' in blob
                assert '{{offer_facts}}' in blob

            # Empty submission preview & scoring are deterministic and never crash
            p_empty_1 = simulate_preview(lab, {}, valid_brand)
            p_empty_2 = simulate_preview(lab, {}, valid_brand)
            assert p_empty_1 == p_empty_2 and p_empty_1['simulated'] is True

            s_empty_1 = score_submission(lab, {}, valid_brand)
            s_empty_2 = score_submission(lab, {}, valid_brand)
            assert s_empty_1 == s_empty_2 and s_empty_1['score'] == 0.0

            # Perfect submission deterministically achieves 100.0 and passes
            perf = PERFECT_SUBMISSIONS[lab.slug]
            s1 = score_submission(lab, perf, valid_brand)
            s2 = score_submission(lab, perf, valid_brand)
            assert s1 == s2
            assert s1['score'] == 100.0, f'{lab.slug} got {s1["score"]}: {s1["feedback"]}'
            assert s1['passed'] is True
            assert s1['simulated'] is True


def test_m10_m12_authz_lock_no_leak_and_xp_delta(app, client, seeded, labs_seeded):
    from lasak_service import xp_total

    sid, token = _make_student(app, 'M10-12 Auth XP')
    headers = auth_header(token)

    # Fresh student blocked from M10-M12 labs.
    assert client.get('/api/lasak/labs/m10-ai-tool-picker-scorecard', headers=headers).status_code == 403
    assert client.get('/api/lasak/labs/m11-prompt-anatomy-builder', headers=headers).status_code == 403
    assert client.get('/api/lasak/labs/m12-human-approval-planner', headers=headers).status_code == 403

    # Unauthenticated and staff/admin rejected on student lab routes.
    assert client.get('/api/lasak/labs/m10-ai-tool-picker-scorecard').status_code == 401
    assert client.post('/api/lasak/labs/m10-ai-tool-picker-scorecard/attempts',
                       json={'submission': {}}).status_code == 401
    assert client.get('/api/lasak/labs/m10-ai-tool-picker-scorecard',
                      headers=auth_header(seeded['admin_token'])).status_code == 403

    # Unlock Modules 01-11 and first 2 topics of Module 12 to test M12.3 allocator lab.
    for mod in range(1, 12):
        _complete_module(client, token, mod)
    for t_idx in (0, 1):
        _complete_topic(client, token, 12, t_idx)

    # Also verify brand personalization on M10 tool-picker lab with zero leaks.
    put_brand = client.put('/api/lasak/practice-brand', json={
        'name': 'BrewBox Cafe',
        'businessType': 'Specialty cafe',
        'city': 'Coimbatore',
        'audience': 'college students and remote workers',
        'offer': 'Free filter coffee with first brunch combo',
        'priceRange': '₹180–₹450',
    }, headers=headers)
    assert put_brand.status_code == 200

    detail = client.get('/api/lasak/labs/m12-human-approval-planner', headers=headers)
    assert detail.status_code == 200
    body = detail.get_data(as_text=True)
    assert 'scoring_key' not in body
    assert 'scoringKey' not in body
    lab_json = detail.get_json()['lab']
    assert 'BrewBox Cafe' in lab_json['scenarioBrief']
    assert lab_json['contentStatus'] == 'draft'
    assert lab_json['simulated'] is True

    partial = {
        'oversight_map': {
            'internal_tag': 'auto_spot',
            'caption_draft': 'auto_spot',
            'customer_email': 'draft_approval',
            'big_refund': 'auto_spot',   # wrong
            'health_claim': 'auto_spot',  # wrong
        },
        'oversight_split': {
            'exception_approvals': 25,
            'quality_spot_checks': 25,
            'log_error_review': 25,
            'knowledge_freshness': 25,
        },
        'rubber_stamp_read': 'rubber_stamping',
    }
    perfect = PERFECT_SUBMISSIONS['m12-human-approval-planner']

    # Client-spoofed score/xp/student_id ignored.
    r1 = client.post('/api/lasak/labs/m12-human-approval-planner/attempts',
                     json={'submission': partial, 'score': 100, 'xp': 99999, 'student_id': 999999},
                     headers=headers)
    assert r1.status_code == 201
    d1 = r1.get_json()
    assert d1['attempt']['studentId'] == sid
    assert 0 < d1['attempt']['score'] < 100
    assert d1['xpAwarded'] > 0
    first_score = d1['attempt']['score']
    first_xp = d1['xpAwarded']
    xp_before_repeat = None
    with app.app_context():
        xp_before_repeat = xp_total(sid)

    # Repeating identical submission is deterministic and grants 0 extra XP.
    r2 = client.post('/api/lasak/labs/m12-human-approval-planner/attempts',
                     json={'submission': partial}, headers=headers)
    assert r2.status_code == 201
    d2 = r2.get_json()
    assert d2['attempt']['score'] == first_score
    assert d2['xpAwarded'] == 0

    # Improving to 100% awards only the delta up to xpMax (70 XP).
    r3 = client.post('/api/lasak/labs/m12-human-approval-planner/attempts',
                     json={'submission': perfect}, headers=headers)
    assert r3.status_code == 201
    d3 = r3.get_json()
    assert d3['attempt']['score'] == 100.0
    assert d3['attempt']['passed'] is True
    assert d3['xpAwarded'] == d3['xpMax'] - first_xp
    assert d3['xpEarnedTotal'] == d3['xpMax']

    # Retrying perfect submission awards 0 XP.
    r4 = client.post('/api/lasak/labs/m12-human-approval-planner/attempts',
                     json={'submission': perfect}, headers=headers)
    assert r4.get_json()['xpAwarded'] == 0

    with app.app_context():
        assert xp_total(sid) == xp_before_repeat + (d3['xpMax'] - first_xp)
