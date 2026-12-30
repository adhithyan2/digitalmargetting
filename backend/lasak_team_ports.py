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


# --- Increment 23: landing-page message match + M01 strategy depth ---
# Concepts: team repo M02 landing_page_engine (message relevance /
# headline / CTA rubric, offer + objective-CTA mismatch flags) and
# M01 10-stage business-strategy simulator. Original LASAK code.
import re as _re

_STOP = {'the', 'a', 'an', 'and', 'or', 'for', 'to', 'of', 'in', 'on',
         'with', 'your', 'you', 'our', 'we', 'is', 'are', 'at', 'by',
         'from', 'this', 'that', 'it', 'as', 'be', 'near', 'me', 'best',
         'buy', 'online', 'shop', 'get', 'now'}


def _tokens(text):
    return {w for w in _re.findall(r'[a-z0-9]+', str(text or '').lower())
            if len(w) > 2 and w not in _STOP}


def _text_list(value, field):
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value.strip() else []
    if not isinstance(value, list):
        raise ValueError(f'{field} must be a list')
    out = []
    for item in value:
        text = item.get('text') if isinstance(item, dict) else item
        if str(text or '').strip():
            out.append(str(text).strip())
    return out


def _overlap_ratio(source_tokens, target_tokens):
    if not source_tokens:
        return 0.0
    return len(source_tokens & target_tokens) / len(source_tokens)


_CTA_CATEGORIES = {
    'purchase': {'buy', 'shop', 'order', 'checkout', 'purchase'},
    'lead': {'book', 'enquire', 'enquiry', 'quote', 'call', 'whatsapp',
             'register', 'signup', 'join', 'apply', 'consultation'},
    'trial': {'trial', 'demo', 'free', 'start', 'try'},
    'learn': {'learn', 'read', 'explore', 'discover', 'view', 'see'},
}
_VAGUE_CTA = {'click here', 'submit', 'go', 'ok', 'more', 'here'}
_EXAGGERATED = ('95% off', 'guaranteed', 'best in india', 'number 1',
                '#1', '100% results', 'cheapest ever')


def _cta_category(text):
    words = set(_re.findall(r'[a-z]+', str(text or '').lower()))
    for category, verbs in _CTA_CATEGORIES.items():
        if words & verbs:
            return category
    return None


def _offer_signals(text):
    low = str(text or '').lower()
    percents = {float(p) for p in _re.findall(r'(\d+(?:\.\d+)?)\s*%', low)}
    amounts = {float(a.replace(',', ''))
               for a in _re.findall(r'(?:₹|rs\.?|inr)\s*([\d,]+)', low)}
    perks = {p for p in ('free shipping', 'free delivery', 'cod',
                         'cash on delivery', 'returns', 'free trial',
                         'free class', 'discount', 'offer', 'sale')
             if p in low}
    return percents, amounts, perks


def evaluate_message_match(data):
    """Cross-check ad keywords/RSA headlines against the landing page
    headline, offer and CTA. Deterministic rubric out of 100."""
    if not isinstance(data, dict):
        raise ValueError('request body must be an object')
    keywords = _text_list(data.get('keywords'), 'keywords')
    headlines = _text_list(data.get('headlines'), 'headlines')
    landing_headline = str(data.get('landingHeadline') or '').strip()
    landing_offer = str(data.get('landingOffer') or '').strip()
    landing_cta = str(data.get('landingCta') or '').strip()
    objective = str(data.get('objective') or '').strip().lower()
    if not keywords and not headlines:
        raise ValueError('keywords or headlines are required')
    if not landing_headline:
        raise ValueError('landingHeadline is required')

    flags, feedback = [], []
    page_tokens = _tokens(landing_headline) | _tokens(landing_offer)
    keyword_tokens = set().union(*[_tokens(k) for k in keywords]) \
        if keywords else set()
    headline_tokens = set().union(*[_tokens(h) for h in headlines]) \
        if headlines else set()

    # 1) Keyword relevance on page (25)
    kw_ratio = _overlap_ratio(keyword_tokens, page_tokens)
    kw_score = round(25 * kw_ratio, 1) if keywords else 0
    missing_kw = sorted(keyword_tokens - page_tokens)[:6]
    if keywords and kw_ratio < 0.4:
        flags.append({'code': 'keyword_missing_on_page',
                      'message': 'Core keyword terms do not appear in the '
                                 'landing headline/offer: '
                                 + ', '.join(missing_kw)})
        feedback.append('Mirror the searched product/service words in '
                        'the landing headline so visitors instantly see '
                        'they are in the right place.')

    # 2) Headline mirror (25)
    hl_ratio = _overlap_ratio(_tokens(landing_headline), headline_tokens) \
        if headlines else 0
    # Also credit landing headline covering headline themes.
    hl_ratio = max(hl_ratio, _overlap_ratio(headline_tokens,
                                            _tokens(landing_headline)))
    hl_score = round(25 * min(hl_ratio * 1.6, 1.0), 1) if headlines else 0
    if headlines and hl_score < 12:
        flags.append({'code': 'headline_not_mirrored',
                      'message': 'Landing headline does not echo the ad '
                                 'headlines — post-click message break.'})
        feedback.append('Repeat the main ad promise in the landing H1 '
                        '(same product, same benefit words).')

    # 3) Offer consistency (25)
    ad_offer_text = ' '.join(headlines)
    ad_pct, ad_amt, ad_perks = _offer_signals(ad_offer_text)
    pg_pct, pg_amt, pg_perks = _offer_signals(
        landing_offer + ' ' + landing_headline)
    offer_score, offer_note = 25.0, 'No numeric offer promised in the ad.'
    if ad_pct or ad_amt or ad_perks:
        matched = bool((ad_pct & pg_pct) or (ad_amt & pg_amt)
                       or (ad_perks & pg_perks))
        conflict = bool((ad_pct and pg_pct and not ad_pct & pg_pct)
                        or (ad_amt and pg_amt and not ad_amt & pg_amt))
        if conflict:
            offer_score = 0.0
            flags.append({'code': 'offer_mismatch',
                          'message': 'Ad offer numbers differ from the '
                                     'landing page offer — trust and '
                                     'conversion killer.'})
            feedback.append('Make the discount/price in the ad exactly '
                            'match the landing page offer.')
            offer_note = 'Conflicting offer numbers between ad and page.'
        elif matched:
            offer_score = 25.0
            offer_note = 'Ad offer is repeated on the landing page.'
        else:
            offer_score = 8.0
            flags.append({'code': 'offer_not_on_page',
                          'message': 'Ad promises an offer that the '
                                     'landing page never repeats.'})
            feedback.append('Repeat the ad offer (discount, free '
                            'shipping, trial) above the fold on the page.')
            offer_note = 'Ad offer missing from landing page.'
    if any(p in ad_offer_text.lower() for p in _EXAGGERATED):
        offer_score = min(offer_score, 8.0)
        flags.append({'code': 'exaggerated_claim',
                      'message': 'Ad headline makes an exaggerated / '
                                 'unprovable claim.'})
        feedback.append('Remove exaggerated claims; only promise what '
                        'the business can prove.')

    # 4) CTA alignment (25)
    cta_cat = _cta_category(landing_cta)
    objective_cat = _cta_category(objective) or (
        'purchase' if 'purchase' in objective or 'sales' in objective
        else 'lead' if 'lead' in objective else None)
    if not landing_cta:
        cta_score = 0.0
        flags.append({'code': 'missing_cta',
                      'message': 'Landing page has no CTA.'})
        feedback.append('Add one clear CTA button matching the campaign '
                        'objective.')
    elif landing_cta.strip().lower() in _VAGUE_CTA or cta_cat is None:
        cta_score = 8.0
        flags.append({'code': 'vague_cta',
                      'message': f'CTA "{landing_cta}" does not say what '
                                 'happens next.'})
        feedback.append('Use a specific CTA verb: Shop Now, Book Free '
                        'Class, Get Quote, Order on WhatsApp…')
    elif objective_cat and cta_cat != objective_cat and not (
            objective_cat == 'purchase' and cta_cat == 'trial'):
        cta_score = 10.0
        flags.append({'code': 'cta_mismatch',
                      'message': f'Objective is {objective_cat} but CTA '
                                 f'"{landing_cta}" is a {cta_cat} action.'})
        feedback.append('Align the CTA with the campaign objective — '
                        'purchase objective needs a buy/order CTA.')
    else:
        cta_score = 25.0

    breakdown = [
        {'key': 'keyword_relevance', 'label': 'Keyword relevance on page',
         'score': kw_score, 'max': 25,
         'feedback': f'{round(kw_ratio * 100)}% of keyword terms appear '
                     'in the landing headline/offer.'},
        {'key': 'headline_mirror', 'label': 'Headline message mirror',
         'score': hl_score, 'max': 25,
         'feedback': 'Landing H1 echoes ad headline themes.'
                     if hl_score >= 12 else
                     'Landing H1 barely echoes the ad headlines.'},
        {'key': 'offer_consistency', 'label': 'Offer consistency',
         'score': offer_score, 'max': 25, 'feedback': offer_note},
        {'key': 'cta_alignment', 'label': 'CTA alignment',
         'score': cta_score, 'max': 25,
         'feedback': f'CTA "{landing_cta or "—"}"'
                     + (f' is a {cta_cat} action.' if cta_cat else '.')},
    ]
    total = round(sum(r['score'] for r in breakdown), 1)
    grade = ('Excellent match' if total >= 85 else
             'Good match' if total >= 70 else
             'Weak match — fix flags' if total >= 45 else
             'Message break — rework page or ad')
    if not feedback:
        feedback.append('Strong message match: keyword, headline, offer '
                        'and CTA all tell the same story.')
    return {'simulated': True, 'score': total, 'maxScore': 100,
            'grade': grade, 'breakdown': breakdown, 'flags': flags,
            'feedback': feedback,
            'note': 'Deterministic educational check — not a live '
                    'Quality Score.'}


M01_STAGES = [
    ('discovery', '1 · Business discovery',
     'What the business sells, where, price range, current situation.',
     ('sell', 'business', 'shop', 'service', 'price', 'customer')),
    ('product_offer', '2 · Product & offer',
     'Main product/service and the offer that makes people act.',
     ('offer', 'free', 'discount', 'package', 'price', 'trial')),
    ('audience', '3 · Target audience',
     'Who exactly: age, location, income, behaviour.',
     ('age', 'women', 'men', 'students', 'families', 'local',
      'working', 'owners')),
    ('persona', '4 · Buyer persona',
     'One named persona: goals, problems, favourite apps.',
     ('goal', 'problem', 'pain', 'instagram', 'youtube', 'whatsapp',
      'google')),
    ('competitors', '5 · Competitors & SWOT',
     'Two competitors, their strengths, your edge (SWOT).',
     ('competitor', 'strength', 'weakness', 'opportunity', 'threat',
      'review', 'price')),
    ('positioning', '6 · Positioning',
     'One-line positioning: for whom, what, why you.',
     ('for', 'only', 'best', 'trusted', 'quality', 'affordable',
      'premium')),
    ('objective', '7 · Objective (SMART)',
     'Specific, measurable objective with a deadline.',
     ('increase', 'grow', 'achieve', 'within', 'month', 'leads',
      'sales', 'orders')),
    ('channels', '8 · Channels',
     'Three channels and why each fits the persona.',
     ('instagram', 'google', 'seo', 'youtube', 'whatsapp', 'facebook',
      'linkedin', 'ads', 'email')),
    ('budget', '9 · Budget split',
     'Monthly budget and how it splits across channels.',
     ('₹', 'rs', 'budget', '%', 'month', 'spend')),
    ('kpis', '10 · KPIs & integrated strategy',
     'KPIs you will track and how stages connect into one strategy.',
     ('kpi', 'ctr', 'cpa', 'roas', 'conversion', 'leads', 'revenue',
      'track', 'measure')),
]


def evaluate_m01_strategy(data):
    """10-stage Module 01 business-strategy lab scoring (10 pts/stage):
    completeness + stage-specific signals + cross-stage consistency."""
    if not isinstance(data, dict):
        raise ValueError('request body must be an object')
    stages_in = data.get('stages') or data
    if not isinstance(stages_in, dict):
        raise ValueError('stages object is required')
    rows, texts = [], {}
    for key, label, hint, signals in M01_STAGES:
        text = str(stages_in.get(key) or '').strip()
        texts[key] = text
        words = len(text.split())
        completeness = 5.0 if words >= 25 else 4.0 if words >= 15 else \
            2.5 if words >= 8 else 1.0 if words >= 3 else 0.0
        low = text.lower()
        hits = sum(1 for s in signals if s in low)
        signal_score = round(5.0 * min(hits / 3, 1.0), 1)
        if key in ('budget', 'objective') and not _re.search(r'\d', text):
            signal_score = min(signal_score, 1.5)
        score = round(completeness + signal_score, 1)
        rows.append({'key': key, 'label': label, 'hint': hint,
                     'score': score, 'max': 10, 'wordCount': words,
                     'feedback': ('Solid stage.' if score >= 8 else
                                  'Add specifics: ' + hint
                                  if score >= 4 else
                                  'Too thin — ' + hint)})
    consistency = []
    audience_tokens = _tokens(texts['audience'])
    if audience_tokens and not (audience_tokens & _tokens(texts['persona'])):
        consistency.append('Persona does not echo the audience stage — '
                           'make the persona a member of that audience.')
    channel_words = {c for c in ('instagram', 'google', 'seo', 'youtube',
                                 'whatsapp', 'facebook', 'linkedin',
                                 'email') if c in texts['channels'].lower()}
    if channel_words and not any(
            c in texts['budget'].lower() for c in channel_words):
        consistency.append('Budget split does not mention your chosen '
                           'channels — allocate money per channel.')
    if texts['kpis'] and not _re.search(r'\d', texts['kpis']):
        consistency.append('KPIs need target numbers (e.g. CPL under '
                           '₹300, 50 leads/month).')
    total = round(sum(r['score'] for r in rows), 1)
    grade = ('Strategy-ready' if total >= 80 else
             'Good draft' if total >= 60 else
             'Needs depth' if total >= 40 else 'Just started')
    return {'simulated': True, 'score': total, 'maxScore': 100,
            'grade': grade, 'stages': rows,
            'completedStages': sum(1 for r in rows if r['score'] >= 4),
            'consistencyNotes': consistency,
            'note': 'Draft-content educational scoring — trainer '
                    'verification pending.'}
