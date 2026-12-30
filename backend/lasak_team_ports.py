"""Increment 21 — concepts ported from the team simulator
(SANJEEVNATHCP/project-1, branch sanjeevnath; see
~/workspace/lasak-edu/TEAM_SIMULATOR_AUDIT.md). Original LASAK
implementations of three ideas that repo does deeper than we did:

1. Campaign budget calculator with conservative/expected/optimistic
   scenarios and break-even CPA/ROAS profitability.
2. Optimisation-challenge diagnosis: turn a finished Google Ads run
   into evidence-backed problems with targeted actions.
3. Search-terms simulation: show which fictional queries match
   (exact/phrase/broad) or are excluded by negative keywords.

Pure Python, deterministic, simulated/educational only.
"""
import math

HEALTHY_CPA = 500.0
BREAK_EVEN_CPA = 749.5
TARGET_ROAS = 2.0

BIDDING_GUIDANCE = {
    'manual_cpc': 'Granular bid control; good for early testing, slow at scale.',
    'maximize_clicks': 'Most clicks within budget; needs tight keywords/negatives.',
    'maximize_conversions': 'Most conversions; needs conversion tracking.',
    'target_cpa': 'Hold CPA near target; needs conversion history.',
    'target_roas': 'Hold ROAS near target; needs revenue value tracking.',
}


def _num(data, field, default=None, lo=None, hi=None):
    raw = data.get(field, default)
    if raw is None or raw == '':
        raise ValueError(f'{field} is required')
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ValueError(f'{field} must be a number')
    if not math.isfinite(value):
        raise ValueError(f'{field} must be finite')
    if lo is not None and value < lo:
        raise ValueError(f'{field} must be at least {lo}')
    if hi is not None and value > hi:
        raise ValueError(f'{field} must be at most {hi}')
    return value


def _estimate(budget, cpc, ctr_pct, cvr_pct, aov, margin_pct, target_cpa):
    clicks = budget / cpc
    impressions = clicks / (ctr_pct / 100)
    conversions = clicks * cvr_pct / 100
    if conversions <= 0:
        raise ValueError('estimated conversions are zero; adjust inputs')
    cpa = budget / conversions
    revenue = conversions * aov
    roas = revenue / budget
    contribution = revenue * margin_pct / 100 - budget
    return {
        'estimatedImpressions': round(impressions),
        'estimatedClicks': round(clicks, 2),
        'estimatedConversions': round(conversions, 2),
        'estimatedCpa': round(cpa, 2),
        'estimatedRevenue': round(revenue, 2),
        'estimatedRoas': round(roas, 2),
        'contributionAfterAds': round(contribution, 2),
        'isProfitable': contribution > 0,
        'withinTargetCpa': cpa <= target_cpa,
    }


def calculate_budget_scenarios(data):
    if not isinstance(data, dict):
        raise ValueError('request body must be an object')
    budget = _num(data, 'monthlyBudget', 20000, 1, 100_000_000)
    days = int(_num(data, 'durationDays', 30, 1, 365))
    aov = _num(data, 'aov', 1499, 0.01, 10_000_000)
    margin = _num(data, 'grossMarginPercent', 50, 0.01, 100)
    cpc = _num(data, 'avgCpc', 25, 0.01, 100_000)
    ctr = _num(data, 'estimatedCtrPercent', 4, 0.01, 100)
    cvr = _num(data, 'estimatedCvrPercent', 4, 0.01, 100)
    target_cpa = _num(data, 'targetCpa', HEALTHY_CPA, 0.01)
    strategy = str(data.get('biddingStrategy') or 'maximize_clicks')
    specs = {
        'conservative': ('Conservative', cpc * 1.25, ctr * 0.75, cvr * 0.70),
        'expected': ('Expected', cpc, ctr, cvr),
        'optimistic': ('Optimistic', max(1.0, cpc * 0.85),
                       min(100, ctr * 1.25), min(100, cvr * 1.30)),
    }
    scenarios = {}
    for key, (label, s_cpc, s_ctr, s_cvr) in specs.items():
        scenarios[key] = {'label': label, 'assumptions': {
            'avgCpc': round(s_cpc, 2), 'ctrPercent': round(s_ctr, 2),
            'cvrPercent': round(s_cvr, 2)},
            **_estimate(budget, s_cpc, s_ctr, s_cvr, aov, margin, target_cpa)}
    return {
        'simulated': True,
        'disclaimer': 'Educational estimates only — not guaranteed results '
                      'or real market benchmarks.',
        'dailyBudget': round(budget / days, 2),
        'breakEvenCpa': round(aov * margin / 100, 2),
        'breakEvenRoas': round(100 / margin, 2),
        'targetCpa': target_cpa,
        'biddingStrategy': strategy,
        'biddingGuidance': BIDDING_GUIDANCE.get(strategy),
        'scenarios': scenarios,
    }


ACTIONS = {
    'add_negative_keywords': 'Add negative keywords (free, jobs, diy, pdf…)',
    'refine_keywords': 'Refine keywords toward phrase/exact high intent',
    'improve_headlines': 'Improve RSA headlines (keyword + value + CTA)',
    'improve_assets': 'Add sitelinks and callouts',
    'improve_landing_match': 'Align landing-page headline/offer/CTA with the ad',
    'adjust_budget': 'Adjust daily budget allocation and pacing',
    'review_bidding': 'Review bidding strategy vs conversion data readiness',
    'fix_tracking': 'Configure a meaningful conversion goal',
}


def _problem(code, title, evidence, causes, action_ids):
    return {'code': code, 'title': title, 'evidence': evidence,
            'possibleCauses': causes,
            'availableActions': [{'id': a, 'label': ACTIONS[a]}
                                 for a in action_ids]}


def diagnose_campaign(metrics, summary=None):
    """metrics use LASAK fractions for ctr/conversionRate."""
    if not isinstance(metrics, dict):
        raise ValueError('metrics object is required')
    summary = summary or {}
    ctr = float(metrics.get('ctr') or 0) * 100
    cvr = float(metrics.get('conversionRate') or 0) * 100
    cpa = metrics.get('cpa')
    cpc = float(metrics.get('avgCpc') or 0)
    roas = float(metrics.get('roas') or 0)
    cost = float(metrics.get('cost') or 0)
    budget = float(summary.get('monthlyBudget') or 20000)
    negatives = int(summary.get('negativeKeywordsCount') or 0)
    problems = []
    if cpa is None or float(cpa) > HEALTHY_CPA:
        problems.append(_problem(
            'high_cpa', 'High cost per acquisition',
            f"CPA {'—' if cpa is None else round(float(cpa), 2)} vs healthy "
            f"target {HEALTHY_CPA:.0f}, break-even {BREAK_EVEN_CPA:.0f}, "
            f"ROAS {roas:.2f}x.",
            ['Broad/irrelevant keywords', 'Weak landing-page match',
             'Missing negative keywords'],
            ['add_negative_keywords', 'refine_keywords',
             'improve_landing_match', 'review_bidding']))
    if ctr < 4.5:
        problems.append(_problem(
            'low_ctr', 'Low click-through rate',
            f'CTR {ctr:.2f}% — headlines may not mirror searcher intent.',
            ['Headlines miss the keyword', 'Few assets (sitelinks/callouts)'],
            ['improve_headlines', 'improve_assets', 'refine_keywords']))
    if cpc > 18:
        problems.append(_problem(
            'high_cpc', 'Elevated average CPC',
            f'Average CPC {cpc:.2f} is above the 18 baseline assumption.',
            ['Low relevance signals', 'Aggressive bidding'],
            ['refine_keywords', 'improve_headlines', 'review_bidding']))
    if negatives < 5:
        problems.append(_problem(
            'weak_negatives', 'Weak negative-keyword filtering',
            f'Only {negatives} negative keywords; target at least 5–10.',
            ['Irrelevant queries still trigger ads'],
            ['add_negative_keywords', 'refine_keywords']))
    if cvr < 3.5:
        problems.append(_problem(
            'poor_landing_match', 'Weak landing-page match / conversion rate',
            f'Conversion rate {cvr:.2f}% suggests post-click drop-off.',
            ['Landing headline/CTA differs from ad promise'],
            ['improve_landing_match', 'improve_headlines']))
    if summary.get('conversionTracking') is False:
        problems.append(_problem(
            'missing_tracking', 'Conversion tracking is off',
            'Optimisation cannot target real outcomes without tracking.',
            ['No conversion goal configured'], ['fix_tracking']))
    if budget and cost / budget < 0.85:
        problems.append(_problem(
            'budget_pacing', 'Budget under-utilised',
            f'Spent {cost:.0f} of {budget:.0f} '
            f'({cost / budget * 100:.0f}%).',
            ['Daily budget too low vs CPC', 'Keyword volume too narrow'],
            ['adjust_budget', 'review_bidding']))
    if not problems:
        problems.append(_problem(
            'efficiency', 'Incremental efficiency optimisation',
            f'Campaign is healthy (CTR {ctr:.2f}%, ROAS {roas:.2f}x); '
            'test tighter targeting next.',
            ['Room to refine top ad copy and match types'],
            ['refine_keywords', 'improve_headlines', 'improve_assets']))
    return {'simulated': True,
            'targets': {'healthyCpa': HEALTHY_CPA,
                        'breakEvenCpa': BREAK_EVEN_CPA,
                        'targetRoas': TARGET_ROAS},
            'problems': problems,
            'note': 'Pick an action per problem, explain with evidence, '
                    'then re-run the simulation and compare.'}


def simulate_search_terms(keywords, negatives, brand_term='cotton t shirts'):
    if not isinstance(keywords, list) or not keywords:
        raise ValueError('keywords list is required')
    negs = [str(n).strip().lower() for n in (negatives or []) if str(n).strip()]
    term = str(brand_term or 'cotton t shirts').strip().lower()
    queries = [f'best {term} near me', f'buy {term} online',
               f'free {term} sample pdf', f'{term} jobs and salary',
               f'affordable {term} booking']
    for kw in keywords[:2]:
        text = str(kw.get('text') or '').strip().lower()
        if text and f'{text} review' not in queries:
            queries.append(f'{text} review')
    rows = []
    for query in queries:
        blocked = next((n for n in negs if n in query), None)
        if blocked:
            rows.append({'searchTerm': query, 'outcome': 'excluded',
                         'matchedKeyword': None,
                         'explanation': f"Blocked by negative '-{blocked}', "
                                        'saving wasted spend.'})
            continue
        matched = None
        for kw in keywords:
            text = str(kw.get('text') or '').strip().lower()
            match = str(kw.get('matchType') or 'phrase').lower()
            if not text:
                continue
            if ((match == 'exact' and query == text)
                    or (match == 'phrase' and text in query)
                    or (match == 'broad' and any(
                        w in query for w in text.split() if len(w) > 3))):
                matched = (text, match)
                break
        if matched:
            rows.append({'searchTerm': query,
                         'outcome': f'matched ({matched[1]})',
                         'matchedKeyword': matched[0],
                         'explanation': f"Triggered by {matched[1]} match "
                                        f"keyword '{matched[0]}'."})
        else:
            rows.append({'searchTerm': query, 'outcome': 'unmatched',
                         'matchedKeyword': None,
                         'explanation': 'No active keyword matched this query.'})
    return {'simulated': True,
            'disclaimer': 'Deterministic educational search-term simulation; '
                          'live matching can vary.',
            'searchTerms': rows}
