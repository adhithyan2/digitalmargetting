"""Deterministic Topic Simulator Lab scoring & live simulation engine.

Pure Python, zero database dependency, zero randomness, zero eval/exec.
Same (lab, inputs, brand) ALWAYS produces the exact same score, rubric,
simulated metrics, and feedback.

All simulated metrics are explicitly labelled as simulated practice data.
Hidden ``scoring_key`` rules MUST never be returned by preview/get APIs.
"""
import re

ENGINE_VERSION = 'topic-lab-v1'
SIM_LABEL = 'Simulated practice data — not live marketing performance.'

DEFAULT_BRAND = {
    'name': 'BrewBox Cafe',
    'business_type': 'Local cafe',
    'city': 'Coimbatore',
    'audience': 'college students and young professionals',
    'offer': 'Free filter coffee with first brunch combo',
    'price_range': '₹150–₹450',
}


def brand_context(brand):
    """Normalise a practice brand dict/ORM object into safe strings."""
    if not brand:
        return dict(DEFAULT_BRAND)
    if isinstance(brand, dict):
        src = brand
    else:
        src = {
            'name': getattr(brand, 'name', None),
            'business_type': getattr(brand, 'business_type', None),
            'city': getattr(brand, 'city', None),
            'audience': getattr(brand, 'audience', None),
            'offer': getattr(brand, 'offer', None),
            'price_range': getattr(brand, 'price_range', None),
        }
    out = {}
    for key, fallback in DEFAULT_BRAND.items():
        val = (src.get(key) or '').strip() if isinstance(src.get(key), str) else ''
        out[key] = val or fallback
    return out


def personalize(value, brand):
    """Safely substitute {brand}, {city}, {business_type}, {audience}, {offer},
    {price_range} recursively using plain str.replace (never str.format)."""
    ctx = brand_context(brand)
    replacements = {
        'brand': ctx['name'],
        'name': ctx['name'],
        'business_type': ctx['business_type'],
        'city': ctx['city'],
        'audience': ctx['audience'],
        'offer': ctx['offer'],
        'price_range': ctx['price_range'],
    }
    if isinstance(value, str):
        text = value
        for key, replacement in replacements.items():
            text = text.replace('{' + key + '}', replacement)
        return text
    if isinstance(value, list):
        return [personalize(item, ctx) for item in value]
    if isinstance(value, dict):
        return {k: personalize(v, ctx) for k, v in value.items()}
    return value


def _str(val):
    if isinstance(val, str):
        return val.strip()
    if val is None:
        return ''
    return str(val).strip()


def _words(text):
    return [w for w in re.split(r'\s+', _str(text)) if w]


def _num(val, default=None):
    if isinstance(val, bool) or val is None or val == '':
        return default
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def _term_in(term, text_lower):
    t = str(term).lower().strip()
    if not t:
        return False
    if ' ' in t or '-' in t or '/' in t or len(t) <= 2:
        return t in text_lower
    return bool(re.search(r'\b' + re.escape(t), text_lower))


def _resolve_field(inputs, field):
    if not isinstance(inputs, dict):
        return None
    if field in inputs:
        return inputs[field]
    return None


def _eval_check(check, inputs, ctx):
    """Return (fraction 0..1, feedback_tip_or_None)."""
    ctype = check.get('type')
    field = check.get('field')
    val = _resolve_field(inputs, field) if field else None
    tip = personalize(check.get('tip') or '', ctx)

    if ctype == 'non_empty':
        min_chars = int(check.get('min_chars', 1))
        ok = len(_str(val)) >= min_chars
        return (1.0 if ok else 0.0), (None if ok else tip)

    if ctype == 'length_range':
        length = len(_str(val))
        lo = int(check.get('min', 1))
        hi = int(check.get('max', 200))
        if lo <= length <= hi:
            return 1.0, None
        if length == 0:
            return 0.0, tip
        if lo > length:
            frac = max(0.0, min(0.75, length / float(max(lo, 1))))
            return round(frac, 2), tip
        # Slightly over max
        over = length - hi
        frac = max(0.25, 1.0 - (over / float(max(hi, 1))))
        return round(frac, 2), tip

    if ctype == 'word_count':
        count = len(_words(val))
        lo = int(check.get('min', 1))
        hi = int(check.get('max', 500))
        if lo <= count <= hi:
            return 1.0, None
        if count == 0:
            return 0.0, tip
        if count < lo:
            return round(max(0.1, min(0.75, count / float(max(lo, 1)))), 2), tip
        over = count - hi
        return round(max(0.3, 1.0 - over / float(max(hi, 1))), 2), tip

    if ctype == 'contains_any':
        text_l = _str(val).lower()
        terms = personalize(check.get('terms') or [], ctx)
        hits = sum(1 for t in terms if _term_in(t, text_l))
        ok = hits >= int(check.get('min_hits', 1))
        if ok:
            return 1.0, None
        min_hits = max(1, int(check.get('min_hits', 1)))
        return round(hits / float(min_hits), 2), tip

    if ctype == 'contains_count':
        text_l = _str(val).lower()
        terms = personalize(check.get('terms') or [], ctx)
        min_hits = max(1, int(check.get('min_hits', len(terms) or 1)))
        hits = sum(1 for t in terms if _term_in(t, text_l))
        frac = min(1.0, hits / float(min_hits))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'contains_brand':
        text_l = _str(val).lower()
        brand_name = ctx['name'].lower().strip()
        if not brand_name:
            return 1.0, None
        first_word = brand_name.split()[0]
        ok = brand_name in text_l or (len(first_word) >= 3 and first_word in text_l)
        return (1.0 if ok else 0.0), (None if ok else tip)

    if ctype == 'contains_city':
        text_l = _str(val).lower()
        city = ctx['city'].lower().strip()
        ok = bool(city) and city in text_l
        return (1.0 if ok else 0.0), (None if ok else tip)

    if ctype == 'contains_number':
        ok = bool(re.search(r'\d', _str(val)))
        return (1.0 if ok else 0.0), (None if ok else tip)

    if ctype == 'excludes_any':
        text = _str(val)
        if not text:
            return 0.0, tip
        text_l = text.lower()
        terms = check.get('terms') or []
        found = any(
            (bool(re.search(r'\s', text)) if str(t) == ' ' else _term_in(t, text_l))
            for t in terms
        )
        return (0.0 if found else 1.0), (tip if found else None)

    if ctype == 'url_slug_check':
        slug = _str(val).lstrip('/').rstrip('/')
        if not slug:
            return 0.0, tip
        score = 0.0
        parts = 4.0
        if re.fullmatch(r'[a-z0-9-]+', slug):
            score += 1.0
        if 4 <= len(slug) <= int(check.get('max', 45)):
            score += 1.0
        if '-' in slug and '--' not in slug:
            score += 1.0
        terms = check.get('terms') or []
        if not terms or any(t.lower() in slug for t in terms):
            score += 1.0
        frac = score / parts
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'equals':
        expected = check.get('expected')
        ok = _str(val).lower() == _str(expected).lower()
        return (1.0 if ok else 0.0), (None if ok else tip)

    if ctype == 'in_set':
        expected = {str(x).lower() for x in (check.get('expected') or [])}
        ok = _str(val).lower() in expected
        return (1.0 if ok else 0.0), (None if ok else tip)

    if ctype == 'multi_match':
        if not isinstance(val, list):
            return 0.0, tip
        picked = {str(x) for x in val}
        expected = {str(x) for x in (check.get('expected') or [])}
        bad = {str(x) for x in (check.get('bad') or [])}
        if not expected:
            return 1.0, None
        hits = len(picked & expected)
        penalties = len(picked & bad)
        max_picks = check.get('max_picks')
        extra_pen = 0
        if max_picks is not None and len(picked) > int(max_picks):
            extra_pen = len(picked) - int(max_picks)
        raw = (hits - 0.5 * penalties - 0.5 * extra_pen) / float(len(expected))
        frac = max(0.0, min(1.0, raw))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'mapping_match':
        expected = check.get('expected') or {}
        if not isinstance(val, dict) or not expected:
            return 0.0, tip
        hits = sum(1 for k, v in expected.items()
                   if _str(val.get(k)).lower() == _str(v).lower())
        frac = hits / float(len(expected))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'ordering_match':
        expected = [str(x) for x in (check.get('expected') or [])]
        if not isinstance(val, list) or not expected:
            return 0.0, tip
        hits = sum(1 for i, item in enumerate(expected)
                   if i < len(val) and str(val[i]) == item)
        frac = hits / float(len(expected))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'number_tolerance':
        num = _num(val)
        expected = _num(check.get('expected'))
        tol = float(check.get('tolerance', 0.01))
        ptol = float(check.get('partial_tolerance', max(tol * 3, 1.0)))
        if num is None or expected is None:
            return 0.0, tip
        diff = abs(num - expected)
        if diff <= tol:
            return 1.0, None
        if diff <= ptol:
            return 0.5, tip
        return 0.0, tip

    if ctype == 'allocation_sum':
        if not isinstance(val, dict) or not val:
            return 0.0, tip
        total = sum(_num(v, 0.0) for v in val.values())
        target = float(check.get('target', 100.0))
        tol = float(check.get('tolerance', 1.0))
        diff = abs(total - target)
        if diff <= tol:
            return 1.0, None
        if diff <= 10:
            return 0.4, tip
        return 0.0, tip

    if ctype == 'allocation_targets':
        if not isinstance(val, dict):
            return 0.0, tip
        ranges = check.get('ranges') or {}
        if not ranges:
            return 1.0, None
        score = 0.0
        for key, bounds in ranges.items():
            lo, hi = float(bounds[0]), float(bounds[1])
            num = _num(val.get(key), 0.0)
            if lo <= num <= hi:
                score += 1.0
            elif (lo - 10) <= num <= (hi + 10):
                score += 0.5
        frac = score / float(len(ranges))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'checklist_score':
        if not isinstance(val, list):
            return 0.0, tip
        picked = {str(x) for x in val}
        good = {str(x) for x in (check.get('good') or [])}
        bad = {str(x) for x in (check.get('bad') or [])}
        if not good:
            return 1.0, None
        hits = len(picked & good)
        penalties = len(picked & bad)
        frac = max(0.0, min(1.0, (hits - 0.6 * penalties) / float(len(good))))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'distinct_fields':
        fields = check.get('fields') or []
        min_chars = int(check.get('min_chars', 3))
        values = [_str(_resolve_field(inputs, f)) for f in fields]
        non_empty = [v for v in values if len(v) >= min_chars]
        distinct = len({v.lower() for v in non_empty})
        if not fields:
            return 1.0, None
        frac = distinct / float(len(fields))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'field_count_filled':
        fields = check.get('fields') or []
        min_chars = int(check.get('min_chars', 3))
        filled = sum(1 for f in fields if len(_str(_resolve_field(inputs, f))) >= min_chars)
        if not fields:
            return 1.0, None
        frac = filled / float(len(fields))
        return round(frac, 2), (None if frac >= 1.0 else tip)

    if ctype == 'boolean_equals':
        expected = bool(check.get('expected'))
        actual = bool(val)
        return (1.0 if actual == expected else 0.0), (None if actual == expected else tip)

    return 0.0, tip


def _simulate_metrics(lab, inputs, ctx, score_hint=None):
    """Compute deterministic simulated outcome metrics + rich preview card.

    ``score_hint`` is only used inside final scoring; during live preview we
    compute pure observable heuristics without revealing hidden answers.
    """
    sim = (getattr(lab, 'scoring_key', None) or {}).get('simulation') or {}
    kind = getattr(lab, 'preview_mode', None) or sim.get('kind') or 'metrics'
    inputs = inputs if isinstance(inputs, dict) else {}

    if kind == 'seo_serp':
        title = _str(inputs.get('title_tag'))
        meta = _str(inputs.get('meta_description'))
        slug = _str(inputs.get('url_slug')).lstrip('/')
        h1 = _str(inputs.get('h1'))
        faq = _str(inputs.get('faq_answer'))
        kw = _str(inputs.get('primary_keyword') or sim.get('keyword') or 'cafe near me').lower()
        t_len, m_len, faq_words = len(title), len(meta), len(_words(faq))
        quality = 20
        if 35 <= t_len <= 60:
            quality += 20
        elif 20 <= t_len <= 70:
            quality += 10
        if kw and kw in title.lower():
            quality += 15
        if 110 <= m_len <= 155:
            quality += 15
        elif 60 <= m_len <= 170:
            quality += 7
        if slug and re.fullmatch(r'[a-z0-9-]+', slug) and len(slug) <= 45:
            quality += 10
        if h1 and (not kw or any(w in h1.lower() for w in kw.split()[:2])):
            quality += 10
        if 30 <= faq_words <= 65:
            quality += 10
        est_pos = max(1, min(32, round(30 - (quality / 100.0) * 26)))
        ctr = round(max(0.8, 18.5 * (0.78 ** (est_pos - 1))), 1)
        impressions = int(sim.get('monthly_impressions', 4200))
        clicks = round(impressions * ctr / 100.0)
        return {
            'previewKind': 'seo_serp',
            'metrics': [
                {'key': 'est_position', 'label': 'Est. SERP Position', 'value': f'#{est_pos}', 'tone': 'good' if est_pos <= 8 else ('warn' if est_pos <= 15 else 'bad')},
                {'key': 'est_ctr', 'label': 'Est. Organic CTR', 'value': f'{ctr}%', 'tone': 'good' if ctr >= 6 else 'warn'},
                {'key': 'est_clicks', 'label': 'Est. Monthly Clicks', 'value': clicks, 'tone': 'good' if clicks >= 220 else 'warn'},
                {'key': 'aeo_readiness', 'label': 'AEO Snippet Fit', 'value': 'Ready' if 30 <= faq_words <= 65 else 'Needs tuning', 'tone': 'good' if 30 <= faq_words <= 65 else 'warn'},
            ],
            'previewCard': {
                'type': 'serp',
                'url': f"https://www.{re.sub(r'[^a-z0-9]', '', ctx['name'].lower()) or 'practicebrand'}.in/{slug or 'page'}",
                'title': title or '(Enter a title tag under 60 chars)',
                'titleLen': t_len,
                'meta': meta or '(Enter a meta description under 155 chars)',
                'metaLen': m_len,
                'h1': h1 or '(Enter your page H1)',
                'faqWords': faq_words,
            },
        }

    if kind == 'landing_page':
        headline = _str(inputs.get('headline'))
        sub = _str(inputs.get('subheadline'))
        cta = _str(inputs.get('cta_text'))
        proof = _str(inputs.get('trust_signal'))
        fields_order = inputs.get('section_order') if isinstance(inputs.get('section_order'), list) else []
        score_est = 15
        if 18 <= len(headline) <= 70:
            score_est += 20
        if any(w in headline.lower() for w in ('free', 'get', 'book', 'save', 'start', 'trial', 'off', 'demo', 'consult', '%')):
            score_est += 10
        if len(sub) >= 20:
            score_est += 10
        if 2 <= len(_words(cta)) <= 5 and len(cta) >= 6:
            score_est += 15
        if len(proof) >= 15:
            score_est += 15
        if fields_order and fields_order[0] == 'headline':
            score_est += 15
        cvr = round(1.1 + (score_est / 100.0) * 5.2, 2)
        bounce = round(max(24, 78 - score_est * 0.48))
        visits = int(sim.get('monthly_visits', 2000))
        leads = round(visits * cvr / 100.0)
        return {
            'previewKind': 'landing_page',
            'metrics': [
                {'key': 'est_cvr', 'label': 'Est. Conversion Rate', 'value': f'{cvr}%', 'tone': 'good' if cvr >= 4.0 else ('warn' if cvr >= 2.5 else 'bad')},
                {'key': 'est_bounce', 'label': 'Est. Bounce Rate', 'value': f'{bounce}%', 'tone': 'good' if bounce <= 45 else 'warn'},
                {'key': 'est_leads', 'label': 'Est. Leads / 2,000 visits', 'value': leads, 'tone': 'good' if leads >= 80 else 'warn'},
                {'key': 'cta_words', 'label': 'CTA Length', 'value': f'{len(_words(cta))} words', 'tone': 'good' if 2 <= len(_words(cta)) <= 5 else 'warn'},
            ],
            'previewCard': {
                'type': 'landing_page',
                'brand': ctx['name'],
                'headline': headline or '(Write a clear, outcome-focused headline)',
                'subheadline': sub or '(Who is this for and what is the offer?)',
                'cta': cta or 'Submit',
                'trust': proof or '(Add a specific review, rating or proof point)',
            },
        }

    if kind == 'cro_form':
        fields = inputs.get('form_fields') if isinstance(inputs.get('form_fields'), list) else []
        n_fields = len(fields)
        ab_test = _str(inputs.get('first_ab_test'))
        incentive = _str(inputs.get('offer_hook'))
        visits = int(sim.get('monthly_visits', 2500))
        base_rate = 6.2
        if n_fields == 0:
            cvr = 0.0
        else:
            cvr = max(1.0, base_rate - max(0, n_fields - 3) * 0.95)
            if 'phone' in fields and 'name' in fields and n_fields <= 4:
                cvr += 0.8
            if ab_test:
                cvr += 0.5
            if len(incentive) >= 12:
                cvr += 0.6
        cvr = round(min(10.5, cvr), 2)
        leads = round(visits * cvr / 100.0)
        spend = float(sim.get('ad_spend', 25000))
        cpa = round(spend / max(leads, 1))
        return {
            'previewKind': 'cro_form',
            'metrics': [
                {'key': 'field_count', 'label': 'Form Fields Selected', 'value': n_fields, 'tone': 'good' if 2 <= n_fields <= 4 else 'bad'},
                {'key': 'est_cvr', 'label': 'Est. Form Completion', 'value': f'{cvr}%', 'tone': 'good' if cvr >= 5.0 else 'warn'},
                {'key': 'est_leads', 'label': 'Est. Monthly Leads', 'value': leads, 'tone': 'good' if leads >= 120 else 'warn'},
                {'key': 'est_cpa', 'label': 'Est. Cost / Lead', 'value': f'₹{cpa:,}', 'tone': 'good' if cpa <= 220 else 'warn'},
            ],
            'previewCard': {
                'type': 'form_preview',
                'brand': ctx['name'],
                'fields': fields,
                'offer': incentive or '(Add a clear offer hook above the form)',
                'cvr': cvr,
            },
        }

    if kind == 'speed_audit':
        fixes = inputs.get('priority_fixes') if isinstance(inputs.get('priority_fixes'), list) else []
        mobile_score = 38
        lcp = 6.2
        trust_score = 30
        boosts = {
            'compress_images': (22, -1.9, 0),
            'remove_scripts': (14, -1.1, 0),
            'lazy_load': (9, -0.7, 0),
            'browser_cache': (8, -0.5, 0),
            'thumb_cta': (5, 0, 15),
            'ssl_https': (2, 0, 22),
            'add_reviews': (0, 0, 22),
            'whatsapp_btn': (3, 0, 11),
            'auto_popup': (-14, 0.8, -12),
            'heavy_video': (-18, 1.5, 0),
            'tiny_text': (-10, 0, -10),
        }
        for fx in fixes:
            dm, dl, dt = boosts.get(fx, (0, 0, 0))
            mobile_score += dm
            lcp += dl
            trust_score += dt
        mobile_score = max(10, min(98, mobile_score))
        lcp = round(max(1.2, min(9.5, lcp)), 1)
        trust_score = max(10, min(100, trust_score))
        bounce = round(max(22, 82 - mobile_score * 0.52))
        return {
            'previewKind': 'speed_audit',
            'metrics': [
                {'key': 'pagespeed', 'label': 'Est. Mobile PageSpeed', 'value': f'{mobile_score}/100', 'tone': 'good' if mobile_score >= 75 else ('warn' if mobile_score >= 55 else 'bad')},
                {'key': 'lcp', 'label': 'Est. Load Time (LCP)', 'value': f'{lcp}s', 'tone': 'good' if lcp <= 2.8 else 'warn'},
                {'key': 'trust', 'label': 'Trust Score', 'value': f'{trust_score}/100', 'tone': 'good' if trust_score >= 70 else 'warn'},
                {'key': 'bounce', 'label': 'Est. Mobile Bounce', 'value': f'{bounce}%', 'tone': 'good' if bounce <= 45 else 'warn'},
            ],
            'previewCard': {
                'type': 'audit_gauges',
                'speed': mobile_score,
                'trust': trust_score,
                'lcp': lcp,
                'selectedFixes': len(fixes),
            },
        }

    if kind == 'content_calendar':
        slots = inputs.get('calendar_map') if isinstance(inputs.get('calendar_map'), dict) else {}
        pillar_split = inputs.get('pillar_split') if isinstance(inputs.get('pillar_split'), dict) else {}
        hashtags_raw = _str(inputs.get('hashtag_set'))
        hashtags = [h for h in re.split(r'[\s,]+', hashtags_raw) if h.startswith('#')]
        theme = _str(inputs.get('calendar_theme') or inputs.get('lead_magnet_hook'))
        if pillar_split:
            total_pct = round(sum(_num(v, 0.0) for v in pillar_split.values()), 1)
            active = sum(1 for v in pillar_split.values() if _num(v, 0.0) > 0)
            balanced = all(10 <= _num(v, 0.0) <= 45 for v in pillar_split.values()) and abs(total_pct - 100) <= 1
            tag_ok = 3 <= len(hashtags) <= 8
            est_reach = int(sim.get('base_reach', 3500)) + (1800 if balanced else 600) + (900 if tag_ok else 0) + (400 if len(theme) >= 12 else 0)
            est_saves = round(est_reach * (0.042 if balanced else 0.022))
            pillar_bars = [
                {'key': k, 'label': k.replace('_', ' ').title(), 'pct': max(0.0, _num(v, 0.0))}
                for k, v in pillar_split.items()
            ]
            return {
                'previewKind': 'content_calendar',
                'metrics': [
                    {'key': 'pillar_total', 'label': 'Pillar Mix Total', 'value': f'{total_pct}%', 'tone': 'good' if abs(total_pct - 100) <= 1 else 'bad'},
                    {'key': 'active_pillars', 'label': 'Active Pillars', 'value': f'{active}/{len(pillar_split)}', 'tone': 'good' if active >= 4 else 'warn'},
                    {'key': 'hashtag_count', 'label': 'Clean Hashtags', 'value': len(hashtags), 'tone': 'good' if tag_ok else 'warn'},
                    {'key': 'est_saves', 'label': 'Est. Monthly Saves', 'value': est_saves, 'tone': 'good' if est_saves >= 200 else 'warn'},
                ],
                'previewCard': {
                    'type': 'content_calendar',
                    'brand': ctx['name'],
                    'mode': 'pillars',
                    'theme': theme or '(Define your content focus or hashtag brand tag)',
                    'pillars': pillar_bars,
                    'hashtags': hashtags[:8],
                    'slots': [],
                },
            }

        slot_labels = sim.get('slot_labels') or {}
        filled_slots = []
        distinct_formats = set()
        for k, v in slots.items():
            val = _str(v)
            if val:
                distinct_formats.add(val.lower())
            filled_slots.append({
                'day': slot_labels.get(k, k.replace('_', ' ').title()),
                'value': val.replace('_', ' ').title() if val else '— Empty —',
                'filled': bool(val),
            })
        if not filled_slots and slot_labels:
            for k, lbl in slot_labels.items():
                filled_slots.append({'day': lbl, 'value': '— Empty —', 'filled': False})
        planned = sum(1 for s in filled_slots if s['filled'])
        total_slots = max(len(filled_slots), 1)
        variety = len(distinct_formats)
        est_reach = round(planned * 1250 + variety * 900 + (800 if len(theme) >= 12 else 0))
        est_leads = round(est_reach * (0.018 if variety >= 3 else 0.010))
        return {
            'previewKind': 'content_calendar',
            'metrics': [
                {'key': 'posts_planned', 'label': 'Slots Scheduled', 'value': f'{planned}/{total_slots}', 'tone': 'good' if planned == total_slots else 'warn'},
                {'key': 'format_variety', 'label': 'Format Variety', 'value': f'{variety} types', 'tone': 'good' if variety >= 3 else 'warn'},
                {'key': 'est_reach', 'label': 'Est. Weekly Reach', 'value': f'{est_reach:,}', 'tone': 'good' if est_reach >= 7500 else 'warn'},
                {'key': 'est_leads', 'label': 'Est. Content Leads', 'value': est_leads, 'tone': 'good' if est_leads >= 120 else 'warn'},
            ],
            'previewCard': {
                'type': 'content_calendar',
                'brand': ctx['name'],
                'mode': 'weekly',
                'theme': theme or '(Add a weekly campaign theme or CTA hook)',
                'slots': filled_slots,
                'pillars': [],
                'hashtags': hashtags[:8],
            },
        }

    if kind == 'social_reel':
        hook = _str(inputs.get('reel_hook'))
        body = _str(inputs.get('reel_body'))
        cta = _str(inputs.get('reel_cta'))
        caption = _str(inputs.get('caption_text'))
        hashtags_raw = _str(inputs.get('hashtag_set'))
        hashtags = [h for h in re.split(r'[\s,]+', hashtags_raw) if h.startswith('#')]
        checklist = inputs.get('reel_checklist') if isinstance(inputs.get('reel_checklist'), list) else []

        hook_words = len(_words(hook))
        hold_rate = 24
        if 4 <= hook_words <= 14:
            hold_rate += 16
        elif hook_words > 0:
            hold_rate += 6
        if any(w in hook.lower() for w in ('stop', 'mistake', 'secret', 'how', 'why', 'free', 'never', 'don\'t', 'dont', '3 ', '5 ', '?', '!')) or re.search(r'\d', hook):
            hold_rate += 14
        if 'on_screen_captions' in checklist:
            hold_rate += 11
        if 'vertical_9_16' in checklist:
            hold_rate += 6
        if 'slow_logo_intro' in checklist:
            hold_rate -= 18
        if 'trending_audio_mismatch' in checklist:
            hold_rate -= 12
        hold_rate = max(12, min(78, hold_rate))

        completion = 22
        if 18 <= len(_words(body)) <= 75:
            completion += 18
        if 'on_screen_captions' in checklist:
            completion += 12
        if 'fast_cuts' in checklist:
            completion += 8
        if len(cta) >= 10:
            completion += 8
        if 'slow_logo_intro' in checklist:
            completion -= 12
        completion = max(10, min(76, completion))

        base_views = int(sim.get('base_views', 2400))
        est_views = round(base_views * (hold_rate / 32.0) * (completion / 35.0))
        save_rate = 1.2 + (1.8 if len(caption) >= 40 else 0.3) + (0.9 if 3 <= len(hashtags) <= 8 else 0.0)
        est_saves = round(est_views * save_rate / 100.0)
        return {
            'previewKind': 'social_reel',
            'metrics': [
                {'key': 'hold_rate', 'label': 'Est. 3s Hook Hold', 'value': f'{hold_rate}%', 'tone': 'good' if hold_rate >= 55 else ('warn' if hold_rate >= 40 else 'bad')},
                {'key': 'completion', 'label': 'Est. Watch Complete', 'value': f'{completion}%', 'tone': 'good' if completion >= 52 else 'warn'},
                {'key': 'est_views', 'label': 'Est. Organic Views', 'value': f'{est_views:,}', 'tone': 'good' if est_views >= 5000 else 'warn'},
                {'key': 'est_saves', 'label': 'Est. Saves', 'value': est_saves, 'tone': 'good' if est_saves >= 120 else 'warn'},
            ],
            'previewCard': {
                'type': 'social_reel',
                'brand': ctx['name'],
                'handle': '@' + (re.sub(r'[^a-z0-9]', '', ctx['name'].lower()) or 'practicebrand'),
                'hook': hook or '(Write a punchy 3-second hook that stops the scroll)',
                'hookWords': hook_words,
                'body': body or '(Add 2–3 quick value tips or proof shots)',
                'cta': cta or '(End with a clear action: Save / Comment / Link in bio)',
                'caption': caption or '(Add a scannable caption with value + keyword)',
                'hashtags': hashtags[:8],
                'hasCaptions': 'on_screen_captions' in checklist,
            },
        }

    if kind == 'search_ad_preview':
        raw_headlines = [
            _str(inputs.get(f'headline_{i}')) for i in range(1, 11)
        ]
        # Pinned headlines lead the preview combination, as in Google Ads.
        pinned = []
        for pin_field in ('pin_position_1', 'pin_position_2'):
            pin = _str(inputs.get(pin_field))
            if pin.startswith('headline_'):
                idx = int(pin.split('_')[1]) - 1
                if 0 <= idx < len(raw_headlines) and raw_headlines[idx]:
                    pinned.append(raw_headlines[idx])
        raw_descs = [
            _str(inputs.get(f'description_{i}')) for i in range(1, 5)
        ]
        assets = inputs.get('ad_assets') if isinstance(inputs.get('ad_assets'), list) else []
        match_map = inputs.get('match_map') if isinstance(inputs.get('match_map'), dict) else {}
        neg_kws = inputs.get('negative_keywords') if isinstance(inputs.get('negative_keywords'), list) else []
        display_path = _str(inputs.get('display_path') or 'offers').lstrip('/').lower()[:30]
        domain_slug = re.sub(r'[^a-z0-9]', '', ctx['name'].lower()) or 'practicebrand'

        headlines = [{'text': h, 'len': len(h), 'ok': 6 <= len(h) <= 30} for h in raw_headlines if h]
        descs = [{'text': d, 'len': len(d), 'ok': 30 <= len(d) <= 90} for d in raw_descs if d]
        h_ok = sum(1 for h in headlines if h['ok'])
        d_ok = sum(1 for d in descs if d['ok'])
        distinct_h = len({h['text'].lower() for h in headlines})

        if headlines or descs:
            strength_pts = h_ok * 8 + d_ok * 9 + (10 if distinct_h >= 8 else 5 if distinct_h >= 4 else 0) + min(18, len(assets) * 4) + (6 if len(pinned) == 2 else 0)
            strength_pts -= sum(10 for h in headlines if h['len'] > 30)
            strength_pts -= sum(10 for d in descs if d['len'] > 90)
            strength_pts = max(5, min(100, strength_pts))
            strength_label = 'Excellent' if strength_pts >= 85 else ('Good' if strength_pts >= 65 else ('Average' if strength_pts >= 40 else 'Poor'))
            est_qs = max(2, min(10, round(3 + strength_pts * 0.07)))
            est_ctr = round(1.8 + strength_pts * 0.062, 1)
            est_cpc = max(14, round(42 - est_qs * 2.4))
            return {
                'previewKind': 'search_ad_preview',
                'metrics': [
                    {'key': 'ad_strength', 'label': 'Est. Ad Strength', 'value': strength_label, 'tone': 'good' if strength_label in ('Good', 'Excellent') else ('warn' if strength_label == 'Average' else 'bad')},
                    {'key': 'est_qs', 'label': 'Est. Quality Score', 'value': f'{est_qs}/10', 'tone': 'good' if est_qs >= 7 else 'warn'},
                    {'key': 'est_ctr', 'label': 'Est. Search CTR', 'value': f'{est_ctr}%', 'tone': 'good' if est_ctr >= 5.5 else 'warn'},
                    {'key': 'est_cpc', 'label': 'Est. Avg. CPC', 'value': f'₹{est_cpc}', 'tone': 'good' if est_cpc <= 25 else 'warn'},
                ],
                'previewCard': {
                    'type': 'search_ad',
                    'url': f'www.{domain_slug}.in/{display_path}',
                    'headlines': ([{'text': t, 'len': len(t), 'ok': 6 <= len(t) <= 30, 'pinned': True} for t in pinned]
                                  + [h for h in headlines if h['text'] not in pinned]) if headlines else [{'text': '(Add RSA headlines ≤ 30 chars)', 'len': 0, 'ok': False}],
                    'descriptions': descs if descs else [{'text': '(Add descriptions ≤ 90 chars)', 'len': 0, 'ok': False}],
                    'assets': ([_str(inputs.get(f)) for f in
                                ('sitelink_1', 'sitelink_2', 'callout_1', 'callout_2')
                                if _str(inputs.get(f))]
                               + [a.replace('_', ' ').title() for a in assets[:6]])[:8],
                    'adStrength': strength_label,
                    'matchCount': len([v for v in match_map.values() if _str(v)]),
                    'negativeCount': len(neg_kws),
                },
            }

        # Fallback for match-type / account-structure labs using search_ad_preview
        mapped = len([v for v in match_map.values() if _str(v)])
        good_negs = {'free', 'jobs', 'job', 'pdf', 'salary', 'diy', 'course', 'syllabus', 'intern', 'internship'}
        neg_hits = sum(1 for k in neg_kws if k in good_negs)
        waste_pct = max(4, min(48, 38 - neg_hits * 7 - mapped * 2))
        est_qs = max(3, min(10, 4 + mapped + (2 if neg_hits >= 3 else 0)))
        est_cpc = max(14, round(38 - est_qs * 2.0))
        return {
            'previewKind': 'search_ad_preview',
            'metrics': [
                {'key': 'keywords_sorted', 'label': 'Keywords Classified', 'value': f'{mapped}/{max(len(match_map), 4)}', 'tone': 'good' if mapped >= 4 else 'warn'},
                {'key': 'wasted_spend', 'label': 'Est. Wasted Spend', 'value': f'{waste_pct}%', 'tone': 'good' if waste_pct <= 14 else ('warn' if waste_pct <= 24 else 'bad')},
                {'key': 'est_qs', 'label': 'Est. Quality Score', 'value': f'{est_qs}/10', 'tone': 'good' if est_qs >= 7 else 'warn'},
                {'key': 'est_cpc', 'label': 'Est. Avg. CPC', 'value': f'₹{est_cpc}', 'tone': 'good' if est_cpc <= 24 else 'warn'},
            ],
            'previewCard': {
                'type': 'search_ad',
                'url': f'www.{domain_slug}.in/{display_path}',
                'headlines': [
                    {'text': f"{ctx['name'][:20]} | {ctx['city'][:7]}".strip(), 'len': len(ctx['name'][:20]), 'ok': True},
                    {'text': 'Book Today — Fast Reply', 'len': 23, 'ok': True},
                ],
                'descriptions': [
                    {'text': f"Serving {ctx['audience'][:40]} in {ctx['city']}. Claim your offer today.", 'len': 68, 'ok': True},
                ],
                'assets': [f'{len(neg_kws)} Negatives Blocked'] if neg_kws else [],
                'adStrength': 'Preview',
                'matchCount': mapped,
                'negativeCount': len(neg_kws),
            },
        }

    if kind == 'meta_ad_preview':
        budget = float(_num(inputs.get('monthly_budget'), sim.get('budget', 15000)))
        if budget <= 0:
            budget = 15000.0
        primary_text = _str(inputs.get('primary_text') or inputs.get('retargeting_angle') or inputs.get('ads_manager_reason'))
        headline = _str(inputs.get('ad_headline'))
        cta = _str(inputs.get('cta_button') or 'Learn More')
        fmt = _str(inputs.get('creative_format'))
        checklist = inputs.get('creative_checklist') if isinstance(inputs.get('creative_checklist'), list) else []
        placements = inputs.get('placements') if isinstance(inputs.get('placements'), list) else []
        meta_split = inputs.get('meta_split') if isinstance(inputs.get('meta_split'), dict) else {}
        pixel_checks = inputs.get('pixel_checks') if isinstance(inputs.get('pixel_checks'), list) else []
        fatigue_fix = _str(inputs.get('fatigue_fix'))
        high_ctr_fix = _str(inputs.get('high_ctr_fix'))
        handle = '@' + (re.sub(r'[^a-z0-9]', '', ctx['name'].lower()) or 'practicebrand')
        mode = sim.get('mode') or 'creative'

        # Budget & Pixel allocation mode
        if meta_split:
            total_pct = round(sum(_num(v, 0.0) for v in meta_split.values()), 1)
            cold = max(0.0, _num(meta_split.get('cold_interest'), 0.0))
            lal = max(0.0, _num(meta_split.get('lookalike_1pct'), 0.0))
            ret = max(0.0, _num(meta_split.get('retargeting'), 0.0))
            cpm = 185.0
            impressions = (budget / cpm) * 1000.0
            # Simulated CTR/CVR blend across ad sets (fictional)
            ctr_pct = 1.15 + (lal * 0.008) + (ret * 0.015) - (max(0.0, ret - 38) * 0.025)
            ctr_pct = round(max(0.7, min(2.9, ctr_pct)), 2)
            clicks = impressions * (ctr_pct / 100.0)
            base_cvr = 0.032 + (lal * 0.0005) + (ret * 0.0009)
            if 'lead_event' in pixel_checks and 'base_pixel' in pixel_checks:
                base_cvr += 0.012
            if fatigue_fix == 'refresh_creative':
                base_cvr += 0.005
            if high_ctr_fix == 'landing_page':
                base_cvr += 0.007
            leads = max(1, round(clicks * base_cvr))
            cpl = round(budget / leads)
            freq = round(max(1.4, min(6.8, 1.8 + (ret / 100.0) * 6.5 - (1.2 if fatigue_fix == 'refresh_creative' else 0.0))), 1)
            bars = [
                {'key': k, 'label': k.replace('_', ' ').title(), 'pct': max(0.0, _num(v, 0.0)), 'spend': round(budget * max(0.0, _num(v, 0.0)) / 100.0)}
                for k, v in meta_split.items()
            ]
            return {
                'previewKind': 'meta_ad_preview',
                'metrics': [
                    {'key': 'budget_total', 'label': 'Budget Allocated', 'value': f'{total_pct}%', 'tone': 'good' if abs(total_pct - 100) <= 1 else 'bad'},
                    {'key': 'est_ctr', 'label': 'Est. Meta CTR', 'value': f'{ctr_pct}%', 'tone': 'good' if ctr_pct >= 1.6 else 'warn'},
                    {'key': 'est_leads', 'label': 'Est. Monthly Leads', 'value': leads, 'tone': 'good' if leads >= 45 else 'warn'},
                    {'key': 'est_cpl', 'label': 'Est. Cost / Lead', 'value': f'₹{cpl:,}', 'tone': 'good' if cpl <= 380 else ('warn' if cpl <= 550 else 'bad')},
                ],
                'previewCard': {
                    'type': 'meta_ad',
                    'mode': 'budget',
                    'brand': ctx['name'],
                    'handle': handle,
                    'primaryText': f"Sponsored campaign for {ctx['audience']} in {ctx['city']}. Offer: {ctx['offer']}.",
                    'headline': f"₹{round(budget):,}/mo · Freq ~{freq}",
                    'cta': 'Get Offer',
                    'format': '3-Ad-Set Funnel',
                    'bars': bars,
                    'placements': ['FB Feed', 'IG Reels', 'IG Stories'],
                },
            }

        # Creative / Structure / Audience feed card mode
        ctr_pts = 0.55
        if 45 <= len(primary_text) <= 190:
            ctr_pts += 0.45
        elif len(primary_text) >= 20:
            ctr_pts += 0.2
        if 12 <= len(headline) <= 42:
            ctr_pts += 0.35
        if fmt in ('ugc_video', 'carousel_proof'):
            ctr_pts += 0.45
        elif fmt in ('logo_only', 'wall_of_text'):
            ctr_pts -= 0.2
        ctr_pts += sum(0.14 for k in ('hook_first_sec', 'clear_benefit', 'social_proof', 'readable_captions') if k in checklist)
        ctr_pts -= sum(0.25 for k in ('long_intro', 'no_cta') if k in checklist)
        ctr_pts += sum(0.12 for p in ('ig_reels', 'fb_feed', 'ig_stories') if p in placements)
        ctr_pct = round(max(0.35, min(2.85, ctr_pts)), 2)
        est_cpc = round(max(6.0, min(45.0, 28.0 - (ctr_pct - 0.6) * 8.5)), 1)
        est_clicks = round((budget / est_cpc))
        est_freq = round(max(1.5, min(4.8, 3.2 - (0.5 if fmt in ('ugc_video', 'carousel_proof') else 0.0))), 1)
        fmt_label = {
            'ugc_video': '9:16 UGC Video',
            'carousel_proof': 'Proof Carousel',
            'logo_only': 'Static Logo',
            'wall_of_text': 'Text Flyer',
        }.get(fmt, 'Feed & Reels Ad' if mode != 'audience' else 'Warm Retargeting Ad')
        placement_labels = [p.replace('_', ' ').upper() for p in placements[:4]]
        return {
            'previewKind': 'meta_ad_preview',
            'metrics': [
                {'key': 'est_ctr', 'label': 'Est. Meta CTR', 'value': f'{ctr_pct}%', 'tone': 'good' if ctr_pct >= 1.4 else ('warn' if ctr_pct >= 0.9 else 'bad')},
                {'key': 'est_cpc', 'label': 'Est. CPC', 'value': f'₹{est_cpc}', 'tone': 'good' if est_cpc <= 16 else 'warn'},
                {'key': 'est_clicks', 'label': 'Est. Clicks / ₹15k', 'value': f'{est_clicks:,}', 'tone': 'good' if est_clicks >= 900 else 'warn'},
                {'key': 'est_freq', 'label': 'Est. Frequency', 'value': f'{est_freq}×', 'tone': 'good' if est_freq <= 3.0 else 'warn'},
            ],
            'previewCard': {
                'type': 'meta_ad',
                'mode': mode,
                'brand': ctx['name'],
                'handle': handle,
                'primaryText': primary_text or f"(Write scroll-stopping primary text for {ctx['name']} in {ctx['city']})",
                'headline': headline or f"{ctx['offer'][:42]}",
                'cta': cta,
                'format': fmt_label,
                'bars': [],
                'placements': placement_labels,
            },
        }

    if kind == 'email_seq':
        subject = _str(inputs.get('email_subject'))
        preheader = _str(inputs.get('email_preheader'))
        wa_msg = _str(inputs.get('whatsapp_message'))
        seq_order = inputs.get('sequence_order') if isinstance(inputs.get('sequence_order'), list) else []
        consent = inputs.get('consent_checklist') if isinstance(inputs.get('consent_checklist'), list) else []
        wa_comp = inputs.get('wa_compliance') if isinstance(inputs.get('wa_compliance'), list) else []
        deliv_fixes = inputs.get('deliverability_fixes') if isinstance(inputs.get('deliverability_fixes'), list) else []
        nurture_split = inputs.get('nurture_split') if isinstance(inputs.get('nurture_split'), dict) else {}
        magnet = _str(inputs.get('lead_magnet_hook'))
        mode = sim.get('mode') or 'sequence'

        open_rate = 22.0
        if 20 <= len(subject) <= 55:
            open_rate += 14.0
        elif len(subject) > 0:
            open_rate += 5.0
        if 30 <= len(preheader) <= 95:
            open_rate += 7.0
        if any(w in subject.lower() for w in ('buy now!!!', 'urgent cash', '100% free!!!', 'winner')):
            open_rate -= 14.0
        if 'explicit_optin' in consent:
            open_rate += 8.0
        if 'buy_50k' in consent or 'prechecked_spam' in consent:
            open_rate -= 18.0
        open_rate += sum(4.0 for k in ('remove_bounces', 'auth_dns', 'send_test') if k in deliv_fixes)
        open_rate -= sum(8.0 for k in ('resend_same', 'hide_unsub') if k in deliv_fixes)
        open_rate = round(max(6.0, min(62.0, open_rate)), 1)

        ctr_rate = 1.6
        if 'single_cta' in deliv_fixes:
            ctr_rate += 1.4
        if len(seq_order) == 5 and seq_order[0] == 'deliver_guide':
            ctr_rate += 1.2
        if nurture_split:
            edu = _num(nurture_split.get('education'), 0.0)
            if 30 <= edu <= 50:
                ctr_rate += 0.9
        ctr_rate = round(max(0.4, min(7.5, ctr_rate)), 1)

        bounce_rate = 10.0 if mode == 'deliverability' else 1.8
        if 'remove_bounces' in deliv_fixes:
            bounce_rate -= 5.8
        if 'auth_dns' in deliv_fixes:
            bounce_rate -= 2.2
        if 'buy_50k' in consent:
            bounce_rate += 9.5
        bounce_rate = round(max(0.5, min(18.0, bounce_rate)), 1)

        has_optout = any(k in wa_msg.lower() for k in ('stop', 'opt out', 'opt-out', 'unsubscribe'))
        wa_risk = 'Low'
        if 'daily_blast' in wa_comp or 'ignore_blocks' in wa_comp or (wa_msg and not has_optout):
            wa_risk = 'High'
        elif mode == 'whatsapp_nurture' and not wa_msg:
            wa_risk = 'Pending'

        step_labels = {
            'deliver_guide': 'D0 · Lead Magnet',
            'common_mistakes': 'D2 · Mistakes Guide',
            'proof_story': 'D5 · Customer Proof',
            'invite_event': 'D8 · Demo / Q&A',
            'offer_cta': 'D12 · Offer CTA',
        }
        steps_preview = [step_labels.get(sid, sid.replace('_', ' ').title()) for sid in seq_order]
        bars = [
            {'key': k, 'label': k.replace('_', ' ').title(), 'pct': max(0.0, _num(v, 0.0))}
            for k, v in nurture_split.items()
        ]
        metrics = [
            {'key': 'est_open', 'label': 'Est. Open Rate', 'value': f'{open_rate}%', 'tone': 'good' if open_rate >= 35 else ('warn' if open_rate >= 22 else 'bad')},
            {'key': 'est_ctr', 'label': 'Est. Click Rate', 'value': f'{ctr_rate}%', 'tone': 'good' if ctr_rate >= 3.0 else 'warn'},
            {'key': 'est_bounce', 'label': 'Est. Bounce Rate', 'value': f'{bounce_rate}%', 'tone': 'good' if bounce_rate <= 2.5 else ('warn' if bounce_rate <= 5.0 else 'bad')},
            {'key': 'wa_risk' if mode == 'whatsapp_nurture' else 'spam_safety',
             'label': 'WA Block Risk' if mode == 'whatsapp_nurture' else 'Inbox Safety',
             'value': wa_risk if mode == 'whatsapp_nurture' else ('Strong' if bounce_rate <= 2.5 and open_rate >= 32 else 'At Risk'),
             'tone': 'good' if (wa_risk == 'Low' if mode == 'whatsapp_nurture' else (bounce_rate <= 2.5 and open_rate >= 32)) else ('bad' if wa_risk == 'High' else 'warn')},
        ]
        return {
            'previewKind': 'email_seq',
            'metrics': metrics,
            'previewCard': {
                'type': 'email_seq',
                'mode': mode,
                'brand': ctx['name'],
                'sender': f"hello@{re.sub(r'[^a-z0-9]', '', ctx['name'].lower()) or 'practicebrand'}.in",
                'subject': subject or (magnet if magnet else '(Write an inbox-ready subject line, 20–55 chars)'),
                'preheader': preheader or '(Add preview text that complements your subject line)',
                'steps': steps_preview,
                'whatsapp': wa_msg,
                'hasOptOut': has_optout,
                'bars': bars,
            },
        }

    if kind == 'ga4_funnel':
        mode = sim.get('mode') or 'funnel'
        utm_source = _str(inputs.get('utm_source')).lower()
        utm_medium = _str(inputs.get('utm_medium')).lower()
        utm_campaign = _str(inputs.get('utm_campaign')).lower()
        utm_rules = inputs.get('utm_rules') if isinstance(inputs.get('utm_rules'), list) else []
        roas_in = _num(inputs.get('roas_x'))
        roi_in = _num(inputs.get('roi_pct'))
        event_name = _str(inputs.get('custom_event_name'))
        event_param = _str(inputs.get('event_param'))
        key_events = inputs.get('key_events_pick') if isinstance(inputs.get('key_events_pick'), list) else []
        funnel_order = inputs.get('funnel_order') if isinstance(inputs.get('funnel_order'), list) else []
        dropoff_in = _num(inputs.get('checkout_dropoff_pct'))
        domain_slug = re.sub(r'[^a-z0-9]', '', ctx['name'].lower()) or 'practicebrand'

        if mode == 'utm':
            parts = []
            if utm_source:
                parts.append(f'utm_source={utm_source}')
            if utm_medium:
                parts.append(f'utm_medium={utm_medium}')
            if utm_campaign:
                parts.append(f'utm_campaign={utm_campaign}')
            clean_url = f'https://www.{domain_slug}.in/offer' + ('?' + '&'.join(parts) if parts else '')
            tags_ready = len(parts)
            has_spaces = any(' ' in v for v in (utm_source, utm_medium, utm_campaign) if v)
            hygiene_ok = tags_ready == 3 and not has_spaces and 'internal_links' not in utm_rules
            return {
                'previewKind': 'ga4_funnel',
                'metrics': [
                    {'key': 'utm_tags', 'label': 'UTM Tags Set', 'value': f'{tags_ready}/3', 'tone': 'good' if tags_ready == 3 else 'warn'},
                    {'key': 'utm_clean', 'label': 'Tag Hygiene', 'value': 'Clean' if hygiene_ok else 'Check rules', 'tone': 'good' if hygiene_ok else 'warn'},
                    {'key': 'your_roas', 'label': 'Your ROAS', 'value': f'{roas_in}×' if roas_in is not None else '—', 'tone': 'neutral'},
                    {'key': 'your_roi', 'label': 'Your ROI', 'value': f'{roi_in}%' if roi_in is not None else '—', 'tone': 'neutral'},
                ],
                'previewCard': {
                    'type': 'ga4_funnel',
                    'mode': 'utm',
                    'brand': ctx['name'],
                    'utmUrl': clean_url,
                    'hasSpaces': has_spaces,
                    'stages': [],
                    'eventName': '',
                    'eventParam': '',
                },
            }

        if mode == 'events':
            valid_name = bool(event_name) and bool(re.fullmatch(r'[a-z][a-z0-9_]{4,39}', event_name))
            bad_ke = sum(1 for k in key_events if k in ('page_view', 'session_start'))
            good_ke = sum(1 for k in key_events if k in ('generate_lead', 'purchase', 'whatsapp_click'))
            return {
                'previewKind': 'ga4_funnel',
                'metrics': [
                    {'key': 'key_events', 'label': 'Key Events Picked', 'value': f'{good_ke} good' + (f' / {bad_ke} noise' if bad_ke else ''), 'tone': 'good' if good_ke >= 2 and bad_ke == 0 else 'warn'},
                    {'key': 'event_syntax', 'label': 'Event Syntax', 'value': 'Valid' if valid_name else 'Check name', 'tone': 'good' if valid_name else 'warn'},
                    {'key': 'param_set', 'label': 'Parameter Ready', 'value': 'Yes' if len(event_param) >= 4 else 'No', 'tone': 'good' if len(event_param) >= 4 else 'warn'},
                    {'key': 'tracking_health', 'label': 'Signal Quality', 'value': 'High' if (good_ke >= 2 and bad_ke == 0 and valid_name) else 'Partial', 'tone': 'good' if (good_ke >= 2 and bad_ke == 0 and valid_name) else 'warn'},
                ],
                'previewCard': {
                    'type': 'ga4_funnel',
                    'mode': 'events',
                    'brand': ctx['name'],
                    'eventName': event_name or 'your_custom_event',
                    'eventParam': event_param or 'button_location',
                    'keyEvents': key_events,
                    'stages': [],
                    'utmUrl': '',
                },
            }

        stages = sim.get('stages') or [
            {'label': 'View Offer', 'count': 10000},
            {'label': 'Start Form / Cart', 'count': 2400},
            {'label': 'Begin Checkout', 'count': 1200},
            {'label': 'Completed Key Event', 'count': 240},
        ]
        max_cnt = max(s.get('count', 1) for s in stages) or 1
        stage_bars = [
            {'label': s['label'], 'count': s['count'], 'pct': round(100.0 * s['count'] / max_cnt, 1)}
            for s in stages
        ]
        eng_in = _num(inputs.get('engagement_rate_pct'))
        spu_in = _num(inputs.get('sessions_per_user'))
        if mode == 'reports':
            return {
                'previewKind': 'ga4_funnel',
                'metrics': [
                    {'key': 'your_eng', 'label': 'Your Engagement %', 'value': f'{eng_in}%' if eng_in is not None else '—', 'tone': 'neutral'},
                    {'key': 'your_spu', 'label': 'Your Sessions/User', 'value': str(spu_in) if spu_in is not None else '—', 'tone': 'neutral'},
                    {'key': 'users_28d', 'label': 'Users (28d)', 'value': '2,000', 'tone': 'neutral'},
                    {'key': 'sessions_28d', 'label': 'Sessions (28d)', 'value': '3,000', 'tone': 'neutral'},
                ],
                'previewCard': {
                    'type': 'ga4_funnel',
                    'mode': 'reports',
                    'brand': ctx['name'],
                    'stages': [
                        {'label': 'Total Sessions', 'count': 3000, 'pct': 100},
                        {'label': 'Total Users', 'count': 2000, 'pct': 67},
                        {'label': 'Engaged Sessions', 'count': 1950, 'pct': 65},
                    ],
                    'utmUrl': '',
                    'eventName': '',
                    'eventParam': '',
                },
            }
        return {
            'previewKind': 'ga4_funnel',
            'metrics': [
                {'key': 'funnel_steps', 'label': 'Steps Ordered', 'value': f'{len(funnel_order)}/4', 'tone': 'good' if len(funnel_order) == 4 else 'warn'},
                {'key': 'checkout_drop', 'label': 'Your Drop-Off %', 'value': f'{dropoff_in}%' if dropoff_in is not None else '—', 'tone': 'neutral'},
                {'key': 'page_a_cvr', 'label': 'Page A CVR', 'value': '1.5%', 'tone': 'warn'},
                {'key': 'page_b_cvr', 'label': 'Page B CVR', 'value': '5.0%', 'tone': 'good'},
            ],
            'previewCard': {
                'type': 'ga4_funnel',
                'mode': 'funnel',
                'brand': ctx['name'],
                'stages': stage_bars,
                'utmUrl': '',
                'eventName': '',
                'eventParam': '',
            },
        }

    if kind == 'channel_alloc':
        alloc = (inputs.get('channel_split')
                 or inputs.get('distribution_split')
                 or inputs.get('budget_split'))
        alloc = alloc if isinstance(alloc, dict) else {}
        total_pct = round(sum(_num(v, 0.0) for v in alloc.values()), 1)
        budget = float(_num(inputs.get('monthly_budget'), sim.get('budget', 30000)))
        if budget <= 0:
            budget = 30000.0
        # Simulated CPC/CVR benchmarks per channel (clearly fictional)
        bench = {
            'search_seo': (18.0, 0.055),
            'google_ads': (28.0, 0.050),
            'social_reels': (12.0, 0.018),
            'meta_retargeting': (16.0, 0.048),
            'email_whatsapp': (6.0, 0.075),
            # Module 04 content distribution channels
            'owned_blog_email': (8.0, 0.062),
            'social_organic': (10.0, 0.025),
            'community_earned': (7.0, 0.045),
            'paid_boost': (22.0, 0.040),
            # Module 06 Google Ads budget buckets
            'high_intent_search': (20.0, 0.062),
            'brand_search': (10.0, 0.110),
            'display_remarketing': (12.0, 0.042),
            'competitor_broad': (34.0, 0.015),
        }
        est_clicks = 0.0
        est_leads = 0.0
        bars = []
        for ch, raw_pct in alloc.items():
            pct = max(0.0, _num(raw_pct, 0.0))
            spend = budget * (pct / 100.0)
            cpc, cvr = bench.get(ch, (22.0, 0.03))
            clicks = spend / cpc
            leads = clicks * cvr
            est_clicks += clicks
            est_leads += leads
            bars.append({'key': ch, 'label': ch.replace('_', ' ').title(), 'pct': pct, 'spend': round(spend)})
        cpa = round(budget / max(est_leads, 1.0)) if est_leads > 0 else 0
        return {
            'previewKind': 'channel_alloc',
            'metrics': [
                {'key': 'total_pct', 'label': 'Budget Allocated', 'value': f'{total_pct}%', 'tone': 'good' if abs(total_pct - 100) <= 1 else 'bad'},
                {'key': 'est_clicks', 'label': 'Est. Monthly Clicks', 'value': round(est_clicks), 'tone': 'good' if est_clicks >= 1000 else 'warn'},
                {'key': 'est_leads', 'label': 'Est. Monthly Leads', 'value': round(est_leads), 'tone': 'good' if est_leads >= 45 else 'warn'},
                {'key': 'est_cpa', 'label': 'Est. Cost / Lead', 'value': f'₹{cpa:,}' if cpa else '—', 'tone': 'good' if 0 < cpa <= 650 else 'warn'},
            ],
            'previewCard': {
                'type': 'allocation',
                'totalPct': total_pct,
                'budget': round(budget),
                'bars': bars,
            },
        }

    if kind == 'funnel':
        order = inputs.get('funnel_order') if isinstance(inputs.get('funnel_order'), list) else []
        rate_ans = _num(inputs.get('leak_rate_pct'))
        visit_enq = _num(inputs.get('overall_cvr_pct'))
        return {
            'previewKind': 'funnel',
            'metrics': [
                {'key': 'stages_placed', 'label': 'Stages Ordered', 'value': f'{len(order)}/4', 'tone': 'good' if len(order) == 4 else 'warn'},
                {'key': 'leak_rate', 'label': 'Your Leak Stage Rate', 'value': f'{rate_ans}%' if rate_ans is not None else '—', 'tone': 'neutral'},
                {'key': 'overall_cvr', 'label': 'Your Overall Funnel %', 'value': f'{visit_enq}%' if visit_enq is not None else '—', 'tone': 'neutral'},
            ],
            'previewCard': {
                'type': 'funnel',
                'stages': [
                    {'label': 'Impressions / Viewers', 'count': 20000},
                    {'label': 'Landing Page Visits', 'count': 2000},
                    {'label': 'Enquiries', 'count': 50},
                    {'label': 'Paying Customers', 'count': 10},
                ],
                'order': order,
            },
        }

    # Generic live completion metrics
    schema = getattr(lab, 'inputs_schema', None) or []
    total_fields = len(schema)
    filled = 0
    for inp in schema:
        fid = inp.get('id')
        v = inputs.get(fid)
        if isinstance(v, list) and v:
            filled += 1
        elif isinstance(v, dict) and any(x not in (None, '', False) for x in v.values()):
            filled += 1
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            filled += 1
        elif isinstance(v, str) and v.strip():
            filled += 1
    pct = round(100 * filled / max(total_fields, 1))
    metrics = [
        {'key': 'completion', 'label': 'Inputs Completed', 'value': f'{filled}/{total_fields}', 'tone': 'good' if pct >= 85 else 'warn'},
        {'key': 'ready_pct', 'label': 'Draft Completeness', 'value': f'{pct}%', 'tone': 'good' if pct >= 85 else 'warn'},
    ]
    if score_hint is not None:
        metrics.append({'key': 'rubric_score', 'label': 'Rubric Score', 'value': f'{score_hint}%', 'tone': 'good' if score_hint >= 70 else 'warn'})
    return {
        'previewKind': kind,
        'metrics': metrics,
        'previewCard': {
            'type': 'checklist_progress',
            'filled': filled,
            'total': total_fields,
            'percent': pct,
        },
    }


def _live_input_checks(lab, inputs):
    """Non-spoiler formatting/length checks shown while typing."""
    checks = []
    inputs = inputs if isinstance(inputs, dict) else {}
    for inp in (getattr(lab, 'inputs_schema', None) or []):
        fid = inp.get('id')
        label = inp.get('label') or fid
        itype = inp.get('type')
        val = inputs.get(fid)
        if itype in ('text', 'textarea'):
            text = _str(val)
            min_c = inp.get('minChars')
            max_c = inp.get('maxChars')
            if min_c or max_c:
                ok = (not min_c or len(text) >= int(min_c)) and (not max_c or len(text) <= int(max_c))
                checks.append({
                    'field': fid,
                    'label': f'{label}: {len(text)} chars'
                             + (f' (target {min_c or 0}–{max_c or "∞"})' if (min_c or max_c) else ''),
                    'ok': ok if text else False,
                })
        elif itype == 'allocation':
            if isinstance(val, dict):
                s = round(sum(_num(v, 0.0) for v in val.values()), 1)
                target = inp.get('target', 100)
                checks.append({
                    'field': fid,
                    'label': f'{label}: {s}% / {target}%',
                    'ok': abs(s - target) <= 1,
                })
    return checks


def simulate_preview(lab, inputs, brand=None):
    """Return live simulated outcome preview (no hidden answers exposed)."""
    ctx = brand_context(brand)
    sim = _simulate_metrics(lab, inputs, ctx)
    return {
        'simulated': True,
        'label': SIM_LABEL,
        'engineVersion': ENGINE_VERSION,
        'previewKind': sim['previewKind'],
        'metrics': sim['metrics'],
        'previewCard': sim['previewCard'],
        'liveChecks': _live_input_checks(lab, inputs),
    }


def score_submission(lab, inputs, brand=None):
    """Deterministically score a lab submission server-side.

    Returns dict:
        score (0..100 float), passed (bool), rubric (list),
        simulatedMetrics (dict), feedback (list[str]), engineVersion (str).
    """
    ctx = brand_context(brand)
    inputs = inputs if isinstance(inputs, dict) else {}
    scoring_key = getattr(lab, 'scoring_key', None) or {}
    criteria = scoring_key.get('criteria') or []
    passing = int(getattr(lab, 'passing_score', 70) or 70)

    rubric = []
    feedback = []
    total_earned = 0.0
    total_max = 0.0

    for crit in criteria:
        cmax = float(crit.get('max', 0))
        checks = crit.get('checks') or []
        total_w = sum(float(ch.get('weight', 1)) for ch in checks) or 1.0
        earned_w = 0.0
        crit_tips = []
        for ch in checks:
            w = float(ch.get('weight', 1))
            frac, tip = _eval_check(ch, inputs, ctx)
            earned_w += w * frac
            if tip and frac < 1.0:
                crit_tips.append(tip)
        cscore = round(cmax * (earned_w / total_w), 1)
        cscore = max(0.0, min(cmax, cscore))
        total_earned += cscore
        total_max += cmax
        pct = round(100 * cscore / cmax) if cmax else 0
        label = personalize(crit.get('label') or crit.get('key'), ctx)
        pass_note = personalize(
            crit.get('pass_feedback') or 'Strong work on this criterion.', ctx)
        comment = crit_tips[0] if crit_tips else pass_note
        status = 'correct' if pct >= 80 else 'partial' if pct >= 50 else 'mistake'
        rubric.append({
            'key': crit.get('key'),
            'label': label,
            'score': cscore,
            'max': cmax,
            'percent': pct,
            'feedback': comment,
            'status': status,
            # Increment 16 evaluation detail (derived from rubric tips
            # only; scoring checks/answers are never exposed).
            'correctActions': [pass_note] if status == 'correct' else [],
            'mistakes': crit_tips[:3] if status != 'correct' else [],
            'improvement': (crit_tips[0] if crit_tips else
                            'Keep this standard on the next topic.'),
        })
        if crit_tips:
            feedback.extend(crit_tips)

    score = round(100.0 * total_earned / total_max, 1) if total_max else 0.0
    score = max(0.0, min(100.0, score))
    passed = score >= passing

    # Deduplicate feedback while preserving order
    dedup_feedback = []
    for item in feedback:
        if item and item not in dedup_feedback:
            dedup_feedback.append(item)

    if not dedup_feedback and passed:
        dedup_feedback.append(
            'Great execution — you nailed every rubric check! You can still '
            'experiment with the inputs to explore how the simulated metrics react.')

    sim = _simulate_metrics(lab, inputs, ctx, score_hint=score)
    sim['simulated'] = True
    sim['label'] = SIM_LABEL

    evaluation = {
        'correctActions': [
            {'criterion': r['label'], 'detail': r['correctActions'][0]}
            for r in rubric if r['correctActions']],
        'mistakes': [
            {'criterion': r['label'], 'explanation': tip}
            for r in rubric for tip in r['mistakes']][:8],
        'improvements': [
            {'criterion': r['label'], 'suggestion': r['improvement']}
            for r in rubric if r['status'] != 'correct'][:5],
        'weakCriteria': [
            {'key': r['key'], 'label': r['label'], 'percent': r['percent']}
            for r in rubric if r['percent'] < 70],
    }
    return {
        'score': score,
        'passed': passed,
        'rubric': rubric,
        'evaluation': evaluation,
        'simulatedMetrics': sim,
        'feedback': dedup_feedback[:8],
        'engineVersion': ENGINE_VERSION,
        'simulated': True,
        'label': SIM_LABEL,
    }
