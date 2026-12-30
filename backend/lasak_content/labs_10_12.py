"""Original draft Topic Simulator Labs for Modules 10–12.

Draft status: pending trainer verification.
All scenarios, AI drafts, tool scorecards, prompt benchmarks, and agent
blueprints are fictional / simulated practice data. Every lab personalizes to
the student's practice brand via safe placeholders ({brand}, {business_type},
{city}, {audience}, {offer}, {price_range}).

Prompt template variables taught to students deliberately use double braces
(e.g. ``{{product}}``, ``{{target_group}}``, ``{{offer_facts}}``, ``{{tone}}``)
so they never collide with single-brace practice brand placeholders.

Mapped to the Student Learning Guide (Modules 10–12 + Student Tasks):
- Module 10 (AI Fundamentals for Marketers / AI Tools Exploration and
  Fact-Check Challenge): subtopics 10.1–10.9 + Student Task
- Module 11 (Prompt Engineering for Marketing / Build a Marketing Prompt
  Library): subtopics 11.1–11.9 + Student Task
- Module 12 (AI Agent Fundamentals / Design Your First AI Agent on Paper):
  subtopics 12.1–12.15 + Student Task
"""

LABS_10_12 = [
    # ======================================================================
    # MODULE 10: AI Tools Exploration and Fact-Check Challenge
    # ======================================================================
    {
        'slug': 'm10-ai-tool-picker-scorecard',
        'module_number': 10,
        'topic_title': 'Surveying AI Marketing Tools',
        'order_index': 0,
        'title': 'AI Tool Picker & Privacy Scorecard',
        'lab_type': 'analyst',
        'estimated_minutes': 9,
        'preview_mode': 'metrics',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '10.1 Artificial Intelligence (AI)',
            '10.2 Machine Learning Basics',
            '10.5 AI Models',
            '10.7 AI in Digital Marketing',
            '10.9 Responsible AI',
        ],
        'student_task_ref': 'Module 10 Student Task — Compare AI Tools & Responsible AI Rules',
        'scenario_brief': (
            '{brand} ({business_type} in {city}) is choosing AI tools to speed up marketing '
            'for {audience} without risking customer privacy or vendor lock-in. Match each '
            'job to the right AI layer, order a fair tool trial, calculate honest net time '
            'saved after human verification, and approve safe usage rules.'
        ),
        'business_context': {
            'note': 'Simulated AI tool shortlist & time log (fictional practice data).',
            'items': [
                {'label': 'Current manual drafting', 'value': '9 hours / week'},
                {'label': 'AI-assisted drafting', 'value': '3 hours / week'},
                {'label': 'Human review & fact-checking', 'value': '2 hours / week'},
                {'label': 'Option A (paid, exportable)', 'value': '₹650/seat · CSV export · no-training toggle'},
                {'label': 'Option B (free, no export)', 'value': '₹0 · trains on inputs · no data export'},
            ],
        },
        'tasks': [
            'Match each {brand} marketing job to the right AI capability type.',
            'Put the 4 steps of a fair AI tool evaluation trial in order.',
            'Calculate the honest net weekly hours saved after verification.',
            'Choose the safer tool option for sensitive campaign work.',
            'Select the responsible AI practices {brand} should adopt.',
        ],
        'inputs_schema': [
            {
                'id': 'job_ai_map',
                'type': 'mapping',
                'label': 'Match each {brand} job to the best AI capability layer',
                'hint': 'Pick the simplest, safest layer suited to the job.',
                'rows': [
                    {'key': 'spam_bidding', 'label': 'Predicting which ad clicks convert or filtering spam emails'},
                    {'key': 'review_summary', 'label': 'Summarising 200 customer reviews into top 5 complaints'},
                    {'key': 'poster_feedback', 'label': 'Checking a screenshot of a draft poster for mobile readability'},
                    {'key': 'final_price_claim', 'label': 'Approving a live competitor accusation or health-benefit claim'},
                    {'key': 'caption_drafts', 'label': 'Drafting 5 Instagram caption options for {offer}'},
                ],
                'options': [
                    {'value': 'ml_predictive', 'label': 'Machine Learning / Predictive AI'},
                    {'value': 'text_llm', 'label': 'Generative AI / Text LLM'},
                    {'value': 'multimodal', 'label': 'Multimodal AI (image + text)'},
                    {'value': 'human_approval', 'label': 'Human-Only Final Approval'},
                ],
            },
            {
                'id': 'trial_order',
                'type': 'ordering',
                'label': 'Order the 4 steps of a sound AI tool evaluation',
                'hint': 'Move items up/down so criteria come before demos.',
                'items': [
                    {'id': 'score_decide', 'label': 'Score quality, total cost, privacy & export, then decide'},
                    {'id': 'trial_same', 'label': 'Trial finalists on identical real {brand} tasks'},
                    {'id': 'define_job', 'label': 'Define the job, volume, and quality scorecard first'},
                    {'id': 'shortlist', 'label': 'Shortlist 2–3 candidate tools against the criteria'},
                ],
            },
            {
                'id': 'net_hours_saved',
                'type': 'number',
                'label': 'What is {brand}\'s honest NET weekly time saved (in hours)?',
                'hint': 'Drafting drops from 9h to 3h, and verification takes 2h. Formula: manual − AI draft − verification.',
                'unit': 'hours/week',
                'min': 0,
                'max': 20,
                'step': 0.5,
            },
            {
                'id': 'tool_choice',
                'type': 'single_choice',
                'label': 'Which tool should {brand} pick for client-facing campaigns and reusable templates?',
                'options': [
                    {'value': 'option_a_safe', 'label': 'Option A (₹650/seat, exportable templates, no-training privacy setting)'},
                    {'value': 'option_b_free', 'label': 'Option B (free, trains on inputs, cannot export templates)'},
                    {'value': 'both_unvetted', 'label': 'Buy 5 trending tools immediately and skip privacy checks'},
                    {'value': 'influencer_pick', 'label': 'Whichever tool has the flashiest social media demo'},
                ],
            },
            {
                'id': 'responsible_checklist',
                'type': 'checklist',
                'label': 'Select ALL safe tool-adoption practices for {brand}',
                'hint': 'Avoid practices that expose personal data or lock in your work.',
                'items': [
                    {'id': 'approved_list', 'label': 'Maintain a short list of approved AI tools for the team'},
                    {'id': 'strip_pii', 'label': 'Remove customer phone numbers and personal details before prompting'},
                    {'id': 'check_export', 'label': 'Confirm data/template export and retention rules before paying'},
                    {'id': 'human_check', 'label': 'Count human review time inside total cost of ownership'},
                    {'id': 'paste_client_list', 'label': 'Paste the full customer spreadsheet into a free public chatbot'},
                    {'id': 'skip_terms', 'label': 'Assume free tools never train on uploaded campaign briefs'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'job_ai_mapping',
                    'label': 'AI Capability Matching',
                    'max': 30,
                    'pass_feedback': 'Every marketing task is matched to the right AI layer or human gate.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'job_ai_map',
                            'expected': {
                                'spam_bidding': 'ml_predictive',
                                'review_summary': 'text_llm',
                                'poster_feedback': 'multimodal',
                                'final_price_claim': 'human_approval',
                                'caption_drafts': 'text_llm',
                            },
                            'weight': 1,
                            'tip': 'ML handles spam/bidding predictions; text LLMs summarise/draft; multimodal reviews poster images; high-risk claims stay human-approved.',
                        },
                    ],
                },
                {
                    'key': 'trial_order',
                    'label': 'Evaluation Trial Sequence',
                    'max': 15,
                    'pass_feedback': 'Solid evaluation order — criteria first, identical task trials next.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'trial_order',
                            'expected': ['define_job', 'shortlist', 'trial_same', 'score_decide'],
                            'weight': 1,
                            'tip': 'Start by defining the job & scorecard, shortlist tools, trial on identical tasks, then score cost/privacy/export and decide.',
                        },
                    ],
                },
                {
                    'key': 'net_saving_math',
                    'label': 'Honest Net Time Saving',
                    'max': 15,
                    'pass_feedback': 'Exact math! 9 − 3 − 2 = 4 net hours saved weekly.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'net_hours_saved',
                            'expected': 4,
                            'tolerance': 0.1,
                            'partial_tolerance': 1,
                            'weight': 1,
                            'tip': 'Subtract both AI drafting time (3h) and human verification (2h) from manual time (9h) = 4 net hours.',
                        },
                    ],
                },
                {
                    'key': 'privacy_decision',
                    'label': 'Privacy & Lock-In Decision',
                    'max': 15,
                    'pass_feedback': 'Smart — exportability and no-training privacy beat a risky free tool.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'tool_choice',
                            'expected': 'option_a_safe',
                            'weight': 1,
                            'tip': 'Choose Option A: exportable data and a no-training privacy toggle protect {brand} from lock-in and leaks.',
                        },
                    ],
                },
                {
                    'key': 'responsible_ai_checklist',
                    'label': 'Responsible Adoption Checklist',
                    'max': 25,
                    'pass_feedback': 'Clean privacy and governance habits selected with zero risky shortcuts.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'responsible_checklist',
                            'good': ['approved_list', 'strip_pii', 'check_export', 'human_check'],
                            'bad': ['paste_client_list', 'skip_terms'],
                            'weight': 1,
                            'tip': 'Pick approved tools, strip personal data, verify export/retention, and budget review time — never paste client lists into public tools.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm10-ai-output-fact-checker',
        'module_number': 10,
        'topic_title': 'Verifying AI Output',
        'order_index': 0,
        'title': 'AI Output Fact-Checker & Hallucination Spotter',
        'lab_type': 'checker',
        'estimated_minutes': 9,
        'preview_mode': 'metrics',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '10.3 Generative AI',
            '10.4 Large Language Models (LLMs)',
            '10.8 Benefits & Limitations',
            '10.9 Responsible AI',
        ],
        'student_task_ref': 'Module 10 Student Task — Verify Industry Claims & Write Responsible AI Rules',
        'scenario_brief': (
            'An AI chatbot just drafted a promo blog for {brand} in {city}. It sounds '
            'polished, yet several claims are shaky or invented. Audit each claim against '
            'the simulated source notes, fix the wrong growth percentage, pick the right '
            'triangulation method, and write Responsible AI rules for {brand}\'s team.'
        ),
        'business_context': {
            'note': 'Simulated internal facts vs AI draft claims (fictional practice data).',
            'items': [
                {'label': 'Live price/offer record', 'value': '{offer} ({price_range})'},
                {'label': 'Actual revenue change', 'value': '₹200k → ₹260k (last 2 quarters)'},
                {'label': 'Booking data', 'value': '41% of customers prefer morning slots'},
                {'label': 'AI draft claim A', 'value': '"73% prefer mornings — Journal of Local Trends 2024" (journal does not exist)'},
                {'label': 'AI draft claim B', 'value': '"Flat 50% off every day" (actual offer requires first visit)'},
            ],
        },
        'tasks': [
            'Assign the accurate verdict to each of 5 AI-drafted claims for {brand}.',
            'Calculate the TRUE percentage revenue growth from ₹200k to ₹260k.',
            'Choose the strongest verification method for an AI-cited statistic.',
            'Write 3 practical Responsible AI rules tailored to {brand}.',
        ],
        'inputs_schema': [
            {
                'id': 'claim_verdicts',
                'type': 'mapping',
                'label': 'Give a verdict for each claim in the AI draft for {brand}',
                'hint': 'Compare against the simulated internal facts box above.',
                'rows': [
                    {'key': 'journal_stat', 'label': '"73% prefer mornings (Journal of Local Trends 2024 — does not exist)"'},
                    {'key': 'discount_omit', 'label': '"Get a flat 50% discount on every visit" (omits first-visit rule)'},
                    {'key': 'city_hours', 'label': '"{brand} serves {audience} in {city}" (matches brand profile)'},
                    {'key': 'competitor_fine', 'label': '"Our rival was fined by regulators" (no official notice found)'},
                    {'key': 'cures_issue', 'label': '"Our product guarantees curing stress in 3 days" (no clinical study)'},
                ],
                'options': [
                    {'value': 'supported', 'label': 'Supported — verified by evidence'},
                    {'value': 'misleading', 'label': 'Misleading — omits key condition or context'},
                    {'value': 'unsupported', 'label': 'Unsupported — no credible source found'},
                    {'value': 'hallucinated', 'label': 'Hallucinated / False — fabricated citation or data'},
                ],
            },
            {
                'id': 'true_growth_pct',
                'type': 'number',
                'label': 'AI wrote "50% revenue growth". Actual went ₹200k → ₹260k. True growth %?',
                'hint': 'Formula: (new − old) ÷ old × 100.',
                'unit': '%',
                'min': 0,
                'max': 200,
                'step': 1,
            },
            {
                'id': 'verify_method',
                'type': 'single_choice',
                'label': 'How should you verify a statistic cited by an LLM before publishing?',
                'options': [
                    {'value': 'primary_triangulate', 'label': 'Open the primary source and confirm with an independent second source'},
                    {'value': 'ask_same_ai', 'label': 'Ask the same chatbot "Are you 100% sure?"'},
                    {'value': 'second_ai_only', 'label': 'Ask a second chatbot summary and skip opening original links'},
                    {'value': 'looks_formatted', 'label': 'Trust it if the citation has a neat year and journal name'},
                ],
            },
            {
                'id': 'team_ai_rules',
                'type': 'textarea',
                'label': 'Write 3 Responsible AI rules for {brand}\'s marketing team',
                'hint': 'Name {brand}, require fact-checking/sources, protect customer privacy/data, and require human review before publishing.',
                'placeholder': '1. At {brand}, fact-check every statistic against a primary source link before publishing.\n2. Never paste customer phone numbers or private data into unapproved AI tools.\n3. Require human review for every customer-facing post or offer claim.',
                'rows': 4,
                'minChars': 90,
                'maxChars': 480,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'claim_classification',
                    'label': 'Claim Verdict Accuracy',
                    'max': 35,
                    'pass_feedback': 'Every hallucination, omission, and unsupported claim caught cleanly.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'claim_verdicts',
                            'expected': {
                                'journal_stat': 'hallucinated',
                                'discount_omit': 'misleading',
                                'city_hours': 'supported',
                                'competitor_fine': 'unsupported',
                                'cures_issue': 'unsupported',
                            },
                            'weight': 1,
                            'tip': 'Invented journal = hallucinated; missing offer condition = misleading; matching profile = supported; unverified fine/cure claims = unsupported.',
                        },
                    ],
                },
                {
                    'key': 'growth_math_check',
                    'label': 'Number Verification Math',
                    'max': 15,
                    'pass_feedback': 'Spot on — (260 − 200) ÷ 200 = 30%, catching the AI error.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'true_growth_pct',
                            'expected': 30,
                            'tolerance': 0.5,
                            'partial_tolerance': 5,
                            'weight': 1,
                            'tip': 'Compute (260 − 200) ÷ 200 × 100 = 30% growth (not 50%).',
                        },
                    ],
                },
                {
                    'key': 'triangulation_choice',
                    'label': 'Source Triangulation Rule',
                    'max': 20,
                    'pass_feedback': 'Strong habit — always open primary sources and triangulate independently.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'verify_method',
                            'expected': 'primary_triangulate',
                            'weight': 1,
                            'tip': 'Open the original primary source and cross-check against an independent source; never verify an AI only with another AI.',
                        },
                    ],
                },
                {
                    'key': 'team_ai_rules',
                    'label': 'Responsible AI Team Rules',
                    'max': 30,
                    'pass_feedback': 'Clear, actionable rules covering verification, privacy, and human review.',
                    'checks': [
                        {
                            'type': 'contains_brand',
                            'field': 'team_ai_rules',
                            'weight': 1,
                            'tip': 'Tailor your Responsible AI rules explicitly to {brand}.',
                        },
                        {
                            'type': 'length_range',
                            'field': 'team_ai_rules',
                            'min': 90,
                            'max': 480,
                            'weight': 1,
                            'tip': 'Write 3 clear, specific rules (90–480 characters).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'team_ai_rules',
                            'terms': ['fact', 'verif', 'source', 'check', 'citation', 'primary'],
                            'weight': 1,
                            'tip': 'Include a rule requiring fact-checking or primary sources.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'team_ai_rules',
                            'terms': ['privacy', 'private', 'personal', 'phone', 'data', 'pii', 'customer', 'confidential'],
                            'weight': 1,
                            'tip': 'Include a rule protecting customer privacy/personal data.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'team_ai_rules',
                            'terms': ['human', 'review', 'approv', 'editor', 'publish'],
                            'weight': 1,
                            'tip': 'Include human review/approval before publishing AI drafts.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm10-fact-check-copy-brief-lab',
        'module_number': 10,
        'topic_title': 'Fact-Check Challenge',
        'order_index': 0,
        'title': 'Fact-Check Workflow & Creative Copy Brief Lab',
        'lab_type': 'writer',
        'estimated_minutes': 10,
        'preview_mode': 'metrics',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '10.6 Multimodal AI',
            '10.8 Benefits & Limitations',
            '10.9 Responsible AI',
        ],
        'student_task_ref': 'Module 10 Student Task — Timed Fact-Check + Multimodal Poster Brief',
        'scenario_brief': (
            'Before launching a weekend campaign in {city}, {brand} needs two things: '
            'a fast, auditable fact-check workflow that catches high-risk claims first, '
            'and a clear multimodal AI creative brief to inspect or generate a mobile-ready '
            'promo poster and copy for {audience}.'
        ),
        'business_context': {
            'note': 'Simulated timed fact-check sprint (fictional practice data).',
            'items': [
                {'label': 'AI draft time saved', 'value': '120 minutes (2 hours)'},
                {'label': 'Fact-checking 12 claims', 'value': '45 minutes'},
                {'label': 'Campaign channel', 'value': 'Instagram 4:5 poster + caption'},
                {'label': 'Core offer', 'value': '{offer}'},
            ],
        },
        'tasks': [
            'Put the 4 steps of the repeatable fact-check workflow in order.',
            'Assign the right editorial action to each flagged claim by risk.',
            'Write a multimodal AI image/copy brief for {brand}\'s {city} poster.',
            'Calculate the net minutes saved during the timed challenge.',
        ],
        'inputs_schema': [
            {
                'id': 'workflow_order',
                'type': 'ordering',
                'label': 'Order the 4-step claim-checking workflow',
                'hint': 'Risk ranking makes sure harmful claims get verified before style tweaks.',
                'items': [
                    {'id': 'log_verdicts', 'label': 'Record verdicts, sources, and fixes in a correction log'},
                    {'id': 'verify_sources', 'label': 'Verify high-risk claims against primary sources first'},
                    {'id': 'extract_claims', 'label': 'Extract every checkable claim (numbers, dates, quotes)'},
                    {'id': 'rank_risk', 'label': 'Rank claims by potential harm (health, money, legal)'},
                ],
            },
            {
                'id': 'claim_action_map',
                'type': 'mapping',
                'label': 'Choose the editorial action for each claim in {brand}\'s draft',
                'hint': 'Action depends on the verdict and risk level.',
                'rows': [
                    {'key': 'verified_hours', 'label': 'Verified address & hours matching the live Google profile'},
                    {'key': 'missing_min_spend', 'label': '"Free gift" headline omitting the ₹500 minimum spend rule'},
                    {'key': 'fake_testimonial', 'label': 'Invented 5-star customer quote nobody actually gave'},
                    {'key': 'competitor_fraud', 'label': 'Draft accusation calling a named rival a "scam"'},
                ],
                'options': [
                    {'value': 'keep_logged', 'label': 'Keep — attach source link in log'},
                    {'value': 'rewrite_context', 'label': 'Rewrite — add the missing condition clearly'},
                    {'value': 'cut_claim', 'label': 'Cut — remove unsupported/invented claim'},
                    {'value': 'escalate_legal', 'label': 'Escalate & block — high legal/reputation risk'},
                ],
            },
            {
                'id': 'creative_brief',
                'type': 'textarea',
                'label': 'Write a multimodal AI image & copy brief for {brand}\'s poster',
                'hint': 'Include {brand}, {city}, target audience, format/dimensions (e.g. 4:5 or 1080x1350), visual readability check (contrast/text/mobile), and offer/CTA.',
                'placeholder': 'Create a 4:5 (1080x1350) Instagram poster brief for {brand} in {city} targeting {audience}. Highlight "{offer}" with a bold headline under 8 words, high contrast, readable mobile text, warm colors, and CTA "Book Now". Check that no fake badges or invented claims appear.',
                'rows': 4,
                'minChars': 100,
                'maxChars': 500,
            },
            {
                'id': 'challenge_net_min',
                'type': 'number',
                'label': 'Drafting saved 120 min; checking 12 claims took 45 min. Net saving (minutes)?',
                'unit': 'minutes',
                'min': 0,
                'max': 240,
                'step': 5,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'workflow_order',
                    'label': 'Fact-Check Workflow Order',
                    'max': 20,
                    'pass_feedback': 'Auditable sequence — extract, rank risk, verify, then log.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'workflow_order',
                            'expected': ['extract_claims', 'rank_risk', 'verify_sources', 'log_verdicts'],
                            'weight': 1,
                            'tip': 'Order: Extract claims → Rank by risk → Verify against primary sources → Log verdicts in correction log.',
                        },
                    ],
                },
                {
                    'key': 'claim_action_map',
                    'label': 'Risk-Based Editorial Actions',
                    'max': 30,
                    'pass_feedback': 'Every claim gets the exact right action — keep, rewrite, cut, or escalate.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'claim_action_map',
                            'expected': {
                                'verified_hours': 'keep_logged',
                                'missing_min_spend': 'rewrite_context',
                                'fake_testimonial': 'cut_claim',
                                'competitor_fraud': 'escalate_legal',
                            },
                            'weight': 1,
                            'tip': 'Keep verified facts, rewrite missing-condition discounts, cut fake quotes, and escalate competitor fraud accusations.',
                        },
                    ],
                },
                {
                    'key': 'creative_brief_quality',
                    'label': 'Multimodal Image & Copy Brief',
                    'max': 35,
                    'pass_feedback': 'Specific, mobile-ready creative brief grounded in brand context and specs.',
                    'checks': [
                        {
                            'type': 'contains_brand',
                            'field': 'creative_brief',
                            'weight': 1,
                            'tip': 'Name {brand} in your creative brief.',
                        },
                        {
                            'type': 'contains_city',
                            'field': 'creative_brief',
                            'weight': 1,
                            'tip': 'Mention {city} for local relevance.',
                        },
                        {
                            'type': 'contains_number',
                            'field': 'creative_brief',
                            'weight': 1,
                            'tip': 'Add a concrete spec (e.g. 4:5, 1080x1350, under 8 words, 3-second hook).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'creative_brief',
                            'terms': ['mobile', 'readab', 'contrast', 'color', 'colour', 'visual', 'font', 'headline', 'layout', 'poster'],
                            'weight': 1,
                            'tip': 'Specify visual/readability criteria (mobile readability, contrast, colors, headline, layout).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'creative_brief',
                            'terms': ['cta', 'book', 'visit', 'order', 'offer', 'dm', 'click', 'sign', 'claim'],
                            'weight': 1,
                            'tip': 'Include the offer or clear CTA expected on the creative.',
                        },
                    ],
                },
                {
                    'key': 'challenge_time_math',
                    'label': 'Timed Sprint Net Saving',
                    'max': 15,
                    'pass_feedback': 'Correct — 120 − 45 = 75 net minutes saved.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'challenge_net_min',
                            'expected': 75,
                            'tolerance': 1,
                            'partial_tolerance': 10,
                            'weight': 1,
                            'tip': 'Net saving = 120 minutes drafting saved − 45 minutes verification = 75 minutes.',
                        },
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 11: Build a Marketing Prompt Library
    # ======================================================================
    {
        'slug': 'm11-prompt-anatomy-builder',
        'module_number': 11,
        'topic_title': 'Prompt Patterns for Marketers',
        'order_index': 0,
        'title': 'Structured Prompt Anatomy Builder',
        'lab_type': 'builder',
        'estimated_minutes': 9,
        'preview_mode': 'metrics',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '11.1 Prompt Structure',
            '11.2 Role-Based Prompting',
            '11.3 Context & Instructions',
            '11.4 Constraints',
            '11.5 Few-Shot Prompting',
            '11.7 Structured Outputs',
        ],
        'student_task_ref': 'Module 11 Student Task — Role + Task + Context + Format + Constraints',
        'scenario_brief': (
            'Your team at {brand} keeps getting generic, off-brand AI copy with invented '
            'discounts. Master the 5 core prompt patterns, then assemble one production-grade '
            'prompt using Role, Context, Task/Format, and Safety Constraints tailored to '
            '{audience} in {city}.'
        ),
        'business_context': {
            'note': 'Simulated prompt brief (fictional practice data).',
            'items': [
                {'label': 'Formula', 'value': 'Role + Task + Context + Format + Constraints (+ Examples)'},
                {'label': 'Practice brand', 'value': '{brand} ({business_type}, {city})'},
                {'label': 'Verified offer', 'value': '{offer}'},
                {'label': 'Known failure to prevent', 'value': 'AI inventing fake 50% discounts or medical claims'},
            ],
        },
        'tasks': [
            'Match 5 marketing jobs to the right prompt pattern.',
            'Write a sharp Role for the AI (e.g. senior copywriter, SEO specialist).',
            'Supply real {brand} Context ({brand}, {city}, audience/offer facts).',
            'Specify one clear Task + structured Format (e.g. table, 3 options, bullets).',
            'Add strict Constraints (numeric limit + no invented facts/claims).',
            'Identify why few-shot examples beat vague adjectives.',
        ],
        'inputs_schema': [
            {
                'id': 'pattern_map',
                'type': 'mapping',
                'label': 'Match each marketing task to its best prompt pattern',
                'hint': 'Pick one clear job per prompt instead of mixing everything together.',
                'rows': [
                    {'key': 'ten_angles', 'label': 'Generate 10 fresh campaign angles for {offer}'},
                    {'key': 'blog_to_reel', 'label': 'Rewrite an approved blog post into a 30-second reel script'},
                    {'key': 'pull_objections', 'label': 'Pull top customer objections out of 200 pasted reviews'},
                    {'key': 'compress_report', 'label': 'Compress a 30-page market report into 5 key bullets'},
                    {'key': 'score_ad', 'label': 'Stress-test a draft Google Ad against a 5-point rubric'},
                ],
                'options': [
                    {'value': 'brainstorm', 'label': 'Brainstorm'},
                    {'value': 'transform', 'label': 'Transform'},
                    {'value': 'extract', 'label': 'Extract'},
                    {'value': 'summarise', 'label': 'Summarise'},
                    {'value': 'critique', 'label': 'Critique'},
                ],
            },
            {
                'id': 'prompt_role',
                'type': 'text',
                'label': '1. Role — Who should the AI act as?',
                'hint': 'Set expertise and perspective (e.g. "Act as a senior social media copywriter for local brands").',
                'placeholder': 'Act as a performance copywriter for local {business_type} brands.',
                'minChars': 18,
                'maxChars': 140,
            },
            {
                'id': 'prompt_context',
                'type': 'textarea',
                'label': '2. Context — Verified facts about {brand}',
                'hint': 'Include {brand}, {city}, target audience, and real offer/price facts so the AI does not guess.',
                'placeholder': '{brand} is a {business_type} in {city} serving {audience}. Verified offer: {offer}. Price range: {price_range}. Tone: warm and clear.',
                'rows': 3,
                'minChars': 45,
                'maxChars': 320,
            },
            {
                'id': 'prompt_task_format',
                'type': 'textarea',
                'label': '3. Task & Structured Format',
                'hint': 'Name one clear job, how many options (number), and the output format (table, bullets, JSON, CSV).',
                'placeholder': 'Write 3 Instagram ad variations. Output as a table with columns: Hook, Caption, CTA.',
                'rows': 2,
                'minChars': 30,
                'maxChars': 240,
            },
            {
                'id': 'prompt_constraints',
                'type': 'textarea',
                'label': '4. Safety & Length Constraints',
                'hint': 'Set a word/char limit (number) AND forbid inventing unprovided prices/discounts/claims.',
                'placeholder': 'Each headline max 40 characters. Use only provided facts; do not invent discounts or claims. Flag missing info instead of guessing.',
                'rows': 2,
                'minChars': 35,
                'maxChars': 260,
            },
            {
                'id': 'few_shot_why',
                'type': 'single_choice',
                'label': 'Why do 2–3 few-shot example captions work better than saying "make it engaging"?',
                'options': [
                    {'value': 'shows_standard', 'label': 'Examples demonstrate exact tone, length, and structure instead of vague adjectives'},
                    {'value': 'makes_cheaper', 'label': 'Examples remove the need to ever check facts'},
                    {'value': 'ignores_context', 'label': 'Examples let you delete the audience and brand facts'},
                    {'value': 'guarantees_viral', 'label': 'Examples guarantee 100% viral reach automatically'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'pattern_mapping',
                    'label': 'Prompt Pattern Selection',
                    'max': 25,
                    'pass_feedback': 'Every marketing job mapped to the exact right prompt pattern.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'pattern_map',
                            'expected': {
                                'ten_angles': 'brainstorm',
                                'blog_to_reel': 'transform',
                                'pull_objections': 'extract',
                                'compress_report': 'summarise',
                                'score_ad': 'critique',
                            },
                            'weight': 1,
                            'tip': 'Angles = brainstorm; blog→reel = transform; reviews→objections = extract; 30-page→bullets = summarise; stress-test = critique.',
                        },
                    ],
                },
                {
                    'key': 'role_and_context',
                    'label': 'Role & Brand Context',
                    'max': 25,
                    'pass_feedback': 'Sharp role and verified brand context eliminate generic output.',
                    'checks': [
                        {
                            'type': 'contains_any',
                            'field': 'prompt_role',
                            'terms': ['act as', 'you are', 'specialist', 'copywriter', 'strategist', 'marketer', 'writer', 'editor', 'analyst', 'expert'],
                            'weight': 1,
                            'tip': 'Start Role with "Act as a..." or "You are a..." naming a specific marketing role.',
                        },
                        {
                            'type': 'contains_brand',
                            'field': 'prompt_context',
                            'weight': 1,
                            'tip': 'Include {brand} in the Context block.',
                        },
                        {
                            'type': 'contains_city',
                            'field': 'prompt_context',
                            'weight': 1,
                            'tip': 'Include {city} in the Context block for local grounding.',
                        },
                    ],
                },
                {
                    'key': 'task_and_format',
                    'label': 'Task & Structured Output',
                    'max': 20,
                    'pass_feedback': 'Clear deliverable count and structured format save rework.',
                    'checks': [
                        {
                            'type': 'contains_number',
                            'field': 'prompt_task_format',
                            'weight': 1,
                            'tip': 'Specify how many options/items you want (e.g. 3 captions, 5 hooks).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'prompt_task_format',
                            'terms': ['table', 'bullet', 'list', 'json', 'csv', 'column', 'headline', 'format'],
                            'weight': 1,
                            'tip': 'Ask for a concrete output format (table, bullets, JSON, CSV, or named columns).',
                        },
                    ],
                },
                {
                    'key': 'constraints_safety',
                    'label': 'Constraints & No-Invention Guard',
                    'max': 20,
                    'pass_feedback': 'Strong guardrails block invented discounts and enforce limits.',
                    'checks': [
                        {
                            'type': 'contains_number',
                            'field': 'prompt_constraints',
                            'weight': 1,
                            'tip': 'Add a numeric limit (e.g. max 40 chars, under 120 words).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'prompt_constraints',
                            'terms': ['do not invent', "don't invent", 'no invent', 'only provided', 'only use', 'provided facts', 'never invent', 'avoid', 'ban', 'flag missing', 'not make up'],
                            'weight': 1,
                            'tip': 'Explicitly forbid inventing offers/facts ("use only provided facts; do not invent discounts; flag missing info").',
                        },
                    ],
                },
                {
                    'key': 'few_shot_principle',
                    'label': 'Few-Shot Prompting',
                    'max': 10,
                    'pass_feedback': 'Exact — sample outputs show the bar better than adjectives.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'few_shot_why',
                            'expected': 'shows_standard',
                            'weight': 1,
                            'tip': 'Few-shot examples demonstrate tone, length, and structure directly.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm11-prompt-template-library-lab',
        'module_number': 11,
        'topic_title': 'Reusable Templates',
        'order_index': 0,
        'title': 'Prompt Library Template Saver Lab',
        'lab_type': 'planner',
        'estimated_minutes': 10,
        'preview_mode': 'metrics',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '11.6 Prompt Templates',
            '11.7 Structured Outputs',
            '11.9 Marketing Prompts: SEO, Content, Social, Ads, Email & Analytics',
        ],
        'student_task_ref': 'Module 11 Student Task — Save & Document Reusable Team Templates',
        'scenario_brief': (
            '{brand} has 14 drifting prompt versions scattered across team chat threads. '
            'Turn a winning campaign prompt into one clean, reusable template using named '
            'double-brace variables (like {{product}} and {{offer_facts}}), document its '
            'governance metadata, guard empty variables, and calculate monthly time saved.'
        ),
        'business_context': {
            'note': 'Simulated prompt library savings case (fictional practice data).',
            'items': [
                {'label': 'Campaign emails per month', 'value': '8 emails'},
                {'label': 'Manual drafting vs template', 'value': '70 min → 25 min per email'},
                {'label': 'Fact & link verification', 'value': '10 min per email'},
                {'label': 'Variable syntax', 'value': 'Use double braces like {{product}}, {{target_group}}, {{offer_facts}}'},
            ],
        },
        'tasks': [
            'Draft one reusable template with at least 3 double-brace variables and a structured format.',
            'Match 4 template documentation fields to the problem each prevents.',
            'Select the essential library metadata items (and reject risky ones).',
            'Calculate total net monthly minutes saved across 8 emails.',
            'Pick the safest rule when a required variable like {{offer_facts}} is blank.',
        ],
        'inputs_schema': [
            {
                'id': 'template_body',
                'type': 'textarea',
                'label': 'Write a reusable marketing prompt template (use {{variables}})',
                'hint': 'Include Role + at least 3 double-brace placeholders (e.g. {{product}}, {{target_group}}, {{offer_facts}}, {{tone}}, {{channel}}) + structured output (table/JSON/CSV/bullets) + no-invention rule.',
                'placeholder': 'Act as an email marketer. Write a campaign email for {{product}} targeting {{target_group}} using only {{offer_facts}} in a {{tone}} tone. Output as a table with columns: Subject, Preview, Body, CTA. Flag missing facts instead of inventing discounts.',
                'rows': 5,
                'minChars': 100,
                'maxChars': 550,
            },
            {
                'id': 'doc_map',
                'type': 'mapping',
                'label': 'Match each template documentation field to its purpose',
                'rows': [
                    {'key': 'owner', 'label': 'Owner'},
                    {'key': 'version', 'label': 'Version number (e.g. v1.2)'},
                    {'key': 'failure_modes', 'label': 'Known failure modes'},
                    {'key': 'example_output', 'label': 'Approved example output'},
                ],
                'options': [
                    {'value': 'who_maintains', 'label': 'Who approves updates and retires outdated copies'},
                    {'value': 'trace_history', 'label': 'Trace past campaigns to the prompt that wrote them'},
                    {'value': 'warn_errors', 'label': 'Warn users about recurring mistakes at run time'},
                    {'value': 'show_bar', 'label': 'Show the expected quality standard'},
                ],
            },
            {
                'id': 'library_checklist',
                'type': 'checklist',
                'label': 'Select ALL items that belong in {brand}\'s canonical prompt library entry',
                'items': [
                    {'id': 'named_vars', 'label': 'Named required variables with short input guidance'},
                    {'id': 'forbidden_notes', 'label': 'Explicit forbidden-inputs note (no customer PII or passwords)'},
                    {'id': 'house_default', 'label': 'Sensible default for tone/style unless overridden'},
                    {'id': 'single_home', 'label': 'Stored in one shared, versioned library doc'},
                    {'id': 'personal_chats', 'label': 'Keep separate edited copies in individual WhatsApp chats'},
                    {'id': 'paste_creds', 'label': 'Include live API keys inside the template text for convenience'},
                ],
            },
            {
                'id': 'monthly_net_min',
                'type': 'number',
                'label': '70→25 min drafting, 10 min check, 8 emails/month. Total NET minutes saved/month?',
                'hint': 'Per email: 70 − 25 − 10 = 35 min. Multiply by 8 emails.',
                'unit': 'min/month',
                'min': 0,
                'max': 800,
                'step': 10,
            },
            {
                'id': 'empty_var_rule',
                'type': 'single_choice',
                'label': 'What should happen if {{offer_facts}} is left blank before running the template?',
                'options': [
                    {'value': 'stop_flag', 'label': 'Stop the run or explicitly flag the missing variable — never guess an offer'},
                    {'value': 'let_ai_invent', 'label': 'Let the model invent a typical 30% discount to keep momentum'},
                    {'value': 'remove_vars', 'label': 'Delete variables completely so nobody sees blanks'},
                    {'value': 'guess_competitor', 'label': 'Copy whatever offer a competitor ran last year'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'template_variables_format',
                    'label': 'Reusable Template & Variables',
                    'max': 30,
                    'pass_feedback': 'Clean, structured template with named {{variables}} and format rules.',
                    'checks': [
                        {
                            'type': 'length_range',
                            'field': 'template_body',
                            'min': 100,
                            'max': 550,
                            'weight': 1,
                            'tip': 'Write a complete reusable template (100–550 characters).',
                        },
                        {
                            'type': 'contains_count',
                            'field': 'template_body',
                            'terms': [
                                'product}}',
                                'target_group}}',
                                'offer_facts}}',
                                'tone}}',
                                'channel}}',
                                'goal}}',
                                'topic}}',
                                'keyword}}',
                                'cta}}',
                            ],
                            'min_hits': 3,
                            'weight': 2,
                            'tip': 'Use at least 3 named double-brace variables such as {{product}}, {{target_group}}, {{offer_facts}}, {{tone}}, {{channel}}, or {{goal}}.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'template_body',
                            'terms': ['table', 'json', 'csv', 'bullet', 'column', 'list'],
                            'weight': 1,
                            'tip': 'Request a structured output format (table, JSON, CSV, or bullets).',
                        },
                    ],
                },
                {
                    'key': 'doc_field_mapping',
                    'label': 'Governance Metadata Mapping',
                    'max': 20,
                    'pass_feedback': 'Every documentation field mapped to the reuse risk it prevents.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'doc_map',
                            'expected': {
                                'owner': 'who_maintains',
                                'version': 'trace_history',
                                'failure_modes': 'warn_errors',
                                'example_output': 'show_bar',
                            },
                            'weight': 1,
                            'tip': 'Owner maintains, Version traces history, Failure modes warn at runtime, Example output sets the bar.',
                        },
                    ],
                },
                {
                    'key': 'library_checklist',
                    'label': 'Canonical Library Discipline',
                    'max': 20,
                    'pass_feedback': 'Strong shared library discipline with zero credential or drift risks.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'library_checklist',
                            'good': ['named_vars', 'forbidden_notes', 'house_default', 'single_home'],
                            'bad': ['personal_chats', 'paste_creds'],
                            'weight': 1,
                            'tip': 'Include named variables, forbidden-input notes, house defaults, and one shared library — never store API keys or scattered chat copies.',
                        },
                    ],
                },
                {
                    'key': 'template_roi_math',
                    'label': 'Monthly Net Time Saving',
                    'max': 15,
                    'pass_feedback': 'Exact — 35 net min × 8 emails = 280 min/month saved.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'monthly_net_min',
                            'expected': 280,
                            'tolerance': 5,
                            'partial_tolerance': 35,
                            'weight': 1,
                            'tip': '(70 − 25 − 10) × 8 = 35 × 8 = 280 net minutes per month.',
                        },
                    ],
                },
                {
                    'key': 'empty_variable_guard',
                    'label': 'Empty Variable Guardrail',
                    'max': 15,
                    'pass_feedback': 'Right call — blank required variables must stop or flag, never invent.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'empty_var_rule',
                            'expected': 'stop_flag',
                            'weight': 1,
                            'tip': 'Always stop or flag when a required variable like {{offer_facts}} is empty.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm11-prompt-fixer-refiner',
        'module_number': 11,
        'topic_title': 'Testing and Refining Prompts',
        'order_index': 0,
        'title': 'Prompt Improver, Fixer & A/B Tester',
        'lab_type': 'editor',
        'estimated_minutes': 9,
        'preview_mode': 'metrics',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '11.4 Constraints',
            '11.5 Few-Shot Prompting',
            '11.8 Prompt Optimization',
        ],
        'student_task_ref': 'Module 11 Student Task — Weak vs Improved Prompt & Iteration Test',
        'scenario_brief': (
            'A junior marketer pasted this weak prompt: "Write an ad for my business and '
            'make it viral." The output was generic, exceeded Google Ads length limits, '
            'and invented a "No. 1 in India" claim. Diagnose the flaws, rewrite the prompt '
            'for {brand}, order a valid A/B test, pick rubric criteria, and check payback.'
        ),
        'business_context': {
            'note': 'Simulated A/B prompt test case (fictional practice data).',
            'items': [
                {'label': 'Weak prompt', 'value': '"Write an ad for my business and make it viral."'},
                {'label': 'One-time A/B test cost', 'value': '50 minutes'},
                {'label': 'Correction time saved', 'value': '15 minutes per campaign batch'},
                {'label': 'Core rule', 'value': 'Change ONE variable at a time on identical inputs'},
            ],
        },
        'tasks': [
            'Identify ALL flaws in the weak prompt.',
            'Rewrite it into a sharp, testable prompt for {brand} in {city}.',
            'Put the 4 steps of an A/B prompt test in order.',
            'Select the core evaluation rubric criteria for prompt outputs.',
            'Calculate how many batches it takes for the 50-min test to pay back.',
        ],
        'inputs_schema': [
            {
                'id': 'weak_flaws',
                'type': 'checklist',
                'label': 'Select ALL flaws in "Write an ad for my business and make it viral"',
                'items': [
                    {'id': 'no_audience', 'label': 'No brand context, offer, or target audience specified'},
                    {'id': 'no_format', 'label': 'No platform, count, or structured output format given'},
                    {'id': 'no_constraints', 'label': 'No character limit or banned-claims constraint'},
                    {'id': 'vague_goal', 'label': '"Make it viral" is vague instead of a concrete standard or example'},
                    {'id': 'too_many_examples', 'label': 'Contains too many few-shot examples'},
                    {'id': 'too_technical', 'label': 'Uses overly strict JSON schema validation'},
                ],
            },
            {
                'id': 'upgraded_prompt',
                'type': 'textarea',
                'label': 'Rewrite the weak prompt into an improved prompt for {brand}',
                'hint': 'Include Role, {brand}, {city}, numeric limit (e.g. 3 ads, max 30 chars / 90 chars), format (table/list), and banned-claim / no-invention rule.',
                'placeholder': 'Act as a performance marketer. Write 3 Google Search ads for {brand} in {city} targeting {audience}. Verified offer: {offer}. Format as a table (Headline max 30 chars, Description max 90 chars, CTA). Do not invent discounts or claim "No. 1" or "best".',
                'rows': 4,
                'minChars': 100,
                'maxChars': 520,
            },
            {
                'id': 'ab_test_order',
                'type': 'ordering',
                'label': 'Order the 4 steps of a reliable A/B prompt test',
                'items': [
                    {'id': 'bump_version', 'label': 'Keep the winner and bump the template version'},
                    {'id': 'score_blind', 'label': 'Score both variants blind using a fixed rubric'},
                    {'id': 'pick_inputs', 'label': 'Pick varied test briefs including missing-fact edge cases'},
                    {'id': 'run_both', 'label': 'Run current and 1-variable-changed variant on identical inputs'},
                ],
            },
            {
                'id': 'rubric_criteria',
                'type': 'multi_choice',
                'label': 'Select the 4 essential evaluation rubric criteria for marketing prompts',
                'maxSelections': 4,
                'options': [
                    {'value': 'factual_accuracy', 'label': 'Factual accuracy (no invented facts)'},
                    {'value': 'brand_tone', 'label': 'Brand tone fit'},
                    {'value': 'format_compliance', 'label': 'Format & length compliance'},
                    {'value': 'claim_safety', 'label': 'Claim safety (no banned promises)'},
                    {'value': 'emoji_count', 'label': 'Using at least 12 emojis per line'},
                    {'value': 'author_ego', 'label': 'Whether the prompt writer likes their own edit'},
                ],
            },
            {
                'id': 'payback_batches',
                'type': 'number',
                'label': 'Test costs 50 min once; new prompt saves 15 min/batch. Full batches to pay back?',
                'hint': 'Round up to the whole batch where cumulative savings exceed 50 min.',
                'unit': 'batches',
                'min': 1,
                'max': 50,
                'step': 1,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'weak_prompt_diagnosis',
                    'label': 'Weak Prompt Diagnosis',
                    'max': 20,
                    'pass_feedback': 'Every missing piece in the weak prompt identified accurately.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'weak_flaws',
                            'good': ['no_audience', 'no_format', 'no_constraints', 'vague_goal'],
                            'bad': ['too_many_examples', 'too_technical'],
                            'weight': 1,
                            'tip': 'The weak prompt lacks audience/context, format, length/claim constraints, and replaces standards with "make it viral".',
                        },
                    ],
                },
                {
                    'key': 'upgraded_prompt',
                    'label': 'Upgraded Brand-Safe Prompt',
                    'max': 35,
                    'pass_feedback': 'Production-ready rewrite — grounded, formatted, capped, and claim-safe.',
                    'checks': [
                        {
                            'type': 'contains_brand',
                            'field': 'upgraded_prompt',
                            'weight': 1,
                            'tip': 'Include {brand} in the upgraded prompt.',
                        },
                        {
                            'type': 'contains_city',
                            'field': 'upgraded_prompt',
                            'weight': 1,
                            'tip': 'Include {city} for local context.',
                        },
                        {
                            'type': 'contains_number',
                            'field': 'upgraded_prompt',
                            'weight': 1,
                            'tip': 'Specify numeric counts and limits (e.g. 3 options, max 30 chars).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'upgraded_prompt',
                            'terms': ['table', 'bullet', 'list', 'json', 'csv', 'format', 'headline', 'description'],
                            'weight': 1,
                            'tip': 'Define the output format (table, bullets, headline/description columns).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'upgraded_prompt',
                            'terms': ['do not', "don't", 'never', 'no invent', 'only provided', 'avoid', 'claim', 'no. 1', 'number 1', 'best'],
                            'weight': 1,
                            'tip': 'Add a constraint blocking invented offers or unsupported claims ("No. 1", "best").',
                        },
                    ],
                },
                {
                    'key': 'ab_test_order',
                    'label': 'A/B Test Discipline',
                    'max': 15,
                    'pass_feedback': 'Clean test sequence — identical briefs, edge cases, blind scoring, versioning.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'ab_test_order',
                            'expected': ['pick_inputs', 'run_both', 'score_blind', 'bump_version'],
                            'weight': 1,
                            'tip': 'Pick inputs + edge cases → Run both on identical inputs → Score blind with rubric → Bump version.',
                        },
                    ],
                },
                {
                    'key': 'rubric_criteria_pick',
                    'label': 'Evaluation Rubric Criteria',
                    'max': 15,
                    'pass_feedback': 'Exact four pillars for objective prompt evaluation.',
                    'checks': [
                        {
                            'type': 'multi_match',
                            'field': 'rubric_criteria',
                            'expected': ['factual_accuracy', 'brand_tone', 'format_compliance', 'claim_safety'],
                            'bad': ['emoji_count', 'author_ego'],
                            'max_picks': 4,
                            'weight': 1,
                            'tip': 'Score factual accuracy, brand tone, format compliance, and claim safety — not emoji spam or writer preference.',
                        },
                    ],
                },
                {
                    'key': 'payback_math',
                    'label': 'Prompt Test Payback Math',
                    'max': 15,
                    'pass_feedback': 'Correct — 4 × 15 = 60 min saved, beating the 50 min test cost.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'payback_batches',
                            'expected': 4,
                            'tolerance': 0,
                            'partial_tolerance': 1,
                            'weight': 1,
                            'tip': '3 batches save 45 min (short of 50); 4 batches save 60 min — pays back by batch 4.',
                        },
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 12: Design Your First AI Agent on Paper
    # ======================================================================
    {
        'slug': 'm12-agent-vs-automation-designer',
        'module_number': 12,
        'topic_title': 'What an Agent Is',
        'order_index': 0,
        'title': 'Agent-on-Paper Designer: Goal, Tools & Memory',
        'lab_type': 'builder',
        'estimated_minutes': 9,
        'preview_mode': 'metrics',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '12.1 What is an AI Agent?',
            '12.2 AI Assistant vs AI Agent',
            '12.3 Agent Components',
            '12.4 LLM (The Brain)',
            '12.5 Instructions',
            '12.6 Memory',
            '12.7 Knowledge',
        ],
        'student_task_ref': 'Module 12 Student Task — Agent Goal, Instructions & Autonomy Choice',
        'scenario_brief': (
            'Design (do not build yet!) {brand}\'s very first AI Agent on paper for a '
            'repetitive task in {city}. Distinguish chatbots, fixed automation, and true '
            'agents, order the agent loop, write a tight goal + system instructions with '
            'hard "never" rules, and pick the safest starting autonomy level.'
        ),
        'business_context': {
            'note': 'Simulated agent-on-paper card (fictional practice data).',
            'items': [
                {'label': 'Candidate job', 'value': 'Review reply or weekly social report helper'},
                {'label': 'Manual staff time', 'value': '5 hours / week saved on drafting'},
                {'label': 'Human approval review', 'value': '1 hour / week'},
                {'label': 'Design rule', 'value': 'Start at the lowest autonomy level that delivers value'},
            ],
        },
        'tasks': [
            'Classify 5 marketing setups as Chatbot, Fixed Automation, or AI Agent.',
            'Order the 4-step agent loop (perceive → decide → act → check).',
            'Write a 1-sentence goal + system instructions for {brand}\'s agent (with "never" rules).',
            'Choose the safest starting autonomy level.',
            'Calculate honest weekly net hours saved after human approvals.',
        ],
        'inputs_schema': [
            {
                'id': 'system_map',
                'type': 'mapping',
                'label': 'Classify each system as Chatbot, Fixed Automation, or AI Agent',
                'rows': [
                    {'key': 'qna_prompt', 'label': 'Explains "how to find broken links" when you ask it in chat'},
                    {'key': 'same_welcome', 'label': 'Every new form lead always receives the exact same welcome email'},
                    {'key': 'reschedule_goal', 'label': 'Spots unconfirmed slots, picks timing, drafts reschedule options, escalates confusion'},
                    {'key': 'monday_csv', 'label': 'Every Monday at 9 AM copies yesterday\'s CSV to a backup folder unchanged'},
                    {'key': 'review_helper', 'label': 'Reads each new review, checks brand FAQ knowledge, chooses reply tone, queues draft for approval'},
                ],
                'options': [
                    {'value': 'chatbot', 'label': 'Chatbot / AI Assistant'},
                    {'value': 'automation', 'label': 'Fixed Automation (rules only)'},
                    {'value': 'agent', 'label': 'AI Agent (goal + decisions + tools)'},
                ],
            },
            {
                'id': 'agent_loop_order',
                'type': 'ordering',
                'label': 'Order the 4 steps of the AI Agent loop',
                'items': [
                    {'id': 'check', 'label': 'Check result and adapt or escalate to a human'},
                    {'id': 'act', 'label': 'Act using approved tools within boundaries'},
                    {'id': 'perceive', 'label': 'Perceive inputs, memory, and knowledge'},
                    {'id': 'decide', 'label': 'Decide next step toward the goal'},
                ],
            },
            {
                'id': 'agent_card_brief',
                'type': 'textarea',
                'label': 'Write {brand}\'s Agent Goal + Instructions Card (short version)',
                'hint': 'Include {brand}, a clear 1-sentence goal, the memory/knowledge it uses, output format, and at least one "never" / escalation rule (e.g. never promise refunds).',
                'placeholder': 'Goal: Draft polite Google review replies for {brand} using our FAQ knowledge base and past brand-tone memory. Output under 80 words in the review queue. Never promise refunds or discounts; escalate 1–3 star complaints to the manager.',
                'rows': 4,
                'minChars': 100,
                'maxChars': 540,
            },
            {
                'id': 'autonomy_level',
                'type': 'single_choice',
                'label': 'Which autonomy level should {brand} start with for a brand-new customer-reply agent?',
                'options': [
                    {'value': 'level_1_draft', 'label': 'Level 1 — Draft actions for human approval before anything reaches customers'},
                    {'value': 'level_4_open', 'label': 'Level 4 — Open-ended autonomous posting & refunds with no oversight'},
                    {'value': 'no_rules', 'label': 'Skip boundaries and let it learn from public mistakes'},
                    {'value': 'no_escalation', 'label': 'Never escalate confused or angry customers to staff'},
                ],
            },
            {
                'id': 'weekly_net_hours',
                'type': 'number',
                'label': 'Agent saves 5h drafting/week; approvals take 1h/week. Honest NET weekly saving (hours)?',
                'unit': 'hours/week',
                'min': 0,
                'max': 20,
                'step': 0.5,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'system_classification',
                    'label': 'Chatbot vs Automation vs Agent',
                    'max': 25,
                    'pass_feedback': 'Clean distinction — you know when fixed rules beat an agent.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'system_map',
                            'expected': {
                                'qna_prompt': 'chatbot',
                                'same_welcome': 'automation',
                                'reschedule_goal': 'agent',
                                'monday_csv': 'automation',
                                'review_helper': 'agent',
                            },
                            'weight': 1,
                            'tip': 'Answers only = chatbot; identical fixed steps = automation; goal-directed decisions using tools/knowledge = agent.',
                        },
                    ],
                },
                {
                    'key': 'agent_loop_order',
                    'label': 'Agent Loop Sequence',
                    'max': 15,
                    'pass_feedback': 'Exact loop — perceive, decide, act, check.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'agent_loop_order',
                            'expected': ['perceive', 'decide', 'act', 'check'],
                            'weight': 1,
                            'tip': 'Order: Perceive inputs → Decide next step → Act with tools → Check result & adapt/escalate.',
                        },
                    ],
                },
                {
                    'key': 'goal_and_instructions',
                    'label': 'Goal, Memory & Never-Rules',
                    'max': 30,
                    'pass_feedback': 'Clear blueprint card grounded in knowledge, memory, and hard boundaries.',
                    'checks': [
                        {
                            'type': 'contains_brand',
                            'field': 'agent_card_brief',
                            'weight': 1,
                            'tip': 'Name {brand} on your agent design card.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'agent_card_brief',
                            'terms': ['memory', 'knowledge', 'faq', 'guide', 'price list', 'catalog', 'catalogue', 'policy', 'brand rule', 'past'],
                            'weight': 1,
                            'tip': 'Specify the knowledge or memory source the agent relies on (e.g. FAQ knowledge base, brand-tone memory).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'agent_card_brief',
                            'terms': ['never', 'must not', 'do not', "don't", 'escalat', 'approv', 'human', 'manager', 'forbidden'],
                            'weight': 1,
                            'tip': 'Include at least one hard "never" rule or human escalation rule.',
                        },
                        {
                            'type': 'length_range',
                            'field': 'agent_card_brief',
                            'min': 100,
                            'max': 540,
                            'weight': 1,
                            'tip': 'Write a concise but complete card (100–540 characters).',
                        },
                    ],
                },
                {
                    'key': 'autonomy_choice',
                    'label': 'Starting Autonomy Level',
                    'max': 15,
                    'pass_feedback': 'Smart — earn trust at Level 1 before widening autonomy.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'autonomy_level',
                            'expected': 'level_1_draft',
                            'weight': 1,
                            'tip': 'Start at Level 1 (draft actions for approval) until approval data proves reliability.',
                        },
                    ],
                },
                {
                    'key': 'oversight_math',
                    'label': 'Honest Net Value Calculation',
                    'max': 15,
                    'pass_feedback': 'Correct — 5h saved minus 1h approval review = 4 net hours/week.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'weekly_net_hours',
                            'expected': 4,
                            'tolerance': 0.1,
                            'partial_tolerance': 1,
                            'weight': 1,
                            'tip': 'Always subtract human oversight: 5 − 1 = 4 net hours saved per week.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm12-agent-workflow-mapper',
        'module_number': 12,
        'topic_title': 'Mapping Inputs and Outputs',
        'order_index': 0,
        'title': 'Agent Workflow, Tools & Failure-Path Mapper',
        'lab_type': 'planner',
        'estimated_minutes': 10,
        'preview_mode': 'metrics',
        'xp_reward': 70,
        'passing_score': 70,
        'guide_subtopics': [
            '12.8 Tools',
            '12.9 APIs',
            '12.10 Tool Calling',
            '12.11 Actions',
            '12.12 Triggers',
            '12.13 Workflows',
        ],
        'student_task_ref': 'Module 12 Student Task — 5-Part Agent Map & IF/ELSE Flowchart',
        'scenario_brief': (
            'Turn {brand}\'s Google review-response agent idea into a reviewable one-page '
            'blueprint. Map every element (trigger, input, knowledge, tool, approval), '
            'design safe failure paths when data is missing or stale, write an IF/ELSE '
            'routing rule, enforce least-privilege tools, and verify net time saved.'
        ),
        'business_context': {
            'note': 'Simulated review-response agent map (fictional practice data).',
            'items': [
                {'label': 'Drafting time saved', 'value': '240 minutes (4 hours / week)'},
                {'label': 'Manager approval time', 'value': '45 minutes / week'},
                {'label': 'Input freshness rule', 'value': 'Menu/price list must be same-day'},
                {'label': 'Least-privilege rule', 'value': 'Read & draft only — no delete or auto-refund'},
            ],
        },
        'tasks': [
            'Map 5 items to Trigger, Input, Knowledge, Tool, or Approval Point.',
            'Assign the safe failure-path response to 4 unhappy-path scenarios.',
            'Write one IF/ELSE workflow rule for 4–5 star vs 1–3 star reviews for {brand}.',
            'Select ONLY least-privilege tools for a drafting-only review agent.',
            'Calculate net weekly minutes saved (240 − 45).',
        ],
        'inputs_schema': [
            {
                'id': 'blueprint_map',
                'type': 'mapping',
                'label': 'Map each item to its agent blueprint element',
                'rows': [
                    {'key': 'new_review_event', 'label': 'New Google review arrives (event)'},
                    {'key': 'rating_and_text', 'label': 'Customer star rating & review text'},
                    {'key': 'policy_faq_doc', 'label': 'Brand FAQ & updated same-day menu document'},
                    {'key': 'draft_api', 'label': 'Function call: draft_reply_to_queue()'},
                    {'key': 'mgr_click', 'label': 'Store manager clicks Approve before posting'},
                ],
                'options': [
                    {'value': 'trigger', 'label': 'Trigger'},
                    {'value': 'input', 'label': 'Input Data'},
                    {'value': 'knowledge', 'label': 'Knowledge Base'},
                    {'value': 'tool', 'label': 'Tool / API Call'},
                    {'value': 'approval', 'label': 'Human Approval Point'},
                ],
            },
            {
                'id': 'failure_map',
                'type': 'mapping',
                'label': 'Map each unhappy-path failure to its designed safe response',
                'rows': [
                    {'key': 'missing_input', 'label': 'Required review text is missing/blank'},
                    {'key': 'stale_price', 'label': 'Price list / menu doc is 7 days stale'},
                    {'key': 'tool_error', 'label': 'Review API times out unexpectedly'},
                    {'key': 'malformed_row', 'label': 'Corrupted/malformed rating field (e.g. "99 stars")'},
                ],
                'options': [
                    {'value': 'stop_escalate', 'label': 'Stop run & escalate to named human with context'},
                    {'value': 'block_stale', 'label': 'Block quoting prices & flag owner to refresh doc'},
                    {'value': 'retry_then_escalate', 'label': 'Retry once, then escalate if still failing'},
                    {'value': 'reject_flag_source', 'label': 'Reject bad record & flag the source row'},
                ],
            },
            {
                'id': 'workflow_rule',
                'type': 'textarea',
                'label': 'Write an IF/ELSE workflow rule for {brand}\'s review agent',
                'hint': 'Include IF / ELSE branching based on star rating (e.g. 4–5 vs 1–3), drafting step, and manager approval / alert.',
                'placeholder': 'IF rating is 4–5 stars, draft a warm thank-you reply referencing {brand} and send to approval queue; ELSE (1–3 stars), draft a calm apology without promising refunds and alert the store manager immediately.',
                'rows': 3,
                'minChars': 70,
                'maxChars': 420,
            },
            {
                'id': 'tool_permissions',
                'type': 'checklist',
                'label': 'Select ONLY least-privilege tools for a drafting-only review agent',
                'hint': 'Avoid destructive, financial, or unapproved publishing powers.',
                'items': [
                    {'id': 'read_reviews', 'label': 'read_reviews (read-only)'},
                    {'id': 'read_faq', 'label': 'read_faq_knowledge (read-only)'},
                    {'id': 'draft_reply', 'label': 'draft_reply (saves to approval queue)'},
                    {'id': 'notify_manager', 'label': 'alert_manager (escalates 1–3 star reviews)'},
                    {'id': 'auto_publish', 'label': 'publish_reply_publicly (skips human approval)'},
                    {'id': 'delete_reviews', 'label': 'delete_records_or_refund (irreversible)'},
                ],
            },
            {
                'id': 'workflow_net_min',
                'type': 'number',
                'label': 'Drafting saves 240 min/week; approvals take 45 min. NET weekly saving (minutes)?',
                'unit': 'minutes/week',
                'min': 0,
                'max': 480,
                'step': 5,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'blueprint_mapping',
                    'label': '5-Part Blueprint Mapping',
                    'max': 25,
                    'pass_feedback': 'Every component placed accurately on the one-page agent map.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'blueprint_map',
                            'expected': {
                                'new_review_event': 'trigger',
                                'rating_and_text': 'input',
                                'policy_faq_doc': 'knowledge',
                                'draft_api': 'tool',
                                'mgr_click': 'approval',
                            },
                            'weight': 1,
                            'tip': 'Event = trigger; review text = input; FAQ/menu = knowledge; function call = tool; manager click = approval.',
                        },
                    ],
                },
                {
                    'key': 'failure_paths',
                    'label': 'Unhappy-Path Failure Design',
                    'max': 20,
                    'pass_feedback': 'No silent guesses — every missing, stale, or broken step fails safely.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'failure_map',
                            'expected': {
                                'missing_input': 'stop_escalate',
                                'stale_price': 'block_stale',
                                'tool_error': 'retry_then_escalate',
                                'malformed_row': 'reject_flag_source',
                            },
                            'weight': 1,
                            'tip': 'Missing → stop & escalate; stale doc → block & refresh; API error → retry once then escalate; malformed → reject & flag.',
                        },
                    ],
                },
                {
                    'key': 'workflow_rule',
                    'label': 'IF/ELSE Workflow Branching',
                    'max': 25,
                    'pass_feedback': 'Clear conditional branching with escalation built directly into the flow.',
                    'checks': [
                        {
                            'type': 'contains_any',
                            'field': 'workflow_rule',
                            'terms': ['if ', 'when '],
                            'weight': 1,
                            'tip': 'Start with an explicit IF condition on the review rating or input.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'workflow_rule',
                            'terms': ['else', 'otherwise'],
                            'weight': 1,
                            'tip': 'Include the ELSE branch for negative/low-rating or unusual reviews.',
                        },
                        {
                            'type': 'contains_number',
                            'field': 'workflow_rule',
                            'weight': 1,
                            'tip': 'Define numeric thresholds in your branch (e.g. 4–5 stars vs 1–3 stars).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'workflow_rule',
                            'terms': ['approv', 'manager', 'alert', 'escalat', 'queue', 'human'],
                            'weight': 1,
                            'tip': 'Route negative reviews to manager alert/escalation and keep drafts in an approval queue.',
                        },
                    ],
                },
                {
                    'key': 'least_privilege_tools',
                    'label': 'Least-Privilege Tool Access',
                    'max': 15,
                    'pass_feedback': 'Minimum safe tool list — read, draft, and escalate only.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'tool_permissions',
                            'good': ['read_reviews', 'read_faq', 'draft_reply', 'notify_manager'],
                            'bad': ['auto_publish', 'delete_reviews'],
                            'weight': 1,
                            'tip': 'Grant only read_reviews, read_faq, draft_reply, and alert_manager — never auto-publish or delete/refund.',
                        },
                    ],
                },
                {
                    'key': 'mapping_time_math',
                    'label': 'Net Weekly Minutes Saved',
                    'max': 15,
                    'pass_feedback': 'Exact — 240 − 45 = 195 net minutes (3h 15m) saved weekly.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'workflow_net_min',
                            'expected': 195,
                            'tolerance': 1,
                            'partial_tolerance': 15,
                            'weight': 1,
                            'tip': 'Net weekly saving = 240 − 45 = 195 minutes.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm12-human-approval-planner',
        'module_number': 12,
        'topic_title': 'Human-in-the-Loop Design',
        'order_index': 0,
        'title': 'Human-Approval Checkpoint & Monitoring Planner',
        'lab_type': 'allocator',
        'estimated_minutes': 10,
        'preview_mode': 'metrics',
        'xp_reward': 70,
        'passing_score': 70,
        'guide_subtopics': [
            '12.11 Actions',
            '12.14 Human Approval (Human-in-the-Loop)',
            '12.15 Monitoring',
        ],
        'student_task_ref': 'Module 12 Student Task — Auto vs Approval Actions & Monitoring Plan',
        'scenario_brief': (
            'Keep humans genuinely in control of {brand}\'s marketing agent without '
            'drowning them in 300 trivial approvals per week. Place checkpoints by risk, '
            'allocate your weekly review time across oversight tasks, design a real '
            'monitoring plan with a stop condition, and spot rubber-stamping early.'
        ),
        'business_context': {
            'note': 'Simulated oversight & approval queue audit (fictional practice data).',
            'items': [
                {'label': 'Reversible low-risk', 'value': 'Internal tags, caption drafts'},
                {'label': 'Threshold example', 'value': 'Refunds ₹500–₹2,000 → lead · >₹2,000 → manager'},
                {'label': 'Warning sign', 'value': '100% approval rate across 2,000 queued items'},
                {'label': 'Goal', 'value': 'High judgement on exceptions, zero rubber-stamping'},
            ],
        },
        'tasks': [
            'Assign each agent action to Auto + Spot Check, Draft Approval, or Manager Escalation.',
            'Allocate 100% of {brand}\'s weekly oversight time across 4 monitoring buckets.',
            'Write a short monitoring & escalation plan naming owner, logs/metrics, and stop/threshold rule.',
            'Interpret a 100% approval rate across 2,000 items.',
            'Choose what the human review queue MUST display for genuine judgement.',
        ],
        'inputs_schema': [
            {
                'id': 'oversight_map',
                'type': 'mapping',
                'label': 'Place each {brand} agent action at the right human checkpoint tier',
                'rows': [
                    {'key': 'internal_tag', 'label': 'Tagging a lead "warm" internally in CRM'},
                    {'key': 'caption_draft', 'label': 'Saving an internal blog outline or caption draft'},
                    {'key': 'customer_email', 'label': 'Sending a custom reply email to a paying customer'},
                    {'key': 'big_refund', 'label': 'Issuing a ₹20,000 refund or ₹10,000 ad budget increase'},
                    {'key': 'health_claim', 'label': 'Publishing a health claim or competitor accusation'},
                ],
                'options': [
                    {'value': 'auto_spot', 'label': 'Automatic + periodic spot check'},
                    {'value': 'draft_approval', 'label': 'Team approval before sending'},
                    {'value': 'manager_escalation', 'label': 'Named manager approval + source/budget check'},
                ],
            },
            {
                'id': 'oversight_split',
                'type': 'allocation',
                'label': 'Allocate 100% of {brand}\'s weekly oversight time across 4 monitoring tasks',
                'hint': 'Focus the biggest share on high-risk exception approvals, while keeping spot checks, error logs, and doc updates funded.',
                'target': 100,
                'defaults': {
                    'exception_approvals': 25,
                    'quality_spot_checks': 25,
                    'log_error_review': 25,
                    'knowledge_freshness': 25,
                },
                'channels': [
                    {'key': 'exception_approvals', 'label': 'High-Risk Exception Approvals'},
                    {'key': 'quality_spot_checks', 'label': 'Sampled Quality Spot Checks'},
                    {'key': 'log_error_review', 'label': 'Audit Log & Override Error Review'},
                    {'key': 'knowledge_freshness', 'label': 'Knowledge / Price-List Freshness Check'},
                ],
            },
            {
                'id': 'monitoring_plan',
                'type': 'textarea',
                'label': 'Write a monitoring & escalation plan for {brand}\'s agent',
                'hint': 'Name {brand}, a responsible owner (e.g. manager/lead), what you monitor (override rate, errors, logs, cost), and a threshold/kill-switch stop condition.',
                'placeholder': 'Every Friday, the {brand} marketing manager reviews the action audit log, override reasons, and error alerts. Any refund over ₹1,000 or 2 repeated factual errors triggers a pause via the kill switch until the knowledge doc is updated.',
                'rows': 4,
                'minChars': 90,
                'maxChars': 480,
            },
            {
                'id': 'rubber_stamp_read',
                'type': 'single_choice',
                'label': 'An agent queue shows a 100% approval rate across 2,000 items. What is the best interpretation?',
                'options': [
                    {'value': 'rubber_stamping', 'label': 'Likely rubber-stamping — review thresholds, queue size, and sample outputs'},
                    {'value': 'perfect_agent', 'label': 'The agent is flawless — delete all human checks forever'},
                    {'value': 'double_volume', 'label': 'Double the queue volume to 4,000 items next week'},
                    {'value': 'ignore_overrides', 'label': 'Disable reject-reason tracking to simplify reports'},
                ],
            },
            {
                'id': 'queue_checklist',
                'type': 'checklist',
                'label': 'Select ALL context items {brand}\'s review queue should display',
                'items': [
                    {'id': 'show_draft', 'label': 'The exact proposed draft message or action'},
                    {'id': 'show_inputs', 'label': 'The inputs & knowledge source used to create it'},
                    {'id': 'show_rule', 'label': 'Which rule or threshold triggered human review'},
                    {'id': 'reject_reason', 'label': 'One-click reject button with required reason (for improvement)'},
                    {'id': 'hide_inputs', 'label': 'Hide source inputs so reviewers just click Approve faster'},
                    {'id': 'approve_all_only', 'label': 'Only offer an "Approve All 300" bulk button'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'oversight_mapping',
                    'label': 'Risk-Based Checkpoint Placement',
                    'max': 25,
                    'pass_feedback': 'Spot on — low-risk reversible work flows smoothly while high-impact actions wait for approval.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'oversight_map',
                            'expected': {
                                'internal_tag': 'auto_spot',
                                'caption_draft': 'auto_spot',
                                'customer_email': 'draft_approval',
                                'big_refund': 'manager_escalation',
                                'health_claim': 'manager_escalation',
                            },
                            'weight': 1,
                            'tip': 'Internal tags/drafts → auto + spot checks; customer emails → team approval; big refunds/budgets/health claims → manager escalation.',
                        },
                    ],
                },
                {
                    'key': 'review_time_allocation',
                    'label': '100% Oversight Time Budget',
                    'max': 25,
                    'pass_feedback': 'Balanced oversight budget keeping exceptions primary and freshness/logs funded.',
                    'checks': [
                        {
                            'type': 'allocation_sum',
                            'field': 'oversight_split',
                            'target': 100,
                            'tolerance': 1,
                            'weight': 1,
                            'tip': 'Your oversight allocation sliders must sum to 100%.',
                        },
                        {
                            'type': 'allocation_targets',
                            'field': 'oversight_split',
                            'ranges': {
                                'exception_approvals': [40, 60],
                                'quality_spot_checks': [15, 25],
                                'log_error_review': [10, 25],
                                'knowledge_freshness': [10, 25],
                            },
                            'weight': 2,
                            'tip': 'Put 40–60% on exception approvals, 15–25% on spot checks, 10–25% on audit logs/errors, and 10–25% on knowledge freshness.',
                        },
                    ],
                },
                {
                    'key': 'monitoring_plan',
                    'label': 'Monitoring & Stop-Condition Plan',
                    'max': 25,
                    'pass_feedback': 'Actionable monitoring cadence with named owner, logs, and pause threshold.',
                    'checks': [
                        {
                            'type': 'contains_brand',
                            'field': 'monitoring_plan',
                            'weight': 1,
                            'tip': 'Name {brand} in your monitoring plan.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'monitoring_plan',
                            'terms': ['manager', 'lead', 'owner', 'editor', 'founder', 'marketer', 'head'],
                            'weight': 1,
                            'tip': 'Assign a named role/owner responsible for reviewing the agent.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'monitoring_plan',
                            'terms': ['log', 'error', 'override', 'alert', 'cost', 'rate', 'audit', 'quality'],
                            'weight': 1,
                            'tip': 'State what you track (audit logs, errors, override reasons, alerts, or costs).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'monitoring_plan',
                            'terms': ['pause', 'stop', 'kill switch', 'threshold', 'disable', 'freeze', 'escalat'],
                            'weight': 1,
                            'tip': 'Define a clear pause/kill-switch condition or approval threshold.',
                        },
                    ],
                },
                {
                    'key': 'rubber_stamp_signal',
                    'label': 'Rubber-Stamping Detection',
                    'max': 10,
                    'pass_feedback': 'Sharp eye — 100% approval at scale means reviewers likely stopped reading.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'rubber_stamp_read',
                            'expected': 'rubber_stamping',
                            'weight': 1,
                            'tip': '100% approval across 2,000 items signals rubber-stamping, not perfection — audit queue design and thresholds.',
                        },
                    ],
                },
                {
                    'key': 'review_queue_checklist',
                    'label': 'Review Queue Context Design',
                    'max': 15,
                    'pass_feedback': 'Reviewers get full context and structured reject reasons — zero blind clicking.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'queue_checklist',
                            'good': ['show_draft', 'show_inputs', 'show_rule', 'reject_reason'],
                            'bad': ['hide_inputs', 'approve_all_only'],
                            'weight': 1,
                            'tip': 'Show draft, source inputs, triggered rule, and reject-with-reason — never hide inputs or push bulk Approve All.',
                        },
                    ],
                },
            ],
        },
    },
]
