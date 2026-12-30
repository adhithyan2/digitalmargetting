"""Original draft Topic Simulator Labs for Modules 04–06.

Draft status: pending trainer verification.
All scenarios, metrics, search terms, creator profiles and benchmarks are
fictional / simulated practice data. Every lab personalizes to the student's
practice brand via safe placeholders ({brand}, {business_type}, {city},
{audience}, {offer}, {price_range}).

Mapped to the Student Learning Guide:
- Module 04 (Content Marketing): subtopics 4.1–4.12 + Student Task
  (Create a 1-Month Content Plan and One Lead Magnet)
- Module 05 (Social Media Marketing): subtopics 5.1–5.14 + Student Task
  (Social Media Launch Plan for Your Practice Brand)
- Module 06 (Google Ads & Paid Search): subtopics 6.1–6.13 + Student Task
  (Plan a Google Search Campaign)
"""

LABS_04_06 = [
    # ======================================================================
    # MODULE 04: Content Marketing
    # ======================================================================
    {
        'slug': 'm04-content-funnel-planner',
        'module_number': 4,
        'topic_title': 'Content Strategy',
        'order_index': 0,
        'title': 'Content Strategy & Funnel Planner',
        'lab_type': 'planner',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '4.1 Content Strategy',
            '4.2 Content Funnel',
            '4.7 E-books & Lead Magnets',
        ],
        'student_task_ref': 'Module 04 Student Task — Map Buyer Questions to TOFU / MOFU / BOFU',
        'scenario_brief': (
            '{brand} ({business_type} in {city}) has been posting random discount graphics '
            'with almost zero enquiries from {audience}. Build a real content strategy by '
            'mapping real buyer questions to TOFU, MOFU, and BOFU, defining a valuable lead '
            'magnet, and aligning every asset to one measurable business goal.'
        ),
        'business_context': {
            'note': 'Simulated audience discovery notes (fictional practice data).',
            'items': [
                {'label': 'Current posting habit', 'value': '4 random promo graphics / week'},
                {'label': 'Monthly blog/site visitors', 'value': '1,100'},
                {'label': 'Monthly leads from content', 'value': '6 (0.55% conversion)'},
                {'label': 'Primary audience', 'value': '{audience}'},
                {'label': 'Core offer', 'value': '{offer}'},
            ],
        },
        'tasks': [
            'Map each buyer question to the correct funnel stage (TOFU, MOFU, or BOFU).',
            'Draft a practical 1-page lead magnet title tailored to {brand} and {audience}.',
            'Write one focused content strategy goal mentioning {brand} and a numeric KPI target.',
            'Choose the best next-step CTA rule for connecting TOFU content into leads.',
        ],
        'inputs_schema': [
            {
                'id': 'funnel_map',
                'type': 'mapping',
                'label': 'Map each {brand} content idea to its funnel stage',
                'hint': 'TOFU = awareness/education · MOFU = comparison/trust · BOFU = purchase decision.',
                'rows': [
                    {'key': 'tips_reel', 'label': 'Short reel: "5 beginner tips before visiting a {business_type}"'},
                    {'key': 'comparison_guide', 'label': 'Guide: "How to choose the right {business_type} in {city}: Checklist"'},
                    {'key': 'case_study', 'label': 'Story: "How a local customer solved their problem with {brand}"'},
                    {'key': 'pricing_faq', 'label': 'Page: "Plans, pricing ({price_range}), trial offer & booking FAQ"'},
                    {'key': 'checklist_pdf', 'label': 'Free 1-page PDF template downloaded in exchange for WhatsApp/email'},
                ],
                'options': [
                    {'value': 'tofu', 'label': 'TOFU — Top of Funnel (Awareness)'},
                    {'value': 'mofu', 'label': 'MOFU — Middle of Funnel (Consideration)'},
                    {'value': 'bofu', 'label': 'BOFU — Bottom of Funnel (Decision)'},
                ],
            },
            {
                'id': 'lead_magnet_title',
                'type': 'text',
                'label': 'Name a free 1-page lead magnet for {audience}',
                'hint': 'Use a clear value format like checklist, guide, template, calculator, or starter kit.',
                'placeholder': 'e.g. The {city} Beginner Checklist: 15 Things to Know Before You Book',
                'minChars': 18,
                'maxChars': 95,
            },
            {
                'id': 'strategy_goal',
                'type': 'textarea',
                'label': 'Write a 1–2 sentence content strategy goal for {brand}',
                'hint': 'Include {brand}, a target audience or city, a channel/cadence, and a numeric lead or traffic goal.',
                'placeholder': 'e.g. Publish 2 helpful blogs and 3 reels weekly for {audience} in {city} to drive 40 lead magnet downloads per month for {brand}.',
                'rows': 3,
                'minChars': 45,
                'maxChars': 280,
            },
            {
                'id': 'strategy_rule',
                'type': 'single_choice',
                'label': 'What turns anonymous blog/reel viewers into leads you can follow up with?',
                'options': [
                    {'value': 'lead_magnet_cta', 'label': 'Offering a relevant free lead magnet (checklist/guide) in exchange for opt-in contact details'},
                    {'value': 'more_hashtags', 'label': 'Adding 30 unrelated trending hashtags to every promo flyer'},
                    {'value': 'delete_old', 'label': 'Deleting educational posts after 48 hours so people feel urgency'},
                    {'value': 'no_cta', 'label': 'Never putting a call-to-action so content stays purely non-commercial'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'funnel_mapping',
                    'label': 'TOFU / MOFU / BOFU Mapping',
                    'max': 40,
                    'pass_feedback': 'Every buyer question and content format sits at the right funnel stage.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'funnel_map',
                            'expected': {
                                'tips_reel': 'tofu',
                                'comparison_guide': 'mofu',
                                'case_study': 'bofu',
                                'pricing_faq': 'bofu',
                                'checklist_pdf': 'mofu',
                            },
                            'weight': 1,
                            'tip': 'TOFU educates broadly (tips reel); MOFU helps evaluate and captures leads (comparison guide, checklist PDF); BOFU closes decisions (case study, pricing/offer FAQ).',
                        },
                    ],
                },
                {
                    'key': 'lead_magnet',
                    'label': 'Lead Magnet Value & Clarity',
                    'max': 25,
                    'pass_feedback': 'Strong, tangible lead magnet title that encourages opt-ins.',
                    'checks': [
                        {
                            'type': 'length_range',
                            'field': 'lead_magnet_title',
                            'min': 18,
                            'max': 95,
                            'weight': 1,
                            'tip': 'Keep your lead magnet title concrete and scannable (18–95 characters).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'lead_magnet_title',
                            'terms': ['checklist', 'guide', 'template', 'kit', 'planner', 'calculator', 'ebook', 'e-book', 'sheet', 'blueprint', 'handbook', 'tips', 'free', 'audit'],
                            'weight': 1,
                            'tip': 'Name the deliverable format (checklist, guide, template, planner, calculator, or free kit).',
                        },
                    ],
                },
                {
                    'key': 'goal_statement',
                    'label': 'Measurable Strategy Goal',
                    'max': 20,
                    'pass_feedback': 'Goal connects brand, measurable metric, and cadence.',
                    'checks': [
                        {
                            'type': 'contains_brand',
                            'field': 'strategy_goal',
                            'weight': 1,
                            'tip': 'Name {brand} in your content strategy goal.',
                        },
                        {
                            'type': 'contains_number',
                            'field': 'strategy_goal',
                            'weight': 1,
                            'tip': 'Add a numeric target (e.g., 2 posts/week, 40 leads/month, 2,500 visits).',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'strategy_goal',
                            'terms': ['lead', 'enquir', 'download', 'traffic', 'visit', 'book', 'order', 'signup', 'sign-up', 'subscrib', 'conversion', 'month', 'week'],
                            'weight': 1,
                            'tip': 'Tie the goal to a real outcome such as leads, downloads, enquiries, bookings, or visits.',
                        },
                    ],
                },
                {
                    'key': 'capture_principle',
                    'label': 'Lead Capture Principle',
                    'max': 15,
                    'pass_feedback': 'Correct — lead magnets bridge content attention and follow-up.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'strategy_rule',
                            'expected': 'lead_magnet_cta',
                            'weight': 1,
                            'tip': 'Pair helpful content with a relevant free lead magnet to convert anonymous readers into opt-in leads.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm04-weekly-content-calendar',
        'module_number': 4,
        'topic_title': 'Planning a Content Calendar',
        'order_index': 0,
        'title': 'Weekly Content Calendar Builder',
        'lab_type': 'builder',
        'estimated_minutes': 9,
        'preview_mode': 'content_calendar',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '4.3 Content Planning',
            '4.5 Video Marketing',
            '4.6 Infographics',
        ],
        'student_task_ref': 'Module 04 Student Task — Build a Balanced Content Calendar',
        'scenario_brief': (
            'A major local festival week is 4 weeks away in {city}. Plan a balanced 5-slot '
            'weekly content calendar for {brand} that mixes educational blogs, short-form '
            'video, visual infographics, social proof, and a clear offer reminder — instead '
            'of waiting until the festival morning to post.'
        ),
        'business_context': {
            'note': 'Simulated pre-festival campaign schedule (fictional practice data).',
            'items': [
                {'label': 'Campaign window', 'value': 'Week 1 of 4-week festival launch'},
                {'label': 'Target audience', 'value': '{audience}'},
                {'label': 'Available formats', 'value': 'Blog, Short Video/Reel, Infographic, Case Study, Offer Post'},
                {'label': 'Team capacity', 'value': '5 quality posts this week'},
            ],
        },
        'tasks': [
            'Assign the strongest content format to each day of {brand}\'s weekly calendar.',
            'Write a cohesive weekly campaign theme + CTA hook.',
            'Choose why planning around events/festivals 4–8 weeks ahead beats day-of posting.',
            'Select the essential columns every content calendar sheet must include.',
        ],
        'inputs_schema': [
            {
                'id': 'calendar_map',
                'type': 'mapping',
                'label': 'Schedule each slot in {brand}\'s weekly calendar',
                'hint': 'Match each day\'s goal to the best content format.',
                'rows': [
                    {'key': 'mon', 'label': 'Monday — Capture Google search traffic with an in-depth how-to'},
                    {'key': 'tue', 'label': 'Tuesday — Reach non-followers quickly with a 30-sec tip'},
                    {'key': 'wed', 'label': 'Wednesday — Turn complex comparison stats into a saveable visual'},
                    {'key': 'fri', 'label': 'Friday — Build BOFU trust with a real customer result story'},
                    {'key': 'sun', 'label': 'Sunday — Drive weekend bookings using "{offer}"'},
                ],
                'options': [
                    {'value': 'blog', 'label': 'SEO Blog Article'},
                    {'value': 'video_reel', 'label': 'Short Video / Reel'},
                    {'value': 'infographic', 'label': 'Infographic / Visual Carousel'},
                    {'value': 'case_study', 'label': 'Customer Case Study'},
                    {'value': 'offer_post', 'label': 'Direct Offer / CTA Reminder'},
                ],
            },
            {
                'id': 'calendar_theme',
                'type': 'text',
                'label': 'Weekly campaign theme & hook for {brand}',
                'hint': 'Mention the theme/problem and the city or offer.',
                'placeholder': 'e.g. Festive Prep Week in {city} — Claim {offer}',
                'minChars': 16,
                'maxChars': 110,
            },
            {
                'id': 'calendar_columns',
                'type': 'checklist',
                'label': 'Select ALL essential columns for a working content calendar sheet',
                'items': [
                    {'id': 'date', 'label': 'Publish date & time'},
                    {'id': 'topic', 'label': 'Topic / working title'},
                    {'id': 'format_platform', 'label': 'Format & target platform'},
                    {'id': 'funnel_stage', 'label': 'Funnel stage (TOFU / MOFU / BOFU)'},
                    {'id': 'owner_status', 'label': 'Owner, status & CTA'},
                    {'id': 'competitor_pass', 'label': 'Competitor account passwords'},
                ],
            },
            {
                'id': 'planning_benefit',
                'type': 'single_choice',
                'label': 'Why did the sweet shop planning 2 months ahead of Diwali beat competitors posting on Diwali day?',
                'options': [
                    {'value': 'early_buyers', 'label': 'It captured early planners, built trust steadily, and avoided last-minute rush'},
                    {'value': 'algorithm_ban', 'label': 'Posting on a festival day is permanently banned by Google and Instagram'},
                    {'value': 'free_ads', 'label': 'Scheduling early makes paid ads automatically free'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {
                'kind': 'content_calendar',
                'slot_labels': {
                    'mon': 'Mon (Search)',
                    'tue': 'Tue (Reach)',
                    'wed': 'Wed (Saveable)',
                    'fri': 'Fri (Trust)',
                    'sun': 'Sun (Offer)',
                },
            },
            'criteria': [
                {
                    'key': 'slot_format_match',
                    'label': 'Format-to-Goal Calendar Fit',
                    'max': 45,
                    'pass_feedback': 'Great format diversity matching each day\'s objective.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'calendar_map',
                            'expected': {
                                'mon': 'blog',
                                'tue': 'video_reel',
                                'wed': 'infographic',
                                'fri': 'case_study',
                                'sun': 'offer_post',
                            },
                            'weight': 1,
                            'tip': 'Use SEO blog for search traffic, Reel for fast discovery, Infographic for saveable data, Case Study for BOFU trust, and Offer post for weekend conversions.',
                        },
                    ],
                },
                {
                    'key': 'theme_hook',
                    'label': 'Weekly Theme & Brand Fit',
                    'max': 15,
                    'pass_feedback': 'Clear, cohesive weekly campaign theme.',
                    'checks': [
                        {
                            'type': 'length_range',
                            'field': 'calendar_theme',
                            'min': 16,
                            'max': 110,
                            'weight': 1,
                            'tip': 'Write a crisp theme/hook between 16 and 110 characters.',
                        },
                    ],
                },
                {
                    'key': 'sheet_columns',
                    'label': 'Content Calendar Sheet Hygiene',
                    'max': 25,
                    'pass_feedback': 'Your calendar sheet tracks every operational detail safely.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'calendar_columns',
                            'good': ['date', 'topic', 'format_platform', 'funnel_stage', 'owner_status'],
                            'bad': ['competitor_pass'],
                            'weight': 1,
                            'tip': 'Include date, topic, format/platform, funnel stage, and owner/status/CTA — never store passwords in a calendar sheet.',
                        },
                    ],
                },
                {
                    'key': 'event_timing',
                    'label': 'Seasonal Planning Principle',
                    'max': 15,
                    'pass_feedback': 'Early planning captures demand before competitors wake up.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'planning_benefit',
                            'expected': 'early_buyers',
                            'weight': 1,
                            'tip': 'Planning ahead lets you educate early buyers and stay consistent without last-minute panic.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm04-converting-blog-story-writer',
        'module_number': 4,
        'topic_title': 'Writing That Converts',
        'order_index': 0,
        'title': 'Converting Blog & Story Writer',
        'lab_type': 'writer',
        'estimated_minutes': 10,
        'preview_mode': 'metrics',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '4.4 Blog Marketing',
            '4.8 Case Studies',
            '4.9 Storytelling',
        ],
        'student_task_ref': 'Module 04 Student Task — Write a Short Converting Blog Post',
        'scenario_brief': (
            'Write the core conversion draft of a helpful blog post for {brand} ({city}). '
            'Remember the storytelling rule: your customer ({audience}) is the hero facing a '
            'real problem, and {brand} is the guide. Back up your claim with a concrete '
            '4-step case-study structure and finish with a relevant CTA.'
        ),
        'business_context': {
            'note': 'Simulated blog performance target (fictional practice data).',
            'items': [
                {'label': 'Target reader', 'value': '{audience} in {city}'},
                {'label': 'Avg. blog read goal', 'value': '2 min+ · easy to scan'},
                {'label': 'Case study formula', 'value': 'Background → Problem → Solution → Results'},
                {'label': 'Core offer to plug', 'value': '{offer}'},
            ],
        },
        'tasks': [
            'Order the 4-part case study structure correctly.',
            'Write a clear, problem-focused blog headline for {city} readers (30–75 chars).',
            'Draft a story-led opening paragraph (25–75 words) showing customer problem → journey → result.',
            'Write a specific closing CTA mentioning {brand} and an action verb + offer.',
        ],
        'inputs_schema': [
            {
                'id': 'case_study_order',
                'type': 'ordering',
                'label': 'Order the 4-part Case Study structure',
                'hint': 'Use arrows to place the story from start to proof.',
                'items': [
                    {'id': 'results', 'label': 'Results (numbers & proof)'},
                    {'id': 'solution', 'label': 'Solution (what steps you took)'},
                    {'id': 'background', 'label': 'Customer Background (who they are)'},
                    {'id': 'problem', 'label': 'Problem (what blocked them)'},
                ],
            },
            {
                'id': 'blog_headline',
                'type': 'text',
                'label': 'Blog headline',
                'hint': 'Aim for 30–75 characters with a clear benefit, number, or "how to" angle.',
                'placeholder': 'e.g. How {audience} in {city} Solve [Problem] in 5 Simple Steps',
                'minChars': 30,
                'maxChars': 75,
            },
            {
                'id': 'story_intro',
                'type': 'textarea',
                'label': 'Story-led opening (customer as hero, {brand} as guide)',
                'hint': 'Include a real problem, a turning point, and a specific number or outcome (25–75 words).',
                'placeholder': 'Write a relatable customer journey before introducing how {brand} helped…',
                'rows': 4,
                'minChars': 120,
                'maxChars': 550,
            },
            {
                'id': 'blog_cta',
                'type': 'text',
                'label': 'Closing blog CTA',
                'hint': 'Include {brand}, an action verb (book/claim/download/try/get), and a concrete next step.',
                'placeholder': 'e.g. Book your free trial at {brand} today and claim {offer}',
                'minChars': 20,
                'maxChars': 140,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'case_structure',
                    'label': 'Case Study Story Structure',
                    'max': 25,
                    'pass_feedback': 'Spot-on sequence: Background → Problem → Solution → Results.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'case_study_order',
                            'expected': ['background', 'problem', 'solution', 'results'],
                            'weight': 1,
                            'tip': 'Order a case study as: Customer Background → Problem → Solution → Results.',
                        },
                    ],
                },
                {
                    'key': 'headline_quality',
                    'label': 'Blog Headline Pull & Length',
                    'max': 20,
                    'pass_feedback': 'Strong, scannable headline with clear reader value.',
                    'checks': [
                        {
                            'type': 'length_range',
                            'field': 'blog_headline',
                            'min': 30,
                            'max': 75,
                            'weight': 1,
                            'tip': 'Keep your blog headline between 30 and 75 characters.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'blog_headline',
                            'terms': ['how', 'guide', 'tips', 'steps', 'mistakes', 'checklist', 'save', 'best', 'routine', 'ways', 'stop', 'why'],
                            'weight': 1,
                            'tip': 'Add a curiosity or utility hook ("How", "5 Steps", "Guide", "Mistakes", "Checklist").',
                        },
                    ],
                },
                {
                    'key': 'story_hook',
                    'label': 'Customer-as-Hero Storytelling',
                    'max': 30,
                    'pass_feedback': 'Compelling opening story backed by concrete details.',
                    'checks': [
                        {
                            'type': 'word_count',
                            'field': 'story_intro',
                            'min': 25,
                            'max': 80,
                            'weight': 1,
                            'tip': 'Write a focused story intro of 25–80 words.',
                        },
                        {
                            'type': 'contains_number',
                            'field': 'story_intro',
                            'weight': 1,
                            'tip': 'Include a concrete number (e.g., 45% to 88%, 3 weeks, ₹500 saved, 40 to 110 bookings) to make the result believable.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'story_intro',
                            'terms': ['struggl', 'problem', 'stuck', 'before', 'after', 'helped', 'result', 'grew', 'saved', 'scored', 'started', 'first', 'finally', 'week', 'month', 'day'],
                            'weight': 1,
                            'tip': 'Show a clear before-and-after transformation (problem → action → result).',
                        },
                    ],
                },
                {
                    'key': 'closing_cta',
                    'label': 'Actionable Closing CTA',
                    'max': 25,
                    'pass_feedback': 'Clear CTA linking the story directly back to {brand}.',
                    'checks': [
                        {
                            'type': 'contains_brand',
                            'field': 'blog_cta',
                            'weight': 1,
                            'tip': 'Mention {brand} in your closing CTA so readers know where to act.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'blog_cta',
                            'terms': ['book', 'claim', 'download', 'get', 'try', 'start', 'call', 'visit', 'message', 'whatsapp', 'check', 'grab', 'order', 'free'],
                            'weight': 1,
                            'tip': 'Use a clear action verb (Book, Claim, Download, Try, Visit, Get).',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm04-repurposing-distribution-allocator',
        'module_number': 4,
        'topic_title': 'Repurposing and Distribution',
        'order_index': 0,
        'title': 'Repurposing & Distribution Allocator',
        'lab_type': 'allocator',
        'estimated_minutes': 8,
        'preview_mode': 'channel_alloc',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '4.10 Content Distribution',
            '4.11 Content Repurposing',
            '4.12 Content Performance Analysis',
        ],
        'student_task_ref': 'Module 04 Student Task — Repurpose 1 Blog into 3+ Formats & Distribute',
        'scenario_brief': (
            '{brand} just published one flagship 20-minute guide/video answering {audience}\'s '
            'top question. Instead of letting it sit unseen on the blog, allocate a 100% '
            'promotion effort split across Owned, Social, Earned, and Paid channels, plan '
            '3 distinct repurposed formats, and pick the winning format from simulated metrics.'
        ),
        'business_context': {
            'note': 'Simulated 90-day content analytics (fictional practice data).',
            'items': [
                {'label': 'Promotion budget equivalent', 'value': '₹15,000 / month'},
                {'label': 'Motivational quote post avg saves', 'value': '14 saves / post'},
                {'label': 'How-to Reel avg saves', 'value': '62 saves / post (4.4× higher)'},
                {'label': 'Plain product flyer avg clicks', 'value': '9 clicks / post'},
                {'label': 'Checklist carousel avg leads', 'value': '11 leads / post'},
            ],
        },
        'tasks': [
            'Allocate 100% of distribution effort across Owned, Organic Social, Earned Community, and Paid Boost.',
            'Write 3 DISTINCT repurposed formats derived from {brand}\'s flagship guide.',
            'Choose the right next-month action after reading the simulated 90-day analytics.',
        ],
        'inputs_schema': [
            {
                'id': 'channel_split',
                'type': 'allocation',
                'label': 'Allocate 100% of distribution effort/budget',
                'hint': 'Owned + Organic Social should carry the core; use a focused Paid Boost and Earned outreach.',
                'target': 100,
                'defaults': {'owned_blog_email': 25, 'social_organic': 25, 'community_earned': 25, 'paid_boost': 25},
                'channels': [
                    {'key': 'owned_blog_email', 'label': 'Owned (Website SEO, Email list, WhatsApp broadcast)'},
                    {'key': 'social_organic', 'label': 'Organic Social (Reels, LinkedIn/IG carousels)'},
                    {'key': 'community_earned', 'label': 'Earned (Relevant communities, reviews, shares, PR)'},
                    {'key': 'paid_boost', 'label': 'Paid Boost (Small targeted promotion of winning piece)'},
                ],
            },
            {
                'id': 'repurpose_1',
                'type': 'text',
                'label': 'Repurposed format #1 (e.g. short video)',
                'placeholder': 'e.g. 30-sec Reel highlighting tip #1 for {audience}',
                'minChars': 12,
                'maxChars': 120,
            },
            {
                'id': 'repurpose_2',
                'type': 'text',
                'label': 'Repurposed format #2 (e.g. visual / carousel)',
                'placeholder': 'e.g. 5-slide Instagram/LinkedIn carousel summarizing the steps',
                'minChars': 12,
                'maxChars': 120,
            },
            {
                'id': 'repurpose_3',
                'type': 'text',
                'label': 'Repurposed format #3 (e.g. email / quote / checklist)',
                'placeholder': 'e.g. Bite-sized email newsletter with download link to full guide',
                'minChars': 12,
                'maxChars': 120,
            },
            {
                'id': 'analytics_action',
                'type': 'single_choice',
                'label': 'Based on the 90-day simulated metrics, what should {brand} do next month?',
                'options': [
                    {'value': 'double_howto', 'label': 'Shift calendar toward more how-to Reels and checklist carousels; cut low-performing quote/flyer posts'},
                    {'value': 'more_quotes', 'label': 'Double down on motivational quote graphics because they are fastest to make'},
                    {'value': 'stop_measuring', 'label': 'Stop checking saves and leads — only count total posts published'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'channel_alloc', 'budget': 15000},
            'criteria': [
                {
                    'key': 'allocation_balance',
                    'label': 'Distribution Effort Split (100%)',
                    'max': 40,
                    'pass_feedback': 'Smart 100% distribution split anchored on Owned + Organic with measured Paid boost.',
                    'checks': [
                        {
                            'type': 'allocation_sum',
                            'field': 'channel_split',
                            'target': 100,
                            'tolerance': 1,
                            'weight': 1,
                            'tip': 'Your distribution split must total 100%.',
                        },
                        {
                            'type': 'allocation_targets',
                            'field': 'channel_split',
                            'ranges': {
                                'owned_blog_email': [20, 45],
                                'social_organic': [20, 40],
                                'community_earned': [10, 25],
                                'paid_boost': [10, 30],
                            },
                            'weight': 2,
                            'tip': 'Balance Owned (20–45%), Organic Social (20–40%), Earned (10–25%), and Paid Boost (10–30%).',
                        },
                    ],
                },
                {
                    'key': 'repurpose_plan',
                    'label': '3 Distinct Repurposed Assets',
                    'max': 35,
                    'pass_feedback': 'One pillar asset multiplied into 3 distinct native formats.',
                    'checks': [
                        {
                            'type': 'distinct_fields',
                            'fields': ['repurpose_1', 'repurpose_2', 'repurpose_3'],
                            'min_chars': 12,
                            'weight': 1,
                            'tip': 'Write 3 distinct repurposed content ideas (at least 12 characters each).',
                        },
                        {
                            'type': 'field_count_filled',
                            'fields': ['repurpose_1', 'repurpose_2', 'repurpose_3'],
                            'min_chars': 12,
                            'weight': 1,
                            'tip': 'Fill in all three repurposed formats.',
                        },
                    ],
                },
                {
                    'key': 'analytics_decision',
                    'label': 'Data-Driven Content Decision',
                    'max': 25,
                    'pass_feedback': 'Correct — double down on high-save, high-lead formats.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'analytics_action',
                            'expected': 'double_howto',
                            'weight': 1,
                            'tip': 'How-to Reels (4.4× more saves) and checklist carousels (11 leads/post) outperform generic quotes and flyers.',
                        },
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 05: Social Media Marketing
    # ======================================================================
    {
        'slug': 'm05-platform-audience-matcher',
        'module_number': 5,
        'topic_title': 'Choosing Platforms',
        'order_index': 0,
        'title': 'Platform & Audience Strategy Matcher',
        'lab_type': 'analyst',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '5.1 Social Media Strategy',
            '5.2 Audience Research',
            '5.5 Facebook',
            '5.6 Instagram',
            '5.7 LinkedIn',
            '5.8 YouTube',
            '5.9 X (formerly Twitter)',
        ],
        'student_task_ref': 'Module 05 Student Task — Choose 2 Platforms & Justify With Audience Data',
        'scenario_brief': (
            'Trying to post daily on 5 platforms burns out a small team. Study the simulated '
            'audience insight report for {brand} ({city}), match each social platform to its '
            'ideal strength, pick the best posting time from insights, and write a focused '
            '2-platform strategy justification.'
        ),
        'business_context': {
            'note': 'Simulated platform audience insights (fictional practice data).',
            'items': [
                {'label': 'Top active age band', 'value': '18–29 (68% of followers)'},
                {'label': 'Peak audience online time', 'value': '8:30 PM – 9:30 PM (Tue–Sun)'},
                {'label': 'Poll result', 'value': '74% prefer quick video tips & carousels'},
                {'label': 'Searchable tutorial demand', 'value': 'High on YouTube ("how to..." queries)'},
            ],
        },
        'tasks': [
            'Match each major social platform (Instagram, LinkedIn, Facebook, YouTube, X) to its best business role.',
            'Select the optimal posting window backed by the simulated audience insights.',
            'Justify the 2 primary platforms you will focus on for {brand} and {audience}.',
            'Select the best measurable social media KPI tied to business outcomes.',
        ],
        'inputs_schema': [
            {
                'id': 'platform_map',
                'type': 'mapping',
                'label': 'Match each platform to its strongest marketing strength',
                'rows': [
                    {'key': 'instagram', 'label': 'Instagram'},
                    {'key': 'linkedin', 'label': 'LinkedIn'},
                    {'key': 'facebook', 'label': 'Facebook'},
                    {'key': 'youtube', 'label': 'YouTube'},
                    {'key': 'x', 'label': 'X (formerly Twitter)'},
                ],
                'options': [
                    {'value': 'visual_reels', 'label': 'Visual discovery via Reels, Stories & Carousels'},
                    {'value': 'b2b_authority', 'label': 'B2B networking, hiring & founder thought leadership'},
                    {'value': 'local_groups', 'label': 'Local community Groups, Events & wide-age reach'},
                    {'value': 'search_video', 'label': 'Long-form searchable tutorials & Shorts'},
                    {'value': 'realtime_news', 'label': 'Fast-moving news, trends & quick support replies'},
                ],
            },
            {
                'id': 'peak_time',
                'type': 'single_choice',
                'label': 'Based on the simulated insights, when should {brand} schedule its main Reels?',
                'options': [
                    {'value': 'evening_8pm', 'label': '8:00 PM – 9:00 PM (right before peak activity at 8:30–9:30 PM)'},
                    {'value': 'morning_5am', 'label': '5:00 AM daily because fewer competitors post then'},
                    {'value': 'noon_random', 'label': 'Randomly whenever someone remembers'},
                ],
            },
            {
                'id': 'platform_justification',
                'type': 'textarea',
                'label': 'Write your 2-platform choice & justification for {brand}',
                'hint': 'Name 2 specific platforms, mention {audience} or {city}, and state a weekly posting cadence.',
                'placeholder': 'e.g. Focus on Instagram (4 reels/wk) and YouTube Shorts (2/wk) because {audience} in {city} actively engage with quick video tips around 8:30 PM.',
                'rows': 3,
                'minChars': 40,
                'maxChars': 280,
            },
            {
                'id': 'primary_kpi',
                'type': 'single_choice',
                'label': 'Which KPI best measures real business impact for a local {business_type} strategy?',
                'options': [
                    {'value': 'tracked_orders_leads', 'label': 'Tracked enquiries / orders via discount code, DM link, or UTM'},
                    {'value': 'total_emojis', 'label': 'Total emojis used in captions'},
                    {'value': 'posting_streak', 'label': 'Number of random posts uploaded regardless of reach'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'platform_roles',
                    'label': 'Platform Strength Matching',
                    'max': 40,
                    'pass_feedback': 'Every major platform matched to its real-world role.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'platform_map',
                            'expected': {
                                'instagram': 'visual_reels',
                                'linkedin': 'b2b_authority',
                                'facebook': 'local_groups',
                                'youtube': 'search_video',
                                'x': 'realtime_news',
                            },
                            'weight': 1,
                            'tip': 'Instagram = Reels/visual; LinkedIn = B2B/thought leadership; Facebook = local Groups/Events; YouTube = searchable video; X = real-time trends/support.',
                        },
                    ],
                },
                {
                    'key': 'timing_insight',
                    'label': 'Audience Insight Timing',
                    'max': 20,
                    'pass_feedback': 'Smart — publish just before peak follower activity.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'peak_time',
                            'expected': 'evening_8pm',
                            'weight': 1,
                            'tip': 'Schedule 15–30 minutes ahead of the 8:30–9:30 PM peak so the post gathers early momentum.',
                        },
                    ],
                },
                {
                    'key': 'strategy_justification',
                    'label': '2-Platform Focus Justification',
                    'max': 25,
                    'pass_feedback': 'Clear, audience-backed 2-platform launch plan.',
                    'checks': [
                        {
                            'type': 'contains_count',
                            'field': 'platform_justification',
                            'terms': ['instagram', 'youtube', 'linkedin', 'facebook', 'twitter', 'whatsapp'],
                            'min_hits': 2,
                            'weight': 1,
                            'tip': 'Explicitly name 2 chosen platforms in your justification.',
                        },
                        {
                            'type': 'contains_number',
                            'field': 'platform_justification',
                            'weight': 1,
                            'tip': 'Include a posting frequency or numeric target (e.g., 4 posts/week or 100 enquiries/month).',
                        },
                    ],
                },
                {
                    'key': 'business_kpi',
                    'label': 'Business-Outcome KPI',
                    'max': 15,
                    'pass_feedback': 'Right — track real enquiries/orders, not vanity activity.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'primary_kpi',
                            'expected': 'tracked_orders_leads',
                            'weight': 1,
                            'tip': 'Connect social media back to tracked enquiries, bookings, or orders (e.g., via discount codes or UTMs).',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm05-content-pillar-hashtag-builder',
        'module_number': 5,
        'topic_title': 'Content Pillars',
        'order_index': 0,
        'title': 'Content Pillars & Hashtag Mix Builder',
        'lab_type': 'builder',
        'estimated_minutes': 8,
        'preview_mode': 'content_calendar',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '5.3 Content Pillars',
            '5.4 Social Media Calendar',
            '5.10 Hashtag Strategy',
        ],
        'student_task_ref': 'Module 05 Student Task — Define 4 Content Pillars & Hashtag Strategy',
        'scenario_brief': (
            'Followers unfollow accounts that only shout "BUY NOW!". Design a balanced '
            '4-pillar content mix summing to 100% for {brand}, assign real post ideas '
            'to each pillar, and craft a clean, non-spammy hashtag set combining broad, '
            'niche, {city} location, and branded tags.'
        ),
        'business_context': {
            'note': 'Simulated social benchmark for local brands (fictional practice data).',
            'items': [
                {'label': 'Recommended pillars', 'value': 'Educational, Entertainment, Community/BTS, Promo'},
                {'label': 'Healthy promo cap', 'value': '10%–25% of total posts'},
                {'label': 'Hashtag mix formula', 'value': 'Broad + Niche + Location ({city}) + Branded'},
                {'label': 'Example branded tag', 'value': '#BrandMoments (no spaces)'},
            ],
        },
        'tasks': [
            'Balance 4 content pillars summing to 100% (keep promotional posts at 10–25%).',
            'Match each sample post idea to the right content pillar.',
            'Build a 4–8 hashtag set containing a {city} tag and a custom branded hashtag.',
        ],
        'inputs_schema': [
            {
                'id': 'pillar_split',
                'type': 'allocation',
                'label': 'Set {brand}\'s 4-pillar content mix (must equal 100%)',
                'hint': 'Keep Education strongest (30–45%) and Promotional light (10–25%).',
                'target': 100,
                'defaults': {'educational': 25, 'entertaining': 25, 'community_bts': 25, 'promotional': 25},
                'channels': [
                    {'key': 'educational', 'label': 'Educational (tips, how-tos, myths)'},
                    {'key': 'entertaining', 'label': 'Entertaining / Relatable (trends, humor)'},
                    {'key': 'community_bts', 'label': 'Community / Behind-the-Scenes (reviews, team)'},
                    {'key': 'promotional', 'label': 'Promotional (offers, product drops, CTAs)'},
                ],
            },
            {
                'id': 'pillar_map',
                'type': 'mapping',
                'label': 'Assign each post idea to its content pillar',
                'rows': [
                    {'key': 'myth_buster', 'label': '"3 common mistakes {audience} make before choosing a {business_type}"'},
                    {'key': 'pov_joke', 'label': 'Relatable 15-sec POV skit about Monday mornings'},
                    {'key': 'customer_spotlight', 'label': '"Customer of the Week" photo & review story'},
                    {'key': 'weekend_offer', 'label': '"This weekend only: {offer}"'},
                ],
                'options': [
                    {'value': 'educational', 'label': 'Educational'},
                    {'value': 'entertaining', 'label': 'Entertaining'},
                    {'value': 'community_bts', 'label': 'Community / Proof'},
                    {'value': 'promotional', 'label': 'Promotional'},
                ],
            },
            {
                'id': 'hashtag_set',
                'type': 'text',
                'label': 'Write 4–8 clean hashtags for {brand}',
                'hint': 'Mix 1–2 broad + niche + location (#{city}...) + 1 branded hashtag. Space-separated.',
                'placeholder': 'e.g. #localbusiness #tips #{city}finds #brandmoments',
                'minChars': 18,
                'maxChars': 180,
            },
            {
                'id': 'hashtag_rule',
                'type': 'single_choice',
                'label': 'Which hashtag habit hurts credibility and looks spammy?',
                'options': [
                    {'value': 'unrelated_stuffing', 'label': 'Stuffing unrelated viral/trending tags on every post'},
                    {'value': 'location_tag', 'label': 'Adding a relevant city/neighbourhood hashtag'},
                    {'value': 'branded_tag', 'label': 'Inviting happy customers to use your unique branded hashtag'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'content_calendar', 'base_reach': 3800},
            'criteria': [
                {
                    'key': 'pillar_balance',
                    'label': 'Balanced 4-Pillar Ratio (100%)',
                    'max': 35,
                    'pass_feedback': 'Well-balanced mix — value first, light promotion.',
                    'checks': [
                        {
                            'type': 'allocation_sum',
                            'field': 'pillar_split',
                            'target': 100,
                            'tolerance': 1,
                            'weight': 1,
                            'tip': 'Your 4 content pillars must total 100%.',
                        },
                        {
                            'type': 'allocation_targets',
                            'field': 'pillar_split',
                            'ranges': {
                                'educational': [30, 45],
                                'entertaining': [15, 30],
                                'community_bts': [15, 30],
                                'promotional': [10, 25],
                            },
                            'weight': 2,
                            'tip': 'Aim for Educational 30–45%, Entertaining 15–30%, Community/BTS 15–30%, and Promotional 10–25%.',
                        },
                    ],
                },
                {
                    'key': 'pillar_mapping',
                    'label': 'Post-to-Pillar Classification',
                    'max': 30,
                    'pass_feedback': 'All four post ideas match their exact pillar.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'pillar_map',
                            'expected': {
                                'myth_buster': 'educational',
                                'pov_joke': 'entertaining',
                                'customer_spotlight': 'community_bts',
                                'weekend_offer': 'promotional',
                            },
                            'weight': 1,
                            'tip': 'Mistakes list = Educational, POV skit = Entertaining, Customer spotlight = Community/Proof, Offer = Promotional.',
                        },
                    ],
                },
                {
                    'key': 'hashtags',
                    'label': 'Clean Hashtag Mix',
                    'max': 20,
                    'pass_feedback': 'Focused hashtag set with local relevance.',
                    'checks': [
                        {
                            'type': 'contains_city',
                            'field': 'hashtag_set',
                            'weight': 1,
                            'tip': 'Include your city ({city}) in a location hashtag.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'hashtag_set',
                            'terms': ['#'],
                            'weight': 1,
                            'tip': 'Format hashtags with # symbols (e.g., #coffeelovers #coimbatore).',
                        },
                        {
                            'type': 'length_range',
                            'field': 'hashtag_set',
                            'min': 20,
                            'max': 160,
                            'weight': 1,
                            'tip': 'Keep your hashtag set focused (4–8 relevant tags, 20–160 chars).',
                        },
                    ],
                },
                {
                    'key': 'hashtag_hygiene',
                    'label': 'Avoiding Spammy Tags',
                    'max': 15,
                    'pass_feedback': 'Correct — skip unrelated trending tag stuffing.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'hashtag_rule',
                            'expected': 'unrelated_stuffing',
                            'weight': 1,
                            'tip': 'Only use relevant broad, niche, location, and branded tags — never unrelated trending tags.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm05-reel-hook-caption-fixer',
        'module_number': 5,
        'topic_title': 'Reels and Short Video',
        'order_index': 0,
        'title': 'Reel Hook, Script & Caption Fixer',
        'lab_type': 'editor',
        'estimated_minutes': 9,
        'preview_mode': 'social_reel',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '5.11 Reels & Short-Form Content',
            '5.12 Influencer Marketing',
        ],
        'student_task_ref': 'Module 05 Student Task — 30-Sec Reel Script with 3-Sec Hook + Micro-Influencer Fit',
        'scenario_brief': (
            '{brand}\'s last Reel opened with a 6-second spinning logo and lost 78% of viewers '
            'before second 3! Repair the 30-second Reel script: craft a scroll-stopping '
            '3-second hook, tight spoken body, action CTA, sound-off caption strategy, and '
            'pick the right influencer partnership tier for a modest local budget.'
        ),
        'business_context': {
            'note': 'Simulated broken Reel diagnostics (fictional practice data).',
            'items': [
                {'label': 'Old intro', 'value': '6-sec animated logo ("Hi guys welcome back")'},
                {'label': 'Old 3-sec hold rate', 'value': '22% (very weak)'},
                {'label': 'On-screen captions', 'value': 'Missing (60% watch muted)'},
                {'label': 'Influencer budget', 'value': '₹15,000 total'},
            ],
        },
        'tasks': [
            'Rewrite the first 3-second hook (4–14 punchy words, no slow greeting).',
            'Draft a concise 30-second Reel body (18–65 words) + clear ending CTA.',
            'Write a helpful caption + relevant hashtags.',
            'Check the real Reel quality boosters and avoid anti-patterns.',
            'Pick the smarter creator tier for {brand}\'s ₹15,000 budget.',
        ],
        'inputs_schema': [
            {
                'id': 'reel_hook',
                'type': 'text',
                'label': 'First 3-second hook (on screen + spoken)',
                'hint': 'Stop the scroll immediately — use a bold mistake, number, question, or "Stop doing...". 4–14 words.',
                'placeholder': 'e.g. Stop wasting money on the wrong {business_type} in {city}!',
                'minChars': 18,
                'maxChars': 95,
            },
            {
                'id': 'reel_body',
                'type': 'textarea',
                'label': 'Middle 20-sec body (quick value tips / proof)',
                'hint': 'Keep it simple, visual and easy to follow (18–70 words).',
                'rows': 3,
                'placeholder': 'Tip 1: ... Tip 2: ... Here is how {brand} fixes it in 1 step.',
                'minChars': 80,
                'maxChars': 420,
            },
            {
                'id': 'reel_cta',
                'type': 'text',
                'label': 'Final 3-sec CTA',
                'hint': 'Tell viewers the single next step (Follow, Save, Comment, or DM keyword).',
                'placeholder': 'e.g. Save this tip and DM "GUIDE" to claim {offer}',
                'minChars': 12,
                'maxChars': 95,
            },
            {
                'id': 'caption_text',
                'type': 'textarea',
                'label': 'Post caption (summary + keyword)',
                'hint': 'Reinforce the takeaway and invite saves/comments (40–220 chars).',
                'rows': 2,
                'placeholder': 'Most {audience} miss this quick fix. Save this checklist before your next visit to {brand}!',
                'minChars': 40,
                'maxChars': 260,
            },
            {
                'id': 'hashtag_set',
                'type': 'text',
                'label': 'Hashtags (3–8 relevant tags)',
                'placeholder': 'e.g. #tips #{city} #reelsindia #localbrand',
                'minChars': 14,
                'maxChars': 160,
            },
            {
                'id': 'reel_checklist',
                'type': 'checklist',
                'label': 'Select ALL production choices that lift Reel retention',
                'items': [
                    {'id': 'on_screen_captions', 'label': 'Burn in readable on-screen captions for muted viewers'},
                    {'id': 'vertical_9_16', 'label': 'Frame cleanly in 9:16 vertical format (safe margins)'},
                    {'id': 'fast_cuts', 'label': 'Switch visuals/shots every 2–4 seconds'},
                    {'id': 'slow_logo_intro', 'label': 'Start with a 6-second spinning company logo'},
                    {'id': 'trending_audio_mismatch', 'label': 'Blast loud random music over spoken voice'},
                ],
            },
            {
                'id': 'influencer_tier',
                'type': 'single_choice',
                'label': 'How should {brand} spend ₹15,000 on creator promotions?',
                'options': [
                    {'value': 'micro_niche', 'label': 'Partner with 5–10 local micro/nano creators with engaged niche audiences and track unique discount codes'},
                    {'value': 'one_celebrity', 'label': 'Spend the whole ₹15,000 on one shoutout from an unrelated celebrity meme page'},
                    {'value': 'fake_followers', 'label': 'Buy 10,000 bot followers so the profile looks bigger'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'social_reel', 'base_views': 2600},
            'criteria': [
                {
                    'key': 'hook_punch',
                    'label': '3-Second Scroll-Stopping Hook',
                    'max': 25,
                    'pass_feedback': 'Punchy hook that earns the next 20 seconds of attention.',
                    'checks': [
                        {
                            'type': 'word_count',
                            'field': 'reel_hook',
                            'min': 4,
                            'max': 15,
                            'weight': 1,
                            'tip': 'Keep your 3-second hook tight: 4–15 words.',
                        },
                        {
                            'type': 'excludes_any',
                            'field': 'reel_hook',
                            'terms': ['hi guys welcome', 'hello everyone welcome', 'welcome back to our channel'],
                            'weight': 1,
                            'tip': 'Cut slow greetings like "Hi guys welcome back" — open straight on the hook!',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'reel_hook',
                            'terms': ['stop', 'mistake', 'secret', 'never', 'why', 'how', 'free', 'don\'t', 'dont', '3', '5', '1', '?', '!'],
                            'weight': 1,
                            'tip': 'Add a hook trigger (a number, question mark, "Stop", "Mistake", "How", or "Why").',
                        },
                    ],
                },
                {
                    'key': 'body_and_cta',
                    'label': 'Value Body & Clear CTA',
                    'max': 25,
                    'pass_feedback': 'Crisp body delivering quick value plus a clear closing CTA.',
                    'checks': [
                        {
                            'type': 'word_count',
                            'field': 'reel_body',
                            'min': 18,
                            'max': 75,
                            'weight': 1,
                            'tip': 'Write a tight 30-second body of 18–75 words.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'reel_cta',
                            'terms': ['save', 'follow', 'comment', 'dm', 'share', 'visit', 'book', 'link', 'bio', 'try', 'claim', 'message'],
                            'weight': 1,
                            'tip': 'Include an action word in your CTA (Save, Follow, Comment, DM, Book, Link in bio).',
                        },
                    ],
                },
                {
                    'key': 'caption_tags',
                    'label': 'Caption & Hashtags',
                    'max': 15,
                    'pass_feedback': 'Readable caption paired with clean tags.',
                    'checks': [
                        {
                            'type': 'length_range',
                            'field': 'caption_text',
                            'min': 40,
                            'max': 260,
                            'weight': 1,
                            'tip': 'Write a 40–260 character caption that reinforces the Reel takeaway.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'hashtag_set',
                            'terms': ['#'],
                            'weight': 1,
                            'tip': 'Add 3–8 relevant #hashtags.',
                        },
                    ],
                },
                {
                    'key': 'production_checklist',
                    'label': 'Reel Production QA',
                    'max': 20,
                    'pass_feedback': 'Great — captions, 9:16 framing and fast pacing boost watch time.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'reel_checklist',
                            'good': ['on_screen_captions', 'vertical_9_16', 'fast_cuts'],
                            'bad': ['slow_logo_intro', 'trending_audio_mismatch'],
                            'weight': 1,
                            'tip': 'Select captions, 9:16 vertical framing, and fast cuts — drop slow logo intros and loud mismatched music.',
                        },
                    ],
                },
                {
                    'key': 'influencer_fit',
                    'label': 'Micro-Influencer Strategy',
                    'max': 15,
                    'pass_feedback': 'Correct — trackable micro/nano creators beat vanity shoutouts.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'influencer_tier',
                            'expected': 'micro_niche',
                            'weight': 1,
                            'tip': 'Local micro/nano creators with trackable codes deliver stronger trust and ROI than generic celebrity shoutouts.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm05-community-reply-analyst',
        'module_number': 5,
        'topic_title': 'Engagement and Community',
        'order_index': 0,
        'title': 'Community Replies & Analytics Checker',
        'lab_type': 'checker',
        'estimated_minutes': 8,
        'preview_mode': 'metrics',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '5.13 Community Management',
            '5.14 Social Media Analytics',
        ],
        'student_task_ref': 'Module 05 Student Task — 3 Polite Reply Templates + Monthly Analytics Review',
        'scenario_brief': (
            'Three comments just landed on {brand}\'s Instagram post: a glowing compliment, a '
            'pricing question, and an angry complaint about a delayed order. Handle all three '
            'publicly like a pro, then calculate the simulated engagement rate and pick the '
            'right monthly optimization action.'
        ),
        'business_context': {
            'note': 'Simulated monthly social analytics snapshot (fictional practice data).',
            'items': [
                {'label': 'Post reach (last 30 days)', 'value': '10,000 accounts'},
                {'label': 'Likes + comments + shares + saves', 'value': '450 total interactions'},
                {'label': 'Top format by saves', 'value': 'Styling / tip carousels at 7 PM'},
                {'label': 'Weakest format', 'value': 'Plain single-image promo flyers'},
            ],
        },
        'tasks': [
            'Write polite, helpful replies for a compliment, a question, and an angry complaint.',
            'Calculate {brand}\'s simulated Engagement Rate by reach (%).',
            'Choose the best community recovery policy and next-month content decision.',
        ],
        'inputs_schema': [
            {
                'id': 'reply_compliment',
                'type': 'textarea',
                'label': 'Reply to compliment: "Loved visiting {brand} yesterday — best service in {city}!"',
                'rows': 2,
                'placeholder': 'Thank them warmly and invite them back or ask them to share with a friend…',
                'minChars': 25,
                'maxChars': 220,
            },
            {
                'id': 'reply_question',
                'type': 'textarea',
                'label': 'Reply to question: "What is your price range and do you have a first-time offer?"',
                'rows': 2,
                'placeholder': 'Answer clearly ({price_range}), mention {offer}, and invite a DM/booking link…',
                'minChars': 30,
                'maxChars': 240,
            },
            {
                'id': 'reply_complaint',
                'type': 'textarea',
                'label': 'Reply to complaint: "My order was 40 mins late and nobody replied!! Very disappointed."',
                'hint': 'Rule: apologize sincerely, show empathy, move the details to DM, and offer a resolution/coupon.',
                'rows': 3,
                'placeholder': 'We are truly sorry for the delay… please DM us your order ID so we can fix this right away.',
                'minChars': 45,
                'maxChars': 280,
            },
            {
                'id': 'eng_rate_pct',
                'type': 'number',
                'label': 'Calculate simulated Engagement Rate by reach (%)',
                'hint': 'Formula: (Total interactions ÷ Reach) × 100. Interactions = 450, Reach = 10,000.',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'next_month_shift',
                'type': 'single_choice',
                'label': 'Based on the analytics snapshot, what should {brand} do next month?',
                'options': [
                    {'value': 'more_carousels_7pm', 'label': 'Publish more tip carousels around 7 PM and trim plain single-image promo flyers'},
                    {'value': 'delete_complaints', 'label': 'Delete all negative comments immediately and keep posting flyers'},
                    {'value': 'argue_publicly', 'label': 'Argue with unhappy customers in the comments to defend the brand'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'metrics'},
            'criteria': [
                {
                    'key': 'compliment_question',
                    'label': 'Compliment & Question Replies',
                    'max': 25,
                    'pass_feedback': 'Warm, helpful public replies that build trust and conversions.',
                    'checks': [
                        {
                            'type': 'contains_any',
                            'field': 'reply_compliment',
                            'terms': ['thank', 'glad', 'appreciate', 'love', 'grateful', 'happy', 'welcome'],
                            'weight': 1,
                            'tip': 'Thank the customer genuinely in your compliment reply.',
                        },
                        {
                            'type': 'length_range',
                            'field': 'reply_question',
                            'min': 30,
                            'max': 240,
                            'weight': 1,
                            'tip': 'Give a helpful, concise answer (30–240 chars) with next steps.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'reply_question',
                            'terms': ['dm', 'link', 'bio', 'whatsapp', 'offer', 'price', 'book', 'message', 'free', '₹', 'rs'],
                            'weight': 1,
                            'tip': 'Answer the price/offer clearly and guide them to DM, WhatsApp, or the booking link.',
                        },
                    ],
                },
                {
                    'key': 'complaint_recovery',
                    'label': 'Complaint De-escalation',
                    'max': 35,
                    'pass_feedback': 'Textbook recovery — empathetic apology, private DM resolution, calm tone.',
                    'checks': [
                        {
                            'type': 'contains_any',
                            'field': 'reply_complaint',
                            'terms': ['sorry', 'apolog', 'regret', 'understand'],
                            'weight': 1,
                            'tip': 'Open your complaint reply with a sincere apology.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'reply_complaint',
                            'terms': ['dm', 'direct message', 'inbox', 'whatsapp', 'call', 'email', 'message us', 'number'],
                            'weight': 1,
                            'tip': 'Move personal order details to DM / WhatsApp / private message.',
                        },
                        {
                            'type': 'excludes_any',
                            'field': 'reply_complaint',
                            'terms': ['your fault', 'calm down', 'not our problem', 'shut up', 'liar'],
                            'weight': 1,
                            'tip': 'Never blame or scold a customer publicly — other shoppers are reading.',
                        },
                    ],
                },
                {
                    'key': 'eng_math',
                    'label': 'Engagement Rate Calculation',
                    'max': 20,
                    'pass_feedback': 'Exact! 450 ÷ 10,000 × 100 = 4.5%.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'eng_rate_pct',
                            'expected': 4.5,
                            'tolerance': 0.1,
                            'partial_tolerance': 0.5,
                            'weight': 1,
                            'tip': 'Check formula: 450 ÷ 10,000 × 100 = 4.5%.',
                        },
                    ],
                },
                {
                    'key': 'analytics_shift',
                    'label': 'Next-Month Optimization Decision',
                    'max': 20,
                    'pass_feedback': 'Correct — follow saves and peak timing rather than deleting feedback.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'next_month_shift',
                            'expected': 'more_carousels_7pm',
                            'weight': 1,
                            'tip': 'Double down on high-save tip carousels at 7 PM and respond politely to every complaint.',
                        },
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 06: Google Ads & Paid Search
    # ======================================================================
    {
        'slug': 'm06-account-structure-builder',
        'module_number': 6,
        'topic_title': 'How Google Ads Works',
        'order_index': 0,
        'title': 'Google Ads Account Structure & Campaign Planner',
        'lab_type': 'planner',
        'estimated_minutes': 8,
        'preview_mode': 'search_ad_preview',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '6.1 Google Ads Fundamentals',
            '6.2 Account Structure',
            '6.3 Search Campaigns',
            '6.5 Ad Groups',
            '6.13 Search, Display, Video, Shopping & App Campaigns',
        ],
        'student_task_ref': 'Module 06 Student Task — Organize 1 Campaign with Tightly Themed Ad Groups',
        'scenario_brief': (
            'Before spending a single rupee on Google Ads, {brand} needs a clean account '
            'structure. Put the hierarchy levels in order, pick the right Google campaign '
            'type for each business goal, and fix a messy "everything in one ad group" setup '
            'so ads stay tightly matched to what {audience} actually search.'
        ),
        'business_context': {
            'note': 'Simulated messy starter account audit (fictional practice data).',
            'items': [
                {'label': 'Current mistake', 'value': '1 generic ad group with 4 unrelated services'},
                {'label': 'Observed Quality Score', 'value': '3 / 10 (high CPC penalty)'},
                {'label': 'Goal', 'value': 'Capture high-intent local searchers in {city}'},
                {'label': 'Ad position factors', 'value': 'Bid × Ad & Landing Page Relevance (Ad Rank)'},
            ],
        },
        'tasks': [
            'Order the 4 levels of Google Ads account hierarchy from top to bottom.',
            'Match each marketing goal to the best Google Ads campaign type.',
            'Decide how to fix a poorly performing generic ad group.',
            'Confirm what actually determines ad position in Google Search auctions.',
        ],
        'inputs_schema': [
            {
                'id': 'hierarchy_order',
                'type': 'ordering',
                'label': 'Order the Google Ads hierarchy (highest level → lowest level)',
                'items': [
                    {'id': 'keywords_ads', 'label': 'Keywords & Responsive Search Ads'},
                    {'id': 'campaign', 'label': 'Campaign (holds budget, location & goal)'},
                    {'id': 'account', 'label': 'Account (billing, access & conversion tracking)'},
                    {'id': 'ad_group', 'label': 'Ad Group (tightly themed keyword cluster)'},
                ],
            },
            {
                'id': 'campaign_type_map',
                'type': 'mapping',
                'label': 'Match each business goal to the right Google Ads campaign type',
                'rows': [
                    {'key': 'urgent_intent', 'label': 'Capture people actively searching "near me" right now'},
                    {'key': 'ecommerce_price', 'label': 'Show product photos and prices in Google search results'},
                    {'key': 'youtube_launch', 'label': 'Launch a new product story on YouTube'},
                    {'key': 'display_retarget', 'label': 'Show reminder image banners across websites to past visitors'},
                ],
                'options': [
                    {'value': 'search', 'label': 'Search Campaign'},
                    {'value': 'shopping', 'label': 'Shopping Campaign'},
                    {'value': 'video', 'label': 'Video Campaign (YouTube)'},
                    {'value': 'display', 'label': 'Display Campaign'},
                ],
            },
            {
                'id': 'adgroup_fix',
                'type': 'single_choice',
                'label': 'A shoe store mixed running, formal, sports & kids shoes in 1 ad group with weak CTR. Best fix?',
                'options': [
                    {'value': 'split_themed', 'label': 'Split into 4 tightly themed ad groups, each with matching keywords, ad copy & landing page'},
                    {'value': 'triple_bid', 'label': 'Triple the CPC bid and keep one generic ad for every shoe type'},
                    {'value': 'turn_off_tracking', 'label': 'Turn off location targeting so the ad runs globally'},
                ],
            },
            {
                'id': 'ad_rank_rule',
                'type': 'single_choice',
                'label': 'What determines whether {brand}\'s search ad appears above a competitor?',
                'options': [
                    {'value': 'bid_and_quality', 'label': 'Both your bid AND the quality/relevance of your ad and landing page'},
                    {'value': 'highest_money_only', 'label': 'Only whoever spends the highest amount of money'},
                    {'value': 'alphabetical', 'label': 'Alphabetical order of the business name'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'search_ad_preview'},
            'criteria': [
                {
                    'key': 'account_hierarchy',
                    'label': 'Account Structure Hierarchy',
                    'max': 30,
                    'pass_feedback': 'Clean hierarchy: Account → Campaign → Ad Group → Keywords & Ads.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'hierarchy_order',
                            'expected': ['account', 'campaign', 'ad_group', 'keywords_ads'],
                            'weight': 1,
                            'tip': 'Order from broadest to most specific: Account → Campaign → Ad Group → Keywords & Ads.',
                        },
                    ],
                },
                {
                    'key': 'campaign_types',
                    'label': 'Campaign Type Selection',
                    'max': 30,
                    'pass_feedback': 'All four Google Ads campaign types matched to their job.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'campaign_type_map',
                            'expected': {
                                'urgent_intent': 'search',
                                'ecommerce_price': 'shopping',
                                'youtube_launch': 'video',
                                'display_retarget': 'display',
                            },
                            'weight': 1,
                            'tip': 'Search = active text intent; Shopping = product photo+price; Video = YouTube launch; Display = visual remarketing banners.',
                        },
                    ],
                },
                {
                    'key': 'adgroup_theme',
                    'label': 'Tight Ad Group Design',
                    'max': 20,
                    'pass_feedback': 'Correct — themed ad groups lift CTR and Quality Score.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'adgroup_fix',
                            'expected': 'split_themed',
                            'weight': 1,
                            'tip': 'Split unrelated products into separate tightly themed ad groups with matching ad copy and landing pages.',
                        },
                    ],
                },
                {
                    'key': 'auction_logic',
                    'label': 'Ad Rank / PPC Mechanics',
                    'max': 20,
                    'pass_feedback': 'Right — relevance and landing page quality beat throwing money blindly.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'ad_rank_rule',
                            'expected': 'bid_and_quality',
                            'weight': 1,
                            'tip': 'Google ranks ads using bid plus ad/landing page quality and expected CTR — not budget alone.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm06-search-intent-match-sorter',
        'module_number': 6,
        'topic_title': 'Keywords and Match Types',
        'order_index': 0,
        'title': 'Search Intent, Match-Type & Negative Keyword Sorter',
        'lab_type': 'builder',
        'estimated_minutes': 9,
        'preview_mode': 'search_ad_preview',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '6.4 Keyword Research for Ads',
            '6.12 Campaign Optimization',
        ],
        'student_task_ref': 'Module 06 Student Task — Match Types + 10 Negative Keywords Audit',
        'scenario_brief': (
            '{brand} is leaking 36% of its simulated search budget on clicks like "free '
            'download", "jobs", and "syllabus pdf". Classify keywords by the right match '
            'type (Exact, Phrase, or Broad), block irrelevant queries with negative keywords, '
            'and spot the winning optimization move from the search terms report.'
        ),
        'business_context': {
            'note': 'Simulated Search Terms Report (fictional practice data).',
            'items': [
                {'label': 'Wasted query: "free {business_type} template"', 'value': '₹1,400 spent · 0 leads'},
                {'label': 'Wasted query: "{business_type} jobs {city}"', 'value': '₹1,900 spent · 0 leads'},
                {'label': 'Winner: "best {business_type} near me"', 'value': '₹2,600 spent · 14 leads'},
                {'label': 'Match notation', 'value': '[exact] · "phrase" · broad'},
            ],
        },
        'tasks': [
            'Classify each keyword into Exact, Phrase, or Broad match based on control needed.',
            'Select ALL negative keywords that immediately stop wasted spend.',
            'Pick the highest buying-intent keyword to prioritize with tight match type.',
            'Explain the weekly Search Terms Report optimization loop.',
        ],
        'inputs_schema': [
            {
                'id': 'match_map',
                'type': 'mapping',
                'label': 'Choose the best match type for each scenario',
                'hint': 'Exact [kw] = tightest control · Phrase "kw" = contains meaning · Broad = widest discovery.',
                'rows': [
                    {'key': 'brand_exact', 'label': '[{brand} {city}] — people searching your exact brand + city'},
                    {'key': 'service_phrase', 'label': '"best {business_type} in {city}" — phrases containing this core meaning'},
                    {'key': 'discovery_broad', 'label': 'Exploratory campaign with smart bidding + conversion tracking seeking new related queries'},
                    {'key': 'urgent_exact', 'label': '[book {business_type} today] — strict high-intent booking query on a small budget'},
                ],
                'options': [
                    {'value': 'exact', 'label': 'Exact Match [keyword]'},
                    {'value': 'phrase', 'label': 'Phrase Match "keyword"'},
                    {'value': 'broad', 'label': 'Broad Match keyword'},
                ],
            },
            {
                'id': 'negative_keywords',
                'type': 'checklist',
                'label': 'Block ALL irrelevant negative keywords to protect {brand}\'s budget',
                'items': [
                    {'id': 'free', 'label': 'free'},
                    {'id': 'jobs', 'label': 'jobs'},
                    {'id': 'pdf', 'label': 'pdf / syllabus'},
                    {'id': 'salary', 'label': 'salary'},
                    {'id': 'diy', 'label': 'diy tutorial'},
                    {'id': 'book_now', 'label': 'book now'},
                    {'id': 'city_near_me', 'label': 'near me'},
                ],
            },
            {
                'id': 'buying_intent_pick',
                'type': 'single_choice',
                'label': 'Which query shows the highest immediate buying intent?',
                'options': [
                    {'value': 'pricing_near_me', 'label': '"{business_type} pricing & trial offer {city}"'},
                    {'value': 'what_is', 'label': '"what is the history of {business_type}"'},
                    {'value': 'memes', 'label': '"funny {business_type} memes instagram"'},
                ],
            },
            {
                'id': 'weekly_opt_habit',
                'type': 'single_choice',
                'label': 'After launching, what weekly report reveals irrelevant searches you actually paid for?',
                'options': [
                    {'value': 'search_terms', 'label': 'The Search Terms Report — then add irrelevant queries as negative keywords'},
                    {'value': 'billing_pdf', 'label': 'Only reading the monthly invoice total'},
                    {'value': 'random_pause', 'label': 'Pausing your highest-converting keyword every Monday'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'search_ad_preview'},
            'criteria': [
                {
                    'key': 'match_types',
                    'label': 'Keyword Match-Type Control',
                    'max': 35,
                    'pass_feedback': 'Accurate use of Exact, Phrase, and Broad match control.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'match_map',
                            'expected': {
                                'brand_exact': 'exact',
                                'service_phrase': 'phrase',
                                'discovery_broad': 'broad',
                                'urgent_exact': 'exact',
                            },
                            'weight': 1,
                            'tip': 'Use Exact for brand & strict high-intent queries on tight budgets, Phrase for meaningful variations, and Broad only with smart bidding + conversion tracking.',
                        },
                    ],
                },
                {
                    'key': 'negative_kws',
                    'label': 'Negative Keyword Filtering',
                    'max': 35,
                    'pass_feedback': 'Blocked every budget-draining query while keeping buyer terms live!',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'negative_keywords',
                            'good': ['free', 'jobs', 'pdf', 'salary', 'diy'],
                            'bad': ['book_now', 'city_near_me'],
                            'weight': 1,
                            'tip': 'Block free, jobs, pdf/syllabus, salary, and DIY queries — NEVER block "book now" or "near me"!',
                        },
                    ],
                },
                {
                    'key': 'intent_and_opt',
                    'label': 'Buying Intent & Weekly Optimization',
                    'max': 30,
                    'pass_feedback': 'Sharp focus on transactional intent and weekly Search Terms audits.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'buying_intent_pick',
                            'expected': 'pricing_near_me',
                            'weight': 1,
                            'tip': 'Queries containing pricing, offer, and city signal ready-to-buy intent.',
                        },
                        {
                            'type': 'equals',
                            'field': 'weekly_opt_habit',
                            'expected': 'search_terms',
                            'weight': 1,
                            'tip': 'Check the Search Terms Report weekly to catch wasted queries and grow your negative keyword list.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm06-rsa-headline-copy-lab',
        'module_number': 6,
        'topic_title': 'Writing Search Ads',
        'order_index': 0,
        'title': 'Responsive Search Ad (RSA) Copy & Assets Lab',
        'lab_type': 'writer',
        'estimated_minutes': 10,
        'preview_mode': 'search_ad_preview',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '6.6 Responsive Search Ads (RSA)',
            '6.7 Assets (Ad Extensions)',
        ],
        'student_task_ref': 'Module 06 Student Task — RSA Headlines (≤30 chars), Descriptions (≤90 chars) & Assets',
        'scenario_brief': (
            'Write a live Responsive Search Ad preview for {brand} in {city}. Follow Google '
            'Ads strict character limits: every headline ≤ 30 characters and every description '
            '≤ 90 characters. Vary your headlines across keyword match, benefit, offer/price, '
            'and CTA — then pick high-value Ad Assets (extensions) to expand screen space.'
        ),
        'business_context': {
            'note': 'Simulated Google RSA limits & guidelines (fictional practice data).',
            'items': [
                {'label': 'Headline limit', 'value': 'Max 30 characters each (distinct ideas)'},
                {'label': 'Description limit', 'value': 'Max 90 characters each'},
                {'label': 'Core offer', 'value': '{offer}'},
                {'label': 'Price range', 'value': '{price_range}'},
            ],
        },
        'tasks': [
            'Write 10 DISTINCT headlines (each 8–30 chars): keyword, benefit, offer, proof, CTA and more angles.',
            'Write 4 compelling descriptions (each 40–90 chars) with a clear offer and action verb.',
            'Pin your keyword headline to position 1 and your CTA headline to position 2.',
            'Write 2 sitelinks and 2 callouts (each ≤ 25 chars), pick a display path, and select helpful ad assets.',
        ],
        'inputs_schema': [
            {
                'id': 'headline_1',
                'type': 'text',
                'label': 'Headline 1 — Keyword / Brand (≤ 30 chars)',
                'placeholder': 'e.g. {brand} | {city}',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_2',
                'type': 'text',
                'label': 'Headline 2 — Key Benefit / Proof (≤ 30 chars)',
                'placeholder': 'e.g. Rated 4.9★ by Locals',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_3',
                'type': 'text',
                'label': 'Headline 3 — Offer / Price (≤ 30 chars)',
                'placeholder': 'e.g. Save 20% — Free Trial',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_4',
                'type': 'text',
                'label': 'Headline 4 — Action CTA (≤ 30 chars)',
                'placeholder': 'e.g. Book Your Slot Today',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_5',
                'type': 'text',
                'label': 'Headline 5 — Trust / Proof (≤ 30 chars)',
                'placeholder': 'Distinct angle, max 30 chars',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_6',
                'type': 'text',
                'label': 'Headline 6 — Location / Near Me (≤ 30 chars)',
                'placeholder': 'Distinct angle, max 30 chars',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_7',
                'type': 'text',
                'label': 'Headline 7 — Price Anchor (≤ 30 chars)',
                'placeholder': 'Distinct angle, max 30 chars',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_8',
                'type': 'text',
                'label': 'Headline 8 — Urgency (≤ 30 chars)',
                'placeholder': 'Distinct angle, max 30 chars',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_9',
                'type': 'text',
                'label': 'Headline 9 — Audience (≤ 30 chars)',
                'placeholder': 'Distinct angle, max 30 chars',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'headline_10',
                'type': 'text',
                'label': 'Headline 10 — Differentiator (≤ 30 chars)',
                'placeholder': 'Distinct angle, max 30 chars',
                'minChars': 8,
                'maxChars': 30,
            },
            {
                'id': 'display_path',
                'type': 'text',
                'label': 'Display URL path (short, lowercase)',
                'placeholder': 'e.g. free-trial',
                'minChars': 4,
                'maxChars': 25,
            },
            {
                'id': 'description_1',
                'type': 'textarea',
                'label': 'Description 1 (40–90 chars)',
                'hint': 'Highlight the outcome, {city} relevance, and key differentiator.',
                'rows': 2,
                'placeholder': 'Top-rated local option in {city} for {audience}. Transparent pricing & fast support.',
                'minChars': 40,
                'maxChars': 90,
            },
            {
                'id': 'description_2',
                'type': 'textarea',
                'label': 'Description 2 — Offer & CTA (40–90 chars)',
                'rows': 2,
                'placeholder': 'Claim {offer} this week. Book online in 30 seconds or call us today!',
                'minChars': 40,
                'maxChars': 90,
            },
            {
                'id': 'description_3',
                'type': 'textarea',
                'label': 'Description 3 — Proof / Trust (40–90 chars)',
                'rows': 2,
                'placeholder': 'Reviews, ratings or guarantees that reduce risk for {audience}.',
                'minChars': 40,
                'maxChars': 90,
            },
            {
                'id': 'description_4',
                'type': 'textarea',
                'label': 'Description 4 — Location / Urgency (40–90 chars)',
                'rows': 2,
                'placeholder': 'Serving {city} today — limited slots, book before they fill.',
                'minChars': 40,
                'maxChars': 90,
            },
            {
                'id': 'pin_position_1',
                'type': 'single_choice',
                'label': 'Pin which headline to position 1 (always shows first)?',
                'options': [
                    {'value': 'headline_1', 'label': 'Headline 1 — Keyword / Brand'},
                    {'value': 'headline_3', 'label': 'Headline 3 — Offer / Price'},
                    {'value': 'headline_4', 'label': 'Headline 4 — Action CTA'},
                    {'value': 'none', 'label': 'Do not pin anything'},
                ],
            },
            {
                'id': 'pin_position_2',
                'type': 'single_choice',
                'label': 'Pin which headline to position 2?',
                'options': [
                    {'value': 'headline_4', 'label': 'Headline 4 — Action CTA'},
                    {'value': 'headline_2', 'label': 'Headline 2 — Key Benefit / Proof'},
                    {'value': 'headline_1', 'label': 'Headline 1 — Keyword / Brand'},
                    {'value': 'none', 'label': 'Do not pin anything'},
                ],
            },
            {
                'id': 'sitelink_1',
                'type': 'text',
                'label': 'Sitelink 1 text (≤ 25 chars)',
                'placeholder': 'e.g. View Pricing',
                'minChars': 4,
                'maxChars': 25,
            },
            {
                'id': 'sitelink_2',
                'type': 'text',
                'label': 'Sitelink 2 text (≤ 25 chars)',
                'placeholder': 'e.g. Read Reviews',
                'minChars': 4,
                'maxChars': 25,
            },
            {
                'id': 'callout_1',
                'type': 'text',
                'label': 'Callout 1 text (≤ 25 chars)',
                'placeholder': 'e.g. Free Trial',
                'minChars': 4,
                'maxChars': 25,
            },
            {
                'id': 'callout_2',
                'type': 'text',
                'label': 'Callout 2 text (≤ 25 chars)',
                'placeholder': 'e.g. Open All Days',
                'minChars': 4,
                'maxChars': 25,
            },
            {
                'id': 'ad_assets',
                'type': 'checklist',
                'label': 'Select ALL helpful Google Ads Assets (extensions) for a local business',
                'items': [
                    {'id': 'sitelinks', 'label': 'Sitelinks (Pricing, Reviews, Offers, Contact)'},
                    {'id': 'callouts', 'label': 'Callouts (Free Trial, Open Daily, Trusted Locally)'},
                    {'id': 'call_asset', 'label': 'Call asset (tap-to-call button on mobile)'},
                    {'id': 'location_asset', 'label': 'Location asset (maps address & directions)'},
                    {'id': 'fake_badge', 'label': 'Fake "#1 by Government" claim without proof'},
                    {'id': 'competitor_phone', 'label': 'Competitor phone number'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'search_ad_preview'},
            'criteria': [
                {
                    'key': 'headline_limits',
                    'label': 'Core Headlines Within 30-Char Limit',
                    'max': 20,
                    'pass_feedback': 'Every headline fits cleanly inside Google\'s 30-character limit.',
                    'checks': [
                        {'type': 'length_range', 'field': 'headline_1', 'min': 8, 'max': 30, 'weight': 1, 'tip': 'Keep Headline 1 between 8 and 30 characters.'},
                        {'type': 'length_range', 'field': 'headline_2', 'min': 8, 'max': 30, 'weight': 1, 'tip': 'Keep Headline 2 between 8 and 30 characters.'},
                        {'type': 'length_range', 'field': 'headline_3', 'min': 8, 'max': 30, 'weight': 1, 'tip': 'Keep Headline 3 between 8 and 30 characters.'},
                        {'type': 'length_range', 'field': 'headline_4', 'min': 8, 'max': 30, 'weight': 1, 'tip': 'Keep Headline 4 between 8 and 30 characters.'},
                    ],
                },
                {
                    'key': 'headline_variety',
                    'label': 'Headline Distinctness & CTA',
                    'max': 15,
                    'pass_feedback': 'Distinct headline mix with strong action CTA.',
                    'checks': [
                        {
                            'type': 'distinct_fields',
                            'fields': ['headline_1', 'headline_2', 'headline_3', 'headline_4'],
                            'min_chars': 8,
                            'weight': 1,
                            'tip': 'Make all 4 headlines unique — Google RSA needs varied angles to test.',
                        },
                        {
                            'type': 'contains_any',
                            'field': 'headline_4',
                            'terms': ['book', 'call', 'get', 'claim', 'try', 'start', 'visit', 'order', 'shop', 'check', 'free', 'today', 'now'],
                            'weight': 1,
                            'tip': 'Include an action verb in Headline 4 (Book, Call, Claim, Try, Start, Order).',
                        },
                    ],
                },
                {
                    'key': 'descriptions',
                    'label': 'Descriptions Within 90-Char Limit',
                    'max': 20,
                    'pass_feedback': 'Crisp, persuasive descriptions under 90 characters each.',
                    'checks': [
                        {'type': 'length_range', 'field': 'description_1', 'min': 40, 'max': 90, 'weight': 1, 'tip': 'Keep Description 1 between 40 and 90 characters.'},
                        {'type': 'length_range', 'field': 'description_2', 'min': 40, 'max': 90, 'weight': 1, 'tip': 'Keep Description 2 between 40 and 90 characters.'},
                        {'type': 'length_range', 'field': 'description_3', 'min': 40, 'max': 90, 'weight': 1, 'tip': 'Keep Description 3 between 40 and 90 characters.'},
                        {'type': 'length_range', 'field': 'description_4', 'min': 40, 'max': 90, 'weight': 1, 'tip': 'Keep Description 4 between 40 and 90 characters.'},
                        {
                            'type': 'contains_any',
                            'field': 'description_2',
                            'terms': ['book', 'claim', 'call', 'get', 'try', 'start', 'visit', 'free', 'today', 'offer', 'save', 'order'],
                            'weight': 1,
                            'tip': 'End Description 2 with a clear offer or action CTA.',
                        },
                    ],
                },
                {
                    'key': 'extra_headlines',
                    'label': 'Full RSA: 10 Distinct Headlines',
                    'max': 15,
                    'pass_feedback': 'Full 10-headline RSA with distinct angles for Google to test.',
                    'checks': [
                        {
                            'type': 'field_count_filled',
                            'fields': ['headline_5', 'headline_6', 'headline_7', 'headline_8', 'headline_9', 'headline_10'],
                            'min_chars': 8,
                            'weight': 1,
                            'tip': 'Fill Headlines 5–10 (8–30 chars each) — a full RSA gives Google 10 headlines to combine.',
                        },
                        {
                            'type': 'distinct_fields',
                            'fields': ['headline_1', 'headline_2', 'headline_3', 'headline_4', 'headline_5', 'headline_6', 'headline_7', 'headline_8', 'headline_9', 'headline_10'],
                            'min_chars': 8,
                            'weight': 1,
                            'tip': 'Make all 10 headlines distinct — duplicates waste RSA combinations.',
                        },
                    ],
                },
                {
                    'key': 'pinning_and_asset_text',
                    'label': 'Pinning + Sitelink/Callout Copy',
                    'max': 15,
                    'pass_feedback': 'Keyword headline pinned first, CTA second, with crisp sitelinks and callouts.',
                    'checks': [
                        {'type': 'equals', 'field': 'pin_position_1', 'expected': 'headline_1', 'weight': 1, 'tip': 'Pin Headline 1 (keyword/brand) to position 1 so the ad always matches the search.'},
                        {'type': 'equals', 'field': 'pin_position_2', 'expected': 'headline_4', 'weight': 1, 'tip': 'Pin Headline 4 (CTA) to position 2 so the action is always visible.'},
                        {'type': 'length_range', 'field': 'sitelink_1', 'min': 4, 'max': 25, 'weight': 1, 'tip': 'Sitelink 1 must be 4–25 characters.'},
                        {'type': 'length_range', 'field': 'sitelink_2', 'min': 4, 'max': 25, 'weight': 1, 'tip': 'Sitelink 2 must be 4–25 characters.'},
                        {'type': 'length_range', 'field': 'callout_1', 'min': 4, 'max': 25, 'weight': 1, 'tip': 'Callout 1 must be 4–25 characters.'},
                        {'type': 'length_range', 'field': 'callout_2', 'min': 4, 'max': 25, 'weight': 1, 'tip': 'Callout 2 must be 4–25 characters.'},
                    ],
                },
                {
                    'key': 'ad_assets_pick',
                    'label': 'Ad Assets / Extensions Selection',
                    'max': 15,
                    'pass_feedback': 'Great — sitelinks, callouts, call and location assets lift CTR.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'ad_assets',
                            'good': ['sitelinks', 'callouts', 'call_asset', 'location_asset'],
                            'bad': ['fake_badge', 'competitor_phone'],
                            'weight': 1,
                            'tip': 'Enable Sitelinks, Callouts, Call asset, and Location asset — avoid misleading claims or competitor details.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm06-bidding-budget-allocator',
        'module_number': 6,
        'topic_title': 'Budgets, Bidding and Conversions',
        'order_index': 0,
        'title': 'Budget, Bidding & Conversion Calculator Lab',
        'lab_type': 'allocator',
        'estimated_minutes': 9,
        'preview_mode': 'channel_alloc',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '6.8 Bidding Strategies',
            '6.9 Budget Planning',
            '6.10 Conversion Tracking',
            '6.11 Remarketing',
        ],
        'student_task_ref': 'Module 06 Student Task — ₹20,000/mo Forecast, Bidding Strategy & Conversion Action',
        'scenario_brief': (
            '{brand} has a ₹20,000/month starter Google Ads budget. Forecast expected clicks, '
            'leads, and cost per lead (CPL) using the module formula, allocate the ₹20,000 '
            'budget across search buckets, choose the right bidding progression, and pick '
            'the conversion action to track — then graduate to the full Google Ads capstone simulator!'
        ),
        'business_context': {
            'note': 'Simulated starter budget forecast (fictional practice data).',
            'capstonePath': '/simulate/google-ads',
            'capstoneLabel': 'Open full Google Ads Capstone Simulator',
            'items': [
                {'label': 'Monthly starter budget', 'value': '₹20,000'},
                {'label': 'Assumed average CPC', 'value': '₹20 / click'},
                {'label': 'Landing page conversion rate', 'value': '5%'},
                {'label': 'Lead formula', 'value': 'Budget ÷ CPC × Conversion Rate'},
            ],
        },
        'tasks': [
            'Calculate expected clicks, expected leads, and CPL (₹ per lead) for ₹20,000 at ₹20 CPC and 5% CVR.',
            'Allocate 100% of the ₹20,000 budget across High-Intent Search, Brand, Remarketing, and Competitor/Broad.',
            'Choose the safest bidding strategy progression for a brand-new account.',
            'Pick the highest-value conversion action to import into Google Ads.',
        ],
        'inputs_schema': [
            {
                'id': 'expected_clicks',
                'type': 'number',
                'label': 'Expected monthly clicks (₹20,000 ÷ ₹20 CPC)',
                'unit': 'clicks',
                'min': 0,
                'max': 100000,
                'step': 1,
            },
            {
                'id': 'expected_leads',
                'type': 'number',
                'label': 'Expected monthly leads (clicks × 5% CVR)',
                'unit': 'leads',
                'min': 0,
                'max': 10000,
                'step': 1,
            },
            {
                'id': 'expected_cpl',
                'type': 'number',
                'label': 'Expected Cost Per Lead / CPL (₹20,000 ÷ expected leads)',
                'unit': '₹',
                'min': 0,
                'max': 50000,
                'step': 1,
            },
            {
                'id': 'channel_split',
                'type': 'allocation',
                'label': 'Allocate ₹20,000 Google Ads budget across buckets (100%)',
                'hint': 'Concentrate on High-Intent Search (50–70%), keep Brand lean (10–20%), add Remarketing (15–25%), limit Competitor/Broad (0–10%).',
                'target': 100,
                'defaults': {'high_intent_search': 25, 'brand_search': 25, 'display_remarketing': 25, 'competitor_broad': 25},
                'channels': [
                    {'key': 'high_intent_search', 'label': 'High-Intent Local Search (Phrase/Exact)'},
                    {'key': 'brand_search', 'label': 'Brand Name Protection Search'},
                    {'key': 'display_remarketing', 'label': 'Remarketing (past site visitors)'},
                    {'key': 'competitor_broad', 'label': 'Competitor / Broad Test Keywords'},
                ],
            },
            {
                'id': 'bidding_choice',
                'type': 'single_choice',
                'label': 'Which bidding progression is smartest for a brand-new Google Ads account with zero conversion history?',
                'options': [
                    {'value': 'clicks_then_tcpa', 'label': 'Start with Maximize Clicks / Manual CPC to gather 30–50 tracked conversions, then switch to Target CPA'},
                    {'value': 'immediate_troas', 'label': 'Start immediately with Target ROAS on day 1 with no conversion tag installed'},
                    {'value': 'max_bid_blind', 'label': 'Raise max CPC bid to the maximum every morning without checking leads'},
                ],
            },
            {
                'id': 'conversion_action',
                'type': 'single_choice',
                'label': 'Which action should {brand} track as its PRIMARY conversion via Google tag / GA4?',
                'options': [
                    {'value': 'real_leads_calls', 'label': 'Completed enquiry form, booked trial, purchase, or verified WhatsApp/call click'},
                    {'value': 'homepage_scroll', 'label': 'Anyone who scrolled 5% down the homepage'},
                    {'value': 'ad_impression', 'label': 'Anyone who simply saw the ad without clicking'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'channel_alloc', 'budget': 20000},
            'criteria': [
                {
                    'key': 'budget_math',
                    'label': 'Clicks, Leads & CPL Forecast Math',
                    'max': 35,
                    'pass_feedback': 'Exact math! 1,000 clicks → 50 leads → ₹400 per lead.',
                    'checks': [
                        {
                            'type': 'number_tolerance',
                            'field': 'expected_clicks',
                            'expected': 1000,
                            'tolerance': 10,
                            'partial_tolerance': 100,
                            'weight': 1,
                            'tip': 'Clicks = ₹20,000 ÷ ₹20 CPC = 1,000 clicks.',
                        },
                        {
                            'type': 'number_tolerance',
                            'field': 'expected_leads',
                            'expected': 50,
                            'tolerance': 1,
                            'partial_tolerance': 8,
                            'weight': 1,
                            'tip': 'Leads = 1,000 clicks × 5% = 50 leads.',
                        },
                        {
                            'type': 'number_tolerance',
                            'field': 'expected_cpl',
                            'expected': 400,
                            'tolerance': 5,
                            'partial_tolerance': 40,
                            'weight': 1,
                            'tip': 'CPL = ₹20,000 ÷ 50 leads = ₹400 per lead.',
                        },
                    ],
                },
                {
                    'key': 'budget_split',
                    'label': '₹20,000 Campaign Split (100%)',
                    'max': 35,
                    'pass_feedback': 'Disciplined starter split focused on high-intent clicks + remarketing.',
                    'checks': [
                        {
                            'type': 'allocation_sum',
                            'field': 'channel_split',
                            'target': 100,
                            'tolerance': 1,
                            'weight': 1,
                            'tip': 'Your Google Ads budget split must sum to 100%.',
                        },
                        {
                            'type': 'allocation_targets',
                            'field': 'channel_split',
                            'ranges': {
                                'high_intent_search': [50, 70],
                                'brand_search': [10, 20],
                                'display_remarketing': [15, 25],
                                'competitor_broad': [0, 10],
                            },
                            'weight': 2,
                            'tip': 'Put 50–70% in High-Intent Search, 10–20% in Brand, 15–25% in Remarketing, and cap Competitor/Broad at 0–10%.',
                        },
                    ],
                },
                {
                    'key': 'bidding_strategy',
                    'label': 'Bidding Strategy Progression',
                    'max': 15,
                    'pass_feedback': 'Smart — earn conversion data before handing control to Target CPA.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'bidding_choice',
                            'expected': 'clicks_then_tcpa',
                            'weight': 1,
                            'tip': 'Start simple (Max Clicks / Manual CPC), collect 30–50 tracked conversions, then switch to Target CPA.',
                        },
                    ],
                },
                {
                    'key': 'conversion_tracking',
                    'label': 'Primary Conversion Tracking',
                    'max': 15,
                    'pass_feedback': 'Correct — track real enquiries, bookings, purchases, and calls.',
                    'checks': [
                        {
                            'type': 'equals',
                            'field': 'conversion_action',
                            'expected': 'real_leads_calls',
                            'weight': 1,
                            'tip': 'Track real business actions (form submits, bookings, purchases, calls), not impressions or tiny scrolls.',
                        },
                    ],
                },
            ],
        },
    },
]
