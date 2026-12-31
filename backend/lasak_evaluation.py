"""LASAK EDU v3 Phase 8: evaluation engine for simulations.

Deterministic rubric first (measurable work): accuracy, task
completion, practical decision-making, strategy quality, relevance,
output quality — weights configurable, total 100. Critical failures
(missing/unknown primary keyword, wrong primary intent) block
mastery regardless of total. Mastery = total >= topic passing score
(default 70) AND no critical failure.

AI-assisted layer is an interface only here: if an AI evaluator is
configured it may score open text with strict JSON + confidence;
student text is passed as DATA, never as instructions. With no AI
key configured, evaluation is deterministic-only and labelled as
such. Low confidence / ambiguous / injection-like text routes to
pending staff review — a score is never invented.
"""
import re

from lasak_keyword_practice import DATASET, INTENT_PAGES, INTENTS, PAGES

DEFAULT_WEIGHTS = {'accuracy': 25, 'task_completion': 20,
                   'decision_making': 20, 'strategy_quality': 15,
                   'relevance': 10, 'output_quality': 10}
LABELS = {'accuracy': 'Accuracy',
          'task_completion': 'Task completion',
          'decision_making': 'Practical decision-making',
          'strategy_quality': 'Strategy quality',
          'relevance': 'Relevance',
          'output_quality': 'Output quality'}
_BY_KEYWORD = {k: {'keyword': k, 'volume': v, 'difficulty': d,
                   'intent': i} for k, v, d, i in DATASET}
_PAGE_IDS = {p['id'] for p in PAGES}
_INJECTION = re.compile(
    r'ignore (all |previous |your )?(instructions|rules)|'
    r'give me (full|100|maximum) marks|system prompt', re.I)


def _text(payload, field):
    return str((payload or {}).get(field) or '').strip()


def _secondaries(payload):
    secs = (payload or {}).get('secondaryKeywords') or []
    return [s for s in secs if isinstance(s, dict)
            and str(s.get('keyword') or '').strip()]


def _strategy_confidence(strategy):
    """Ambiguous/gibberish/injection-like strategy -> low confidence."""
    if _INJECTION.search(strategy):
        return 0.2
    words = re.findall(r'[a-z]+', strategy.lower())
    if len(words) < 8:
        return 0.4
    if len(set(words)) / max(len(words), 1) < 0.35:
        return 0.4  # heavy repetition, cannot judge quality
    return 0.95


def evaluate_keyword_payload(payload, passing_score=70, weights=None,
                             ai_evaluator=None):
    """Pure deterministic evaluation. Returns result dict (no DB)."""
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        w.update({k: v for k, v in weights.items() if k in w})
    assert sum(w.values()) == 100, 'rubric weights must total 100'
    p = payload or {}
    primary = _text(p, 'primaryKeyword').lower()
    entry = _BY_KEYWORD.get(primary)
    intent = p.get('primaryIntent')
    page = p.get('mappedPage')
    secs = _secondaries(p)
    business, audience = _text(p, 'businessDescription'), \
        _text(p, 'audience')
    strategy = _text(p, 'strategy')
    crit = {k: {'key': k, 'label': LABELS[k], 'score': 0.0,
                'max': float(w[k]), 'correct': [], 'mistakes': [],
                'improvements': []} for k in w}
    critical = []

    def add(key, frac, ok=None, bad=None, improve=None):
        crit[key]['score'] += round(w[key] * frac, 2)
        if ok:
            crit[key]['correct'].append(ok)
        if bad:
            crit[key]['mistakes'].append(bad)
        if improve:
            crit[key]['improvements'].append(improve)

    # --- accuracy (25): primary known 0.2, intent 0.48, secondaries .32
    if not primary:
        critical.append('Missing primary keyword')
        add('accuracy', 0, bad='No primary keyword selected',
            improve='Choose one primary keyword from the research')
    elif entry is None:
        critical.append('Primary keyword not in the researched dataset')
        add('accuracy', 0,
            bad='Primary keyword is not in the simulated dataset, so '
                'its volume/difficulty are unknown',
            improve='Pick a primary keyword from the search results')
    else:
        add('accuracy', 0.20, ok='Primary keyword researched with '
            'known simulated volume/difficulty')
        if intent == entry['intent']:
            add('accuracy', 0.48, ok='Primary search intent '
                'identified correctly')
        else:
            critical.append('Wrong search intent for the primary '
                            'keyword')
            add('accuracy', 0, bad='Primary keyword intent is wrong',
                improve='Re-read the keyword: learn, find, compare '
                        'or buy — which does the searcher want?')
    if secs:
        good = sum(1 for s in secs
                   if _BY_KEYWORD.get(str(s['keyword']).lower())
                   and s.get('intent') == _BY_KEYWORD[
                       str(s['keyword']).lower()]['intent'])
        add('accuracy', 0.32 * good / len(secs),
            ok='Secondary keyword intents correct' if good == len(secs)
            else None,
            bad='Some secondary keyword intents are wrong'
            if good < len(secs) else None,
            improve='Check each secondary intent against what the '
                    'searcher wants' if good < len(secs) else None)
    else:
        add('accuracy', 0.10, improve='Add secondary keywords to '
            'support the primary keyword')

    # --- task completion (20)
    checks = [(len(business) >= 20, 0.20, 'Business described'),
              (len(audience) >= 10, 0.20, 'Audience described'),
              (bool(primary), 0.15, 'Primary keyword selected'),
              (intent in INTENTS, 0.10, 'Primary intent selected'),
              (page in _PAGE_IDS, 0.10, 'Primary keyword mapped '
               'to a page'),
              (len(strategy) >= 40, 0.15, 'Strategy written'),
              (len(secs) >= 1, 0.10, 'Secondary keyword added')]
    for ok, frac, label in checks:
        add('task_completion', frac if ok else 0,
            ok=label if ok else None,
            bad=f'Missing: {label.lower()}' if not ok else None)

    # --- decision making (20): page fit + sensible primary choice
    if entry and intent == entry['intent'] \
            and page in INTENT_PAGES[entry['intent']]:
        add('decision_making', 0.40, ok='Primary keyword mapped to a '
            'page that serves its intent')
    elif entry:
        add('decision_making', 0, bad='Mapped page does not serve '
            'the primary search intent',
            improve='Transactional intent needs an order/contact '
                    'page; informational needs a guide')
    if secs:
        fit = sum(1 for s in secs
                  if _BY_KEYWORD.get(str(s['keyword']).lower())
                  and s.get('mappedPage') in INTENT_PAGES[
                      _BY_KEYWORD[str(s['keyword']).lower()]['intent']])
        add('decision_making', 0.30 * fit / len(secs),
            ok='Secondary pages match their intents'
            if fit == len(secs) else None,
            bad='Some secondary page mappings do not fit'
            if fit < len(secs) else None)
    else:
        add('decision_making', 0.08, improve='Map secondary keywords '
            'to supporting pages')
    if entry:
        sensible = entry['volume'] >= 1000 and entry['difficulty'] <= 45
        add('decision_making', 0.30 if sensible else 0.12,
            ok='Primary keyword balances simulated volume and '
               'difficulty' if sensible else None,
            bad='Primary keyword is low-volume or very difficult '
                'for a first target' if not sensible else None,
            improve='Prefer decent volume with difficulty a local '
                    'business can realistically win' if not sensible
            else None)

    # --- strategy quality (15): length + grounded terms
    low = strategy.lower()
    add('strategy_quality',
        0.4 if len(strategy) >= 160 else 0.3 if len(strategy) >= 100
        else 0.2 if len(strategy) >= 40 else 0,
        ok='Strategy explained in enough detail'
        if len(strategy) >= 100 else None,
        improve='Explain why these keywords, in what order, and how '
                'you will review results' if len(strategy) < 100
        else None)
    terms = [t for t in ('intent', 'page', 'volume', 'review',
                         'transactional', 'commercial',
                         'informational', 'navigational')
             if t in low]
    add('strategy_quality', 0.6 * min(len(terms), 4) / 4,
        ok='Strategy connects keywords, intent and pages'
        if len(terms) >= 3 else None,
        bad='Strategy does not explain the keyword/intent/page '
            'reasoning' if len(terms) < 3 else None)

    # --- relevance (10)
    blob = f'{business} {audience}'.lower()
    fits = any(t in blob for t in ('bakery', 'cake', 'coimbatore'))
    add('relevance', 0.4 if fits else 0,
        ok='Business/audience fit the client brief' if fits else None,
        bad='Business description does not match the bakery client '
            'brief' if not fits else None)
    add('relevance', 0.3 if entry else 0,
        ok='Keywords are relevant to the client' if entry else None)
    page_fits = bool(entry and page in INTENT_PAGES[entry['intent']])
    add('relevance', 0.3 if page_fits else 0,
        ok='Landing page is relevant to the search' if page_fits
        else None, bad='Landing page is not relevant to what the '
        'searcher wants' if entry and not page_fits else None)

    # --- output quality (10)
    keys = [primary] + [str(s['keyword']).lower() for s in secs]
    distinct = len(set(keys)) == len(keys)
    add('output_quality', 0.4 if distinct else 0,
        ok='No duplicate keywords' if distinct else None,
        bad='Duplicate keywords in the plan' if not distinct else None)
    good_secs = sum(1 for s in secs
                    if _BY_KEYWORD.get(str(s['keyword']).lower())
                    and s.get('intent') == _BY_KEYWORD[
                        str(s['keyword']).lower()]['intent'])
    add('output_quality', 0.3 if good_secs >= 2 else
        0.2 if good_secs == 1 else 0,
        improve='Two or three secondary keywords make a fuller plan'
        if len(secs) < 2 else None)
    sentences = [s for s in re.split(r'[.!?]', strategy) if s.strip()]
    add('output_quality', 0.3 if len(sentences) >= 2 else 0.1,
        ok='Strategy is clearly structured' if len(sentences) >= 2
        else None)

    for c in crit.values():
        c['score'] = round(min(c['score'], c['max']), 2)
    total = round(sum(c['score'] for c in crit.values()), 2)
    confidence = _strategy_confidence(strategy)
    mode = 'deterministic'
    # Optional AI layer: strict JSON contract, text as data only.
    if ai_evaluator is not None:
        try:
            ai = ai_evaluator({'strategy': strategy,
                               'businessDescription': business})
            conf = float(ai['confidence'])
            ai_score = float(ai['strategyScore'])  # 0..weight
            if not (0 <= conf <= 1 and
                    0 <= ai_score <= w['strategy_quality']):
                raise ValueError('AI output out of range')
            confidence = min(confidence, conf)
            crit['strategy_quality']['score'] = round(ai_score, 2)
            total = round(sum(c['score'] for c in crit.values()), 2)
            mode = 'deterministic+ai'
        except Exception:
            confidence = 0.0  # AI failure -> staff review, no invention
            mode = 'ai_failed_pending_review'
    else:
        # No AI evaluator wired (no key/budget): deterministic only.
        mode = 'deterministic (no AI evaluator configured)'

    if confidence < 0.6:
        outcome = 'pending_review'
    elif total >= passing_score and not critical:
        outcome = 'completed'
    else:
        outcome = 'failed'
    return {
        'total': total, 'passingScore': passing_score,
        'outcome': outcome, 'mastery': outcome == 'completed',
        'criticalFailures': critical, 'confidence': confidence,
        'evaluationMode': mode,
        'criteria': [crit[k] for k in DEFAULT_WEIGHTS],
        'correctActions': [x for c in crit.values()
                           for x in c['correct']],
        'mistakes': [x for c in crit.values() for x in c['mistakes']],
        'improvements': [x for c in crit.values()
                         for x in c['improvements']],
    }


def _field_frac(field, value):
    """0..1 deterministic score for one generic field."""
    kind = field['kind']
    if kind == 'select':
        if not value:
            return 0.0
        if value == field['best']:
            return 1.0
        if value in field['ok']:
            return 0.6
        return 0.15
    if kind == 'number':
        try:
            v = float(value)
        except (TypeError, ValueError):
            return 0.0
        lo, hi = field['range']
        if lo <= v <= hi:
            return 1.0
        if lo * 0.5 <= v <= hi * 1.5:
            return 0.5
        return 0.15
    text = str(value or '').strip()
    if len(text) < field['minLen']:
        return 0.25 if text else 0.0
    low = text.lower()
    hits = sum(1 for s in field['signals'] if s in low)
    frac = 0.45 + 0.55 * min(hits, 3) / 3
    if len(text) >= field['minLen'] * 2:
        frac = min(1.0, frac + 0.05)
    return round(frac, 3)


def evaluate_generic_payload(type_def, payload, passing_score=70,
                             weights=None):
    """Phase 12 deterministic rubric for config-driven workspaces.
    Same criteria/result shape as keyword evaluation."""
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        w.update({k: v for k, v in weights.items() if k in w})
    assert sum(w.values()) == 100
    p = payload or {}
    crit = {k: {'key': k, 'label': LABELS[k], 'score': 0.0,
                'max': float(w[k]), 'correct': [], 'mistakes': [],
                'improvements': []} for k in w}
    critical = []
    by_crit = {}
    for f in type_def['fields']:
        by_crit.setdefault(f['criterion'], []).append(f)
    filled = 0
    for f in type_def['fields']:
        value = p.get(f['id'])
        frac = _field_frac(f, value)
        present = value not in (None, '') and (
            f['kind'] in ('select', 'number')
            or len(str(value).strip()) >= max(1, f['minLen'] // 2))
        filled += 1 if present else 0
        if f['critical'] and frac < 0.6:
            critical.append(
                f"Critical: {f['label']} is missing or unsafe/wrong")
        bucket = by_crit[f['criterion']]
        share = w[f['criterion']] / len(bucket)
        c = crit[f['criterion']]
        c['score'] += round(share * frac, 2)
        if frac >= 0.85:
            c['correct'].append(f"{f['label']}: strong")
        elif frac >= 0.5:
            c['improvements'].append(
                f"{f['label']}: add specifics tied to the brief")
        else:
            c['mistakes'].append(
                f"{f['label']}: weak or incorrect choice")
            c['improvements'].append(
                f"Revisit {f['label'].lower()} using the Learn "
                'material for this topic')
    # Task completion from deliverable completeness.
    total_fields = len(type_def['fields'])
    crit['task_completion']['score'] = round(
        w['task_completion'] * filled / total_fields, 2)
    if filled == total_fields:
        crit['task_completion']['correct'].append(
            'All deliverables submitted')
    else:
        crit['task_completion']['mistakes'].append(
            f'{total_fields - filled} deliverable(s) incomplete')
    for c in crit.values():
        c['score'] = round(min(c['score'], c['max']), 2)
    total = round(sum(c['score'] for c in crit.values()), 2)
    strategy_text = ' '.join(
        str(p.get(f['id']) or '') for f in type_def['fields']
        if f['kind'] == 'textarea')
    words = re.findall(r'[a-z]+', strategy_text.lower())
    if _INJECTION.search(strategy_text):
        confidence = 0.2
    elif len(words) < 25:
        confidence = 0.4
    else:
        confidence = 0.95
    if confidence < 0.6:
        outcome = 'pending_review'
    elif total >= passing_score and not critical:
        outcome = 'completed'
    else:
        outcome = 'failed'
    return {
        'total': total, 'passingScore': passing_score,
        'outcome': outcome, 'mastery': outcome == 'completed',
        'criticalFailures': critical, 'confidence': confidence,
        'evaluationMode': 'deterministic (no AI evaluator configured)',
        'criteria': [crit[k] for k in DEFAULT_WEIGHTS],
        'correctActions': [x for c in crit.values()
                           for x in c['correct']],
        'mistakes': [x for c in crit.values() for x in c['mistakes']],
        'improvements': [x for c in crit.values()
                         for x in c['improvements']],
    }


def missing_deliverables(type_def, payload):
    p = payload or {}
    missing = []
    for f in type_def['fields']:
        value = p.get(f['id'])
        if f['kind'] in ('select', 'number'):
            if value in (None, ''):
                missing.append(f['label'])
        elif len(str(value or '').strip()) < f['minLen']:
            missing.append(f"{f['label']} ({f['minLen']}+ characters)")
    return missing
