"""Increment 21 team-simulator ports: budget scenarios, optimisation
diagnosis, search terms. Pure-engine tests + auth guard."""
import pytest

from lasak_team_ports import (calculate_budget_scenarios, diagnose_campaign,
                              simulate_search_terms)


def test_budget_scenarios_math_and_profitability():
    out = calculate_budget_scenarios({
        'monthlyBudget': 20000, 'durationDays': 30, 'aov': 1499,
        'grossMarginPercent': 50, 'avgCpc': 25,
        'estimatedCtrPercent': 4, 'estimatedCvrPercent': 4})
    assert out['dailyBudget'] == 666.67
    assert out['breakEvenCpa'] == 749.5
    assert out['breakEvenRoas'] == 2.0
    exp = out['scenarios']['expected']
    assert exp['estimatedClicks'] == 800
    assert exp['estimatedConversions'] == 32
    assert exp['estimatedCpa'] == 625
    assert exp['isProfitable'] is True
    assert (out['scenarios']['conservative']['estimatedCpa']
            > exp['estimatedCpa']
            > out['scenarios']['optimistic']['estimatedCpa'])


def test_budget_validation():
    with pytest.raises(ValueError):
        calculate_budget_scenarios({'avgCpc': 0})
    with pytest.raises(ValueError):
        calculate_budget_scenarios({'estimatedCvrPercent': 101})


def test_diagnosis_flags_problems_with_actions():
    out = diagnose_campaign(
        {'ctr': 0.02, 'conversionRate': 0.01, 'cpa': 900, 'avgCpc': 30,
         'roas': 1.4, 'cost': 9000},
        {'monthlyBudget': 20000, 'negativeKeywordsCount': 1,
         'conversionTracking': False})
    codes = {p['code'] for p in out['problems']}
    assert {'high_cpa', 'low_ctr', 'high_cpc', 'weak_negatives',
            'poor_landing_match', 'missing_tracking',
            'budget_pacing'} <= codes
    assert all(p['availableActions'] and p['evidence']
               for p in out['problems'])


def test_diagnosis_healthy_campaign():
    out = diagnose_campaign(
        {'ctr': 0.07, 'conversionRate': 0.05, 'cpa': 420, 'avgCpc': 15,
         'roas': 3.2, 'cost': 19000},
        {'monthlyBudget': 20000, 'negativeKeywordsCount': 10,
         'conversionTracking': True})
    assert [p['code'] for p in out['problems']] == ['efficiency']


def test_search_terms_match_and_exclusion():
    out = simulate_search_terms(
        [{'text': 'buy cotton t shirts online', 'matchType': 'phrase'},
         {'text': 'cotton t shirts', 'matchType': 'broad'}],
        ['free', 'jobs'])
    rows = {r['searchTerm']: r for r in out['searchTerms']}
    assert rows['free cotton t shirts sample pdf']['outcome'] == 'excluded'
    assert rows['cotton t shirts jobs and salary']['outcome'] == 'excluded'
    assert 'matched' in rows['buy cotton t shirts online review']['outcome']
    with pytest.raises(ValueError):
        simulate_search_terms([], [])


def test_routes_require_student(client):
    for path in ('budget-calculator', 'optimisation-diagnosis',
                 'search-terms'):
        res = client.post(f'/api/lasak/simulations/google-ads/{path}',
                          json={})
        assert res.status_code in (401, 403)
