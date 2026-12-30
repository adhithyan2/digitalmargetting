"""Original draft Topic Simulator Labs for Modules 01–03.

Draft status: pending trainer verification.
All scenarios, competitors, traffic numbers and benchmarks are fictional /
simulated practice data. Every lab references the student's practice brand
via safe placeholders ({brand}, {business_type}, {city}, {audience}, {offer}).

Mapped to the Student Learning Guide:
- Module 01: subtopics 1.1–1.12 + Student Task (Mini Marketing Strategy)
- Module 02: subtopics 2.1–2.11 + Student Task (Audit & Redesign a Landing Page)
- Module 03: subtopics 3.1–3.15 + Student Task (Keyword Research & On-Page SEO Plan)
"""

LABS_01_03 = [
    # ======================================================================
    # MODULE 01: Digital Marketing Fundamentals
    # ======================================================================
    {
        'slug': 'm01-ecosystem-channel-builder',
        'module_number': 1,
        'topic_title': 'What Digital Marketing Is',
        'order_index': 0,
        'title': 'Digital Ecosystem & Media Builder',
        'lab_type': 'builder',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 50,
        'passing_score': 70,
        'guide_subtopics': [
            '1.1 Introduction to Digital Marketing',
            '1.2 Traditional vs Digital Marketing',
            '1.3 Digital Marketing Ecosystem',
            '1.11 B2B & B2C Marketing',
        ],
        'student_task_ref': 'Module 01 Student Task — Ecosystem & Channel Basics',
        'scenario_brief': (
            '{brand} ({business_type} in {city}) spent ₹18,000 on printed flyers last '
            'month and cannot tell how many {audience} actually visited because of them. '
            'Map how {brand} should move into a measurable digital ecosystem, classify '
            'owned/paid/earned media, and calculate core campaign metrics.'
        ),
        'business_context': {
            'note': 'Simulated historical flyer & test ad numbers (fictional).',
            'items': [
                {'label': 'Flyer spend (last month)', 'value': '₹18,000 (untracked)'},
                {'label': 'Test search ad impressions', 'value': '12,000'},
                {'label': 'Test search ad clicks', 'value': '360'},
                {'label': 'Test ad spend', 'value': '₹5,400'},
                {'label': 'Enquiries generated', 'value': '18'},
            ],
        },
        'tasks': [
            'Classify each marketing touchpoint as Owned, Paid, or Earned media.',
            'Choose the right buyer model (B2C vs B2B) and explain one key difference.',
            'Calculate the simulated CTR (%) and CPA (₹) from the test ad numbers.',
            'Select the digital advantage that solves {brand}\'s flyer tracking problem.',
        ],
        'inputs_schema': [
            {
                'id': 'media_map',
                'type': 'mapping',
                'label': 'Classify each channel for {brand}',
                'hint': 'Match each touchpoint to Owned, Paid, or Earned media.',
                'rows': [
                    {'key': 'website', 'label': '{brand} website & enquiry page'},
                    {'key': 'search_ad', 'label': 'Google Search ad campaign'},
                    {'key': 'customer_review', 'label': 'Unpaid 5-star Google review from a happy customer'},
                    {'key': 'email_list', 'label': 'Opt-in customer WhatsApp/email list'},
                ],
                'options': [
                    {'value': 'owned', 'label': 'Owned media'},
                    {'value': 'paid', 'label': 'Paid media'},
                    {'value': 'earned', 'label': 'Earned media'},
                ],
            },
            {
                'id': 'buyer_model',
                'type': 'single_choice',
                'label': 'Which buying model usually has a faster, more emotional decision?',
                'options': [
                    {'value': 'b2c', 'label': 'B2C — selling directly to individual consumers'},
                    {'value': 'b2b', 'label': 'B2B — selling to companies with multiple approvers'},
                ],
            },
            {
                'id': 'ctr_pct',
                'type': 'number',
                'label': 'Calculate test ad CTR (%)',
                'hint': 'Formula: (clicks ÷ impressions) × 100. Impressions = 12,000, Clicks = 360.',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'cpa_inr',
                'type': 'number',
                'label': 'Calculate test ad CPA (₹ per enquiry)',
                'hint': 'Formula: spend ÷ enquiries. Spend = ₹5,400, Enquiries = 18.',
                'unit': '₹',
                'min': 0,
                'max': 100000,
                'step': 1,
            },
            {
                'id': 'ecosystem_advantage',
                'type': 'single_choice',
                'label': 'Why does switching from flyers to a digital ecosystem help {brand} most?',
                'options': [
                    {'value': 'measurable', 'label': 'Precise local targeting plus measurable clicks, leads and cost per result'},
                    {'value': 'free', 'label': 'Digital marketing is always 100% free with zero effort'},
                    {'value': 'viral', 'label': 'Every post automatically goes viral overnight'},
                    {'value': 'no_website', 'label': 'You never need a website or landing page if you post reels'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'media_types',
                    'label': 'Owned / Paid / Earned Classification',
                    'max': 30,
                    'pass_feedback': 'Accurate media classification across all four touchpoints.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'media_map',
                            'expected': {
                                'website': 'owned',
                                'search_ad': 'paid',
                                'customer_review': 'earned',
                                'email_list': 'owned',
                            },
                            'weight': 1,
                            'tip': 'Remember: Owned = channels you control (website, opt-in list), Paid = bought placement (ads), Earned = unpaid coverage/reviews.',
                        },
                    ],
                },
                {
                    'key': 'metrics_math',
                    'label': 'CTR & CPA Calculations',
                    'max': 35,
                    'pass_feedback': 'Both CTR (3.0%) and CPA (₹300) are spot on.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'ctr_pct',
                            'expected': 3.0,
                            'tolerance': 0.1,
                            'partial_tolerance': 0.5,
                            'weight': 1,
                            'tip': 'Check CTR: 360 ÷ 12,000 × 100 = 3.0%.',
                        },
                        {
                            'type': 'number_tolerance',
                            'field': 'cpa_inr',
                            'expected': 300,
                            'tolerance': 2,
                            'partial_tolerance': 20,
                            'weight': 1,
                            'tip': 'Check CPA: ₹5,400 ÷ 18 enquiries = ₹300 per enquiry.',
                        },
                    ],
                },
                {
                    'key': 'ecosystem_logic',
                    'label': 'B2C vs B2B & Digital Advantage',
                    'max': 35,
                    'pass_feedback': 'Clear grasp of buyer models and measurable digital advantage.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'buyer_model',
                            'expected': 'b2c',
                            'weight': 1,
                            'tip': 'B2C decisions are usually faster and more emotional than multi-approver B2B sales.',
                        },
                        {
                            'type': 'equals',
                            'field': 'ecosystem_advantage',
                            'expected': 'measurable',
                            'weight': 1,
                            'tip': 'Digital wins over flyers because you can target locally and measure clicks, enquiries and cost per lead.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm01-practice-brand-positioning',
        'module_number': 1,
        'topic_title': 'What Digital Marketing Is',
        'order_index': 1,
        'title': 'Practice Brand Positioning Statement Writer',
        'lab_type': 'writer',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 50,
        'passing_score': 70,
        'guide_subtopics': [
            'Practice Brand Setup (Module 01)',
            '1.8 Brand Positioning',
        ],
        'student_task_ref': 'Module 01 Student Task — Steps 1 & 4 (Brand description & positioning)',
        'scenario_brief': (
            'Every module in this course builds on your practice brand: {brand} '
            '({business_type} in {city}). Draft a clear one-paragraph business snapshot '
            'and a sharp one-line positioning statement that tells {audience} why to '
            'choose {brand} instead of local alternatives.'
        ),
        'business_context': {
            'note': 'Positioning template: For [audience], [brand] is the [category] in [city] that [key benefit] because [proof].',
            'items': [
                {'label': 'Brand', 'value': '{brand}'},
                {'label': 'City', 'value': '{city}'},
                {'label': 'Core offer', 'value': '{offer}'},
                {'label': 'Target audience', 'value': '{audience}'},
            ],
        },
        'tasks': [
            'Write a 25–80 word business description covering what {brand} sells, where ({city}), and price range.',
            'Write a 15–40 word positioning statement naming {brand}, {audience}, and a clear differentiator.',
            'Add a concrete proof point (number, credential, turnaround time, or guarantee).',
            'Avoid empty clichés like "best in the world" or "number one for everyone".',
        ],
        'inputs_schema': [
            {
                'id': 'brand_snapshot',
                'type': 'textarea',
                'label': 'One-paragraph business snapshot for {brand}',
                'hint': 'Include what you sell, city ({city}), and approximate price range (e.g. ₹299–₹999).',
                'placeholder': 'Example: BrewBox Cafe is a cozy specialty cafe in Coimbatore serving...',
                'minChars': 100,
                'maxChars': 480,
                'rows': 4,
            },
            {
                'id': 'positioning_line',
                'type': 'textarea',
                'label': 'One-line brand positioning statement',
                'hint': 'For [who], {brand} is the [what] that [unique benefit] because [reason to believe].',
                'placeholder': 'For busy IT professionals in Coimbatore, BrewBox Cafe is the...',
                'minChars': 60,
                'maxChars': 260,
                'rows': 3,
            },
            {
                'id': 'proof_point',
                'type': 'text',
                'label': 'One concrete proof point or differentiator',
                'hint': 'Use a specific number or fact (e.g. "4.8 rating from 320 reviews" or "30-min evening delivery").',
                'placeholder': 'e.g. Roasted fresh daily, 4.8★ across 240 local reviews',
                'minChars': 12,
                'maxChars': 140,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'snapshot_clarity',
                    'label': 'Business Snapshot Completeness',
                    'max': 35,
                    'pass_feedback': 'Clear snapshot covering your brand, city and pricing.',
                    'checks': [
                        {'type': 'word_count', 'field': 'brand_snapshot', 'min': 20, 'max': 95, 'weight': 1, 'tip': 'Keep your business snapshot between 20 and 95 words so it stays crisp.'},
                        {'type': 'contains_city', 'field': 'brand_snapshot', 'weight': 1, 'tip': 'Mention your practice brand city ({city}) in the snapshot.'},
                        {'type': 'contains_number', 'field': 'brand_snapshot', 'weight': 1, 'tip': 'Include a price range or specific number (e.g. ₹250–₹600) in the snapshot.'},
                    ],
                },
                {
                    'key': 'positioning_structure',
                    'label': 'Positioning Statement Focus',
                    'max': 40,
                    'pass_feedback': 'Strong positioning statement with clear audience and differentiation.',
                    'checks': [
                        {'type': 'word_count', 'field': 'positioning_line', 'min': 12, 'max': 48, 'weight': 1, 'tip': 'Write a tight 12–48 word one-line positioning statement.'},
                        {'type': 'contains_brand', 'field': 'positioning_line', 'weight': 1, 'tip': 'Include your brand name ({brand}) inside the positioning statement.'},
                        {'type': 'contains_any', 'field': 'positioning_line', 'terms': ['for ', 'because', 'without', 'only', 'who ', 'helps', 'designed for', 'built for'], 'min_hits': 1, 'weight': 1, 'tip': 'Frame it clearly: "For [audience], {brand} is the [category] that [benefit] because [proof].".'},
                        {'type': 'excludes_any', 'field': 'positioning_line', 'terms': ['for everyone', 'best in the world', '#1 in the world', 'we sell everything'], 'weight': 1, 'tip': 'Avoid vague claims like "for everyone" or "best in the world" — be specific.'},
                    ],
                },
                {
                    'key': 'proof_specificity',
                    'label': 'Specific Proof Point',
                    'max': 25,
                    'pass_feedback': 'Specific, verifiable proof point strengthens credibility.',
                    'checks': [
                        {'type': 'length_range', 'field': 'proof_point', 'min': 12, 'max': 140, 'weight': 1, 'tip': 'Write a concise proof point (12–140 characters).'},
                        {'type': 'contains_number', 'field': 'proof_point', 'weight': 1, 'tip': 'Add a concrete number (rating, years, minutes, customers, or %) to make your proof believable.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm01-funnel-mapper-leak-finder',
        'module_number': 1,
        'topic_title': 'Channels and Funnels',
        'order_index': 0,
        'title': 'Funnel Mapper & Leak Finder',
        'lab_type': 'planner',
        'estimated_minutes': 8,
        'preview_mode': 'funnel',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '1.4 Marketing Funnel & Customer Journey',
            '1.12 Digital Marketing Channels',
        ],
        'student_task_ref': 'Module 01 Student Task — Funnel & Channel Fit',
        'scenario_brief': (
            '{brand} ran a simulated campaign reaching 20,000 people. 2,000 visited '
            'the landing page, 50 submitted an enquiry, and 10 became paying customers. '
            'Order the funnel stages, map each channel to its stage, find the leakiest '
            'step, and pick the smartest fix before spending more on ads.'
        ),
        'business_context': {
            'note': 'Simulated 30-day funnel snapshot (fictional numbers).',
            'items': [
                {'label': 'Ad viewers (Top)', 'value': '20,000'},
                {'label': 'Landing page visits', 'value': '2,000 (10% of viewers)'},
                {'label': 'Enquiries submitted', 'value': '50'},
                {'label': 'Paying customers', 'value': '10 (20% of enquiries)'},
            ],
        },
        'tasks': [
            'Order the 4 marketing funnel stages from first touch to repeat advocate.',
            'Match 4 digital channels to the funnel stage where each performs best.',
            'Calculate the conversion rate (%) of the Visit → Enquiry stage.',
            'Calculate the overall Viewer → Customer conversion rate (%).',
            'Choose the highest-leverage fix instead of blindly buying more traffic.',
        ],
        'inputs_schema': [
            {
                'id': 'funnel_order',
                'type': 'ordering',
                'label': 'Order the funnel stages from top to bottom',
                'hint': 'Use Move Up / Move Down to arrange from first discovery to repeat buying.',
                'items': [
                    {'id': 'loyalty', 'label': 'Loyalty & Referral'},
                    {'id': 'consideration', 'label': 'Consideration'},
                    {'id': 'conversion', 'label': 'Conversion'},
                    {'id': 'awareness', 'label': 'Awareness'},
                ],
            },
            {
                'id': 'channel_map',
                'type': 'mapping',
                'label': 'Match each channel to its primary funnel job',
                'rows': [
                    {'key': 'reels', 'label': 'Short Instagram/YouTube discovery reels'},
                    {'key': 'reviews_guide', 'label': 'Comparison guide & customer review page'},
                    {'key': 'search_ads', 'label': 'High-intent Google Search ads ("near me")'},
                    {'key': 'whatsapp_followup', 'label': 'Post-purchase WhatsApp referral nudge'},
                ],
                'options': [
                    {'value': 'awareness', 'label': 'Awareness'},
                    {'value': 'consideration', 'label': 'Consideration'},
                    {'value': 'conversion', 'label': 'Conversion'},
                    {'value': 'loyalty', 'label': 'Loyalty & Referral'},
                ],
            },
            {
                'id': 'leak_rate_pct',
                'type': 'number',
                'label': 'Visit → Enquiry conversion rate (%)',
                'hint': '50 enquiries ÷ 2,000 visits × 100',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'overall_cvr_pct',
                'type': 'number',
                'label': 'Overall Viewer → Customer rate (%)',
                'hint': '10 customers ÷ 20,000 viewers × 100',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.01,
            },
            {
                'id': 'best_fix',
                'type': 'single_choice',
                'label': 'What should {brand} fix FIRST?',
                'options': [
                    {'value': 'fix_page', 'label': 'Fix the landing page (2.5% visit→enquiry leak) before buying more ads'},
                    {'value': 'double_ads', 'label': 'Double top-of-funnel ad spend immediately'},
                    {'value': 'ignore_metrics', 'label': 'Turn off analytics and focus on follower count'},
                    {'value': 'cut_awareness', 'label': 'Delete all social reels because they did not close directly'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'funnel'},
            'criteria': [
                {
                    'key': 'stage_order',
                    'label': 'Funnel Stage Sequence',
                    'max': 25,
                    'pass_feedback': 'Stages ordered cleanly from Awareness to Loyalty.',
                    'checks': [
                        {'type': 'ordering_match', 'field': 'funnel_order', 'expected': ['awareness', 'consideration', 'conversion', 'loyalty'], 'weight': 1, 'tip': 'Correct order: Awareness → Consideration → Conversion → Loyalty & Referral.'},
                    ],
                },
                {
                    'key': 'channel_fit',
                    'label': 'Channel-to-Stage Mapping',
                    'max': 30,
                    'pass_feedback': 'Every channel is matched to the right funnel stage.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'channel_map',
                            'expected': {
                                'reels': 'awareness',
                                'reviews_guide': 'consideration',
                                'search_ads': 'conversion',
                                'whatsapp_followup': 'loyalty',
                            },
                            'weight': 1,
                            'tip': 'Reels spark Awareness, comparisons aid Consideration, high-intent Search closes Conversion, WhatsApp drives Loyalty/referrals.',
                        },
                    ],
                },
                {
                    'key': 'dropoff_math',
                    'label': 'Drop-Off & Overall Rate Math',
                    'max': 25,
                    'pass_feedback': 'Accurate funnel maths (2.5% visit→enquiry, 0.05% overall).',
                    'checks': [
                        {'type': 'number_tolerance', 'field': 'leak_rate_pct', 'expected': 2.5, 'tolerance': 0.1, 'partial_tolerance': 0.5, 'weight': 1, 'tip': '50 ÷ 2,000 × 100 = 2.5%.'},
                        {'type': 'number_tolerance', 'field': 'overall_cvr_pct', 'expected': 0.05, 'tolerance': 0.01, 'partial_tolerance': 0.05, 'weight': 1, 'tip': '10 ÷ 20,000 × 100 = 0.05% overall.'},
                    ],
                },
                {
                    'key': 'diagnosis',
                    'label': 'Leak Diagnosis Decision',
                    'max': 20,
                    'pass_feedback': 'Smart call: patch the leakiest step before buying more traffic.',
                    'checks': [
                        {'type': 'equals', 'field': 'best_fix', 'expected': 'fix_page', 'weight': 1, 'tip': 'Visit → Enquiry is only 2.5% — fix the landing page before pouring more spend into a leaky funnel.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm01-buyer-persona-builder',
        'module_number': 1,
        'topic_title': 'Audiences and Personas',
        'order_index': 0,
        'title': 'Buyer Persona Builder',
        'lab_type': 'builder',
        'estimated_minutes': 9,
        'preview_mode': 'metrics',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '1.5 Target Audience & Buyer Persona',
            '1.6 Market Research',
        ],
        'student_task_ref': 'Module 01 Student Task — Step 2 (Detailed buyer persona)',
        'scenario_brief': (
            'Generic ads ("Great quality for everyone!") waste budget. Build one '
            'evidence-based buyer persona for {brand} targeting {audience} in {city}. '
            'Focus on real triggers, pain points, objections, and trusted research sources.'
        ),
        'business_context': {
            'note': 'Persona cards guide every headline, ad, and email you build in Modules 02–18.',
            'items': [
                {'label': 'Brand', 'value': '{brand}'},
                {'label': 'City', 'value': '{city}'},
                {'label': 'Audience hint', 'value': '{audience}'},
            ],
        },
        'tasks': [
            'Give your persona a realistic name, age, and occupation.',
            'Describe the buying trigger (why they search right now) and top pain point.',
            'Write the #1 objection that stops them from buying.',
            'Pick 2 credible primary/secondary market research sources to validate this persona.',
            'Select the apps/channels where this persona actually spends decision time.',
        ],
        'inputs_schema': [
            {
                'id': 'persona_name_role',
                'type': 'text',
                'label': 'Persona name, age & role',
                'placeholder': 'e.g. Kavya, 29, Software Analyst in {city}',
                'minChars': 12,
                'maxChars': 120,
            },
            {
                'id': 'goal_trigger',
                'type': 'textarea',
                'label': 'Goal & buying trigger (why now?)',
                'placeholder': 'e.g. Wants reliable evening batches after getting a new hybrid office shift...',
                'minChars': 40,
                'maxChars': 300,
                'rows': 3,
            },
            {
                'id': 'top_objection',
                'type': 'textarea',
                'label': 'Top hesitation / objection',
                'placeholder': 'e.g. Worried about hidden fees or wasting money without trying first...',
                'minChars': 25,
                'maxChars': 220,
                'rows': 2,
            },
            {
                'id': 'research_sources',
                'type': 'multi_choice',
                'label': 'Pick the 2 strongest evidence sources to validate this persona',
                'maxSelections': 3,
                'options': [
                    {'value': 'interviews', 'label': 'Short interviews / survey with 20 recent customers (Primary)'},
                    {'value': 'reviews_trends', 'label': 'Google reviews & Google Trends search patterns (Secondary)'},
                    {'value': 'owner_guess', 'label': 'Owner gut feeling without talking to buyers'},
                    {'value': 'viral_meme', 'label': 'This week\'s trending meme audio'},
                ],
            },
            {
                'id': 'fav_channels',
                'type': 'multi_choice',
                'label': 'Select 2–3 channels where this persona discovers & compares options',
                'options': [
                    {'value': 'google_search', 'label': 'Google Search & Maps reviews'},
                    {'value': 'instagram', 'label': 'Instagram Reels / Stories'},
                    {'value': 'youtube', 'label': 'YouTube explainers / reviews'},
                    {'value': 'whatsapp', 'label': 'WhatsApp referrals from friends'},
                    {'value': 'linkedin', 'label': 'LinkedIn'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'persona_identity',
                    'label': 'Specific Persona Identity',
                    'max': 20,
                    'pass_feedback': 'Clear, specific persona profile.',
                    'checks': [
                        {'type': 'length_range', 'field': 'persona_name_role', 'min': 12, 'max': 120, 'weight': 1, 'tip': 'Include name, age and job/role (12–120 chars).'},
                        {'type': 'contains_number', 'field': 'persona_name_role', 'weight': 1, 'tip': 'Add a concrete age (e.g. 28) instead of a vague band.'},
                    ],
                },
                {
                    'key': 'motivation_objection',
                    'label': 'Triggers & Objections Depth',
                    'max': 35,
                    'pass_feedback': 'Specific trigger and objection give you real copy angles.',
                    'checks': [
                        {'type': 'word_count', 'field': 'goal_trigger', 'min': 8, 'max': 65, 'weight': 1, 'tip': 'Describe the goal and what triggered their search (8–65 words).'},
                        {'type': 'word_count', 'field': 'top_objection', 'min': 6, 'max': 50, 'weight': 1, 'tip': 'State a concrete hesitation like price, trust, distance, or timing (6–50 words).'},
                    ],
                },
                {
                    'key': 'research_rigor',
                    'label': 'Primary & Secondary Market Research',
                    'max': 30,
                    'pass_feedback': 'Strong mix of primary and secondary evidence.',
                    'checks': [
                        {
                            'type': 'multi_match',
                            'field': 'research_sources',
                            'expected': ['interviews', 'reviews_trends'],
                            'bad': ['owner_guess', 'viral_meme'],
                            'max_picks': 2,
                            'weight': 1,
                            'tip': 'Pick customer interviews (primary) and Google reviews/Trends (secondary) — skip gut feelings and memes.',
                        },
                    ],
                },
                {
                    'key': 'channel_habits',
                    'label': 'Channel Habits Selected',
                    'max': 15,
                    'pass_feedback': 'Useful channel set to anchor your content and ads.',
                    'checks': [
                        {
                            'type': 'multi_match',
                            'field': 'fav_channels',
                            'expected': ['google_search', 'instagram'],
                            'max_picks': 3,
                            'weight': 1,
                            'tip': 'Select 2–3 realistic channels (e.g. Google Search & Maps plus Instagram/WhatsApp/YouTube).',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm01-competitor-teardown',
        'module_number': 1,
        'topic_title': 'Audiences and Personas',
        'order_index': 1,
        'title': 'Competitor Teardown Lab',
        'lab_type': 'analyst',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 50,
        'passing_score': 70,
        'guide_subtopics': [
            '1.7 Competitor Analysis',
        ],
        'student_task_ref': 'Module 01 Student Task — Step 3 (Analyse 2 competitors)',
        'scenario_brief': (
            'Before launching ads for {brand} in {city}, inspect two fictional nearby '
            'competitors and spot the market gap hiding in their Google reviews and '
            'social media activity.'
        ),
        'business_context': {
            'note': 'Fictional competitor benchmark table (simulated data).',
            'items': [
                {'label': 'Competitor A — Metro Plus', 'value': '₹499 avg · 4.1★ (190 reviews) · Posts 5x/week · Complaint: slow replies & hidden add-ons'},
                {'label': 'Competitor B — Value Hub', 'value': '₹249 avg · 3.6★ (85 reviews) · Posts 1x/month · Complaint: inconsistent quality & outdated hours'},
                {'label': 'Market Opportunity', 'value': 'Compare price, social consistency & review themes'},
            ],
        },
        'tasks': [
            'Identify which competitor owns stronger social consistency.',
            'Select the top 2 review weaknesses creating an opening for {brand}.',
            'Write a 20–55 word differentiation move explaining how {brand} wins that gap.',
        ],
        'inputs_schema': [
            {
                'id': 'stronger_social',
                'type': 'single_choice',
                'label': 'Which competitor has stronger social presence today?',
                'options': [
                    {'value': 'comp_a', 'label': 'Competitor A — Metro Plus (5 posts/week)'},
                    {'value': 'comp_b', 'label': 'Competitor B — Value Hub (1 post/month)'},
                ],
            },
            {
                'id': 'review_gaps',
                'type': 'multi_choice',
                'label': 'Pick the 2 highest-impact weaknesses from customer reviews',
                'maxSelections': 3,
                'options': [
                    {'value': 'slow_replies', 'label': 'Slow replies & hidden add-on charges'},
                    {'value': 'inconsistent_quality', 'label': 'Inconsistent quality & outdated business hours'},
                    {'value': 'has_logo', 'label': 'Uses a blue brand logo'},
                    {'value': 'too_many_reviews', 'label': 'Has 190 Google reviews'},
                ],
            },
            {
                'id': 'win_angle',
                'type': 'textarea',
                'label': 'How should {brand} win this gap in {city}?',
                'placeholder': 'e.g. Promise transparent all-in pricing, reply on WhatsApp in 10 mins, and keep fresh Google hours...',
                'minChars': 60,
                'maxChars': 320,
                'rows': 3,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'benchmark_reading',
                    'label': 'Reading Competitor Presence',
                    'max': 25,
                    'pass_feedback': 'Correct read on social presence.',
                    'checks': [
                        {'type': 'equals', 'field': 'stronger_social', 'expected': 'comp_a', 'weight': 1, 'tip': 'Metro Plus posts 5x/week vs Value Hub\'s 1x/month.'},
                    ],
                },
                {
                    'key': 'gap_spotting',
                    'label': 'Spotting Review Weaknesses',
                    'max': 40,
                    'pass_feedback': 'You isolated the exact customer complaints to turn into strengths.',
                    'checks': [
                        {
                            'type': 'multi_match',
                            'field': 'review_gaps',
                            'expected': ['slow_replies', 'inconsistent_quality'],
                            'bad': ['has_logo', 'too_many_reviews'],
                            'max_picks': 2,
                            'weight': 1,
                            'tip': 'Focus on buyer pain from reviews: slow replies/hidden fees and inconsistent quality/outdated hours.',
                        },
                    ],
                },
                {
                    'key': 'differentiation',
                    'label': 'Actionable Differentiation Plan',
                    'max': 35,
                    'pass_feedback': 'Clear counter-positioning rooted in real competitor weaknesses.',
                    'checks': [
                        {'type': 'word_count', 'field': 'win_angle', 'min': 12, 'max': 65, 'weight': 1, 'tip': 'Explain your winning move in 12–65 words.'},
                        {'type': 'contains_any', 'field': 'win_angle', 'terms': ['transparent', 'price', 'pricing', 'reply', 'whatsapp', 'fast', 'consistent', 'quality', 'hours', 'review', 'clear'], 'min_hits': 2, 'weight': 1, 'tip': 'Directly address competitor flaws like pricing clarity, fast replies, consistent quality, or accurate hours.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm01-smart-goal-budget-planner',
        'module_number': 1,
        'topic_title': 'Setting Marketing Goals and KPIs',
        'order_index': 0,
        'title': 'SMART Goal & Channel Budget Allocator',
        'lab_type': 'allocator',
        'estimated_minutes': 9,
        'preview_mode': 'channel_alloc',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '1.9 Digital Marketing Strategy',
            '1.10 Objectives & KPIs',
            '1.12 Digital Marketing Channels',
        ],
        'student_task_ref': 'Module 01 Student Task — Steps 5 & 6 (SMART goal, KPIs & 3 channels)',
        'scenario_brief': (
            '{brand} wants 20 new paying customers next month in {city}. It closes '
            '25% of enquiries into customers, and its landing page converts 5% of '
            'visitors into enquiries. Work backwards to find the required enquiries '
            'and visits, write a SMART goal, and allocate a ₹30,000 simulated budget.'
        ),
        'business_context': {
            'note': 'Simulated planning assumptions (fictional).',
            'items': [
                {'label': 'Target customers', 'value': '20 / month'},
                {'label': 'Enquiry → Customer close rate', 'value': '25%'},
                {'label': 'Visit → Enquiry rate', 'value': '5%'},
                {'label': 'Simulated monthly budget', 'value': '₹30,000'},
            ],
        },
        'tasks': [
            'Calculate enquiries needed (20 ÷ 0.25) and visits needed.',
            'Write one SMART goal with a number, city/audience, and deadline.',
            'Choose 2 decision-driving KPIs (skip vanity metrics).',
            'Allocate 100% of the ₹30,000 budget across channels to hit the lead target.',
        ],
        'inputs_schema': [
            {
                'id': 'enquiries_needed',
                'type': 'number',
                'label': 'Enquiries needed for 20 sales (25% close rate)',
                'unit': 'enquiries',
                'min': 0,
                'max': 5000,
            },
            {
                'id': 'visits_needed',
                'type': 'number',
                'label': 'Landing page visits needed (5% page CVR)',
                'unit': 'visits',
                'min': 0,
                'max': 50000,
            },
            {
                'id': 'smart_goal',
                'type': 'textarea',
                'label': 'Write a SMART goal for {brand}',
                'placeholder': 'e.g. Generate 80 qualified enquiries in Coimbatore within 30 days at ≤ ₹375 CPL.',
                'minChars': 35,
                'maxChars': 220,
                'rows': 2,
            },
            {
                'id': 'core_kpis',
                'type': 'multi_choice',
                'label': 'Pick the 2 strongest KPIs (avoid vanity metrics)',
                'maxSelections': 3,
                'options': [
                    {'value': 'cpl', 'label': 'Cost per qualified enquiry (CPL / CPA)'},
                    {'value': 'page_cvr', 'label': 'Landing page conversion rate (%)'},
                    {'value': 'likes', 'label': 'Total post likes'},
                    {'value': 'followers', 'label': 'Raw follower count'},
                ],
            },
            {
                'id': 'channel_split',
                'type': 'allocation',
                'label': 'Allocate 100% of the ₹30,000 monthly budget',
                'hint': 'Balance high-intent capture (Search) with awareness (Reels) and follow-up (Retargeting/Email).',
                'target': 100,
                'channels': [
                    {'key': 'google_ads', 'label': 'Google Search Ads (high intent)'},
                    {'key': 'search_seo', 'label': 'SEO & Local Content'},
                    {'key': 'social_reels', 'label': 'Instagram Reels (awareness)'},
                    {'key': 'meta_retargeting', 'label': 'Meta Retargeting'},
                    {'key': 'email_whatsapp', 'label': 'Email & WhatsApp Nurture'},
                ],
                'defaults': {
                    'google_ads': 40,
                    'search_seo': 20,
                    'social_reels': 15,
                    'meta_retargeting': 15,
                    'email_whatsapp': 10,
                },
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'channel_alloc', 'budget': 30000},
            'criteria': [
                {
                    'key': 'backwards_math',
                    'label': 'Backwards Funnel Maths',
                    'max': 30,
                    'pass_feedback': '80 enquiries and 1,600 visits — exact backwards maths.',
                    'checks': [
                        {'type': 'number_tolerance', 'field': 'enquiries_needed', 'expected': 80, 'tolerance': 1, 'partial_tolerance': 10, 'weight': 1, 'tip': 'Enquiries needed = 20 ÷ 0.25 = 80.'},
                        {'type': 'number_tolerance', 'field': 'visits_needed', 'expected': 1600, 'tolerance': 20, 'partial_tolerance': 150, 'weight': 1, 'tip': 'Visits needed = 80 ÷ 0.05 = 1,600 visits.'},
                    ],
                },
                {
                    'key': 'smart_goal_check',
                    'label': 'SMART Goal Quality',
                    'max': 20,
                    'pass_feedback': 'Measurable, time-bound goal tied to business results.',
                    'checks': [
                        {'type': 'word_count', 'field': 'smart_goal', 'min': 8, 'max': 45, 'weight': 1, 'tip': 'Write a crisp 8–45 word SMART goal.'},
                        {'type': 'contains_number', 'field': 'smart_goal', 'weight': 1, 'tip': 'Include a numeric target and cost/time limit.'},
                        {'type': 'contains_any', 'field': 'smart_goal', 'terms': ['day', 'week', 'month', 'quarter', '30', '60', '90'], 'min_hits': 1, 'weight': 1, 'tip': 'Make it Time-bound (e.g. "in 30 days" or "next month").'},
                    ],
                },
                {
                    'key': 'kpi_choice',
                    'label': 'KPI Selection vs Vanity Metrics',
                    'max': 20,
                    'pass_feedback': 'Great — both KPIs guide real budget decisions.',
                    'checks': [
                        {'type': 'multi_match', 'field': 'core_kpis', 'expected': ['cpl', 'page_cvr'], 'bad': ['likes', 'followers'], 'max_picks': 2, 'weight': 1, 'tip': 'Pick Cost per qualified enquiry and Landing page conversion rate instead of likes/followers.'},
                    ],
                },
                {
                    'key': 'budget_mix',
                    'label': 'Budget Allocation Balance',
                    'max': 30,
                    'pass_feedback': 'Smart 100% split balancing intent, awareness and nurture.',
                    'checks': [
                        {'type': 'allocation_sum', 'field': 'channel_split', 'target': 100, 'tolerance': 1, 'weight': 1, 'tip': 'Make sure your channel split sums to exactly 100%.'},
                        {
                            'type': 'allocation_targets',
                            'field': 'channel_split',
                            'ranges': {
                                'google_ads': [25, 55],
                                'search_seo': [10, 30],
                                'social_reels': [10, 25],
                                'meta_retargeting': [10, 25],
                                'email_whatsapp': [5, 20],
                            },
                            'weight': 2,
                            'tip': 'Avoid putting everything in one channel: favour high-intent Search (25–55%), back it with SEO/Reels/Retargeting/Nurture.',
                        },
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 02: Website & Landing Page Marketing
    # ======================================================================
    {
        'slug': 'm02-landing-page-fixer',
        'module_number': 2,
        'topic_title': 'Landing Page Anatomy',
        'order_index': 0,
        'title': 'Landing Page Fixer',
        'lab_type': 'editor',
        'estimated_minutes': 9,
        'preview_mode': 'landing_page',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '2.1 Website Fundamentals',
            '2.2 Domain & Hosting',
            '2.3 Website Structure',
            '2.4 Landing Page Fundamentals',
            '2.5 Conversion-Focused Design',
        ],
        'student_task_ref': 'Module 02 Student Task — Steps 4 & 5 (Wireframe & headline)',
        'scenario_brief': (
            '{brand} is running ads promising "{offer}" to {audience} in {city}, but '
            'its current page converts only 1.3%. The headline says "Welcome to our '
            'website", navigation has 9 links, and proof is buried at the bottom. Fix '
            'the domain, section order, headline, and trust signal to lift conversions!'
        ),
        'business_context': {
            'note': 'Simulated current page (before your fix).',
            'items': [
                {'label': 'Ad promise', 'value': '{offer}'},
                {'label': 'Current headline', 'value': 'Welcome to our website'},
                {'label': 'Current conversion rate', 'value': '1.3% (26 leads / 2,000 visits)'},
                {'label': 'Current bounce rate', 'value': '72%'},
            ],
        },
        'tasks': [
            'Pick the cleanest, most memorable domain format for {brand}.',
            'Choose the core website structure suited to a local business.',
            'Reorder the landing page sections from top (above the fold) to bottom.',
            'Rewrite the headline for message match with "{offer}" + add a proof line.',
        ],
        'inputs_schema': [
            {
                'id': 'domain_choice',
                'type': 'single_choice',
                'label': 'Choose the strongest domain name option',
                'options': [
                    {'value': 'clean', 'label': 'shortbrand.in — short, easy to spell, matches brand name'},
                    {'value': 'free_sub', 'label': 'my-brand-2026-official.freehost-xyz.net'},
                    {'value': 'stuffed', 'label': 'best-cheap-deals-near-me-online-shop-99.com'},
                ],
            },
            {
                'id': 'site_structure',
                'type': 'single_choice',
                'label': 'What happens to the main menu on a paid-ad landing page?',
                'options': [
                    {'value': 'focused', 'label': 'Remove distracting menu links — one page, one audience, one action'},
                    {'value': 'mega_menu', 'label': 'Keep 12 dropdown links so visitors explore everything first'},
                ],
            },
            {
                'id': 'section_order',
                'type': 'ordering',
                'label': 'Arrange landing page sections top → bottom',
                'items': [
                    {'id': 'cta_form', 'label': 'Primary CTA & short lead form'},
                    {'id': 'benefits', 'label': '3 clear benefits & what is included'},
                    {'id': 'proof', 'label': 'Customer reviews / social proof'},
                    {'id': 'headline', 'label': 'Outcome headline matching the ad'},
                ],
            },
            {
                'id': 'headline',
                'type': 'text',
                'label': 'Fixed hero headline (message match)',
                'placeholder': 'e.g. Claim Your Free Filter Coffee at BrewBox Cafe, Coimbatore',
                'minChars': 20,
                'maxChars': 70,
            },
            {
                'id': 'subheadline',
                'type': 'text',
                'label': 'Supporting sub-headline (who + detail)',
                'placeholder': 'e.g. Show this pass on your first visit this week — limited to first 50 guests.',
                'minChars': 20,
                'maxChars': 140,
            },
            {
                'id': 'cta_text',
                'type': 'text',
                'label': 'Primary CTA button text',
                'placeholder': 'e.g. Claim Free Coffee',
                'minChars': 6,
                'maxChars': 35,
            },
            {
                'id': 'trust_signal',
                'type': 'text',
                'label': 'Trust signal placed near the claim',
                'placeholder': 'e.g. Rated 4.8★ by 310 Coimbatore regulars · No hidden fees',
                'minChars': 15,
                'maxChars': 140,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'landing_page', 'monthly_visits': 2000},
            'criteria': [
                {
                    'key': 'domain_focus',
                    'label': 'Domain & Single-Goal Focus',
                    'max': 25,
                    'pass_feedback': 'Clean domain and distraction-free landing page setup.',
                    'checks': [
                        {'type': 'equals', 'field': 'domain_choice', 'expected': 'clean', 'weight': 1, 'tip': 'Pick a short, memorable brand domain on owned hosting.'},
                        {'type': 'equals', 'field': 'site_structure', 'expected': 'focused', 'weight': 1, 'tip': 'Landing pages remove distracting menus to focus on one conversion action.'},
                    ],
                },
                {
                    'key': 'anatomy_order',
                    'label': 'Section Flow & Anatomy',
                    'max': 25,
                    'pass_feedback': 'Logical top-to-bottom sequence from promise to proof to CTA.',
                    'checks': [
                        {'type': 'ordering_match', 'field': 'section_order', 'expected': ['headline', 'proof', 'benefits', 'cta_form'], 'weight': 1, 'tip': 'Best flow: Headline → Social Proof → Benefits → Primary CTA & Form.'},
                    ],
                },
                {
                    'key': 'headline_copy',
                    'label': 'Headline & Message Match',
                    'max': 30,
                    'pass_feedback': 'Outcome-driven headline that matches the click promise.',
                    'checks': [
                        {'type': 'length_range', 'field': 'headline', 'min': 20, 'max': 70, 'weight': 1, 'tip': 'Keep your headline sharp (20–70 characters).'},
                        {'type': 'contains_any', 'field': 'headline', 'terms': ['free', 'book', 'claim', 'get', 'save', 'start', 'off', 'trial', 'demo', 'first', 'consult', '%'], 'min_hits': 1, 'weight': 1, 'tip': 'Include an action or offer hook (e.g. free, claim, book, save, off, demo).'},
                        {'type': 'excludes_any', 'field': 'headline', 'terms': ['welcome to our website', 'welcome to'], 'weight': 1, 'tip': 'Never waste the headline on "Welcome to our website".'},
                    ],
                },
                {
                    'key': 'trust_cta',
                    'label': 'Trust Signal & Action Button',
                    'max': 20,
                    'pass_feedback': 'Specific proof paired with a crisp CTA button.',
                    'checks': [
                        {'type': 'word_count', 'field': 'cta_text', 'min': 2, 'max': 5, 'weight': 1, 'tip': 'Keep button copy punchy (2–5 words, e.g. "Claim Free Pass").'},
                        {'type': 'contains_number', 'field': 'trust_signal', 'weight': 1, 'tip': 'Use a specific number in your trust signal (e.g. 4.8★, 300+ customers, 5 years).'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm02-headline-cta-copy-lab',
        'module_number': 2,
        'topic_title': 'Calls to Action',
        'order_index': 0,
        'title': 'UX, Headline & CTA Copy Lab',
        'lab_type': 'writer',
        'estimated_minutes': 7,
        'preview_mode': 'landing_page',
        'xp_reward': 50,
        'passing_score': 70,
        'guide_subtopics': [
            '2.6 UX Basics',
            '2.7 Call-to-Action (CTA)',
        ],
        'student_task_ref': 'Module 02 Student Task — Step 5 (Exact headline & CTA button text)',
        'scenario_brief': (
            'Visitors scan {brand}\'s page on their phones in under 4 seconds, and '
            'the current button just says "Click Here". Upgrade the headline, CTA '
            'button copy, microcopy, and UX choices to turn passive readers into clicks.'
        ),
        'business_context': {
            'note': 'Simulated A/B benchmark (fictional).',
            'items': [
                {'label': 'Old button copy', 'value': '"Click Here" (1.6% click rate)'},
                {'label': 'Old UX issue', 'value': 'Full-screen pop-up appears after 1 second'},
                {'label': 'Mobile traffic share', 'value': '82%'},
            ],
        },
        'tasks': [
            'Rewrite the hero headline for {audience} in {city}.',
            'Replace "Click Here" with a 2–5 word action-first CTA button.',
            'Add reassuring microcopy under the button (e.g. "Takes 30 sec · No spam").',
            'Pick 2 UX fixes that make mobile scanning effortless.',
        ],
        'inputs_schema': [
            {
                'id': 'headline',
                'type': 'text',
                'label': 'High-clarity hero headline',
                'placeholder': 'e.g. Get Your Free Trial Class in {city} This Week',
                'minChars': 22,
                'maxChars': 70,
            },
            {
                'id': 'cta_text',
                'type': 'text',
                'label': 'New CTA button text (2–5 words)',
                'placeholder': 'e.g. Book My Free Trial',
                'minChars': 8,
                'maxChars': 32,
            },
            {
                'id': 'trust_signal',
                'type': 'text',
                'label': 'Microcopy under the button (removes hesitation)',
                'placeholder': 'e.g. Takes 30 seconds · No credit card needed',
                'minChars': 14,
                'maxChars': 90,
            },
            {
                'id': 'ux_fixes',
                'type': 'multi_choice',
                'label': 'Select the 2 best UX improvements for mobile readers',
                'maxSelections': 3,
                'options': [
                    {'value': 'readable_scan', 'label': 'Short paragraphs, readable font (16px+) and clear visual hierarchy'},
                    {'value': 'kill_popup', 'label': 'Remove instant full-screen pop-ups that block content'},
                    {'value': 'wall_of_text', 'label': 'Use 200-word centered italic paragraphs'},
                    {'value': 'five_ctas', 'label': 'Put 5 competing brightly coloured buttons side by side'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'landing_page', 'monthly_visits': 2000},
            'criteria': [
                {
                    'key': 'cta_punch',
                    'label': 'Action-Driven CTA Button',
                    'max': 35,
                    'pass_feedback': 'Specific, action-first button beats generic "Click Here".',
                    'checks': [
                        {'type': 'word_count', 'field': 'cta_text', 'min': 2, 'max': 5, 'weight': 1, 'tip': 'Keep CTA button text between 2 and 5 words.'},
                        {'type': 'contains_any', 'field': 'cta_text', 'terms': ['book', 'get', 'claim', 'start', 'download', 'reserve', 'join', 'order', 'try', 'schedule', 'grab', 'request'], 'min_hits': 1, 'weight': 1, 'tip': 'Start with a concrete verb like Book, Claim, Get, Start, Try, or Reserve.'},
                        {'type': 'excludes_any', 'field': 'cta_text', 'terms': ['click here', 'submit', 'send', 'go'], 'weight': 1, 'tip': 'Replace generic labels like "Click Here" or "Submit" with the outcome.'},
                    ],
                },
                {
                    'key': 'headline_microcopy',
                    'label': 'Headline & Friction-Reducing Microcopy',
                    'max': 35,
                    'pass_feedback': 'Clear promise plus reassuring microcopy lowers hesitation.',
                    'checks': [
                        {'type': 'length_range', 'field': 'headline', 'min': 22, 'max': 70, 'weight': 1, 'tip': 'Keep your headline focused (22–70 chars).'},
                        {'type': 'contains_any', 'field': 'trust_signal', 'terms': ['no spam', 'no card', 'no credit', '30 sec', '1 min', 'free', 'cancel', 'instant', 'reply', 'minute', 'guarantee', 'no hidden'], 'min_hits': 1, 'weight': 1, 'tip': 'Reduce anxiety right under the button (e.g. "No spam", "Takes 30 sec", "No card required").'},
                    ],
                },
                {
                    'key': 'ux_basics',
                    'label': 'Mobile UX Decisions',
                    'max': 30,
                    'pass_feedback': 'Clean, pop-up-free mobile hierarchy.',
                    'checks': [
                        {'type': 'multi_match', 'field': 'ux_fixes', 'expected': ['readable_scan', 'kill_popup'], 'bad': ['wall_of_text', 'five_ctas'], 'max_picks': 2, 'weight': 1, 'tip': 'Pick readable hierarchy and removing intrusive instant pop-ups.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm02-lead-form-cro-sim',
        'module_number': 2,
        'topic_title': 'Lead Forms and CRO Basics',
        'order_index': 0,
        'title': 'Lead Form & CRO Experiment Lab',
        'lab_type': 'allocator',
        'estimated_minutes': 8,
        'preview_mode': 'cro_form',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '2.8 Lead Generation Forms',
            '2.9 Conversion Rate Optimization (CRO)',
        ],
        'student_task_ref': 'Module 02 Student Task — Step 4 (3-field lead form)',
        'scenario_brief': (
            '{brand}\'s enquiry form asks 8 fields (including Home Address, DOB, and '
            'Company Revenue) and converts just 2.2% of visitors. Trim it down to only '
            'essential fields, compute CRO maths, and design your first A/B test to '
            'win more leads from the exact same traffic.'
        ),
        'business_context': {
            'note': 'Simulated CRO baseline (fictional).',
            'items': [
                {'label': 'Monthly visitors', 'value': '2,500'},
                {'label': 'Current conversions (8-field form)', 'value': '55'},
                {'label': 'Ad spend', 'value': '₹25,000'},
                {'label': 'Goal', 'value': 'Lift CVR to ≥ 5% without raising ad spend'},
            ],
        },
        'tasks': [
            'Calculate the baseline conversion rate (%) from 55 ÷ 2,500.',
            'Trim the lead form down to 2–3 essential fields (watch live completion rate climb!).',
            'Write a compelling offer hook above the form.',
            'Pick ONE clean A/B test hypothesis (change one variable at a time).',
        ],
        'inputs_schema': [
            {
                'id': 'baseline_cvr',
                'type': 'number',
                'label': 'Baseline conversion rate (%)',
                'hint': '(55 conversions ÷ 2,500 visitors) × 100',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'form_fields',
                'type': 'multi_choice',
                'label': 'Choose the fields to KEEP on your form (aim for 3 max)',
                'options': [
                    {'value': 'name', 'label': 'Full name'},
                    {'value': 'phone', 'label': 'Phone / WhatsApp number'},
                    {'value': 'email', 'label': 'Email address (optional if WhatsApp used)'},
                    {'value': 'dob', 'label': 'Date of birth'},
                    {'value': 'home_address', 'label': 'Full home postal address'},
                    {'value': 'fax', 'label': 'Fax number'},
                    {'value': 'source_essay', 'label': '200-word essay: how did you hear about us?'},
                ],
            },
            {
                'id': 'offer_hook',
                'type': 'text',
                'label': 'Offer hook placed right above the form',
                'placeholder': 'e.g. Get a free consultation slot + starter price guide on WhatsApp',
                'minChars': 15,
                'maxChars': 120,
            },
            {
                'id': 'first_ab_test',
                'type': 'single_choice',
                'label': 'Which A/B test design teaches you the clearest lesson?',
                'options': [
                    {'value': 'one_var', 'label': 'Test 2 headlines on the same traffic split while keeping button, offer and form identical'},
                    {'value': 'change_all', 'label': 'Change headline, colours, price, offer and form all at once'},
                    {'value': 'no_split', 'label': 'Ask 2 friends which design looks prettier and launch it'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'cro_form', 'monthly_visits': 2500, 'ad_spend': 25000},
            'criteria': [
                {
                    'key': 'cro_math',
                    'label': 'Conversion Rate Calculation',
                    'max': 25,
                    'pass_feedback': 'Exact baseline CVR: 2.2%.',
                    'checks': [
                        {'type': 'number_tolerance', 'field': 'baseline_cvr', 'expected': 2.2, 'tolerance': 0.1, 'partial_tolerance': 0.5, 'weight': 1, 'tip': 'Conversion rate = 55 ÷ 2,500 × 100 = 2.2%.'},
                    ],
                },
                {
                    'key': 'form_length',
                    'label': 'Lean 3-Field Form',
                    'max': 35,
                    'pass_feedback': 'Lean, high-converting form with zero unnecessary friction.',
                    'checks': [
                        {'type': 'multi_match', 'field': 'form_fields', 'expected': ['name', 'phone', 'email'], 'bad': ['dob', 'home_address', 'fax', 'source_essay'], 'max_picks': 3, 'weight': 1, 'tip': 'Keep only Name, Phone/WhatsApp, and optionally Email. Drop DOB, address, fax and essays.'},
                    ],
                },
                {
                    'key': 'offer_hook_check',
                    'label': 'Offer Hook Clarity',
                    'max': 20,
                    'pass_feedback': 'Clear value exchange motivates visitors to submit.',
                    'checks': [
                        {'type': 'length_range', 'field': 'offer_hook', 'min': 15, 'max': 120, 'weight': 1, 'tip': 'Write a crisp offer hook (15–120 chars).'},
                        {'type': 'contains_any', 'field': 'offer_hook', 'terms': ['free', 'guide', 'quote', 'discount', 'off', 'call', 'demo', 'trial', 'slot', 'bonus', 'checklist', 'whatsapp'], 'min_hits': 1, 'weight': 1, 'tip': 'Tell visitors what they get immediately (free slot, quote, checklist, discount, trial).'},
                    ],
                },
                {
                    'key': 'ab_discipline',
                    'label': 'Valid A/B Test Design',
                    'max': 20,
                    'pass_feedback': 'Correct — isolate one variable per A/B test.',
                    'checks': [
                        {'type': 'equals', 'field': 'first_ab_test', 'expected': 'one_var', 'weight': 1, 'tip': 'Test one variable at a time on split traffic so you actually know what caused the lift.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm02-mobile-trust-speed-audit',
        'module_number': 2,
        'topic_title': 'Trust, Mobile and Page Performance',
        'order_index': 0,
        'title': 'Mobile, Trust & PageSpeed Audit',
        'lab_type': 'checker',
        'estimated_minutes': 8,
        'preview_mode': 'speed_audit',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '2.10 Mobile Optimization',
            '2.11 Website Performance',
        ],
        'student_task_ref': 'Module 02 Student Task — Steps 2 & 3 (Score mobile, trust & PageSpeed)',
        'scenario_brief': (
            '{brand}\'s mobile landing page currently scores 38/100 on simulated '
            'PageSpeed Insights and takes 6.2 seconds to load (LCP). Toggle the right '
            'speed, mobile UX, and trust fixes below — watch your simulated mobile '
            'score, LCP, trust score, and bounce rate react in real time.'
        ),
        'business_context': {
            'note': 'Simulated PageSpeed & Mobile Audit (fictional baseline).',
            'items': [
                {'label': 'Baseline Mobile PageSpeed', 'value': '38 / 100 (Poor)'},
                {'label': 'Baseline Load Time (LCP)', 'value': '6.2 seconds'},
                {'label': 'Trust Score', 'value': '30 / 100 (HTTP, no reviews)'},
                {'label': 'Mobile Bounce Rate', 'value': '62%'},
            ],
        },
        'tasks': [
            'Toggle all genuine speed, mobile, and trust fixes (avoid harmful changes).',
            'Push simulated Mobile PageSpeed above 75/100 and Trust above 70/100.',
            'Write the #1 priority fix note explaining its revenue impact.',
        ],
        'inputs_schema': [
            {
                'id': 'priority_fixes',
                'type': 'checklist',
                'label': 'Apply fixes to {brand}\'s mobile landing page',
                'hint': 'Select every improvement that lifts speed, mobile usability, or trust. Watch out for traps!',
                'items': [
                    {'id': 'compress_images', 'label': 'Compress hero images to WebP (<150 KB each)'},
                    {'id': 'remove_scripts', 'label': 'Remove unused third-party scripts & bloated plugins'},
                    {'id': 'lazy_load', 'label': 'Lazy-load below-the-fold images'},
                    {'id': 'browser_cache', 'label': 'Enable caching & reliable hosting CDN'},
                    {'id': 'ssl_https', 'label': 'Turn on HTTPS (SSL padlock) across all pages'},
                    {'id': 'add_reviews', 'label': 'Add verified customer reviews, address & contact details'},
                    {'id': 'thumb_cta', 'label': 'Make CTA buttons 44px+ tall and thumb-reachable'},
                    {'id': 'whatsapp_btn', 'label': 'Add click-to-call / click-to-WhatsApp button'},
                    {'id': 'auto_popup', 'label': 'Add an auto-playing pop-up discount wheel on load'},
                    {'id': 'heavy_video', 'label': 'Embed a 25 MB autoplay background video on mobile'},
                    {'id': 'tiny_text', 'label': 'Shrink body font to 10px to fit more text above the fold'},
                ],
            },
            {
                'id': 'audit_note',
                'type': 'textarea',
                'label': 'Which fix would you ship FIRST and why?',
                'placeholder': 'e.g. Compress the 4 MB hero image first because load time drops nearly 2s for 82% mobile users...',
                'minChars': 35,
                'maxChars': 260,
                'rows': 3,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'speed_audit'},
            'criteria': [
                {
                    'key': 'speed_mobile_trust',
                    'label': 'Speed, Mobile & Trust Fix Selection',
                    'max': 75,
                    'pass_feedback': 'Every real performance, mobile and trust fix applied with zero traps!',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'priority_fixes',
                            'good': ['compress_images', 'remove_scripts', 'lazy_load', 'browser_cache', 'ssl_https', 'add_reviews', 'thumb_cta', 'whatsapp_btn'],
                            'bad': ['auto_popup', 'heavy_video', 'tiny_text'],
                            'weight': 1,
                            'tip': 'Enable image compression, script cleanup, lazy loading, caching, HTTPS, reviews, thumb-sized buttons and click-to-WhatsApp. Skip autoplay videos, pop-ups and tiny text.',
                        },
                    ],
                },
                {
                    'key': 'prioritization_note',
                    'label': 'Audit Prioritisation Note',
                    'max': 25,
                    'pass_feedback': 'Clear, business-focused rationale for your #1 fix.',
                    'checks': [
                        {'type': 'word_count', 'field': 'audit_note', 'min': 8, 'max': 60, 'weight': 1, 'tip': 'Explain your #1 priority fix in 8–60 words.'},
                        {'type': 'contains_any', 'field': 'audit_note', 'terms': ['image', 'compress', 'speed', 'lcp', 'https', 'ssl', 'mobile', 'bounce', 'trust', 'review', 'second', 'load'], 'min_hits': 2, 'weight': 1, 'tip': 'Connect your top fix (e.g. compressing images or HTTPS) to load time, mobile UX, or bounce rate.'},
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 03: Search Engine Optimization (SEO)
    # ======================================================================
    {
        'slug': 'm03-crawl-index-serp-diagnostic',
        'module_number': 3,
        'topic_title': 'How Search Engines Work',
        'order_index': 0,
        'title': 'Crawl–Index–Rank & SERP Diagnostic',
        'lab_type': 'analyst',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '3.1 Search Engine Fundamentals',
            '3.2 Crawling, Indexing & Ranking',
            '3.3 SERPs',
            '3.12 Google Search Console',
        ],
        'student_task_ref': 'Module 03 Student Task — Step 6 (SERP feature check)',
        'scenario_brief': (
            '{brand} launched a new website in {city} 4 weeks ago, yet searching '
            '"{brand}" returns zero results on Google! Inspect the simulated Google '
            'Search Console alert, fix the root cause, order the search pipeline, and '
            'identify the SERP features worth targeting.'
        ),
        'business_context': {
            'note': 'Simulated Google Search Console report (fictional).',
            'items': [
                {'label': 'Pages submitted', 'value': '12'},
                {'label': 'Pages indexed', 'value': '0'},
                {'label': 'GSC Warning', 'value': '"Excluded by noindex tag" + robots.txt Disallow: /'},
                {'label': 'Organic impressions (28d)', 'value': '0'},
            ],
        },
        'tasks': [
            'Order the 3 stages Google performs before showing a page.',
            'Diagnose the GSC warning blocking {brand} from appearing.',
            'Select the best 2 SERP features to win for local searches in {city}.',
            'Explain which GSC report confirms the fix worked.',
        ],
        'inputs_schema': [
            {
                'id': 'seo_pipeline',
                'type': 'ordering',
                'label': 'Order how Google processes web pages',
                'items': [
                    {'id': 'ranking', 'label': 'Ranking (order by relevance & quality)'},
                    {'id': 'crawling', 'label': 'Crawling (bots discover links & pages)'},
                    {'id': 'indexing', 'label': 'Indexing (store & understand content)'},
                ],
            },
            {
                'id': 'gsc_fix',
                'type': 'single_choice',
                'label': 'Why does {brand} have 0 indexed pages?',
                'options': [
                    {'value': 'unblock_submit', 'label': 'Developer left noindex + Disallow: / active — remove both and resubmit XML sitemap in GSC'},
                    {'value': 'buy_ads', 'label': 'Google never indexes websites that do not buy Google Ads'},
                    {'value': 'change_colour', 'label': 'The logo colour is not SEO-friendly'},
                    {'value': 'keyword_stuff', 'label': 'Repeat the brand name 50 times in white text at the footer'},
                ],
            },
            {
                'id': 'serp_features',
                'type': 'multi_choice',
                'label': 'Pick the 2 highest-value SERP features for a local {business_type} in {city}',
                'maxSelections': 3,
                'options': [
                    {'value': 'map_pack', 'label': 'Local Map Pack (Google Business Profile + reviews)'},
                    {'value': 'paa', 'label': 'People Also Ask (Q&A snippets)'},
                    {'value': 'login_box', 'label': 'Enterprise stock ticker widget'},
                ],
            },
            {
                'id': 'verify_step',
                'type': 'single_choice',
                'label': 'Which Google Search Console tool checks whether a fixed URL is ready for Google?',
                'options': [
                    {'value': 'url_inspect', 'label': 'URL Inspection tool → Request Indexing + Pages Coverage report'},
                    {'value': 'ga_realtime', 'label': 'Instagram Insights'},
                    {'value': 'ads_billing', 'label': 'Google Ads Billing Invoice tab'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'pipeline_order',
                    'label': 'Crawl → Index → Rank Pipeline',
                    'max': 25,
                    'pass_feedback': 'Exact search engine sequence!',
                    'checks': [
                        {'type': 'ordering_match', 'field': 'seo_pipeline', 'expected': ['crawling', 'indexing', 'ranking'], 'weight': 1, 'tip': 'Always: Crawling → Indexing → Ranking. A page cannot rank if it is not indexed.'},
                    ],
                },
                {
                    'key': 'gsc_diagnosis',
                    'label': 'GSC Root-Cause Fix',
                    'max': 30,
                    'pass_feedback': 'You caught the noindex/robots block immediately.',
                    'checks': [
                        {'type': 'equals', 'field': 'gsc_fix', 'expected': 'unblock_submit', 'weight': 1, 'tip': 'Remove noindex and Disallow: /, then submit the sitemap in Search Console.'},
                    ],
                },
                {
                    'key': 'serp_feature_fit',
                    'label': 'Local SERP Opportunities',
                    'max': 25,
                    'pass_feedback': 'Smart focus on Map Pack and People Also Ask.',
                    'checks': [
                        {'type': 'multi_match', 'field': 'serp_features', 'expected': ['map_pack', 'paa'], 'bad': ['login_box'], 'max_picks': 2, 'weight': 1, 'tip': 'Target Local Map Pack and People Also Ask boxes for local search visibility.'},
                    ],
                },
                {
                    'key': 'gsc_verification',
                    'label': 'Verifying Fixes in Search Console',
                    'max': 20,
                    'pass_feedback': 'URL Inspection + Pages report confirms indexing.',
                    'checks': [
                        {'type': 'equals', 'field': 'verify_step', 'expected': 'url_inspect', 'weight': 1, 'tip': 'Use GSC\'s URL Inspection tool and Pages report to confirm indexing.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm03-keyword-intent-sorter',
        'module_number': 3,
        'topic_title': 'Keywords and Search Intent',
        'order_index': 0,
        'title': 'Keyword Intent & Tail Sorter',
        'lab_type': 'builder',
        'estimated_minutes': 9,
        'preview_mode': 'metrics',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '3.4 Search Intent',
            '3.5 Keyword Research',
            '3.6 Short-Tail & Long-Tail Keywords',
            '3.7 Search Volume & Keyword Difficulty',
            '3.8 Competitor Keyword Research',
        ],
        'student_task_ref': 'Module 03 Student Task — Steps 1–3 (Intent, tail & target keywords)',
        'scenario_brief': (
            'Sort 6 keyword ideas for a local service page by Search Intent '
            '(Informational, Navigational, Commercial, Transactional), distinguish '
            'short-tail vs long-tail terms, and pick the smartest beginner keyword '
            'using simulated volume and Keyword Difficulty (KD) data.'
        ),
        'business_context': {
            'note': 'Simulated keyword planner snapshot (fictional numbers).',
            'items': [
                {'label': '"shoes" (short-tail)', 'value': 'Vol: 200,000 · KD: 94/100'},
                {'label': '"best coffee shop coimbatore"', 'value': 'Vol: 1,900 · KD: 38/100'},
                {'label': '"specialty filter coffee cafe rs puram"', 'value': 'Vol: 320 · KD: 14/100'},
                {'label': '"how to brew filter coffee at home"', 'value': 'Vol: 4,400 · KD: 29/100'},
            ],
        },
        'tasks': [
            'Classify 6 search queries by their true search intent.',
            'Choose the best long-tail beginner keyword (good intent + low KD).',
            'Explain why matching content format to intent matters.',
            'Pick the strongest competitor keyword research tactic.',
        ],
        'inputs_schema': [
            {
                'id': 'intent_map',
                'type': 'mapping',
                'label': 'Label each keyword by search intent',
                'rows': [
                    {'key': 'how_to', 'label': '"how to brew South Indian filter coffee"'},
                    {'key': 'login', 'label': '"Swiggy partner login"'},
                    {'key': 'compare', 'label': '"best laptop under 50000 in 2026"'},
                    {'key': 'buy_now', 'label': '"book dental checkup online {city}"'},
                    {'key': 'what_is', 'label': '"what is digital marketing funnel"'},
                    {'key': 'order_near', 'label': '"order birthday cake same day {city}"'},
                ],
                'options': [
                    {'value': 'informational', 'label': 'Informational'},
                    {'value': 'navigational', 'label': 'Navigational'},
                    {'value': 'commercial', 'label': 'Commercial'},
                    {'value': 'transactional', 'label': 'Transactional'},
                ],
            },
            {
                'id': 'best_starter_kw',
                'type': 'single_choice',
                'label': 'Which keyword is smartest for a NEW local site to target first?',
                'options': [
                    {'value': 'long_tail', 'label': '"specialty filter coffee cafe rs puram" (Vol 320 · KD 14 — specific, low difficulty)'},
                    {'value': 'short_tail', 'label': '"shoes" (Vol 200,000 · KD 94 — huge volume, brutal competition)'},
                    {'value': 'brand_only', 'label': '"random xyz word" (Vol 0 · KD 0)'},
                ],
            },
            {
                'id': 'competitor_gap',
                'type': 'single_choice',
                'label': 'What is the smartest use of competitor keyword research?',
                'options': [
                    {'value': 'find_gaps', 'label': 'Find relevant keywords competitors rank for AND spot low-KD gaps they missed'},
                    {'value': 'copy_paste', 'label': 'Copy-paste a competitor\'s entire blog article word for word'},
                    {'value': 'only_brand', 'label': 'Stuff a rival\'s trademark name into hidden footer text'},
                ],
            },
            {
                'id': 'intent_note',
                'type': 'textarea',
                'label': 'In one sentence: what happens if you send an Informational searcher straight to a hard-sell checkout page?',
                'placeholder': 'e.g. They leave immediately because they wanted to learn first, hurting engagement and rankings...',
                'minChars': 30,
                'maxChars': 220,
                'rows': 2,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'intent_sorting',
                    'label': 'Search Intent Classification (6 queries)',
                    'max': 45,
                    'pass_feedback': 'Clean intent sorting across all 4 intent types.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'intent_map',
                            'expected': {
                                'how_to': 'informational',
                                'login': 'navigational',
                                'compare': 'commercial',
                                'buy_now': 'transactional',
                                'what_is': 'informational',
                                'order_near': 'transactional',
                            },
                            'weight': 1,
                            'tip': 'Informational = learn/how/what; Navigational = specific site login; Commercial = best/compare; Transactional = buy/book/order.',
                        },
                    ],
                },
                {
                    'key': 'long_tail_kd',
                    'label': 'Short vs Long-Tail & KD Selection',
                    'max': 30,
                    'pass_feedback': 'Great instinct: target specific long-tail terms with low KD first.',
                    'checks': [
                        {'type': 'equals', 'field': 'best_starter_kw', 'expected': 'long_tail', 'weight': 1, 'tip': 'Start with specific long-tail keywords that have clear intent and low KD.'},
                        {'type': 'equals', 'field': 'competitor_gap', 'expected': 'find_gaps', 'weight': 1, 'tip': 'Study competitor pages to uncover realistic keyword gaps — never copy-paste content.'},
                    ],
                },
                {
                    'key': 'intent_match_reasoning',
                    'label': 'Intent-to-Page Reasoning',
                    'max': 25,
                    'pass_feedback': 'Clear explanation of intent mismatch and bounce impact.',
                    'checks': [
                        {'type': 'word_count', 'field': 'intent_note', 'min': 8, 'max': 50, 'weight': 1, 'tip': 'Write a crisp 8–50 word explanation.'},
                        {'type': 'contains_any', 'field': 'intent_note', 'terms': ['bounce', 'leave', 'exit', 'guide', 'learn', 'mismatch', 'rank', 'trust', 'blog', 'compare'], 'min_hits': 2, 'weight': 1, 'tip': 'Mention how mismatch makes users leave/bounce because they wanted a guide or info before buying.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm03-onpage-seo-ranking-sim',
        'module_number': 3,
        'topic_title': 'On-Page SEO Basics',
        'order_index': 0,
        'title': 'On-Page SEO, AEO & Ranking Simulator',
        'lab_type': 'editor',
        'estimated_minutes': 10,
        'preview_mode': 'seo_serp',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '3.9 On-Page SEO',
            '3.14 AEO (Answer Engine Optimization)',
            '3.15 GEO (Generative Engine Optimization)',
        ],
        'student_task_ref': 'Module 03 Student Task — Steps 4 & 5 (Title, meta, URL, H1 & AEO FAQ)',
        'scenario_brief': (
            '{brand}\'s main service page sits at simulated position #24 because its '
            'title tag is "Home Page", its URL is "/page?id=4", and it has no meta '
            'description or FAQ. Edit the on-page SEO elements and write one AEO-ready '
            'FAQ answer — watch the live Google SERP snippet, position, CTR, and '
            'monthly clicks update instantly!'
        ),
        'business_context': {
            'note': 'Simulated organic search baseline (fictional).',
            'items': [
                {'label': 'Current ranking', 'value': '#24 (page 3)'},
                {'label': 'Monthly impressions', 'value': '4,200'},
                {'label': 'Current title tag', 'value': '"Home Page" (9 chars)'},
                {'label': 'Current URL', 'value': '/page?id=4'},
            ],
        },
        'tasks': [
            'Enter a target primary keyword (2–5 words, include service + {city}).',
            'Write an SEO title tag (35–60 chars) containing your primary keyword.',
            'Write a compelling meta description (110–155 chars) with a reason to click.',
            'Create a clean lowercase hyphenated URL slug (no spaces or ?id=).',
            'Write a clear H1 heading + one 35–55 word AEO FAQ answer for featured snippets.',
        ],
        'inputs_schema': [
            {
                'id': 'primary_keyword',
                'type': 'text',
                'label': 'Target primary keyword',
                'placeholder': 'e.g. specialty coffee coimbatore',
                'minChars': 10,
                'maxChars': 55,
            },
            {
                'id': 'title_tag',
                'type': 'text',
                'label': 'SEO Title Tag (target 35–60 characters)',
                'placeholder': 'e.g. Specialty Coffee Coimbatore | Fresh Brews – BrewBox Cafe',
                'minChars': 35,
                'maxChars': 60,
            },
            {
                'id': 'meta_description',
                'type': 'textarea',
                'label': 'Meta Description (target 110–155 characters)',
                'placeholder': 'e.g. Visit BrewBox Cafe for specialty coffee in Coimbatore. Enjoy fresh daily roasts, cozy seating & free filter coffee on your first brunch. Book today!',
                'minChars': 110,
                'maxChars': 155,
                'rows': 3,
            },
            {
                'id': 'url_slug',
                'type': 'text',
                'label': 'Clean URL slug (lowercase + hyphens only)',
                'placeholder': 'e.g. specialty-coffee-coimbatore',
                'minChars': 6,
                'maxChars': 45,
            },
            {
                'id': 'h1',
                'type': 'text',
                'label': 'Main H1 Heading on the page',
                'placeholder': 'e.g. Fresh Specialty Coffee in the Heart of Coimbatore',
                'minChars': 18,
                'maxChars': 80,
            },
            {
                'id': 'faq_answer',
                'type': 'textarea',
                'label': 'AEO / GEO FAQ Answer (target 35–55 words)',
                'hint': 'Answer one common customer question directly with a concrete fact or step for featured snippets & AI answers.',
                'placeholder': 'BrewBox Cafe serves fresh single-estate specialty coffee in Coimbatore daily from 8 AM to 10 PM...',
                'minChars': 150,
                'maxChars': 420,
                'rows': 3,
            },
            {
                'id': 'geo_choice',
                'type': 'single_choice',
                'label': 'Which tactic best improves GEO (citations inside AI Overviews / ChatGPT / Gemini)?',
                'options': [
                    {'value': 'original_authority', 'label': 'Publish original data, clear structure, author expertise & earn trusted mentions'},
                    {'value': 'hide_keywords', 'label': 'Repeat keywords 100 times in invisible white text'},
                    {'value': 'delete_dates', 'label': 'Remove headings, dates, and author details completely'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'seo_serp', 'monthly_impressions': 4200},
            'criteria': [
                {
                    'key': 'title_optimization',
                    'label': 'Title Tag & Length (≤60 chars)',
                    'max': 25,
                    'pass_feedback': 'Crisp title tag fits inside Google\'s pixel limit.',
                    'checks': [
                        {'type': 'length_range', 'field': 'title_tag', 'min': 35, 'max': 60, 'weight': 2, 'tip': 'Keep your SEO title tag between 35 and 60 characters so it does not truncate.'},
                        {'type': 'contains_city', 'field': 'title_tag', 'weight': 1, 'tip': 'Include your city ({city}) or local modifier in the title tag.'},
                    ],
                },
                {
                    'key': 'meta_optimization',
                    'label': 'Meta Description & CTR Hook (≤155 chars)',
                    'max': 20,
                    'pass_feedback': 'Strong meta description length and click appeal.',
                    'checks': [
                        {'type': 'length_range', 'field': 'meta_description', 'min': 110, 'max': 155, 'weight': 2, 'tip': 'Keep your meta description between 110 and 155 characters.'},
                        {'type': 'contains_any', 'field': 'meta_description', 'terms': ['book', 'visit', 'explore', 'free', 'call', 'discover', 'order', 'get', 'start', 'today', 'now', 'try'], 'min_hits': 1, 'weight': 1, 'tip': 'Include an action verb or benefit hook inside the meta description.'},
                    ],
                },
                {
                    'key': 'url_and_h1',
                    'label': 'Clean URL Slug & H1 Heading',
                    'max': 20,
                    'pass_feedback': 'Readable URL slug and clear H1 heading.',
                    'checks': [
                        {'type': 'url_slug_check', 'field': 'url_slug', 'max': 45, 'weight': 1, 'tip': 'Use lowercase letters, numbers and single hyphens only (no spaces, underscores, or ?id=).'},
                        {'type': 'length_range', 'field': 'h1', 'min': 18, 'max': 80, 'weight': 1, 'tip': 'Write a clear H1 heading (18–80 characters) describing the page topic.'},
                    ],
                },
                {
                    'key': 'aeo_geo',
                    'label': 'AEO Direct Answer & GEO Readiness',
                    'max': 35,
                    'pass_feedback': 'Concise snippet-ready FAQ answer and sound GEO strategy.',
                    'checks': [
                        {'type': 'word_count', 'field': 'faq_answer', 'min': 30, 'max': 65, 'weight': 2, 'tip': 'Target 35–55 words for your AEO FAQ answer so snippets can quote it directly.'},
                        {'type': 'contains_brand', 'field': 'faq_answer', 'weight': 1, 'tip': 'Mention {brand} naturally in your direct FAQ answer for brand citation.'},
                        {'type': 'equals', 'field': 'geo_choice', 'expected': 'original_authority', 'weight': 1, 'tip': 'GEO rewards original data, structured clarity, author credibility and trusted mentions.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm03-technical-offpage-audit',
        'module_number': 3,
        'topic_title': 'Technical SEO and Site Audits',
        'order_index': 0,
        'title': 'Technical SEO, Off-Page & AI Search Audit',
        'lab_type': 'checker',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '3.10 Technical SEO',
            '3.11 Off-Page SEO',
            '3.13 AI-Powered Search',
        ],
        'student_task_ref': 'Module 03 — Technical, Off-Page & AI Overview Readiness',
        'scenario_brief': (
            'Run a quick technical and off-page SEO audit for {brand}. Spot the real '
            'crawlability, security, structured data, and link-building actions that '
            'help both classic Google rankings and AI-powered search overviews — while '
            'rejecting risky spam shortcuts!'
        ),
        'business_context': {
            'note': 'Simulated site audit findings (fictional).',
            'items': [
                {'label': 'Broken internal links (404s)', 'value': '14 found'},
                {'label': 'XML sitemap & robots.txt', 'value': 'Missing sitemap'},
                {'label': 'Structured data (Schema)', 'value': 'Not implemented'},
                {'label': 'Off-page backlink offer', 'value': '500 cheap spam links for ₹499'},
            ],
        },
        'tasks': [
            'Approve only legitimate Technical SEO fixes (avoid spam traps).',
            'Choose the highest-quality Off-Page authority action.',
            'Pick how {brand} adapts to AI-Powered Search (AI Overviews).',
            'Summarize the #1 risky shortcut to reject and why.',
        ],
        'inputs_schema': [
            {
                'id': 'tech_fixes',
                'type': 'checklist',
                'label': 'Approve legitimate Technical SEO fixes',
                'items': [
                    {'id': 'xml_sitemap', 'label': 'Generate & submit XML sitemap in Search Console'},
                    {'id': 'fix_404', 'label': 'Fix or 301-redirect the 14 broken 404 internal links'},
                    {'id': 'https_ssl', 'label': 'Enforce HTTPS with valid SSL certificate'},
                    {'id': 'schema', 'label': 'Add LocalBusiness / FAQ JSON-LD structured data'},
                    {'id': 'canonical', 'label': 'Resolve duplicate pages with canonical tags'},
                    {'id': 'buy_spam_links', 'label': 'Buy 500 cheap spam directory backlinks for ₹499'},
                    {'id': 'block_bots', 'label': 'Add Disallow: / in robots.txt on all service pages'},
                ],
            },
            {
                'id': 'offpage_choice',
                'type': 'single_choice',
                'label': 'Which Off-Page SEO activity builds real authority for {brand}?',
                'options': [
                    {'value': 'quality_links', 'label': 'Earn reviews, local press mentions, and backlinks from trusted industry/city sites'},
                    {'value': 'link_farm', 'label': 'Trade links on 50 unrelated coupon spam blogs'},
                    {'value': 'fake_reviews', 'label': 'Buy 100 fake 5-star reviews from bots'},
                ],
            },
            {
                'id': 'ai_search_strategy',
                'type': 'single_choice',
                'label': 'With AI Overviews appearing above blue links, what should {brand} do?',
                'options': [
                    {'value': 'clear_answers', 'label': 'Publish accurate, well-structured, experience-backed answers with fresh facts & brand proof'},
                    {'value': 'quit_seo', 'label': 'Delete the website because nobody searches anymore'},
                    {'value': 'unverified_ai', 'label': 'Auto-publish 200 unedited AI articles with invented statistics'},
                ],
            },
            {
                'id': 'risk_note',
                'type': 'textarea',
                'label': 'Why must {brand} reject the 500 cheap spam links offer?',
                'placeholder': 'e.g. Low-quality spam links hurt trust and can trigger a Google penalty, dropping rankings...',
                'minChars': 25,
                'maxChars': 220,
                'rows': 2,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'technical_checklist',
                    'label': 'Technical SEO Audit Checklist',
                    'max': 45,
                    'pass_feedback': 'Every real technical fix approved and both traps skipped!',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'tech_fixes',
                            'good': ['xml_sitemap', 'fix_404', 'https_ssl', 'schema', 'canonical'],
                            'bad': ['buy_spam_links', 'block_bots'],
                            'weight': 1,
                            'tip': 'Select XML sitemap, fix 404s, HTTPS, schema and canonical tags — avoid spam links and blocking bots.',
                        },
                    ],
                },
                {
                    'key': 'offpage_ai',
                    'label': 'Off-Page Authority & AI Search',
                    'max': 35,
                    'pass_feedback': 'Sound authority-building and AI Overview strategy.',
                    'checks': [
                        {'type': 'equals', 'field': 'offpage_choice', 'expected': 'quality_links', 'weight': 1, 'tip': 'One mention/link from a respected site beats hundreds of spam links or fake reviews.'},
                        {'type': 'equals', 'field': 'ai_search_strategy', 'expected': 'clear_answers', 'weight': 1, 'tip': 'AI Overviews reward structured, accurate, original expertise — never invented facts.'},
                    ],
                },
                {
                    'key': 'risk_reasoning',
                    'label': 'Spam Risk Reasoning',
                    'max': 20,
                    'pass_feedback': 'Good catch on Google penalty and brand trust risks.',
                    'checks': [
                        {'type': 'word_count', 'field': 'risk_note', 'min': 6, 'max': 50, 'weight': 1, 'tip': 'Briefly explain the risk in 6–50 words.'},
                        {'type': 'contains_any', 'field': 'risk_note', 'terms': ['penalty', 'spam', 'trust', 'drop', 'rank', 'manual', 'ban', 'harm', 'hurt', 'quality'], 'min_hits': 1, 'weight': 1, 'tip': 'Mention trust damage, spam signals, or Google ranking penalties.'},
                    ],
                },
            ],
        },
    },
]
