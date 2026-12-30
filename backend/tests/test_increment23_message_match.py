"""Increment 23: message-match cross-check, M01 10-stage strategy
lab, simulation registry honesty. Pure engines + auth guards."""
import pytest

from lasak_team_ports import evaluate_m01_strategy, evaluate_message_match
from routes.lasak_increment23 import build_simulation_registry

STRONG = {
    'keywords': ['buy cotton t shirts online', 'cotton kurtis'],
    'headlines': ['Cotton T-Shirts Online', 'Free Shipping Over ₹999'],
    'landingHeadline': 'Cotton T-Shirts & Kurtis for Indian Weather',
    'landingOffer': 'Free shipping over ₹999 · Easy returns',
    'landingCta': 'Shop Now', 'objective': 'purchases',
}
WEAK = {
    'keywords': ['buy cotton t shirts'],
    'headlines': ['Designer Brands at 95% Off'],
    'landingHeadline': 'Welcome to our store',
    'landingOffer': '10% off today', 'landingCta': 'Click Here',
    'objective': 'purchases',
}


def test_message_match_strong_scores_high_no_flags():
    out = evaluate_message_match(STRONG)
    assert out['score'] >= 85
    assert out['flags'] == []
    assert sum(r['max'] for r in out['breakdown']) == 100


def test_message_match_flags_offer_cta_keyword_breaks():
    out = evaluate_message_match(WEAK)
    codes = {f['code'] for f in out['flags']}
    assert {'offer_mismatch', 'vague_cta', 'keyword_missing_on_page',
            'headline_not_mirrored', 'exaggerated_claim'} <= codes
    assert out['score'] < 45
    assert out['feedback']


def test_message_match_cta_objective_mismatch_and_validation():
    out = evaluate_message_match({**STRONG, 'landingCta': 'Read Our Blog'})
    assert 'cta_mismatch' in {f['code'] for f in out['flags']}
    with pytest.raises(ValueError):
        evaluate_message_match({'landingHeadline': 'x'})
    with pytest.raises(ValueError):
        evaluate_message_match({'keywords': ['a']})
    with pytest.raises(ValueError):
        evaluate_message_match('nope')


def test_m01_strategy_full_depth_scores_high():
    stage = ('Our practice brand sells quality products to local '
             'customers at honest prices with Instagram Google WhatsApp '
             'channels, budget ₹20000 per month split 50% ads, KPI CPA '
             'under ₹300 and 50 leads within 3 months, goal problem '
             'pain points, competitor strength weakness opportunity, '
             'trusted affordable positioning for working women age 25-40 '
             'families, free trial offer package discount.')
    out = evaluate_m01_strategy({'stages': {
        key: stage for key in (
            'discovery', 'product_offer', 'audience', 'persona',
            'competitors', 'positioning', 'objective', 'channels',
            'budget', 'kpis')}})
    assert len(out['stages']) == 10
    assert out['score'] >= 80
    assert out['completedStages'] == 10


def test_m01_strategy_empty_and_consistency_notes():
    out = evaluate_m01_strategy({'stages': {
        'audience': 'Working women in Coimbatore aged 25 to 40 who '
                    'shop online for family clothing every month',
        'persona': 'Ravi is a college student who loves gaming videos',
        'channels': 'Instagram and Google Ads for discovery',
        'budget': 'We will spend some money every month somehow',
        'kpis': 'We will track things regularly and see results'}})
    assert out['score'] < 40
    assert len(out['consistencyNotes']) >= 2


def test_registry_honesty_counts_and_statuses():
    reg = build_simulation_registry()
    s = reg['summary']
    assert s['topicLabs'] == 65
    assert s['tools'] == 31
    assert s['moduleSimulations'] >= 6
    assert s['teamPorts'] == 5
    assert s['playable'] + s['draft'] == s['total'] == len(reg['entries'])
    assert all(e['status'] in ('playable', 'draft')
               and e['contentStatus'] == 'draft'
               for e in reg['entries'])
    draft_keys = {e['key'] for e in reg['entries']
                  if e['status'] == 'draft'}
    assert {'ai-tutor-live', 'lesson-videos'} <= draft_keys
    assert any(e['key'] == 'message-match-checker'
               and e['status'] == 'playable' for e in reg['entries'])


def test_routes_require_auth(client):
    assert client.post('/api/lasak/simulations/message-match',
                       json=STRONG).status_code in (401, 403)
    assert client.post('/api/lasak/simulations/m01-strategy',
                       json={'stages': {}}).status_code in (401, 403)
    assert client.get('/api/lasak/simulation-registry').status_code \
        in (401, 403)
