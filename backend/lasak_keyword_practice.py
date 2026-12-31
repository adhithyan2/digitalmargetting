"""LASAK EDU v3 Phase 6: Keyword Research practice workspace.

Module 03 topic "Keywords and Search Intent". Scenario (master
prompt sample): a Coimbatore bakery wants better Google visibility.
Volume/difficulty come from a staff-approved-style SIMULATED dataset
below and are labelled simulated everywhere; no live keyword API.
Correct intents stay server-side: search results never include them,
validation gives specific feedback instead.
"""
from datetime import datetime

from lasak_journey_models import (LasakPracticeDraft,
                                  LasakTutorialProgress)
from lasak_journey_service import JourneyError, get_topic_state, transition
from models import db

WORKSPACE_KEY = 'keyword-research'
TUTORIAL_KEY = 'keyword-research-practice'
TUTORIAL_VERSION = 1
INTENTS = ('informational', 'navigational', 'commercial',
           'transactional')
PAGES = [
    {'id': 'home', 'label': 'Home page'},
    {'id': 'cakes-menu', 'label': 'Cakes & menu page'},
    {'id': 'order-online', 'label': 'Order online page'},
    {'id': 'about', 'label': 'About us page'},
    {'id': 'contact', 'label': 'Contact / visit us page'},
    {'id': 'blog', 'label': 'Blog / guides'},
]
# intent -> pages that sensibly serve it (mapping validation)
INTENT_PAGES = {
    'informational': {'blog'},
    'navigational': {'home', 'about', 'contact'},
    'commercial': {'cakes-menu', 'home'},
    'transactional': {'order-online', 'contact'},
}
# Simulated dataset: keyword, monthly volume, difficulty 0-100, intent.
DATASET = [
    ('best bakery in coimbatore', 2900, 38, 'commercial'),
    ('birthday cake order online coimbatore', 1600, 34, 'transactional'),
    ('eggless cake near me', 2400, 41, 'transactional'),
    ('how to choose birthday cake flavour', 880, 18, 'informational'),
    ('sweet crumb bakery coimbatore', 720, 12, 'navigational'),
    ('custom wedding cake price coimbatore', 1100, 36, 'commercial'),
    ('cake delivery in coimbatore same day', 1900, 44, 'transactional'),
    ('difference between fondant and buttercream', 590, 15,
     'informational'),
    ('bakery near rs puram', 1300, 29, 'transactional'),
    ('best chocolate cake coimbatore', 2100, 47, 'commercial'),
    ('sweet crumb bakery menu', 480, 10, 'navigational'),
    ('how long does fresh cream cake last', 720, 14, 'informational'),
]
_BY_KEYWORD = {k: {'keyword': k, 'volume': v, 'difficulty': d,
                   'intent': i} for k, v, d, i in DATASET}

TUTORIAL_STEPS = [
    {'id': 'kw-01', 'targetId': 'keyword-search-input',
     'instruction': 'Click the keyword search field.',
     'action': {'type': 'focus'},
     'validation': {'rule': 'element_focused'},
     'hints': ['Look at the top of the research panel.']},
    {'id': 'kw-02', 'targetId': 'keyword-search-input',
     'instruction': 'Type a keyword idea for the bakery, e.g. "cake".',
     'action': {'type': 'type'},
     'validation': {'rule': 'min_length', 'value': 3},
     'hints': ['Try a word customers would search, like "cake".']},
    {'id': 'kw-03', 'targetId': 'keyword-search-button',
     'instruction': 'Click Search to see simulated volume & difficulty.',
     'action': {'type': 'click'},
     'validation': {'rule': 'searched'},
     'hints': ['The Search button is next to the field.']},
    {'id': 'kw-04', 'targetId': 'keyword-results',
     'instruction': 'Choose one keyword as your primary keyword.',
     'action': {'type': 'select'},
     'validation': {'rule': 'primary_selected'},
     'hints': ['Pick a specific keyword with clear intent, not the '
               'hardest one.']},
    {'id': 'kw-05', 'targetId': 'keyword-intent',
     'instruction': 'Select the search intent of your primary keyword.',
     'action': {'type': 'select'},
     'validation': {'rule': 'intent_selected'},
     'hints': ['Ask: does the searcher want to learn, find us, '
               'compare, or buy now?']},
    {'id': 'kw-06', 'targetId': 'keyword-page',
     'instruction': 'Map the keyword to the page that should rank.',
     'action': {'type': 'select'},
     'validation': {'rule': 'page_selected'},
     'hints': ['Transactional searches need an order/contact page.']},
    {'id': 'kw-07', 'targetId': 'keyword-submit',
     'instruction': 'Submit your keyword mapping.',
     'action': {'type': 'submit'},
     'validation': {'rule': 'submitted'},
     'hints': ['Check the feedback first, then submit.']},
]


def is_keyword_topic(topic):
    return (topic.module.number == 3
            and 'keyword' in topic.title.lower())


def _require_practice_open(student, topic):
    if not is_keyword_topic(topic):
        raise JourneyError('Keyword Research practice is not '
                           'configured for this topic', 404)
    state = get_topic_state(student, topic)
    if state is None or state.state == 'locked':
        raise JourneyError('Topic is locked; complete the previous '
                           'topic first', 403)
    if state.state in ('available', 'learning'):
        raise JourneyError('Finish Learn first to open Practice', 403)
    return state


def _draft_row(student, topic):
    row = LasakPracticeDraft.query.filter_by(
        student_id=student.id, topic_id=topic.id,
        workspace_key=WORKSPACE_KEY).first()
    if row is None:
        row = LasakPracticeDraft(student_id=student.id,
                                topic_id=topic.id,
                                workspace_key=WORKSPACE_KEY,
                                payload={}, feedback={})
        db.session.add(row)
        db.session.flush()
    return row


def _tutorial_row(student, topic):
    return LasakTutorialProgress.query.filter_by(
        student_id=student.id, topic_id=topic.id,
        tutorial_key=TUTORIAL_KEY,
        tutorial_version=TUTORIAL_VERSION).first()


def validate_mapping(payload):
    """Immediate, specific feedback. Returns (feedback, complete)."""
    p = payload or {}
    fb = {}
    query = str(p.get('query') or '').strip()
    fb['query'] = ('ok' if len(query) >= 3 else
                   'Enter at least 3 characters to research, e.g. '
                   '"cake".')
    primary = str(p.get('primaryKeyword') or '').strip().lower()
    entry = _BY_KEYWORD.get(primary)
    if not primary:
        fb['primaryKeyword'] = 'Choose a primary keyword from the '
        'search results.'
    elif entry is None:
        fb['primaryKeyword'] = ('That keyword is not in the simulated '
                                'dataset; pick one from the results so '
                                'volume/difficulty are known.')
    else:
        fb['primaryKeyword'] = 'ok'
    intent = p.get('intent')
    if intent not in INTENTS:
        fb['intent'] = ('Select the search intent: informational, '
                        'navigational, commercial or transactional.')
    elif entry and intent != entry['intent']:
        fb['intent'] = (f'Not quite: "{primary}" is a '
                        f'{entry["intent"]} search. Think about what '
                        'the searcher wants to do next.')
    else:
        fb['intent'] = 'ok'
    page = p.get('mappedPage')
    if page not in {x['id'] for x in PAGES}:
        fb['mappedPage'] = 'Map the keyword to one page of the site.'
    elif entry and fb['intent'] == 'ok' \
            and page not in INTENT_PAGES[entry['intent']]:
        fb['mappedPage'] = (f'A {entry["intent"]} search is not well '
                            'served by that page; choose a page that '
                            'matches what the searcher wants.')
    else:
        fb['mappedPage'] = 'ok'
    searched = bool(p.get('searched'))
    fb['searched'] = 'ok' if searched else \
        'Run a search first so you can compare volume and difficulty.'
    complete = all(v == 'ok' for v in fb.values())
    return fb, complete


def config_payload(student, topic):
    _require_practice_open(student, topic)
    row = _draft_row(student, topic)
    tut = _tutorial_row(student, topic)
    fb, complete = validate_mapping(row.payload)
    return {
        'workspaceKey': WORKSPACE_KEY,
        'scenario': {
            'business': 'Sweet Crumb Bakery, Coimbatore '
                        '(fictional practice brand)',
            'brief': 'The bakery wants better Google visibility for '
                     'cake orders. Research keywords, judge intent, '
                     'choose a primary keyword and map it to a page.',
            'dataLabel': 'Simulated data — fictional volume & '
                         'difficulty, not live Google data.'},
        'intents': list(INTENTS), 'pages': PAGES,
        'tutorial': {
            'key': TUTORIAL_KEY, 'version': TUTORIAL_VERSION,
            'steps': TUTORIAL_STEPS,
            'hintAfterFails': 2, 'hintAfterIdleSeconds': 20,
            'status': tut.status if tut else 'not_started',
            'currentStep': tut.current_step if tut else 0},
        'draft': row.payload or {}, 'status': row.status,
        'attempts': row.attempts, 'feedback': fb,
        'requiredComplete': complete,
        'submittedAt': row.submitted_at.isoformat()
        if row.submitted_at else None,
    }


def search_keywords(student, topic, query):
    _require_practice_open(student, topic)
    q = str(query or '').strip().lower()
    if len(q) < 3:
        raise JourneyError('Enter at least 3 characters to research, '
                           'e.g. "cake".', 400)
    results = [{'keyword': k, 'volume': v, 'difficulty': d,
                'tail': 'long-tail' if len(k.split()) >= 4
                else 'short-tail'}
               for k, v, d, _i in DATASET if q in k]
    results.sort(key=lambda r: -r['volume'])
    return {'query': q, 'results': results,
            'dataLabel': 'Simulated data — fictional volume & '
                         'difficulty.'}


def save_draft(student, topic, payload):
    _require_practice_open(student, topic)
    if not isinstance(payload, dict):
        raise JourneyError('draft must be an object', 400)
    allowed = ('query', 'searched', 'primaryKeyword', 'intent',
               'mappedPage')
    clean = {k: payload.get(k) for k in allowed
             if payload.get(k) is not None}
    row = _draft_row(student, topic)
    row.payload = clean
    fb, complete = validate_mapping(clean)
    row.feedback = fb
    db.session.commit()
    return {'draft': clean, 'feedback': fb,
            'requiredComplete': complete, 'status': row.status,
            'savedAt': datetime.utcnow().isoformat()}


def submit_mapping(student, topic, payload=None):
    state = _require_practice_open(student, topic)
    row = _draft_row(student, topic)
    if payload:
        save_draft(student, topic, payload)
        row = _draft_row(student, topic)
    fb, complete = validate_mapping(row.payload)
    row.attempts += 1
    row.feedback = fb
    if not complete:
        db.session.commit()
        raise JourneyError(
            'Required actions are not complete yet: '
            + '; '.join(v for v in fb.values() if v != 'ok'), 409)
    row.status = 'submitted'
    row.submitted_at = datetime.utcnow()
    db.session.commit()
    # Practice completes on server-verified required actions, whether
    # or not the tutorial was skipped. Unlimited retries: re-submit
    # after practice_done is idempotent.
    if state.state == 'learn_done':
        state = transition(student, topic, 'complete_practice')
    return {'status': row.status, 'attempts': row.attempts,
            'feedback': fb, 'requiredComplete': True,
            'topicState': state.state,
            'submittedAt': row.submitted_at.isoformat()}
