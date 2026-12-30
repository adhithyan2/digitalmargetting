"""Increment 22 — full optimisation-challenge loop for Module 06.

Concept ported from the team simulator (SANJEEVNATHCP/project-1,
branch sanjeevnath; see ~/workspace/lasak-edu/TEAM_SIMULATOR_AUDIT.md):
after a Google Ads run the student diagnoses evidence-backed problems,
chooses a fix per problem with a written reason, the fixes are applied
to their campaign config, the campaign is re-simulated, and they get a
before/after comparison plus a reasoning rubric (graded on reasoning,
not just metric movement):

    problem understanding 15 · evidence 20 · action relevance 25 ·
    budget awareness 15 · objective alignment 15 · explanation 10

Pure Python, deterministic, simulated/educational only. Fix application
is a transparent, documented transformation of the student's own config
(never hidden score inflation): each action does exactly what its label
says, using only options that exist in the public scenario.
"""
import copy
import re

from lasak_team_ports import ACTIONS, diagnose_campaign

MAX_XP = 100
MIN_REASON_CHARS = 15
MAX_REASON_CHARS = 1000

# Curated, provable RSA/assets from the public scenario bank.
_GOOD_HEADLINES = [
    'hl-cotton-tshirts-499', 'hl-shop-kurtis', 'hl-slim-fit-jeans',
    'hl-free-shipping', 'hl-easy-returns', 'hl-cod',
    'hl-ethnic-collection', 'hl-kurtis-under-999', 'hl-jeans-899',
    'hl-printed-tees',
]
_MISLEADING_HEADLINES = {'hl-free-clothes', 'hl-90-off',
                         'hl-designer-95-off'}
_GOOD_SITELINKS = ['sl-new-arrivals', 'sl-sale', 'sl-size-guide',
                   'sl-easy-returns']
_GOOD_CALLOUTS = ['co-free-shipping', 'co-cod', 'co-returns',
                  'co-secure-payments']
_NEGATIVE_SUGGESTIONS = ['free', 'jobs', 'wholesale', 'diy', 'how to',
                         'download', 'course', 'salary', 'repair',
                         'stitching']

_EVIDENCE_TERMS = ('cpa', 'ctr', 'cpc', 'roas', 'conversion', 'click',
                   'impression', 'cost', 'budget', 'revenue', 'profit',
                   'rate', '%', '₹', 'rs', 'negative', 'keyword',
                   'landing', 'headline', 'tracking', 'spend')
_BUDGET_TERMS = ('budget', 'cpa', 'roas', 'cost', 'spend', 'break-even',
                 'breakeven', 'profit', 'margin', '₹', 'pacing')
_OBJECTIVE_TERMS = ('sales', 'purchase', 'conversion', 'revenue',
                    'profit', 'order', 'customer', 'buy')
_CONNECTORS = ('because', 'so ', 'therefore', 'which', 'while',
               'instead', 'rather', 'trade-off', 'tradeoff', 'but ')


def summary_from_config(config):
    config = config or {}
    return {
        'monthlyBudget': config.get('monthlyBudget') or 20000,
        'negativeKeywordsCount': len(config.get('negativeKeywords') or []),
        'conversionTracking': bool(config.get('conversionTracking')),
    }


def diagnose_attempt(metrics, config):
    return diagnose_campaign(metrics, summary_from_config(config))


def validate_decisions(decisions, problems):
    """Return cleaned decisions or raise ValueError."""
    if not isinstance(decisions, list) or not decisions:
        raise ValueError('decisions list is required')
    if len(decisions) > 12:
        raise ValueError('at most 12 decisions per challenge')
    known = {p['code'] for p in problems}
    cleaned, seen = [], set()
    for item in decisions:
        if not isinstance(item, dict):
            raise ValueError('each decision must be an object')
        code = str(item.get('problemCode') or '').strip()
        action = str(item.get('actionId') or '').strip()
        reason = str(item.get('reason') or '').strip()
        if code not in known:
            raise ValueError(f'unknown problemCode: {code!r}')
        if code in seen:
            raise ValueError(f'duplicate decision for problem: {code}')
        if action not in ACTIONS:
            raise ValueError(f'unknown actionId: {action!r}')
        if len(reason) < MIN_REASON_CHARS:
            raise ValueError(
                f'reason for {code} must be at least '
                f'{MIN_REASON_CHARS} characters — explain your thinking')
        if len(reason) > MAX_REASON_CHARS:
            raise ValueError(f'reason for {code} is too long')
        seen.add(code)
        cleaned.append({'problemCode': code, 'actionId': action,
                        'actionLabel': ACTIONS[action], 'reason': reason})
    return cleaned


def _keyword_intents():
    import google_ads_sim
    return {kw['id']: (kw['intent'], kw['adGroup'])
            for kw in google_ads_sim.get_scenario()['keywordBank']}


def _is_junk_keyword(intents, kid):
    intent, group = intents.get(kid, (None, None))
    return intent == 'informational' or group == 'General / Other'


def _refine_keywords(config):
    """Broad -> phrase; drop informational-intent keywords (keep at
    least one keyword overall so the config stays valid)."""
    intents = _keyword_intents()
    groups = config.get('adGroups') or []
    if groups:
        originals = [list(g.get('keywordIds') or []) for g in groups]
        for group in groups:
            match_types = dict(group.get('matchTypes') or {})
            kept = []
            for kid in group.get('keywordIds') or []:
                if _is_junk_keyword(intents, kid):
                    continue
                kept.append(kid)
                if match_types.get(kid) == 'broad':
                    match_types[kid] = 'phrase'
            group['keywordIds'] = kept
            group['matchTypes'] = {k: v for k, v in match_types.items()
                                   if k in kept}
        refined = [g for g in groups if g.get('keywordIds')]
        if refined:
            config['adGroups'] = refined
        else:
            # Every keyword was junk: keep the originals (broad ->
            # phrase only) so the re-simulation stays valid; the
            # diagnosis will still flag the relevance problem.
            for group, original in zip(groups, originals):
                group['keywordIds'] = original
                match_types = dict(group.get('matchTypes') or {})
                group['matchTypes'] = {
                    k: ('phrase' if v == 'broad' else v)
                    for k, v in match_types.items() if k in original}
            config['adGroups'] = groups
    elif config.get('keywords'):
        kept = []
        for item in config['keywords']:
            if isinstance(item, dict):
                if _is_junk_keyword(intents, item.get('id')):
                    continue
                if item.get('matchType') == 'broad':
                    item = {**item, 'matchType': 'phrase'}
                kept.append(item)
            elif not _is_junk_keyword(intents, item):
                kept.append(item)
        if kept:
            config['keywords'] = kept
    return config


def apply_fixes(config, decisions):
    """Apply each chosen action to a copy of the student's config.
    Returns (new_config, applied_notes)."""
    cfg = copy.deepcopy(config or {})
    notes = []
    for decision in decisions:
        action = decision['actionId']
        if action == 'add_negative_keywords':
            existing = [str(n).strip().lower()
                        for n in cfg.get('negativeKeywords') or []]
            added = [n for n in _NEGATIVE_SUGGESTIONS
                     if n not in existing]
            cfg['negativeKeywords'] = existing + added
            notes.append('Added negative keywords: '
                         + (', '.join(added) if added
                            else 'already covered'))
        elif action == 'refine_keywords':
            cfg = _refine_keywords(cfg)
            notes.append('Tightened broad match to phrase and removed '
                         'informational/unrelated keywords.')
        elif action == 'improve_headlines':
            headlines = [h for h in cfg.get('headlines') or []
                         if h not in _MISLEADING_HEADLINES]
            for h in _GOOD_HEADLINES:
                if len(headlines) >= 10:
                    break
                if h not in headlines:
                    headlines.append(h)
            cfg['headlines'] = headlines[:15]
            notes.append('Removed misleading headlines and filled the '
                         'RSA with specific product/price/trust '
                         'headlines.')
        elif action == 'improve_assets':
            cfg['sitelinks'] = list(dict.fromkeys(
                (cfg.get('sitelinks') or []) + _GOOD_SITELINKS))
            cfg['callouts'] = list(dict.fromkeys(
                (cfg.get('callouts') or []) + _GOOD_CALLOUTS))
            notes.append('Added sitelinks and callouts.')
        elif action == 'improve_landing_match':
            cfg['landingPageId'] = 'lp-collection'
            notes.append('Pointed ads at the dedicated collection page '
                         'that matches the ad promise.')
        elif action == 'adjust_budget':
            cfg['monthlyBudget'] = 20000
            notes.append('Reset monthly budget to the assigned ₹20,000 '
                         'so pacing matches the brief.')
        elif action == 'review_bidding':
            cfg['biddingStrategy'] = 'maximize_conversions'
            notes.append('Switched bidding to Maximise conversions '
                         '(needs conversion tracking to learn).')
        elif action == 'fix_tracking':
            cfg['conversionTracking'] = True
            notes.append('Turned on purchase conversion tracking.')
    return cfg, notes


def _term_hits(text, terms):
    low = text.lower()
    return sum(1 for t in terms if t in low)


def score_reasoning(problems, decisions, before_config, after_config):
    """Reasoning rubric out of 100 (see module docstring)."""
    by_code = {p['code']: p for p in problems}
    addressed = [d for d in decisions if d['problemCode'] in by_code]
    feedback = []

    understanding = 15 * len(addressed) / max(1, len(problems))
    if len(addressed) < len(problems):
        feedback.append(
            f'You addressed {len(addressed)} of {len(problems)} '
            'diagnosed problems — tackle every problem next time.')

    evidence_scores = []
    for d in decisions:
        hits = _term_hits(d['reason'], _EVIDENCE_TERMS)
        has_number = bool(re.search(r'\d', d['reason']))
        evidence_scores.append(min(1.0, hits / 3) * 0.7
                               + (0.3 if has_number else 0.0))
    evidence = 20 * (sum(evidence_scores) / len(evidence_scores)
                     if evidence_scores else 0)
    if evidence < 12:
        feedback.append('Cite the evidence in your reasons — the actual '
                        'CPA/CTR/ROAS numbers from the results.')

    relevant = 0
    for d in decisions:
        allowed = {a['id']
                   for a in by_code[d['problemCode']]['availableActions']}
        if d['actionId'] in allowed:
            relevant += 1
        else:
            feedback.append(
                f"Action '{d['actionLabel']}' does not target "
                f"'{by_code[d['problemCode']]['title']}'.")
    relevance = 25 * relevant / max(1, len(decisions))

    all_reasons = ' '.join(d['reason'] for d in decisions)
    budget_hits = _term_hits(all_reasons, _BUDGET_TERMS)
    budget_action = any(d['actionId'] in ('adjust_budget',
                                          'review_bidding',
                                          'add_negative_keywords')
                        for d in decisions)
    budget = 15 * min(1.0, budget_hits / 3 * 0.7
                      + (0.3 if budget_action else 0.0))
    if budget < 9:
        feedback.append('Show budget awareness: relate fixes to CPA vs '
                        'break-even (₹750) and ROAS.')

    objective_hits = _term_hits(all_reasons, _OBJECTIVE_TERMS)
    objective_ok = (after_config or {}).get('objective', 'sales') == 'sales'
    objective = 15 * min(1.0, objective_hits / 2 * 0.7
                         + (0.3 if objective_ok else 0.0))
    if objective < 9:
        feedback.append('Tie decisions back to the objective: profitable '
                        'purchases, not just clicks.')

    explanation_scores = []
    for d in decisions:
        words = len(d['reason'].split())
        length_score = min(1.0, words / 25)
        connector = 1.0 if _term_hits(d['reason'], _CONNECTORS) else 0.4
        explanation_scores.append(0.7 * length_score + 0.3 * connector)
    explanation = 10 * (sum(explanation_scores) / len(explanation_scores)
                        if explanation_scores else 0)
    if explanation < 6:
        feedback.append('Explain cause and effect ("because… so…") in '
                        'each reason, not just the action.')

    breakdown = [
        {'key': 'problemUnderstanding', 'label': 'Problem understanding',
         'score': round(understanding, 2), 'max': 15},
        {'key': 'evidence', 'label': 'Use of evidence',
         'score': round(evidence, 2), 'max': 20},
        {'key': 'actionRelevance', 'label': 'Action relevance',
         'score': round(relevance, 2), 'max': 25},
        {'key': 'budgetAwareness', 'label': 'Budget awareness',
         'score': round(budget, 2), 'max': 15},
        {'key': 'objectiveAlignment', 'label': 'Objective alignment',
         'score': round(objective, 2), 'max': 15},
        {'key': 'explanation', 'label': 'Explanation quality',
         'score': round(explanation, 2), 'max': 10},
    ]
    total = round(sum(row['score'] for row in breakdown), 2)
    return {'score': total, 'maxScore': 100, 'breakdown': breakdown,
            'feedback': feedback}


_COMPARE_ROWS = [
    ('impressions', 'Impressions', 'neutral'),
    ('clicks', 'Clicks', 'neutral'),
    ('ctr', 'CTR', 'higher'),
    ('avgCpc', 'Avg CPC ₹', 'lower'),
    ('cost', 'Cost ₹', 'neutral'),
    ('conversions', 'Conversions', 'higher'),
    ('conversionRate', 'Conversion rate', 'higher'),
    ('cpa', 'CPA ₹', 'lower'),
    ('revenue', 'Revenue ₹', 'higher'),
    ('roas', 'ROAS', 'higher'),
    ('grossProfit', 'Gross profit ₹', 'higher'),
]


def compare_metrics(before, after, before_score=None, after_score=None):
    rows = []
    for key, label, direction in _COMPARE_ROWS:
        b, a = (before or {}).get(key), (after or {}).get(key)
        delta = (round(a - b, 4)
                 if isinstance(a, (int, float))
                 and isinstance(b, (int, float)) else None)
        delta_pct = (round(delta / abs(b) * 100, 1)
                     if delta is not None and b else None)
        improved = None
        if delta is not None and delta != 0 and direction != 'neutral':
            improved = delta > 0 if direction == 'higher' else delta < 0
        rows.append({'key': key, 'label': label, 'before': b,
                     'after': a, 'delta': delta, 'deltaPct': delta_pct,
                     'improved': improved})
    notes = []
    b_conv = (before or {}).get('conversions') or 0
    a_conv = (after or {}).get('conversions') or 0
    b_cpa, a_cpa = (before or {}).get('cpa'), (after or {}).get('cpa')
    if a_conv > b_conv and b_cpa and a_cpa and a_cpa > b_cpa:
        notes.append('Trade-off: more conversions, but each one costs '
                     'more (CPA rose). Judge against break-even CPA '
                     '₹750, not volume alone.')
    if a_conv < b_conv and b_cpa and a_cpa and a_cpa < b_cpa:
        notes.append('Trade-off: fewer conversions, but cheaper ones '
                     '(CPA fell) — tighter targeting often does this.')
    if b_cpa and a_cpa and a_cpa <= 500 < b_cpa:
        notes.append('CPA moved into the healthy range (≤ ₹500).')
    if (before_score is not None and after_score is not None
            and after_score > before_score):
        notes.append(f'Campaign score improved {before_score:.1f} → '
                     f'{after_score:.1f}.')
    if not notes:
        notes.append('Compare CPA and ROAS first, then volume: '
                     'profitable purchases are the objective.')
    return {'rows': rows, 'notes': notes,
            'beforeScore': before_score, 'afterScore': after_score}
