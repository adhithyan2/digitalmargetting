"""LASAK v3 Phase 12: remaining simulator workspace types.

One reusable, config-driven engine: every type declares its fields
(kind/select options/signals/criterion/critical), scenario and
module mapping. Evaluation is deterministic (lasak_evaluation.
evaluate_generic_payload); select 'best/acceptable' answers and
text signals never leave the server (public_fields strips them).
Topic-specific briefs insert the topic title into the scenario.
Existing labs/tools remain the Practice workspaces; these are the
full-screen Simulate workspaces per topic group.
"""


def F(fid, label, kind, criterion, signals=(), options=None,
      best=None, ok=(), critical=False, min_len=0, num_range=None,
      help_text=''):
    return {'id': fid, 'label': label, 'kind': kind,
            'criterion': criterion, 'signals': list(signals),
            'options': options or [], 'best': best, 'ok': list(ok),
            'critical': critical, 'minLen': min_len,
            'range': num_range, 'help': help_text}


def S(fid, label, criterion, options, best, ok=(), critical=False,
      help_text=''):
    return F(fid, label, 'select', criterion,
             options=[{'value': v, 'label': l} for v, l in options],
             best=best, ok=ok, critical=critical, help_text=help_text)


def T(fid, label, criterion, signals, min_len=60, critical=False,
      help_text=''):
    return F(fid, label, 'textarea', criterion, signals=signals,
             critical=critical, min_len=min_len, help_text=help_text)


def X(fid, label, criterion, signals, min_len=15):
    return F(fid, label, 'text', criterion, signals=signals,
             min_len=min_len)


def N(fid, label, criterion, num_range, critical=False, help_text=''):
    return F(fid, label, 'number', criterion, num_range=num_range,
             critical=critical, help_text=help_text)


CLIENT = 'Kovai Brew Lab, Coimbatore (fictional client)'
LABEL = 'Simulated data — fictional figures for practice, not live platform data.'

TYPES = {
 'business-brief': dict(
  title='Business Brief & Landing Simulation', modules=(1, 2),
  scenario='For {topic}: analyse Kovai Brew Lab (filter-coffee D2C, '
           'Coimbatore) and produce a brief a marketer can act on.',
  fields=[
   S('primaryGoal', 'Primary marketing goal', 'accuracy',
     [('sales', 'Online sales'), ('awareness', 'Brand awareness only'),
      ('followers', 'More followers'), ('traffic', 'Website traffic')],
     'sales', ok=('traffic',), critical=True),
   S('primaryChannel', 'First channel to prioritise', 'decision_making',
     [('search', 'Search / Google'), ('social', 'Instagram social'),
      ('email', 'Email list'), ('offline', 'Offline pamphlets')],
     'search', ok=('social',)),
   X('audience', 'Target audience (who, where, need)', 'relevance',
     ('coffee', 'coimbatore', 'home', 'office', 'buyers'), 20),
   T('positioning', 'Positioning & offer', 'strategy_quality',
     ('fresh', 'filter coffee', 'subscription', 'price', 'quality',
      'delivery'), 80),
   T('landingPlan', 'Landing page plan (headline, proof, CTA)',
     'output_quality', ('headline', 'cta', 'trust', 'reviews',
                        'mobile', 'form'), 80),
   N('monthlyBudget', 'Monthly test budget (₹)', 'decision_making',
     (5000, 60000), help_text='A realistic first test budget.')]),
 'on-page-seo': dict(
  title='On-Page SEO Simulation', modules=(3,),
  scenario='For {topic}: optimise Kovai Brew Lab\'s coffee '
           'subscription page for searchers in Coimbatore.',
  fields=[
   S('targetIntent', 'Target search intent', 'accuracy',
     [('transactional', 'Transactional — buy/subscribe'),
      ('informational', 'Informational — learn'),
      ('navigational', 'Navigational — find brand'),
      ('commercial', 'Commercial — compare')],
     'transactional', ok=('commercial',), critical=True),
   X('titleTag', 'Title tag (<=60 chars ideal)', 'output_quality',
     ('coffee', 'subscription', 'coimbatore'), 20),
   T('metaDescription', 'Meta description', 'relevance',
     ('coffee', 'fresh', 'delivery', 'subscribe', 'coimbatore'), 60),
   T('headingPlan', 'H1/H2 heading plan', 'strategy_quality',
     ('h1', 'h2', 'keyword', 'benefit', 'faq'), 80),
   S('internalLink', 'Best internal link to add', 'decision_making',
     [('pricing', 'Subscription pricing page'),
      ('about', 'About us page'), ('careers', 'Careers page'),
      ('privacy', 'Privacy policy')], 'pricing', ok=('about',)),
   T('contentFixes', 'Content fixes you will make', 'accuracy',
     ('keyword', 'alt text', 'speed', 'mobile', 'schema'), 80)]),
 'seo-audit': dict(
  title='SEO Audit Simulation', modules=(3,),
  scenario='For {topic}: audit the simulated Kovai Brew Lab site '
           'and prioritise fixes by impact.',
  fields=[
   S('topIssue', 'Highest-impact issue to fix first', 'accuracy',
     [('indexing', 'Key pages blocked from indexing'),
      ('favicon', 'Missing favicon'),
      ('footer', 'Footer link colour'),
      ('blog', 'No blog posts this month')],
     'indexing', critical=True),
   S('crawlFix', 'Crawl/index fix', 'decision_making',
     [('sitemap', 'Fix robots.txt + submit sitemap'),
      ('ads', 'Run ads instead'), ('ignore', 'Ignore it'),
      ('delete', 'Delete the pages')], 'sitemap'),
   T('issueLog', 'Issue log (issue, evidence, severity)',
     'output_quality', ('404', 'redirect', 'title', 'speed',
                        'mobile', 'duplicate'), 100),
   T('priorityPlan', 'Priority plan (impact vs effort)',
     'strategy_quality', ('impact', 'effort', 'first', 'week',
                          'measure'), 80),
   X('affectedPages', 'Pages most affected', 'relevance',
     ('product', 'subscription', 'home', 'category'), 15),
   N('fixDays', 'Days to complete priority fixes', 'decision_making',
     (3, 45))]),
 'content-studio': dict(
  title='Content Studio Simulation', modules=(4,),
  scenario='For {topic}: plan and draft content that moves '
           'Kovai Brew Lab readers toward a subscription.',
  fields=[
   S('contentGoal', 'Content goal', 'accuracy',
     [('leads', 'Leads / subscriptions'), ('vanity', 'Likes only'),
      ('filler', 'Fill the calendar'), ('seo_only', 'SEO only')],
     'leads', ok=('seo_only',), critical=True),
   S('format', 'Lead format', 'decision_making',
     [('guide', 'How-to guide + checklist'),
      ('meme', 'Meme post'), ('press', 'Press release'),
      ('podcast', 'Podcast')], 'guide', ok=('podcast',)),
   X('audiencePain', 'Audience pain point', 'relevance',
     ('coffee', 'fresh', 'time', 'taste', 'morning'), 20),
   T('outline', 'Content outline (hook, sections, CTA)',
     'output_quality', ('hook', 'cta', 'example', 'steps',
                        'subscribe'), 100),
   T('distribution', 'Distribution & repurposing plan',
     'strategy_quality', ('instagram', 'email', 'repurpose',
                          'search', 'whatsapp'), 80),
   N('postsPerMonth', 'Pieces per month', 'decision_making', (4, 30))]),
 'social': dict(
  title='Social Media Simulation', modules=(5,),
  scenario='For {topic}: build Kovai Brew Lab\'s social plan for '
           'Coimbatore coffee lovers.',
  fields=[
   S('platform', 'Primary platform', 'accuracy',
     [('instagram', 'Instagram'), ('linkedin', 'LinkedIn'),
      ('x', 'X / Twitter'), ('pinterest', 'Pinterest')],
     'instagram', ok=('pinterest',), critical=True),
   S('pillar', 'Lead content pillar', 'decision_making',
     [('education', 'Brewing education'), ('discounts', 'Daily discounts'),
      ('memes', 'Memes only'), ('company', 'Company news')],
     'education', ok=('discounts',)),
   X('hook', 'Reel/post hook (first line)', 'output_quality',
     ('coffee', 'morning', 'fresh', 'stop', 'secret'), 15),
   T('caption', 'Caption with CTA', 'relevance',
     ('coffee', 'comment', 'save', 'subscribe', 'link'), 60),
   T('engagementPlan', 'Engagement & community plan',
     'strategy_quality', ('reply', 'comment', 'dm', 'poll',
                          'review', 'ugc'), 80),
   N('postsPerWeek', 'Posts per week', 'decision_making', (3, 14))]),
 'google-ads': dict(
  title='Google Ads Simulation', modules=(6,),
  scenario='For {topic}: build a Search campaign for Kovai Brew '
           'Lab subscriptions (simulated ₹20,000/month).',
  fields=[
   S('matchType', 'Launch match type', 'accuracy',
     [('phrase', 'Phrase + exact core'), ('broad', 'Broad only'),
      ('exact', 'Exact only'), ('display', 'Display network')],
     'phrase', ok=('exact',), critical=True),
   S('bidding', 'Bidding strategy at launch', 'decision_making',
     [('maxconv', 'Maximise conversions (capped)'),
      ('manual', 'Manual CPC'), ('tcpa', 'tCPA immediately'),
      ('cpm', 'CPM')], 'maxconv', ok=('manual',)),
   X('headlines', 'Three RSA headlines (comma separated)',
     'output_quality', ('coffee', 'subscription', 'coimbatore',
                        'fresh', 'delivery'), 30),
   T('keywordPlan', 'Keyword & negative keyword plan', 'accuracy',
     ('keyword', 'negative', 'intent', 'match', 'search terms'), 80),
   T('landingMatch', 'Ad-to-landing message match', 'relevance',
     ('headline', 'offer', 'cta', 'price', 'trust'), 60),
   N('dailyBudget', 'Daily budget (₹)', 'decision_making', (300, 1500),
     critical=True, help_text='Monthly budget is ₹20,000 simulated.')]),
 'meta-ads': dict(
  title='Meta Ads Simulation', modules=(7,),
  scenario='For {topic}: plan a Meta campaign for Kovai Brew Lab '
           'first-order subscriptions.',
  fields=[
   S('objective', 'Campaign objective', 'accuracy',
     [('sales', 'Sales / conversions'), ('traffic', 'Traffic'),
      ('engagement', 'Engagement'), ('awareness', 'Awareness')],
     'sales', ok=('traffic',), critical=True),
   S('audienceType', 'Launch audience', 'decision_making',
     [('broad_local', 'Broad, Coimbatore 25-54'),
      ('lookalike', 'Lookalike of buyers'),
      ('interest', 'Coffee interests, narrow'),
      ('all_india', 'All India, no age limit')],
     'broad_local', ok=('lookalike', 'interest')),
   X('hook', 'Creative hook (first 3 seconds / headline)',
     'output_quality', ('coffee', 'fresh', 'morning', 'offer',
                        'stop'), 15),
   T('creativePlan', 'Creative variants plan', 'strategy_quality',
     ('video', 'image', 'test', 'ugc', 'offer', 'angle'), 80),
   T('trackingPlan', 'Pixel / tracking & landing plan', 'relevance',
     ('pixel', 'event', 'purchase', 'landing', 'utm'), 60),
   N('dailyBudget', 'Daily budget (₹)', 'decision_making', (300, 2000))]),
 'email-crm': dict(
  title='Email & WhatsApp Simulation', modules=(8,),
  scenario='For {topic}: design Kovai Brew Lab\'s lead nurture '
           'without spamming anyone.',
  fields=[
   S('listSource', 'Ethical list-building source', 'accuracy',
     [('optin', 'Website opt-in with lead magnet'),
      ('buy', 'Buy an email list'), ('scrape', 'Scrape contacts'),
      ('rent', 'Rent a list')], 'optin', critical=True),
   S('firstEmail', 'First welcome email goal', 'decision_making',
     [('value', 'Deliver value + soft offer'),
      ('hard_sell', 'Hard sell immediately'),
      ('survey', 'Long survey'), ('blank', 'Just a logo')],
     'value', ok=('survey',)),
   X('subjectLine', 'Subject line', 'output_quality',
     ('coffee', 'welcome', 'fresh', 'first', 'offer'), 12),
   T('sequencePlan', 'Sequence plan (emails, timing, goal each)',
     'strategy_quality', ('welcome', 'day', 'story', 'offer',
                          'reminder', 'unsubscribe'), 100),
   T('deliverability', 'Deliverability safeguards', 'relevance',
     ('permission', 'unsubscribe', 'spf', 'dkim', 'spam',
      'segment'), 60),
   N('emailsPerMonth', 'Emails per month per subscriber',
     'decision_making', (2, 12))]),
 'analytics': dict(
  title='Analytics Simulation', modules=(9,),
  scenario='For {topic}: read Kovai Brew Lab\'s simulated GA4 '
           'funnel and decide what to fix.',
  fields=[
   S('keyEvent', 'Key conversion event to track', 'accuracy',
     [('purchase', 'Purchase / subscription start'),
      ('pageview', 'Page view'), ('scroll', 'Scroll'),
      ('click', 'Any click')], 'purchase', critical=True),
   S('biggestLeak', 'Likely biggest funnel leak', 'decision_making',
     [('checkout', 'Cart → checkout drop'),
      ('homepage', 'Homepage bounce'), ('blog', 'Blog exits'),
      ('none', 'No leak')], 'checkout', ok=('homepage',)),
   T('findings', 'Findings from the (simulated) data', 'accuracy',
     ('conversion', 'funnel', 'drop', 'source', 'mobile',
      'revenue'), 100),
   T('utmPlan', 'UTM naming plan', 'output_quality',
     ('utm_source', 'utm_medium', 'utm_campaign', 'consistent',
      'lowercase'), 60),
   T('decision', 'Decision & next test', 'strategy_quality',
     ('test', 'hypothesis', 'measure', 'week', 'roas'), 80),
   N('targetCvr', 'Target conversion rate (%)', 'decision_making',
     (1, 12))]),
 'ai-tools': dict(
  title='AI Tools Simulation', modules=(10,),
  scenario='For {topic}: choose and verify AI tools for Kovai '
           'Brew Lab marketing work.',
  fields=[
   S('toolChoice', 'Tool approach for ad copy drafts', 'accuracy',
     [('llm_review', 'LLM draft + human fact-check'),
      ('auto_publish', 'AI auto-publish, no review'),
      ('none', 'No AI at all'), ('scraper', 'Copy competitors')],
     'llm_review', ok=('none',), critical=True),
   S('verifyStep', 'Verification step before use', 'decision_making',
     [('factcheck', 'Fact-check claims, prices, sources'),
      ('spell', 'Spell-check only'), ('trust', 'Trust the AI'),
      ('vote', 'Team vote')], 'factcheck'),
   T('scorecard', 'Tool scorecard (cost, quality, risk, fit)',
     'output_quality', ('cost', 'quality', 'risk', 'privacy',
                        'fit'), 80),
   T('factCheck', 'Fact-check log for one AI output', 'accuracy',
     ('claim', 'source', 'verified', 'wrong', 'corrected'), 80),
   T('policy', 'Team AI-use policy', 'strategy_quality',
     ('human', 'approve', 'data', 'disclose', 'never'), 80),
   X('useCase', 'First use case to pilot', 'relevance',
     ('copy', 'content', 'image', 'research', 'support'), 15)]),
 'prompt-studio': dict(
  title='Prompt Studio Simulation', modules=(11,),
  scenario='For {topic}: build a reusable prompt template for '
           'Kovai Brew Lab campaigns.',
  fields=[
   S('promptStructure', 'Prompt structure', 'accuracy',
     [('role_context_task', 'Role + context + task + format'),
      ('one_line', 'One vague line'), ('keywords', 'Keyword list'),
      ('example_only', 'Example only')],
     'role_context_task', critical=True),
   S('evaluation', 'How you evaluate outputs', 'decision_making',
     [('rubric', 'Rubric: accuracy, tone, CTA, length'),
      ('vibes', 'Looks fine'), ('length', 'Longest wins'),
      ('first', 'First output always')], 'rubric'),
   T('template', 'Your reusable prompt template', 'output_quality',
     ('role', 'audience', 'tone', 'format', 'cta', 'brand'), 120),
   T('testLog', 'Test log (input, output issue, fix)', 'accuracy',
     ('test', 'output', 'issue', 'fix', 'improved'), 80),
   T('libraryPlan', 'Prompt library organisation', 'strategy_quality',
     ('category', 'version', 'owner', 'review', 'share'), 60),
   X('variables', 'Template variables (comma separated)', 'relevance',
     ('audience', 'offer', 'tone', 'product', 'channel'), 15)]),
 'agent-design': dict(
  title='AI Agent Design Simulation', modules=(12, 13),
  scenario='For {topic}: design a safe marketing agent for Kovai '
           'Brew Lab (design only, no live execution).',
  fields=[
   S('autonomy', 'Autonomy level at launch', 'accuracy',
     [('draft_approve', 'Drafts, human approves sends'),
      ('full_auto', 'Fully autonomous sends'),
      ('chat_only', 'Chat only, no actions'),
      ('schedule', 'Scheduled blasts')],
     'draft_approve', ok=('chat_only',), critical=True),
   S('memory', 'Memory approach', 'decision_making',
     [('brand_kb', 'Approved brand knowledge base'),
      ('all_chats', 'Remember all customer chats forever'),
      ('none', 'No memory'), ('web', 'Live web scraping')],
     'brand_kb', ok=('none',)),
   T('workflowMap', 'Inputs → steps → outputs map', 'output_quality',
     ('input', 'step', 'tool', 'output', 'approval'), 100),
   T('guardrails', 'Guardrails & failure handling', 'accuracy',
     ('limit', 'approve', 'fallback', 'log', 'escalate'), 80),
   T('useCase', 'Use case, value & success metric',
     'strategy_quality', ('save', 'time', 'metric', 'quality',
                          'cost'), 80),
   X('tools', 'Tools the agent may use', 'relevance',
     ('crm', 'email', 'calendar', 'docs', 'analytics'), 15)]),
 'workflow': dict(
  title='Workflow Automation Simulation', modules=(14,),
  scenario='For {topic}: automate Kovai Brew Lab lead follow-up '
           'safely (simulated workflow).',
  fields=[
   S('trigger', 'Workflow trigger', 'accuracy',
     [('form', 'New lead form submission'),
      ('daily', 'Daily at midnight'), ('manual', 'Manual only'),
      ('random', 'Random')], 'form', ok=('daily',), critical=True),
   S('errorHandling', 'On step failure', 'decision_making',
     [('retry_alert', 'Retry, then alert a human'),
      ('ignore', 'Ignore silently'), ('loop', 'Retry forever'),
      ('delete', 'Delete the lead')], 'retry_alert'),
   T('steps', 'Workflow steps in order', 'output_quality',
     ('trigger', 'check', 'email', 'crm', 'wait', 'notify'), 100),
   T('dataMapping', 'Data mapping & deduplication', 'accuracy',
     ('field', 'email', 'duplicate', 'validate', 'consent'), 60),
   T('testing', 'Testing plan before go-live', 'strategy_quality',
     ('test', 'sample', 'edge', 'monitor', 'rollback'), 60),
   N('followUpHours', 'First follow-up within (hours)',
     'decision_making', (1, 48))]),
 'reporting': dict(
  title='Reporting Agent Simulation', modules=(15,),
  scenario='For {topic}: build Kovai Brew Lab\'s weekly marketing '
           'report from simulated data.',
  fields=[
   S('northStar', 'North-star metric', 'accuracy',
     [('subscriptions', 'New subscriptions / revenue'),
      ('likes', 'Likes'), ('followers', 'Followers'),
      ('impressions', 'Impressions')], 'subscriptions',
     critical=True),
   S('anomaly', 'Anomaly to investigate first', 'decision_making',
     [('cpa_spike', 'CPA up 80% week-on-week'),
      ('likes_up', 'Likes up 5%'), ('post', 'One post did well'),
      ('none', 'Ignore anomalies')], 'cpa_spike'),
   T('report', 'Weekly report (results, insight, action)',
     'output_quality', ('revenue', 'cpa', 'roas', 'insight',
                        'action', 'next'), 120),
   T('dataSources', 'Data sources & definitions', 'accuracy',
     ('ga4', 'ads', 'crm', 'definition', 'date'), 60),
   T('automation', 'Automation & human review plan',
     'strategy_quality', ('schedule', 'draft', 'review',
                          'approve', 'send'), 60),
   X('audience', 'Report audience & decision it drives', 'relevance',
     ('owner', 'team', 'budget', 'decision'), 15)]),
 'lead-crm': dict(
  title='Lead & CRM Simulation', modules=(16,),
  scenario='For {topic}: run Kovai Brew Lab leads through a CRM '
           'pipeline without losing or spamming them.',
  fields=[
   S('scoring', 'Lead scoring basis', 'accuracy',
     [('intent_fit', 'Intent + fit signals'),
      ('random', 'Random'), ('name', 'Name length'),
      ('all_hot', 'Everyone is hot')], 'intent_fit', critical=True),
   S('sla', 'First-response SLA for hot leads', 'decision_making',
     [('1h', 'Within 1 hour (working hours)'),
      ('week', 'Within a week'), ('never', 'When free'),
      ('auto_only', 'Auto-reply only')], '1h', ok=('auto_only',)),
   T('pipeline', 'Pipeline stages & exit criteria', 'output_quality',
     ('new', 'qualified', 'trial', 'customer', 'lost',
      'criteria'), 80),
   T('followUp', 'Follow-up sequence', 'strategy_quality',
     ('whatsapp', 'email', 'call', 'value', 'stop'), 80),
   T('privacy', 'Consent & privacy handling', 'accuracy',
     ('consent', 'opt-out', 'delete', 'access', 'secure'), 60),
   X('handoff', 'Sales handoff note fields', 'relevance',
     ('need', 'budget', 'timeline', 'source'), 15)]),
 'security': dict(
  title='AI Security Simulation', modules=(17,),
  scenario='For {topic}: secure Kovai Brew Lab\'s marketing agents '
           'and customer data.',
  fields=[
   S('permissions', 'Agent permission model', 'accuracy',
     [('least', 'Least privilege, scoped tools'),
      ('admin', 'Full admin'), ('shared', 'Shared team login'),
      ('none', 'No controls')], 'least', critical=True),
   S('incident', 'First step on suspected data leak',
     'decision_making',
     [('contain', 'Contain: revoke access, then assess'),
      ('hide', 'Hide it'), ('post', 'Post publicly first'),
      ('wait', 'Wait a month')], 'contain'),
   T('threats', 'Threat list (threat, impact, control)',
     'output_quality', ('injection', 'leak', 'access', 'impact',
                        'control'), 100),
   T('approvalPolicy', 'Approval policy for risky actions',
     'strategy_quality', ('approve', 'spend', 'send', 'delete',
                          'log'), 60),
   T('dataRules', 'Customer data rules', 'accuracy',
     ('minimise', 'consent', 'retention', 'encrypt', 'delete'), 60),
   X('owner', 'Security owner & review cadence', 'relevance',
     ('owner', 'monthly', 'review', 'audit'), 15)]),
 'final-project': dict(
  title='Final Project Simulation', modules=(18,),
  scenario='For {topic}: deliver Kovai Brew Lab\'s integrated '
           'AI-powered marketing plan.',
  fields=[
   S('strategyCore', 'Core growth strategy', 'accuracy',
     [('search_social', 'Search + social + email funnel'),
      ('ads_only', 'Ads only'), ('viral', 'Hope to go viral'),
      ('discount', 'Deepest discounts')], 'search_social',
     ok=('ads_only',), critical=True),
   S('agentRole', 'AI agent role in the plan', 'decision_making',
     [('assist', 'Draft/report with human approval'),
      ('replace', 'Replace the team'), ('none', 'No AI'),
      ('auto_spend', 'Auto-spend budget')], 'assist', ok=('none',)),
   T('plan', 'Integrated plan (channels, funnel, timeline)',
     'output_quality', ('search', 'social', 'email', 'funnel',
                        'week', 'budget'), 140),
   T('measurement', 'Measurement & optimisation plan', 'accuracy',
     ('kpi', 'cpa', 'roas', 'test', 'review'), 80),
   T('risks', 'Risks, ethics & safeguards', 'strategy_quality',
     ('risk', 'consent', 'approve', 'privacy', 'fallback'), 80),
   N('totalBudget', 'Total 90-day budget (₹)', 'decision_making',
     (30000, 300000))]),
}

MODULE_TYPE = {}
for _key, _def in TYPES.items():
    for _m in _def['modules']:
        MODULE_TYPE.setdefault(_m, _key)


def type_for_topic(topic):
    """Keyword topic keeps its Phase 7 type; M3 splits on-page/audit;
    every other module maps to its group type. All 63 covered."""
    from lasak_keyword_practice import is_keyword_topic
    if is_keyword_topic(topic):
        return None  # keyword-research handled by existing entry
    num = topic.module.number
    if num == 3:
        title = (topic.title or '').lower()
        return 'seo-audit' if ('audit' in title or 'technical' in title
                               or 'search engines' in title) \
            else 'on-page-seo'
    return MODULE_TYPE.get(num)


def public_fields(type_def):
    """Strip scoring answers/signals before sending to students."""
    return [{'id': f['id'], 'label': f['label'], 'kind': f['kind'],
             'help': f['help'], 'options': f['options'],
             'minLen': f['minLen']} for f in type_def['fields']]


def brief_for(type_key, topic):
    d = TYPES[type_key]
    return {'business': CLIENT,
            'scenario': d['scenario'].format(topic=topic.title),
            'deliverables': [f['label'] for f in d['fields']],
            'dataLabel': LABEL}
