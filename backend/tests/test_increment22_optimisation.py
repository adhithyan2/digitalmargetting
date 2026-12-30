"""Increment 22: full optimisation-challenge loop.

Pure-engine tests (fix application, reasoning rubric, comparison,
validation) + API integration (diagnose stored attempt, submit
decisions, re-simulate, before/after, reasoning score, improvement-
delta XP with no double award, history, authorization).
"""
import itertools
import uuid

import pytest

import google_ads_sim
from conftest import auth_header
from lasak_optimisation import (
    apply_fixes, compare_metrics, diagnose_attempt, score_reasoning,
    validate_decisions,
)

_counter = itertools.count(2200)
REASON = ('CPA and CTR evidence from the results show wasted spend, so '
          'this fix should improve conversion rate and ROAS toward '
          'profitable purchases because the budget stops leaking.')


@pytest.fixture(scope='session')
def inc22_seeded(app):
    from lasak_service import seed_lasak
    with app.app_context():
        return seed_lasak()


def make_student(app):
    from models import Student, db
    from routes.auth import generate_token
    n = next(_counter)
    with app.app_context():
        student = Student(
            name='Inc22 Student',
            email=f'inc22-{n}-{uuid.uuid4().hex[:6]}@example.test',
            role='student')
        student.set_password('inc22-test-password')
        db.session.add(student)
        db.session.commit()
        return student.id, generate_token(student.id, 'student')


def unlock_through(app, student_id, module_number=6):
    from lasak_models import TOPIC_STEPS, LasakModule, LasakTopicProgress
    from models import db
    with app.app_context():
        modules = LasakModule.query.filter(
            LasakModule.number < module_number).all()
        for module in modules:
            for topic in module.topics:
                if not LasakTopicProgress.query.filter_by(
                        student_id=student_id, topic_id=topic.id).first():
                    db.session.add(LasakTopicProgress(
                        student_id=student_id, topic_id=topic.id,
                        state='completed', steps_completed=list(TOPIC_STEPS),
                        best_score=100, stars=3))
        db.session.commit()


def submit_weak(client, headers):
    resp = client.post('/api/lasak/simulations/google-ads/submit',
                       json={'config': google_ads_sim.fixture_config('weak'),
                             'mode': 'guided'},
                       headers=headers)
    assert resp.status_code == 201, resp.get_json()
    return resp.get_json()['attempt']


def decisions_for(problems, reason=REASON):
    return [{'problemCode': p['code'],
             'actionId': p['availableActions'][0]['id'],
             'reason': reason} for p in problems]


# ------------------------------------------------------------- pure engine
def test_apply_fixes_improves_weak_campaign():
    cfg = google_ads_sim.fixture_config('weak')
    before = google_ads_sim.simulate_campaign(cfg)
    diagnosis = diagnose_attempt(before['metrics'], cfg)
    decisions = validate_decisions(decisions_for(diagnosis['problems']),
                                   diagnosis['problems'])
    new_cfg, notes = apply_fixes(cfg, decisions)
    after = google_ads_sim.simulate_campaign(new_cfg)
    assert notes and all(notes)
    assert after['metrics']['conversions'] > before['metrics']['conversions']
    assert after['metrics']['cpa'] < before['metrics']['cpa']
    assert new_cfg['conversionTracking'] is True
    assert 'free' in new_cfg['negativeKeywords']
    # Original config untouched (copy semantics).
    assert cfg['conversionTracking'] is False


def test_validate_decisions_rejects_bad_input():
    cfg = google_ads_sim.fixture_config('weak')
    diagnosis = diagnose_attempt(
        google_ads_sim.simulate_campaign(cfg)['metrics'], cfg)
    problems = diagnosis['problems']
    with pytest.raises(ValueError):
        validate_decisions([], problems)
    with pytest.raises(ValueError):  # reason too short
        validate_decisions(decisions_for(problems, reason='fix it'),
                           problems)
    bad = decisions_for(problems)
    bad[0]['problemCode'] = 'nope'
    with pytest.raises(ValueError):
        validate_decisions(bad, problems)
    bad = decisions_for(problems)
    bad[0]['actionId'] = 'delete_everything'
    with pytest.raises(ValueError):
        validate_decisions(bad, problems)
    dup = decisions_for(problems) + [decisions_for(problems)[0]]
    with pytest.raises(ValueError):
        validate_decisions(dup, problems)


def test_reasoning_rubric_rewards_evidence_and_relevance():
    cfg = google_ads_sim.fixture_config('weak')
    diagnosis = diagnose_attempt(
        google_ads_sim.simulate_campaign(cfg)['metrics'], cfg)
    problems = diagnosis['problems']
    good = validate_decisions(decisions_for(problems), problems)
    new_cfg, _ = apply_fixes(cfg, good)
    rubric = score_reasoning(problems, good, cfg, new_cfg)
    assert rubric['maxScore'] == 100
    assert sum(r['max'] for r in rubric['breakdown']) == 100
    assert rubric['score'] >= 80

    # Irrelevant action + thin reason scores far lower.
    weak = [{'problemCode': problems[0]['code'],
             'actionId': 'improve_assets',
             'reason': 'It might help a bit I think overall.'}]
    if 'improve_assets' in {a['id']
                            for a in problems[0]['availableActions']}:
        weak[0]['actionId'] = 'adjust_budget'
    weak = validate_decisions(weak, problems)
    weak_rubric = score_reasoning(problems, weak, cfg, cfg)
    assert weak_rubric['score'] < rubric['score'] - 30
    assert weak_rubric['feedback']


def test_compare_metrics_rows_and_tradeoff_notes():
    before = {'impressions': 1000, 'clicks': 20, 'ctr': 0.02,
              'avgCpc': 30, 'cost': 600, 'conversions': 2,
              'conversionRate': 0.1, 'cpa': 300, 'revenue': 2998,
              'roas': 5.0, 'grossProfit': 899}
    after = {**before, 'conversions': 3, 'cpa': 400, 'ctr': 0.03}
    out = compare_metrics(before, after, 50, 65)
    rows = {r['key']: r for r in out['rows']}
    assert rows['conversions']['improved'] is True
    assert rows['cpa']['improved'] is False
    assert rows['ctr']['deltaPct'] == 50.0
    assert any('Trade-off' in n for n in out['notes'])


# ------------------------------------------------------------------- API
def test_optimisation_challenge_full_loop_and_xp_delta(
        app, client, inc22_seeded):
    student_id, token = make_student(app)
    headers = auth_header(token)
    unlock_through(app, student_id)
    attempt = submit_weak(client, headers)
    url = (f"/api/lasak/simulations/google-ads/attempts/{attempt['id']}"
           '/optimisation-challenge')

    state = client.get(url, headers=headers)
    assert state.status_code == 200, state.get_json()
    body = state.get_json()
    problems = body['diagnosis']['problems']
    assert problems and body['history'] == []
    assert body['beforeMetrics']['cpa'] == attempt['metrics']['cpa']

    resp = client.post(url, json={'decisions': decisions_for(problems)},
                       headers=headers)
    assert resp.status_code == 201, resp.get_json()
    out = resp.get_json()
    challenge = out['attempt']
    assert challenge['score'] >= 80
    assert challenge['afterScore'] > challenge['beforeScore']
    assert (challenge['afterMetrics']['conversions']
            > challenge['beforeMetrics']['conversions'])
    assert challenge['comparison']['rows']
    assert sum(r['max'] for r in challenge['rubric']['breakdown']) == 100
    assert out['xpAwarded'] > 0
    assert out['xpEarnedTotal'] == out['xpAwarded']
    assert len(out['history']) == 1

    # Identical retry: persisted, but no double XP.
    resp = client.post(url, json={'decisions': decisions_for(problems)},
                       headers=headers)
    assert resp.status_code == 201, resp.get_json()
    retry = resp.get_json()
    assert retry['xpAwarded'] == 0
    assert retry['xpEarnedTotal'] == out['xpEarnedTotal']
    assert len(retry['history']) == 2

    # History endpoints.
    state = client.get(url, headers=headers).get_json()
    assert len(state['history']) == 2
    assert state['bestScore'] == challenge['score']
    all_rows = client.get(
        '/api/lasak/simulations/google-ads/optimisation-challenges',
        headers=headers).get_json()
    assert len(all_rows['attempts']) == 2


def test_optimisation_challenge_guards(app, client, inc22_seeded):
    student_id, token = make_student(app)
    headers = auth_header(token)
    unlock_through(app, student_id)
    attempt = submit_weak(client, headers)
    url = (f"/api/lasak/simulations/google-ads/attempts/{attempt['id']}"
           '/optimisation-challenge')

    # Unauthenticated / other student / unknown attempt.
    assert client.get(url).status_code in (401, 403)
    _, other = make_student(app)
    assert client.get(url, headers=auth_header(other)).status_code == 404
    assert client.post(url, json={'decisions': []},
                       headers=auth_header(other)).status_code == 404
    missing = ('/api/lasak/simulations/google-ads/attempts/999999'
               '/optimisation-challenge')
    assert client.get(missing, headers=headers).status_code == 404

    # Short reasons rejected; nothing persisted.
    problems = client.get(url, headers=headers).get_json(
    )['diagnosis']['problems']
    resp = client.post(
        url, json={'decisions': decisions_for(problems, reason='fix')},
        headers=headers)
    assert resp.status_code == 400
    assert client.get(url, headers=headers).get_json()['history'] == []

    # Draft (unsubmitted) attempt cannot be challenged.
    draft = client.post('/api/lasak/simulations/google-ads/draft',
                        json={'config':
                              google_ads_sim.fixture_config('weak'),
                              'mode': 'guided'},
                        headers=headers).get_json()['attempt']
    draft_url = (f"/api/lasak/simulations/google-ads/attempts/{draft['id']}"
                 '/optimisation-challenge')
    assert client.get(draft_url, headers=headers).status_code == 409
    assert client.post(draft_url, json={'decisions': []},
                       headers=headers).status_code == 409


def test_rsa_lab_expansion_pinning_assets_preview(app, inc22_seeded):
    """RSA lab now: 10 headlines, 4 descriptions, pinning, asset copy."""
    from lasak_labs_engine import score_submission, simulate_preview
    from lasak_labs_models import LasakTopicLab
    with app.app_context():
        lab = LasakTopicLab.query.filter_by(
            slug='m06-rsa-headline-copy-lab').first()
        assert lab is not None
        ids = {i['id'] for i in lab.inputs_schema}
        assert {f'headline_{i}' for i in range(1, 11)} <= ids
        assert {f'description_{i}' for i in range(1, 5)} <= ids
        assert {'pin_position_1', 'pin_position_2', 'sitelink_1',
                'callout_1'} <= ids
        assert sum(c['max'] for c in lab.scoring_key['criteria']) == 100

        strong = {
            'headline_1': 'BrewBox Cafe | Coimbatore',
            'headline_2': 'Rated 4.9 Stars by Locals',
            'headline_3': 'Free Filter Coffee Today',
            'headline_4': 'Book Your Table Right Now',
            'headline_5': 'Loved by 2,000 Locals',
            'headline_6': 'Cafe Near RS Puram',
            'headline_7': 'Brunch Combos From Rs 299',
            'headline_8': 'Weekend Tables Filling Fast',
            'headline_9': 'For Students and Founders',
            'headline_10': 'Fresh Roasts, Cozy Wi-Fi',
            'display_path': 'free-coffee',
            'description_1': 'Specialty cafe in Coimbatore for students '
                             'and founders. Fresh roasts and cozy Wi-Fi.',
            'description_2': 'Claim a free filter coffee with brunch '
                             'this week. Book your table online today!',
            'description_3': 'Rated 4.9 stars by regulars for friendly '
                             'service and consistent coffee quality.',
            'description_4': 'In Coimbatore today with limited weekend '
                             'tables. Reserve yours before they fill up.',
            'pin_position_1': 'headline_1',
            'pin_position_2': 'headline_4',
            'sitelink_1': 'View Menu', 'sitelink_2': 'Read Reviews',
            'callout_1': 'Free First Coffee',
            'callout_2': 'Open All Days',
            'ad_assets': ['sitelinks', 'callouts', 'call_asset',
                          'location_asset'],
        }
        assert score_submission(lab, strong, None)['score'] == 100.0
        preview = simulate_preview(lab, strong, None)
        card = preview['previewCard']
        assert card['headlines'][0]['pinned'] is True
        assert card['headlines'][0]['text'] == strong['headline_1']
        assert 'View Menu' in card['assets']
        assert preview['metrics'][0]['value'] == 'Excellent'

        # Core-only submission no longer maxes the lab.
        core = {k: strong[k] for k in
                ('headline_1', 'headline_2', 'headline_3', 'headline_4',
                 'display_path', 'description_1', 'description_2',
                 'ad_assets')}
        assert score_submission(lab, core, None)['score'] < 85
