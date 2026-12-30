"""Original draft Topic Simulator Labs for Modules 07–09.

Draft status: pending trainer verification.
All scenarios, metrics, audiences, email stats, GA4 funnel numbers and
benchmarks are fictional / simulated practice data. Every lab personalizes
to the student's practice brand via safe placeholders ({brand}, {business_type},
{city}, {audience}, {offer}, {price_range}).

Mapped to the Student Learning Guide:
- Module 07 (Meta Ads & Social Media Advertising): subtopics 7.1–7.14 +
  Student Task (Design a Meta Ads Lead Campaign, ₹15,000/month)
- Module 08 (Email, WhatsApp & Lead Marketing): subtopics 8.1–8.13 +
  Student Task (Build a Lead Nurturing Journey)
- Module 09 (GA4 & Marketing Analytics): subtopics 9.1–9.15 +
  Student Task (Analyse Real Data in the GA4 Demo Account, UTMs & ROI/ROAS)
"""

LABS_07_09 = [
    # ======================================================================
    # MODULE 07: Meta Ads & Social Media Advertising
    # ======================================================================
    {
        'slug': 'm07-campaign-structure-objective',
        'module_number': 7,
        'topic_title': 'Meta Ads Manager Tour',
        'order_index': 0,
        'title': 'Meta Ads Manager Structure & Objective Planner',
        'lab_type': 'planner',
        'estimated_minutes': 8,
        'preview_mode': 'meta_ad_preview',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '7.1 Meta Ads Manager',
            '7.2 Campaign Structure',
            '7.3 Campaign Objectives',
            '7.4 Facebook Advertising',
            '7.5 Instagram Advertising',
        ],
        'student_task_ref': 'Module 07 Student Task — Step 1: Structure & Campaign Objective',
        'scenario_brief': (
            '{brand} ({business_type} in {city}) has been tapping "Boost Post" on Instagram '
            'and getting random likes with almost no enquiries from {audience}. Rebuild the '
            'setup inside Meta Ads Manager: order the 3 campaign levels correctly, match each '
            'business goal to its true Meta objective, pick native Facebook vs Instagram '
            'placements, and explain why Ads Manager gives better control.'
        ),
        'business_context': {
            'note': 'Simulated account audit snapshot (fictional practice data).',
            'items': [
                {'label': 'Current habit', 'value': 'Pressing "Boost Post" on Instagram'},
                {'label': 'Last 30 days spend', 'value': '₹6,000'},
                {'label': 'Enquiries received', 'value': '4 (₹1,500 cost/lead)'},
                {'label': 'Target audience', 'value': '{audience} in {city}'},
                {'label': 'Offer to promote', 'value': '{offer}'},
            ],
        },
        'tasks': [
            'Put the 3 Meta Ads Manager hierarchy levels in top-to-bottom order.',
            'Match each {brand} business goal to the right Meta campaign objective.',
            'Select the placements that fit visual discovery AND local service intent.',
            'Write a 1–2 sentence reason why Ads Manager beats "Boost Post" for {brand}.',
        ],
        'inputs_schema': [
            {
                'id': 'hierarchy_order',
                'type': 'ordering',
                'label': 'Order the 3 Meta Ads Manager levels from top to bottom',
                'hint': 'Start with the level where you choose the objective, end with the creative.',
                'items': [
                    {'id': 'ad', 'label': 'Ad — creative image/video, primary text, headline, CTA'},
                    {'id': 'campaign', 'label': 'Campaign — choose the business objective'},
                    {'id': 'ad_set', 'label': 'Ad Set — audience, budget, schedule & placements'},
                ],
            },
            {
                'id': 'objective_map',
                'type': 'mapping',
                'label': 'Match each {brand} goal to the best Meta Ads objective',
                'rows': [
                    {'key': 'instant_form', 'label': 'Collect enquiries via instant form for {offer}'},
                    {'key': 'blog_visits', 'label': 'Send curious readers to a helpful guide on your site'},
                    {'key': 'store_launch', 'label': 'Reach the maximum number of people in {city} for a grand opening'},
                    {'key': 'online_orders', 'label': 'Drive direct checkout purchases on your website'},
                ],
                'options': [
                    {'value': 'awareness', 'label': 'Awareness'},
                    {'value': 'traffic', 'label': 'Traffic'},
                    {'value': 'engagement', 'label': 'Engagement'},
                    {'value': 'leads', 'label': 'Leads'},
                    {'value': 'sales', 'label': 'Sales'},
                ],
            },
            {
                'id': 'placements',
                'type': 'multi_choice',
                'label': 'Select the strongest Facebook & Instagram placements to test first',
                'hint': 'Choose 3 placements suited to mobile vertical creative and local feeds.',
                'maxSelections': 4,
                'options': [
                    {'value': 'ig_reels', 'label': 'Instagram Reels (9:16 vertical native video)'},
                    {'value': 'fb_feed', 'label': 'Facebook Feed (strong for local & 30+ audiences)'},
                    {'value': 'ig_stories', 'label': 'Instagram Stories (fast swipe-up / tap CTA)'},
                    {'value': 'desktop_right_col', 'label': 'Desktop Right Column only (tiny static box)'},
                    {'value': 'audience_network_games', 'label': 'Audience Network mobile game pop-ups only'},
                ],
            },
            {
                'id': 'ads_manager_reason',
                'type': 'textarea',
                'label': 'Why should {brand} use Meta Ads Manager instead of "Boost Post"?',
                'hint': 'Mention {brand}, objectives/audiences, testing or reporting control.',
                'placeholder': 'e.g. Meta Ads Manager lets {brand} choose the Leads objective, split-test audiences, control placements, and track cost per lead instead of chasing cheap likes.',
                'rows': 3,
                'minChars': 40,
                'maxChars': 260,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'meta_ad_preview', 'mode': 'structure', 'budget': 15000},
            'criteria': [
                {
                    'key': 'hierarchy',
                    'label': '3-Level Campaign Structure',
                    'max': 25,
                    'pass_feedback': 'Clean Campaign → Ad Set → Ad structure — ready for structured testing.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'hierarchy_order',
                            'expected': ['campaign', 'ad_set', 'ad'],
                            'tip': 'Order levels top-to-bottom: Campaign (objective) → Ad Set (audience, budget, placements) → Ad (creative).',
                        },
                    ],
                },
                {
                    'key': 'objectives',
                    'label': 'Campaign Objective Mapping',
                    'max': 30,
                    'pass_feedback': 'Every goal is aligned to the exact objective Meta optimizes for.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'objective_map',
                            'expected': {
                                'instant_form': 'leads',
                                'blog_visits': 'traffic',
                                'store_launch': 'awareness',
                                'online_orders': 'sales',
                            },
                            'tip': 'Match goal to optimization: instant form = Leads, guide visits = Traffic, grand opening reach = Awareness, checkout = Sales.',
                        },
                    ],
                },
                {
                    'key': 'placements',
                    'label': 'Facebook & Instagram Placement Fit',
                    'max': 20,
                    'pass_feedback': 'Good mix of native Instagram vertical formats and Facebook local reach.',
                    'checks': [
                        {
                            'type': 'multi_match',
                            'field': 'placements',
                            'expected': ['ig_reels', 'fb_feed', 'ig_stories'],
                            'bad': ['desktop_right_col', 'audience_network_games'],
                            'max_picks': 3,
                            'tip': 'Prioritise Instagram Reels, Instagram Stories, and Facebook Feed over right-column or game pop-ups.',
                        },
                    ],
                },
                {
                    'key': 'reasoning',
                    'label': 'Ads Manager Advantage Note',
                    'max': 25,
                    'pass_feedback': 'Clear explanation linking Ads Manager control to real business results.',
                    'checks': [
                        {'type': 'length_range', 'field': 'ads_manager_reason', 'min': 40, 'max': 260, 'weight': 1, 'tip': 'Write 1–2 concise sentences (40–260 chars).'},
                        {'type': 'contains_brand', 'field': 'ads_manager_reason', 'weight': 1, 'tip': 'Mention {brand} in your Ads Manager justification.'},
                        {'type': 'contains_any', 'field': 'ads_manager_reason', 'terms': ['objective', 'audience', 'test', 'report', 'pixel', 'lead', 'placement', 'control'], 'min_hits': 2, 'weight': 2, 'tip': 'Reference at least 2 controls like objective, audience, testing, placements, or reporting.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm07-audience-builder',
        'module_number': 7,
        'topic_title': 'Audiences and Targeting',
        'order_index': 0,
        'title': 'Meta Audience & Retargeting Builder',
        'lab_type': 'builder',
        'estimated_minutes': 9,
        'preview_mode': 'meta_ad_preview',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '7.6 Audience Targeting',
            '7.7 Custom Audiences',
            '7.8 Lookalike Audiences',
            '7.9 Retargeting',
        ],
        'student_task_ref': 'Module 07 Student Task — Step 2: 3 Ad Sets (Cold, Lookalike, Retargeting)',
        'scenario_brief': (
            '{brand} ({business_type} in {city}) wants to stop wasting budget on overly narrow '
            'or unrelated cold clicks. Build the 3-tier Meta audience funnel for {audience}: '
            'classify cold, custom, lookalike, and retargeting sources, pick the best Lookalike '
            'percentage and retargeting window, and write a warm retargeting message that '
            'removes the buyer\'s final doubt.'
        ),
        'business_context': {
            'note': 'Simulated pixel & CRM pool sizes (fictional practice data).',
            'items': [
                {'label': 'City target radius', 'value': '{city} (+10 km)'},
                {'label': 'Past customer list', 'value': '1,400 verified phone/email rows'},
                {'label': 'Website visitors (30d)', 'value': '4,800 tracked via Pixel'},
                {'label': 'IG/FB engagers (60d)', 'value': '9,200 warm profiles'},
                {'label': 'Abandoned enquiries (7d)', 'value': '310 high-intent users'},
            ],
        },
        'tasks': [
            'Classify each audience source as Core (Cold), Custom (Warm), Lookalike, or Retargeting.',
            'Choose the tightest, highest-similarity Lookalike size for an initial cold test.',
            'Select the best retargeting lookback window for high-intent form/cart abandoners.',
            'Write a warm retargeting hook addressing hesitation for {brand} ({offer}).',
            'Choose the smartest testing rule when comparing Core interests vs Advantage+.',
        ],
        'inputs_schema': [
            {
                'id': 'audience_map',
                'type': 'mapping',
                'label': 'Classify each Meta Ads audience source',
                'rows': [
                    {'key': 'city_interests', 'label': 'Ages 22–40 in {city} interested in {business_type} lifestyle'},
                    {'key': 'past_buyers', 'label': 'Uploaded customer list of 1,400 past buyers'},
                    {'key': 'similar_buyers', 'label': 'New strangers sharing traits with your top repeat buyers'},
                    {'key': 'abandoned_7d', 'label': 'People who opened the lead form / cart in the last 7 days but did not finish'},
                ],
                'options': [
                    {'value': 'core', 'label': 'Core / Interest (Cold)'},
                    {'value': 'custom', 'label': 'Custom Audience (Warm)'},
                    {'value': 'lookalike', 'label': 'Lookalike Audience'},
                    {'value': 'retargeting', 'label': 'Retargeting Audience'},
                ],
            },
            {
                'id': 'lookalike_pct',
                'type': 'single_choice',
                'label': 'Which Lookalike size is most similar to {brand}\'s best customers?',
                'options': [
                    {'value': '1pct', 'label': '1% Lookalike — smallest, closest match to best buyers'},
                    {'value': '10pct', 'label': '10% Lookalike — broadest reach, weakest similarity'},
                    {'value': 'random_country', 'label': 'No source audience — target every city randomly'},
                ],
            },
            {
                'id': 'retargeting_window',
                'type': 'single_choice',
                'label': 'Which retargeting window fits high-intent visitors who started {offer}?',
                'options': [
                    {'value': '7_14d', 'label': '7–14 days with social proof, FAQ, or reminder offer'},
                    {'value': '365d_spam', 'label': '365 days showing the exact same "Buy now!" banner 6 times/day'},
                    {'value': 'cold_only', 'label': 'Exclude warm visitors completely so they never see ads again'},
                ],
            },
            {
                'id': 'retargeting_angle',
                'type': 'textarea',
                'label': 'Write a short retargeting message that removes a buyer\'s last doubt',
                'hint': 'Include reassurance (review, FAQ, guarantee, limited offer) + mention {brand} or {offer}.',
                'placeholder': 'e.g. Still deciding about {brand}? Rated 4.8★ by locals in {city}. Book this week and enjoy {offer} — zero obligation.',
                'rows': 3,
                'minChars': 35,
                'maxChars': 220,
            },
            {
                'id': 'adv_plus_rule',
                'type': 'single_choice',
                'label': 'How should {brand} compare Interest targeting vs Advantage+ audience?',
                'options': [
                    {'value': 'split_compare', 'label': 'Test both with the same creative for a week and compare cost per lead'},
                    {'value': 'stack_20', 'label': 'Stack 20 random interests to make the audience tiny and expensive'},
                    {'value': 'change_hourly', 'label': 'Turn Advantage+ on and off every 4 hours before learning completes'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'meta_ad_preview', 'mode': 'audience', 'budget': 15000},
            'criteria': [
                {
                    'key': 'classification',
                    'label': 'Cold / Custom / Lookalike / Retargeting Classification',
                    'max': 30,
                    'pass_feedback': 'Every audience source is mapped cleanly across the full Meta funnel.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'audience_map',
                            'expected': {
                                'city_interests': 'core',
                                'past_buyers': 'custom',
                                'similar_buyers': 'lookalike',
                                'abandoned_7d': 'retargeting',
                            },
                            'tip': 'City interests = Core, uploaded buyer list = Custom, similar new users = Lookalike, 7-day abandoners = Retargeting.',
                        },
                    ],
                },
                {
                    'key': 'lookalike_window',
                    'label': 'Lookalike % & Retargeting Window',
                    'max': 30,
                    'pass_feedback': 'Smart 1% Lookalike seed and tight 7–14 day retargeting window.',
                    'checks': [
                        {'type': 'equals', 'field': 'lookalike_pct', 'expected': '1pct', 'weight': 1, 'tip': 'Start with a 1% Lookalike for highest similarity to your best buyers.'},
                        {'type': 'equals', 'field': 'retargeting_window', 'expected': '7_14d', 'weight': 1, 'tip': 'Use a fresh 7–14 day window for abandoners with reassurance, not 365-day fatigue.'},
                    ],
                },
                {
                    'key': 'retarget_copy',
                    'label': 'Doubt-Removing Retargeting Copy',
                    'max': 25,
                    'pass_feedback': 'Great warm-audience message addressing hesitation with proof or an offer.',
                    'checks': [
                        {'type': 'length_range', 'field': 'retargeting_angle', 'min': 35, 'max': 220, 'weight': 1, 'tip': 'Keep your retargeting hook between 35 and 220 characters.'},
                        {'type': 'contains_brand', 'field': 'retargeting_angle', 'weight': 1, 'tip': 'Name {brand} so warm visitors recognize you immediately.'},
                        {'type': 'contains_any', 'field': 'retargeting_angle', 'terms': ['still', 'review', 'rated', 'faq', 'free', 'guarantee', 'trial', 'question', 'book', 'offer', 'trust', '★', 'save'], 'min_hits': 2, 'weight': 2, 'tip': 'Use reassurance cues like reviews, ratings, FAQ, free trial, or a soft reminder.'},
                    ],
                },
                {
                    'key': 'testing_rule',
                    'label': 'Advantage+ Testing Discipline',
                    'max': 15,
                    'pass_feedback': 'Fair same-creative comparison beats guessing or changing settings mid-learning.',
                    'checks': [
                        {'type': 'equals', 'field': 'adv_plus_rule', 'expected': 'split_compare', 'tip': 'Hold the creative constant and compare Interest vs Advantage+ on cost per lead after a full week.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm07-creative-hook-copy-lab',
        'module_number': 7,
        'topic_title': 'Creative That Stops the Scroll',
        'order_index': 0,
        'title': 'Meta Creative Hook, Copy & A/B Test Lab',
        'lab_type': 'writer',
        'estimated_minutes': 9,
        'preview_mode': 'meta_ad_preview',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '7.10 Creative Strategy',
            '7.12 A/B Testing',
        ],
        'student_task_ref': 'Module 07 Student Task — Steps 3–4: Ad Creatives & Single-Variable A/B Test',
        'scenario_brief': (
            'Your polished stock flyer for {brand} in {city} is getting scrolled past with a '
            '0.4% CTR. Write a scroll-stopping Meta Feed / Reel ad tailored to {audience}: '
            'craft punchy primary text, a crisp headline, choose the strongest native format '
            'and CTA button, and design a clean one-variable A/B test.'
        ),
        'business_context': {
            'note': 'Simulated creative benchmark (fictional practice data).',
            'items': [
                {'label': 'Current ad CTR', 'value': '0.4% (stock logo flyer)'},
                {'label': 'Target CTR benchmark', 'value': '1.4% – 2.2%'},
                {'label': 'Primary audience', 'value': '{audience}'},
                {'label': 'Offer hook', 'value': '{offer}'},
                {'label': 'Price anchor', 'value': '{price_range}'},
            ],
        },
        'tasks': [
            'Write Primary Text (45–190 chars) calling out the problem, proof, and {brand}/{city}.',
            'Write a crisp Meta Ad Headline (12–42 chars) highlighting the benefit or offer.',
            'Pick a native creative format and matching CTA button for lead generation.',
            'Select the best creative element checklist (first-second hook, proof, readable captions).',
            'Choose the ONE valid single-variable A/B test plan.',
        ],
        'inputs_schema': [
            {
                'id': 'primary_text',
                'type': 'textarea',
                'label': 'Ad Primary Text (shown above the creative)',
                'hint': 'Open with a problem or benefit hook, mention {brand} or {city}, include social proof or a number.',
                'placeholder': 'e.g. Tired of overpaying in {city}? Over 300 locals love {brand} for quick results. Claim {offer} this week!',
                'rows': 3,
                'minChars': 45,
                'maxChars': 190,
            },
            {
                'id': 'ad_headline',
                'type': 'text',
                'label': 'Ad Headline (bold line next to CTA button)',
                'hint': 'Keep it punchy: 12–42 characters.',
                'placeholder': 'e.g. {offer} — Limited Slots',
                'minChars': 12,
                'maxChars': 42,
            },
            {
                'id': 'creative_format',
                'type': 'single_choice',
                'label': 'Which creative format should replace the stock logo flyer?',
                'options': [
                    {'value': 'ugc_video', 'label': 'UGC-style phone video showing a real customer outcome in 10 seconds'},
                    {'value': 'carousel_proof', 'label': 'Carousel combining problem → demo → customer review → offer'},
                    {'value': 'logo_only', 'label': 'Static brand logo on a blank white slide'},
                    {'value': 'wall_of_text', 'label': 'Tiny-font flyer stuffed with 150 words of specs'},
                ],
            },
            {
                'id': 'cta_button',
                'type': 'single_choice',
                'label': 'Pick the best Meta Ads CTA button for a lead campaign',
                'options': [
                    {'value': 'Learn More', 'label': 'Learn More'},
                    {'value': 'Get Offer', 'label': 'Get Offer'},
                    {'value': 'Book Now', 'label': 'Book Now'},
                    {'value': 'Send WhatsApp Message', 'label': 'Send WhatsApp Message'},
                    {'value': 'Read Terms', 'label': 'Read Terms'},
                ],
            },
            {
                'id': 'creative_checklist',
                'type': 'checklist',
                'label': 'Tick the traits of a scroll-stopping Meta creative',
                'items': [
                    {'id': 'hook_first_sec', 'label': 'Strong visual/text hook in the first 1–2 seconds'},
                    {'id': 'clear_benefit', 'label': 'Shows the product benefit or outcome clearly'},
                    {'id': 'social_proof', 'label': 'Includes real review, rating, or customer result'},
                    {'id': 'readable_captions', 'label': 'On-screen captions for sound-off scrollers'},
                    {'id': 'long_intro', 'label': '5-second spinning logo intro before mentioning value'},
                    {'id': 'no_cta', 'label': 'Hide the call-to-action so it feels mysterious'},
                ],
            },
            {
                'id': 'ab_test_plan',
                'type': 'single_choice',
                'label': 'Which A/B test is scientifically valid?',
                'options': [
                    {'value': 'one_variable', 'label': 'Same audience, budget & headline — test Static Image vs 10s UGC Video'},
                    {'value': 'change_all', 'label': 'Change audience, budget, headline, placement, and video all at once'},
                    {'value': 'stop_after_2h', 'label': 'Declare a winner after 2 hours and 12 impressions'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'meta_ad_preview', 'mode': 'creative', 'budget': 15000},
            'criteria': [
                {
                    'key': 'primary_copy',
                    'label': 'Scroll-Stopping Primary Text',
                    'max': 25,
                    'pass_feedback': 'Strong, specific primary text built for mobile scrollers.',
                    'checks': [
                        {'type': 'length_range', 'field': 'primary_text', 'min': 45, 'max': 190, 'weight': 1, 'tip': 'Aim for 45–190 characters so the hook stays readable above the fold.'},
                        {'type': 'contains_brand', 'field': 'primary_text', 'weight': 1, 'tip': 'Include {brand} in your primary text.'},
                        {'type': 'contains_any', 'field': 'primary_text', 'terms': ['free', 'save', 'tired', 'stop', 'new', 'offer', 'love', 'local', 'rated', 'book', 'claim', 'quick', 'results', '{city}'], 'min_hits': 2, 'weight': 1.5, 'tip': 'Add a problem/benefit hook, local cue, or social proof phrase.'},
                        {'type': 'contains_number', 'field': 'primary_text', 'weight': 0.5, 'tip': 'Include a specific number (customers, discount, minutes, or rating) to boost trust.'},
                    ],
                },
                {
                    'key': 'headline_cta',
                    'label': 'Headline & CTA Button',
                    'max': 20,
                    'pass_feedback': 'Crisp headline paired with an action-oriented lead CTA button.',
                    'checks': [
                        {'type': 'length_range', 'field': 'ad_headline', 'min': 12, 'max': 42, 'weight': 1.5, 'tip': 'Write a crisp headline between 12 and 42 characters.'},
                        {'type': 'in_set', 'field': 'cta_button', 'expected': ['Get Offer', 'Book Now', 'Learn More', 'Send WhatsApp Message'], 'weight': 1, 'tip': 'Pick a lead-driving button: Get Offer, Book Now, Learn More, or Send WhatsApp Message.'},
                    ],
                },
                {
                    'key': 'format_checklist',
                    'label': 'Creative Format & Quality Checklist',
                    'max': 30,
                    'pass_feedback': 'Native UGC/carousel format with strong scroll-stopping fundamentals.',
                    'checks': [
                        {'type': 'in_set', 'field': 'creative_format', 'expected': ['ugc_video', 'carousel_proof'], 'weight': 1, 'tip': 'Pick UGC-style video or a proof-led carousel rather than a logo slide.'},
                        {
                            'type': 'checklist_score',
                            'field': 'creative_checklist',
                            'good': ['hook_first_sec', 'clear_benefit', 'social_proof', 'readable_captions'],
                            'bad': ['long_intro', 'no_cta'],
                            'weight': 2,
                            'tip': 'Tick hook, clear benefit, social proof, and captions — avoid long intros or hidden CTAs.',
                        },
                    ],
                },
                {
                    'key': 'ab_test',
                    'label': 'Single-Variable A/B Test Design',
                    'max': 25,
                    'pass_feedback': 'Clean one-variable A/B test so you know exactly what caused the lift.',
                    'checks': [
                        {'type': 'equals', 'field': 'ab_test_plan', 'expected': 'one_variable', 'tip': 'Change only ONE variable at a time (e.g. image vs video) while holding audience and budget fixed.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm07-budget-pixel-optimizer',
        'module_number': 7,
        'topic_title': 'Budgets and Optimisation',
        'order_index': 0,
        'title': 'Meta Budget, Pixel Event & Optimisation Lab',
        'lab_type': 'allocator',
        'estimated_minutes': 9,
        'preview_mode': 'meta_ad_preview',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '7.7 Custom Audiences (Meta Pixel)',
            '7.11 Budget Management',
            '7.13 Campaign Optimization',
            '7.14 Performance Analysis',
        ],
        'student_task_ref': 'Module 07 Student Task — Steps 5–6: ₹15,000 Budget Split & Weekly Optimization',
        'scenario_brief': (
            '{brand} has a ₹15,000 monthly Meta Ads budget for {city}. Split the budget smartly '
            'across Cold Interest, Lookalike 1%, and Warm Retargeting ad sets, verify the Meta '
            'Pixel standard event you need to track leads, diagnose two classic performance '
            'warnings (frequency fatigue and high CTR / low conversions), and choose a safe '
            'learning-phase scaling rule.'
        ),
        'business_context': {
            'note': 'Simulated weekly Meta Ads Manager report (fictional practice data).',
            'capstonePath': '/simulate/meta_ads',
            'capstoneLabel': 'Open full Meta Ads capstone simulator',
            'items': [
                {'label': 'Monthly budget', 'value': '₹15,000 (₹500/day)'},
                {'label': 'Ad A: Frequency / CTR', 'value': 'Freq 6.2 · CTR fell 2.1% → 0.9%'},
                {'label': 'Ad B: CTR / Landing CVR', 'value': 'CTR 2.8% · Purchases near 0'},
                {'label': 'Target KPI', 'value': 'Cost per Lead (CPL)'},
            ],
        },
        'tasks': [
            'Split 100% of the ₹15,000 monthly budget across Cold Interest, Lookalike 1%, and Retargeting.',
            'Select the Meta Pixel standard event checklist required to measure leads accurately.',
            'Diagnose Ad A (frequency 6.2, falling CTR) and Ad B (high CTR, low sales).',
            'Pick the safe budget scaling rule that respects Meta\'s learning phase.',
        ],
        'inputs_schema': [
            {
                'id': 'meta_split',
                'type': 'allocation',
                'label': 'Allocate ₹15,000 monthly Meta budget across your 3 ad sets (must total 100%)',
                'hint': 'Balance cold discovery with high-converting warm retargeting (typical split ~40–55% cold/interest, 25–35% lookalike, 15–30% retargeting).',
                'target': 100,
                'defaults': {'cold_interest': 35, 'lookalike_1pct': 35, 'retargeting': 30},
                'channels': [
                    {'key': 'cold_interest', 'label': 'Cold Interest Ad Set (new reach in {city})'},
                    {'key': 'lookalike_1pct', 'label': '1% Lookalike Ad Set (similar to buyers)'},
                    {'key': 'retargeting', 'label': 'Warm Retargeting Ad Set (7–14d visitors)'},
                ],
            },
            {
                'id': 'pixel_checks',
                'type': 'checklist',
                'label': 'Select the Meta Pixel / event checks required before launching',
                'items': [
                    {'id': 'base_pixel', 'label': 'Meta Pixel installed on all pages firing PageView'},
                    {'id': 'lead_event', 'label': 'Standard Lead event firing on thank-you / form submit'},
                    {'id': 'test_events', 'label': 'Verified in Events Manager Test Events tool before spend'},
                    {'id': 'view_only_goal', 'label': 'Track PageView on homepage as the only conversion event'},
                    {'id': 'skip_consent', 'label': 'Skip checking duplicate events or mobile checkout redirects'},
                ],
            },
            {
                'id': 'fatigue_fix',
                'type': 'single_choice',
                'label': 'Ad A hit frequency 6.2 and its CTR halved. What is the best fix?',
                'options': [
                    {'value': 'refresh_creative', 'label': 'Refresh creatives with new hooks/angles to cure ad fatigue'},
                    {'value': 'double_budget', 'label': 'Double budget so the exact same tired audience sees it 12 times'},
                    {'value': 'turn_off_pixel', 'label': 'Remove the Meta Pixel to reset impressions'},
                ],
            },
            {
                'id': 'high_ctr_fix',
                'type': 'single_choice',
                'label': 'Ad B gets a 2.8% CTR but almost zero conversions. Where should you look first?',
                'options': [
                    {'value': 'landing_page', 'label': 'Check mobile landing page speed, offer match, and form friction'},
                    {'value': 'change_font', 'label': 'Keep making wilder clickbait headlines unrelated to the offer'},
                    {'value': 'ignore_site', 'label': 'Never inspect the website — Meta ads control checkout speed'},
                ],
            },
            {
                'id': 'scaling_rule',
                'type': 'single_choice',
                'label': 'Which budget change rule keeps Meta\'s learning phase stable?',
                'options': [
                    {'value': 'gradual_20', 'label': 'Keep budget steady for a week, then raise winners ~20% every few days'},
                    {'value': 'yo_yo', 'label': 'Double and halve budgets daily based on morning mood'},
                    {'value': 'edit_hourly', 'label': 'Reset ad sets and edit targeting 3 times a day'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'meta_ad_preview', 'mode': 'budget', 'budget': 15000},
            'criteria': [
                {
                    'key': 'budget_split',
                    'label': '₹15,000 Ad Set Budget Allocation',
                    'max': 30,
                    'pass_feedback': 'Well-balanced cold, lookalike, and retargeting allocation totalling 100%.',
                    'checks': [
                        {'type': 'allocation_sum', 'field': 'meta_split', 'target': 100, 'tolerance': 1, 'weight': 1, 'tip': 'Make sure your 3 ad set shares add up to exactly 100%.'},
                        {
                            'type': 'allocation_targets',
                            'field': 'meta_split',
                            'ranges': {'cold_interest': [30, 55], 'lookalike_1pct': [20, 40], 'retargeting': [15, 35]},
                            'weight': 2,
                            'tip': 'Aim for roughly 30–55% Cold Interest, 20–40% Lookalike 1%, and 15–35% Retargeting.',
                        },
                    ],
                },
                {
                    'key': 'pixel_hygiene',
                    'label': 'Meta Pixel & Event Verification',
                    'max': 25,
                    'pass_feedback': 'Pixel base code, Lead event, and Test Events check are all verified.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'pixel_checks',
                            'good': ['base_pixel', 'lead_event', 'test_events'],
                            'bad': ['view_only_goal', 'skip_consent'],
                            'tip': 'Verify base PageView, thank-you Lead event, and Test Events before spending budget.',
                        },
                    ],
                },
                {
                    'key': 'diagnostics',
                    'label': 'Performance Diagnosis (Fatigue & Post-Click)',
                    'max': 25,
                    'pass_feedback': 'Accurate diagnosis of both creative fatigue and landing-page friction.',
                    'checks': [
                        {'type': 'equals', 'field': 'fatigue_fix', 'expected': 'refresh_creative', 'weight': 1, 'tip': 'When frequency climbs and CTR drops, refresh creatives to beat ad fatigue.'},
                        {'type': 'equals', 'field': 'high_ctr_fix', 'expected': 'landing_page', 'weight': 1, 'tip': 'High CTR + low conversions means the ad earns clicks — fix the landing page next.'},
                    ],
                },
                {
                    'key': 'scaling',
                    'label': 'Learning-Phase Scaling Rule',
                    'max': 20,
                    'pass_feedback': 'Gradual ~20% scaling protects Meta\'s learning phase.',
                    'checks': [
                        {'type': 'equals', 'field': 'scaling_rule', 'expected': 'gradual_20', 'tip': 'Hold steady for a week, then scale winning ad sets by ~20% every few days.'},
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 08: Email Marketing and Lead Nurturing
    # ======================================================================
    {
        'slug': 'm08-list-lead-magnet-checker',
        'module_number': 8,
        'topic_title': 'Building a List Ethically',
        'order_index': 0,
        'title': 'Ethical List, Lead Magnet & Segmentation Checker',
        'lab_type': 'checker',
        'estimated_minutes': 8,
        'preview_mode': 'email_seq',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '8.1 Email Marketing Fundamentals',
            '8.2 Lead Magnets',
            '8.3 Email Lists',
            '8.4 Segmentation',
        ],
        'student_task_ref': 'Module 08 Student Task — Steps 1 & 4: Lead Magnet & 3 Segments',
        'scenario_brief': (
            '{brand} ({business_type} in {city}) was offered a "50,000 local emails for ₹2,000" '
            'spreadsheet. Audit the ethical list-building checklist before anyone imports bad '
            'data, craft a specific lead magnet title for {audience}, define 3 useful audience '
            'segments, and choose the best permission/hygiene rule.'
        ),
        'business_context': {
            'note': 'Simulated list audit comparison (fictional practice data).',
            'items': [
                {'label': 'Tempting shortcut', 'value': '50,000 bought emails (₹2,000)'},
                {'label': 'Risk of bought list', 'value': 'High bounces, spam flags, domain block'},
                {'label': 'Owned list goal', 'value': '500 genuine opt-in subscribers in 60d'},
                {'label': 'Core audience', 'value': '{audience}'},
            ],
        },
        'tasks': [
            'Audit the list-building practices checklist (tick ethical practices, skip spam traps).',
            'Write a clear, problem-solving lead magnet offer for {brand} ({audience}).',
            'Name 3 distinct email segments you will send tailored messages to.',
            'Choose why a smaller genuine list outperforms a 50,000 bought list.',
        ],
        'inputs_schema': [
            {
                'id': 'consent_checklist',
                'type': 'checklist',
                'label': 'Tick every ethical, permission-based list practice for {brand}',
                'items': [
                    {'id': 'explicit_optin', 'label': 'Explicit sign-up form with clear value & consent notice'},
                    {'id': 'relevant_magnet', 'label': 'Lead magnet directly related to what {brand} sells'},
                    {'id': 'easy_unsub', 'label': 'One-click unsubscribe link in every marketing email'},
                    {'id': 'clean_inactives', 'label': 'Clean bounced and inactive subscribers regularly'},
                    {'id': 'buy_50k', 'label': 'Buy a 50,000-contact list to blast immediately'},
                    {'id': 'prechecked_spam', 'label': 'Hide consent checkboxes and scrape numbers from groups'},
                ],
            },
            {
                'id': 'lead_magnet_hook',
                'type': 'text',
                'label': 'Write a specific 1-problem lead magnet title for {audience}',
                'hint': 'Include format (checklist/guide/calendar/template) and a clear outcome.',
                'placeholder': 'e.g. Free {city} Starter Checklist: 7 Mistakes to Avoid Before Booking',
                'minChars': 18,
                'maxChars': 95,
            },
            {
                'id': 'segment_1',
                'type': 'text',
                'label': 'Segment 1 (e.g. by interest or problem)',
                'placeholder': 'e.g. First-time visitors who downloaded the starter checklist',
                'minChars': 8,
                'maxChars': 70,
            },
            {
                'id': 'segment_2',
                'type': 'text',
                'label': 'Segment 2 (e.g. by purchase/intent stage)',
                'placeholder': 'e.g. High-intent leads who clicked pricing or offer page',
                'minChars': 8,
                'maxChars': 70,
            },
            {
                'id': 'segment_3',
                'type': 'text',
                'label': 'Segment 3 (e.g. repeat/loyal or location)',
                'placeholder': 'e.g. Repeat customers in {city} ready for referral offers',
                'minChars': 8,
                'maxChars': 70,
            },
            {
                'id': 'bought_list_rule',
                'type': 'single_choice',
                'label': 'Why does 500 opted-in subscribers beat 50,000 bought emails?',
                'options': [
                    {'value': 'reputation_deliverability', 'label': 'Higher opens/clicks and protected sender reputation without spam blocks or legal risk'},
                    {'value': 'smaller_cheaper_only', 'label': 'Only because it looks nicer on a spreadsheet'},
                    {'value': 'bought_is_better', 'label': 'Bought lists actually always outperform permission lists'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'email_seq', 'mode': 'list_audit'},
            'criteria': [
                {
                    'key': 'consent_audit',
                    'label': 'Ethical Permission & List Hygiene Audit',
                    'max': 35,
                    'pass_feedback': 'Every ethical opt-in practice selected; spam shortcuts rejected.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'consent_checklist',
                            'good': ['explicit_optin', 'relevant_magnet', 'easy_unsub', 'clean_inactives'],
                            'bad': ['buy_50k', 'prechecked_spam'],
                            'tip': 'Tick opt-in, relevant lead magnet, unsubscribe, and list cleaning — never buy or scrape lists.',
                        },
                    ],
                },
                {
                    'key': 'lead_magnet',
                    'label': 'Lead Magnet Value Proposition',
                    'max': 25,
                    'pass_feedback': 'Specific, relevant lead magnet tailored to your audience.',
                    'checks': [
                        {'type': 'length_range', 'field': 'lead_magnet_hook', 'min': 18, 'max': 95, 'weight': 1, 'tip': 'Write a crisp lead magnet title (18–95 chars).'},
                        {'type': 'contains_any', 'field': 'lead_magnet_hook', 'terms': ['checklist', 'guide', 'template', 'calendar', 'kit', 'plan', 'free', 'pdf', 'blueprint', 'calculator', 'ebook', 'workbook'], 'min_hits': 1, 'weight': 1.5, 'tip': 'Include a clear format word like checklist, guide, calendar, template, or free PDF.'},
                    ],
                },
                {
                    'key': 'segments',
                    'label': '3 Distinct Audience Segments',
                    'max': 25,
                    'pass_feedback': 'Three distinct segments ready for tailored emails and fewer unsubscribes.',
                    'checks': [
                        {'type': 'distinct_fields', 'fields': ['segment_1', 'segment_2', 'segment_3'], 'min_chars': 8, 'tip': 'Write 3 distinct audience segments (at least 8 chars each).'},
                    ],
                },
                {
                    'key': 'reputation_rule',
                    'label': 'Sender Reputation Principle',
                    'max': 15,
                    'pass_feedback': 'Spot-on understanding of sender reputation, deliverability, and consent.',
                    'checks': [
                        {'type': 'equals', 'field': 'bought_list_rule', 'expected': 'reputation_deliverability', 'tip': 'Permission protects sender reputation, inbox placement, and legal compliance.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm08-welcome-sequence-planner',
        'module_number': 8,
        'topic_title': 'Welcome Sequences',
        'order_index': 0,
        'title': '5-Email Welcome Drip Sequence Planner',
        'lab_type': 'planner',
        'estimated_minutes': 9,
        'preview_mode': 'email_seq',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '8.7 Drip Campaigns',
            '8.8 Email Automation',
        ],
        'student_task_ref': 'Module 08 Student Task — Step 2: Plan a 5-Email Welcome Drip Series',
        'scenario_brief': (
            'A new lead just downloaded {brand}\'s free guide in {city}. Instead of sending a '
            'hard-sell promo on minute one, sequence a 5-email automated welcome drip that '
            'delivers value, teaches, builds proof, invites engagement, and presents {offer}. '
            'Draft Email 1\'s subject line and preheader, and pick the best behavioural automation trigger.'
        ),
        'business_context': {
            'note': 'Simulated welcome flow benchmarks (fictional practice data).',
            'items': [
                {'label': 'Entry trigger', 'value': 'Lead magnet form submitted'},
                {'label': 'Target Email 1 open rate', 'value': '45% – 60%'},
                {'label': 'Sequence cadence', 'value': 'Days 0, 2, 5, 8, 12'},
                {'label': 'Goal at Day 12', 'value': 'Convert warm lead via {offer}'},
            ],
        },
        'tasks': [
            'Arrange the 5 welcome drip emails in the right trust-building sequence (Day 0 → Day 12).',
            'Write Email 1\'s subject line (20–55 chars) clearly delivering what the subscriber asked for.',
            'Write Email 1\'s preview text (30–95 chars) reinforcing the value without repeating the subject.',
            'Select the smart behavioural automation trigger for unpurchased carts / enquiries.',
            'Choose the right sequence rule for unsubscribe safety & cadence.',
        ],
        'inputs_schema': [
            {
                'id': 'sequence_order',
                'type': 'ordering',
                'label': 'Order the 5 welcome drip emails (Day 0 to Day 12)',
                'hint': 'Deliver value first, educate, show proof, invite interaction, then pitch.',
                'items': [
                    {'id': 'offer_cta', 'label': 'Day 12: Main offer ({offer}) with clear deadline & CTA'},
                    {'id': 'deliver_guide', 'label': 'Day 0: Deliver the promised lead magnet + warm welcome'},
                    {'id': 'proof_story', 'label': 'Day 5: Customer success story & real proof'},
                    {'id': 'common_mistakes', 'label': 'Day 2: 3 common mistakes to avoid (pure education)'},
                    {'id': 'invite_event', 'label': 'Day 8: Invitation to free demo / Q&A / walkthrough'},
                ],
            },
            {
                'id': 'email_subject',
                'type': 'text',
                'label': 'Email 1 (Day 0) Subject Line',
                'hint': '20–55 characters. Avoid ALL CAPS or spam words like "FREE!!!" or "BUY NOW".',
                'placeholder': 'e.g. Here is your free {brand} starter guide',
                'minChars': 20,
                'maxChars': 55,
            },
            {
                'id': 'email_preheader',
                'type': 'text',
                'label': 'Email 1 Preview Text (Preheader)',
                'hint': '30–95 characters. Complement the subject line with what is inside.',
                'placeholder': 'e.g. Open inside for 5 quick steps tailored for {audience} in {city}.',
                'minChars': 30,
                'maxChars': 95,
            },
            {
                'id': 'automation_trigger',
                'type': 'single_choice',
                'label': 'Which automated trigger recovers someone who abandoned a booking/cart?',
                'options': [
                    {'value': 'cart_1h_24h', 'label': '1 hr reminder ("Still need help?") + 24 hr FAQ/small incentive email'},
                    {'value': 'wait_6_months', 'label': 'Wait 6 months and send a random holiday flyer'},
                    {'value': 'ten_emails_day', 'label': 'Send 10 identical urgent emails in one afternoon'},
                ],
            },
            {
                'id': 'cadence_rule',
                'type': 'single_choice',
                'label': 'What happens when a subscriber buys on Day 4 of the welcome drip?',
                'options': [
                    {'value': 'exit_to_customer', 'label': 'Remove them from the sales pitch drip and move to onboarding / thank-you flow'},
                    {'value': 'keep_pitching', 'label': 'Keep sending "You haven\'t bought yet!" emails until Day 12'},
                    {'value': 'delete_customer', 'label': 'Delete their contact record completely'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'email_seq', 'mode': 'sequence'},
            'criteria': [
                {
                    'key': 'drip_order',
                    'label': '5-Step Welcome Drip Ordering',
                    'max': 35,
                    'pass_feedback': 'Perfect trust-building flow from Day 0 delivery through Day 12 offer.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'sequence_order',
                            'expected': ['deliver_guide', 'common_mistakes', 'proof_story', 'invite_event', 'offer_cta'],
                            'tip': 'Order: Deliver Guide (D0) → Mistakes (D2) → Proof Story (D5) → Demo/Q&A Invite (D8) → Offer (D12).',
                        },
                    ],
                },
                {
                    'key': 'subject_preheader',
                    'label': 'Email 1 Subject & Preheader Craft',
                    'max': 35,
                    'pass_feedback': 'Clean, spam-safe subject and preview text that boost Day 0 opens.',
                    'checks': [
                        {'type': 'length_range', 'field': 'email_subject', 'min': 20, 'max': 55, 'weight': 1, 'tip': 'Keep Email 1 subject line between 20 and 55 characters.'},
                        {'type': 'excludes_any', 'field': 'email_subject', 'terms': ['buy now!!!', 'urgent cash', 'act now!!!', '100% free!!!', 'winner'], 'weight': 1, 'tip': 'Remove spammy trigger phrases or excessive exclamation marks.'},
                        {'type': 'length_range', 'field': 'email_preheader', 'min': 30, 'max': 95, 'weight': 1, 'tip': 'Write preview text of 30–95 characters that adds context to your subject line.'},
                    ],
                },
                {
                    'key': 'automation_logic',
                    'label': 'Behavioural Trigger & Goal-Exit Logic',
                    'max': 30,
                    'pass_feedback': 'Smart recovery timing and goal-exit automation protect customer experience.',
                    'checks': [
                        {'type': 'equals', 'field': 'automation_trigger', 'expected': 'cart_1h_24h', 'weight': 1, 'tip': 'Follow up 1 hour after abandonment with help, then 24 hours later with reassurance/incentive.'},
                        {'type': 'equals', 'field': 'cadence_rule', 'expected': 'exit_to_customer', 'weight': 1, 'tip': 'Exit buyers from the pitch sequence automatically and move them to onboarding.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm08-subject-whatsapp-broadcast-lab',
        'module_number': 8,
        'topic_title': 'Nurture Campaigns',
        'order_index': 0,
        'title': 'Subject Line, WhatsApp Broadcast & Nurture Mix Lab',
        'lab_type': 'writer',
        'estimated_minutes': 9,
        'preview_mode': 'email_seq',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '8.5 Personalization',
            '8.6 Campaign Creation',
            '8.9 WhatsApp Business',
            '8.10 Customer Communication',
            '8.11 Lead Nurturing',
            '8.12 Broadcast Marketing',
            '8.13 Automated Responses',
        ],
        'student_task_ref': 'Module 08 Student Task — Steps 3 & 5: Campaign Email, WhatsApp Templates & Broadcast Check',
        'scenario_brief': (
            '{brand} wants to nurture warm leads in {city} across Email and WhatsApp without '
            'getting blocked or muted. Write a personalized campaign subject line & preview text, '
            'draft a compliant WhatsApp broadcast message (with explicit opt-out!), pass the '
            'WhatsApp consent checker, and balance your monthly nurture content mix.'
        ),
        'business_context': {
            'note': 'Simulated WhatsApp & email nurture rules (fictional practice data).',
            'items': [
                {'label': 'Opted-in WA subscribers', 'value': '1,250 contacts'},
                {'label': 'Recommended WA frequency', 'value': '1–2 broadcasts / month'},
                {'label': 'Compliance requirement', 'value': 'Opt-in + easy opt-out (Reply STOP)'},
                {'label': 'Offer to nurture toward', 'value': '{offer}'},
            ],
        },
        'tasks': [
            'Write a personalized Email 5 subject line (22–55 chars) and preheader (30–95 chars).',
            'Draft a respectful WhatsApp broadcast message mentioning {brand} and an opt-out instruction (e.g. Reply STOP).',
            'Tick the WhatsApp Business & broadcast compliance rules.',
            'Allocate 100% of your monthly nurture mix across Education, Proof, Reminders, and Promo Offers.',
        ],
        'inputs_schema': [
            {
                'id': 'email_subject',
                'type': 'text',
                'label': 'Personalized Offer Email Subject Line',
                'hint': '22–55 chars. Mention benefit, [Name] or {city}, or soft urgency.',
                'placeholder': 'e.g. Hi [Name], ready for {offer} in {city}?',
                'minChars': 22,
                'maxChars': 55,
            },
            {
                'id': 'email_preheader',
                'type': 'text',
                'label': 'Campaign Preview Text (Preheader)',
                'hint': '30–95 chars. Clarify what the reader gets inside.',
                'placeholder': 'e.g. Valid this week for {audience} — reply with any question before you book.',
                'minChars': 30,
                'maxChars': 95,
            },
            {
                'id': 'whatsapp_message',
                'type': 'textarea',
                'label': 'Draft an opted-in WhatsApp Broadcast Template',
                'hint': 'Keep it polite & concise (60–240 chars). Include {brand}, a clear CTA (e.g. Reply YES), and opt-out ("Reply STOP").',
                'placeholder': 'e.g. Hi [Name]! {brand} has opened weekend slots in {city} with {offer}. Reply YES to view details. Reply STOP to opt out.',
                'rows': 4,
                'minChars': 60,
                'maxChars': 240,
            },
            {
                'id': 'wa_compliance',
                'type': 'checklist',
                'label': 'Select all compliant WhatsApp Business & automated-response practices',
                'items': [
                    {'id': 'optin_only', 'label': 'Send marketing broadcasts ONLY to opted-in contacts'},
                    {'id': 'optout_option', 'label': 'Include an easy opt-out line (e.g. Reply STOP) in broadcasts'},
                    {'id': 'low_freq', 'label': 'Limit promotional broadcasts (e.g. ~2/month) to prevent blocks'},
                    {'id': 'human_handoff', 'label': 'Route complex questions from chatbot/auto-reply to a human'},
                    {'id': 'daily_blast', 'label': 'Blast promotional flyers daily to strangers from scraped groups'},
                    {'id': 'ignore_blocks', 'label': 'Keep messaging contacts who asked to stop'},
                ],
            },
            {
                'id': 'nurture_split',
                'type': 'allocation',
                'label': 'Allocate 100% of your monthly lead nurture messages',
                'hint': 'Healthy nurturing leads with education & proof instead of constant discounting.',
                'target': 100,
                'defaults': {'education': 25, 'proof_stories': 25, 'reminders_faq': 25, 'promo_offers': 25},
                'channels': [
                    {'key': 'education', 'label': 'Helpful Tips & Education'},
                    {'key': 'proof_stories', 'label': 'Customer Stories & Social Proof'},
                    {'key': 'reminders_faq', 'label': 'FAQ, Reminders & Automated Care'},
                    {'key': 'promo_offers', 'label': 'Direct Promotional Offers'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'email_seq', 'mode': 'whatsapp_nurture'},
            'criteria': [
                {
                    'key': 'email_copy',
                    'label': 'Personalized Subject & Preheader',
                    'max': 25,
                    'pass_feedback': 'Clean, personalized email copy ready to earn opens without spam flags.',
                    'checks': [
                        {'type': 'length_range', 'field': 'email_subject', 'min': 22, 'max': 55, 'weight': 1, 'tip': 'Keep your subject line between 22 and 55 characters.'},
                        {'type': 'contains_any', 'field': 'email_subject', 'terms': ['name', 'you', 'your', '{city}', 'ready', 'offer', 'save', 'book', 'slot', 'free', 'this week', 'hi '], 'min_hits': 1, 'weight': 1, 'tip': 'Make the subject personal or benefit-led (e.g. [Name], your, {city}, offer).'},
                        {'type': 'length_range', 'field': 'email_preheader', 'min': 30, 'max': 95, 'weight': 1, 'tip': 'Write a helpful preheader between 30 and 95 characters.'},
                    ],
                },
                {
                    'key': 'whatsapp_draft',
                    'label': 'WhatsApp Broadcast Template (CTA + Opt-out)',
                    'max': 30,
                    'pass_feedback': 'Respectful, concise WhatsApp broadcast with brand, clear reply CTA, and opt-out.',
                    'checks': [
                        {'type': 'length_range', 'field': 'whatsapp_message', 'min': 60, 'max': 240, 'weight': 1, 'tip': 'Keep WhatsApp broadcasts short and clear (60–240 chars).'},
                        {'type': 'contains_brand', 'field': 'whatsapp_message', 'weight': 1, 'tip': 'Mention {brand} so recipients recognize the sender immediately.'},
                        {'type': 'contains_any', 'field': 'whatsapp_message', 'terms': ['stop', 'unsubscribe', 'opt out', 'opt-out', 'reply no'], 'min_hits': 1, 'weight': 1.5, 'tip': 'Include an explicit opt-out instruction such as "Reply STOP to opt out".'},
                        {'type': 'contains_any', 'field': 'whatsapp_message', 'terms': ['reply yes', 'click', 'book', 'view', 'tap', 'catalogue', 'catalog', 'slots', 'details', 'claim'], 'min_hits': 1, 'weight': 1, 'tip': 'Add a clear single action like "Reply YES" or "View details".'},
                    ],
                },
                {
                    'key': 'compliance',
                    'label': 'WhatsApp Consent & Handoff Checker',
                    'max': 25,
                    'pass_feedback': 'Every consent, opt-out, frequency, and human-handoff check passed.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'wa_compliance',
                            'good': ['optin_only', 'optout_option', 'low_freq', 'human_handoff'],
                            'bad': ['daily_blast', 'ignore_blocks'],
                            'tip': 'Select opt-in only, opt-out option, limited frequency, and human handoff; never blast daily or ignore STOP requests.',
                        },
                    ],
                },
                {
                    'key': 'nurture_mix',
                    'label': 'Monthly Lead Nurture Balance',
                    'max': 20,
                    'pass_feedback': 'Value-first nurture mix that keeps leads warm instead of fatigued.',
                    'checks': [
                        {'type': 'allocation_sum', 'field': 'nurture_split', 'target': 100, 'tolerance': 1, 'weight': 1, 'tip': 'Your nurture mix must total 100%.'},
                        {
                            'type': 'allocation_targets',
                            'field': 'nurture_split',
                            'ranges': {'education': [30, 50], 'proof_stories': [15, 30], 'reminders_faq': [10, 25], 'promo_offers': [10, 25]},
                            'weight': 2,
                            'tip': 'Lead with value: ~30–50% education, 15–30% proof, 10–25% FAQ/reminders, 10–25% direct promos.',
                        },
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm08-deliverability-metrics-analyst',
        'module_number': 8,
        'topic_title': 'Opens, Clicks and Deliverability',
        'order_index': 0,
        'title': 'Email Deliverability & Campaign Metrics Analyst',
        'lab_type': 'analyst',
        'estimated_minutes': 8,
        'preview_mode': 'email_seq',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '8.1 Email Marketing Fundamentals',
            '8.3 Email Lists (Cleaning & Spam)',
            '8.6 Campaign Creation (Test Send)',
        ],
        'student_task_ref': 'Module 08 Practice — Diagnose Deliverability & Email KPIs',
        'scenario_brief': (
            '{brand}\'s last newsletter to 2,000 contacts saw poor clicks and rising bounces. '
            'Calculate the exact Open Rate, Click-Through Rate (CTR), and Bounce Rate from the '
            'simulated campaign report below, identify the root cause hurting inbox placement, '
            'and tick the deliverability fixes to recover sender reputation.'
        ),
        'business_context': {
            'note': 'Simulated email campaign report (fictional practice data).',
            'capstonePath': '/simulate/email',
            'capstoneLabel': 'Open full Email Nurture capstone simulator',
            'items': [
                {'label': 'Emails sent', 'value': '2,000'},
                {'label': 'Hard/soft bounces', 'value': '200 (delivered = 1,800)'},
                {'label': 'Unique opens', 'value': '360 (vs delivered)'},
                {'label': 'Unique clicks', 'value': '54 (vs delivered)'},
                {'label': 'Complaint spike', 'value': 'Imported 800 old unengaged emails'},
            ],
        },
        'tasks': [
            'Calculate Open Rate = (Unique Opens ÷ Delivered) × 100.',
            'Calculate Click Rate = (Unique Clicks ÷ Delivered) × 100.',
            'Calculate Bounce Rate = (Bounces ÷ Sent) × 100.',
            'Pick the root cause explaining the drop in deliverability.',
            'Select the best deliverability recovery checklist before the next send.',
        ],
        'inputs_schema': [
            {
                'id': 'open_rate_pct',
                'type': 'number',
                'label': 'Open Rate (%) — Opens ÷ Delivered × 100',
                'hint': 'Delivered = 1,800; Opens = 360.',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'click_rate_pct',
                'type': 'number',
                'label': 'Click-Through Rate (%) — Clicks ÷ Delivered × 100',
                'hint': 'Delivered = 1,800; Clicks = 54.',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'bounce_rate_pct',
                'type': 'number',
                'label': 'Bounce Rate (%) — Bounces ÷ Sent × 100',
                'hint': 'Sent = 2,000; Bounces = 200.',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'root_cause',
                'type': 'single_choice',
                'label': 'Why did {brand}\'s bounce rate hit 10% and inbox placement drop?',
                'options': [
                    {'value': 'uncleaned_old_list', 'label': 'Importing 800 old unengaged/invalid emails damaged sender reputation and triggered bounces'},
                    {'value': 'too_short_subject', 'label': 'The subject line was readable on mobile phones'},
                    {'value': 'one_cta_only', 'label': 'Using one clear CTA button breaks email servers'},
                ],
            },
            {
                'id': 'deliverability_fixes',
                'type': 'checklist',
                'label': 'Select every action that recovers email deliverability',
                'items': [
                    {'id': 'remove_bounces', 'label': 'Immediately suppress hard bounces & old inactive contacts'},
                    {'id': 'auth_dns', 'label': 'Authenticate sending domain (SPF, DKIM, DMARC)'},
                    {'id': 'send_test', 'label': 'Send a test email to yourself and check mobile rendering first'},
                    {'id': 'single_cta', 'label': 'Keep one focused primary CTA instead of 7 competing links'},
                    {'id': 'resend_same', 'label': 'Resend the exact same campaign twice to non-openers every hour'},
                    {'id': 'hide_unsub', 'label': 'Hide the unsubscribe link in white text'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'email_seq', 'mode': 'deliverability'},
            'criteria': [
                {
                    'key': 'metrics_math',
                    'label': 'Email KPI Calculations',
                    'max': 40,
                    'pass_feedback': 'Spot-on calculations for Open Rate (20%), CTR (3%), and Bounce Rate (10%).',
                    'checks': [
                        {'type': 'number_tolerance', 'field': 'open_rate_pct', 'expected': 20.0, 'tolerance': 0.5, 'partial_tolerance': 2.0, 'weight': 1.5, 'tip': 'Open Rate = 360 ÷ 1,800 × 100 = 20%.'},
                        {'type': 'number_tolerance', 'field': 'click_rate_pct', 'expected': 3.0, 'tolerance': 0.2, 'partial_tolerance': 1.0, 'weight': 1.5, 'tip': 'Click Rate = 54 ÷ 1,800 × 100 = 3%.'},
                        {'type': 'number_tolerance', 'field': 'bounce_rate_pct', 'expected': 10.0, 'tolerance': 0.5, 'partial_tolerance': 2.0, 'weight': 1.0, 'tip': 'Bounce Rate = 200 ÷ 2,000 × 100 = 10%.'},
                    ],
                },
                {
                    'key': 'diagnosis',
                    'label': 'Deliverability Root-Cause Diagnosis',
                    'max': 25,
                    'pass_feedback': 'Accurate diagnosis — dirty/old imported contacts destroy sender reputation.',
                    'checks': [
                        {'type': 'equals', 'field': 'root_cause', 'expected': 'uncleaned_old_list', 'tip': 'A 10% bounce spike from old imported emails signals list-hygiene damage.'},
                    ],
                },
                {
                    'key': 'recovery_checklist',
                    'label': 'Deliverability Recovery Checklist',
                    'max': 35,
                    'pass_feedback': 'Strong recovery plan: clean bounces, authenticate domain, test send, and focus the CTA.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'deliverability_fixes',
                            'good': ['remove_bounces', 'auth_dns', 'send_test', 'single_cta'],
                            'bad': ['resend_same', 'hide_unsub'],
                            'tip': 'Suppress bounces, set SPF/DKIM/DMARC, send a test email, and keep one clear CTA.',
                        },
                    ],
                },
            ],
        },
    },

    # ======================================================================
    # MODULE 09: Web Analytics and GA4
    # ======================================================================
    {
        'slug': 'm09-ga4-event-parameter-builder',
        'module_number': 9,
        'topic_title': 'Measurement Foundations',
        'order_index': 0,
        'title': 'GA4 Hierarchy, Event & Key Event Builder',
        'lab_type': 'builder',
        'estimated_minutes': 8,
        'preview_mode': 'ga4_funnel',
        'xp_reward': 55,
        'passing_score': 70,
        'guide_subtopics': [
            '9.1 GA4 Overview',
            '9.2 Accounts & Properties',
            '9.3 Data Streams',
            '9.4 Events',
            '9.5 Conversions (Key Events)',
        ],
        'student_task_ref': 'Module 09 Practice — Set Up GA4 Data Streams, Events & Key Events',
        'scenario_brief': (
            '{brand} ({business_type} in {city}) installed GA4 last week, but its dashboard '
            'shows zero Key Events and nobody knows which clicks drive real leads. Order the '
            'GA4 measurement hierarchy, classify automatic vs enhanced vs custom events, mark '
            'only true business outcomes as Key Events, and name a clean custom event for '
            '{brand}\'s WhatsApp / booking button.'
        ),
        'business_context': {
            'note': 'Simulated GA4 property setup (fictional practice data).',
            'items': [
                {'label': 'Property setup', 'value': 'Web Data Stream (G-XXXX1234)'},
                {'label': 'Missing tracking', 'value': 'WhatsApp button clicks untracked'},
                {'label': 'Current Key Events', 'value': '0 configured'},
                {'label': 'Real business goal', 'value': 'Enquiry form + WhatsApp lead'},
            ],
        },
        'tasks': [
            'Order the GA4 measurement hierarchy from business Account down to Key Event.',
            'Classify each event as Automatic, Enhanced Measurement, or Custom.',
            'Pick only the true business outcomes to mark as GA4 Key Events.',
            'Write a clean lowercase snake_case custom event name for clicking the WhatsApp button.',
        ],
        'inputs_schema': [
            {
                'id': 'ga4_hierarchy',
                'type': 'ordering',
                'label': 'Order the GA4 setup hierarchy from top to bottom',
                'items': [
                    {'id': 'key_event', 'label': 'Key Event — mark the most important business action'},
                    {'id': 'property', 'label': 'Property — the website/app container where reports live'},
                    {'id': 'account', 'label': 'Account — the business or client level'},
                    {'id': 'data_stream', 'label': 'Data Stream — Web/iOS/Android source with G- ID'},
                ],
            },
            {
                'id': 'event_type_map',
                'type': 'mapping',
                'label': 'Classify each GA4 event type',
                'rows': [
                    {'key': 'page_view', 'label': 'page_view / session_start / first_visit'},
                    {'key': 'scroll_90', 'label': 'scroll / outbound click / file_download'},
                    {'key': 'whatsapp_click', 'label': 'whatsapp_click on the "Chat Now" button'},
                    {'key': 'brochure_download', 'label': 'brochure_pdf_click custom button tracking'},
                ],
                'options': [
                    {'value': 'automatic', 'label': 'Automatically Collected'},
                    {'value': 'enhanced', 'label': 'Enhanced Measurement'},
                    {'value': 'custom', 'label': 'Custom Event'},
                ],
            },
            {
                'id': 'key_events_pick',
                'type': 'multi_choice',
                'label': 'Which events should {brand} mark as GA4 Key Events (Conversions)?',
                'hint': 'Select 2–3 events that actually represent a lead or purchase.',
                'maxSelections': 4,
                'options': [
                    {'value': 'generate_lead', 'label': 'generate_lead (enquiry form submitted)'},
                    {'value': 'purchase', 'label': 'purchase (completed paid order)'},
                    {'value': 'whatsapp_click', 'label': 'whatsapp_click (high-intent booking chat)'},
                    {'value': 'page_view', 'label': 'page_view (every homepage load)'},
                    {'value': 'session_start', 'label': 'session_start (every casual visit)'},
                ],
            },
            {
                'id': 'custom_event_name',
                'type': 'text',
                'label': 'Write a clean GA4 custom event name (snake_case, no spaces)',
                'hint': 'Example pattern: whatsapp_click or book_demo_click (lowercase letters, digits, underscores only).',
                'placeholder': 'e.g. whatsapp_booking_click',
                'minChars': 6,
                'maxChars': 40,
            },
            {
                'id': 'event_param',
                'type': 'text',
                'label': 'Name one helpful parameter to send with that event',
                'hint': 'e.g. page_location, button_position, city, offer_name.',
                'placeholder': 'e.g. button_location',
                'minChars': 4,
                'maxChars': 40,
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'ga4_funnel', 'mode': 'events'},
            'criteria': [
                {
                    'key': 'hierarchy',
                    'label': 'GA4 Account → Property → Stream → Key Event',
                    'max': 25,
                    'pass_feedback': 'Clean GA4 measurement hierarchy from Account down to Key Event.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'ga4_hierarchy',
                            'expected': ['account', 'property', 'data_stream', 'key_event'],
                            'tip': 'Order: Account → Property → Data Stream (G- ID) → Key Event.',
                        },
                    ],
                },
                {
                    'key': 'event_classification',
                    'label': 'Automatic vs Enhanced vs Custom Events',
                    'max': 25,
                    'pass_feedback': 'Accurate classification of all GA4 event categories.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'event_type_map',
                            'expected': {
                                'page_view': 'automatic',
                                'scroll_90': 'enhanced',
                                'whatsapp_click': 'custom',
                                'brochure_download': 'custom',
                            },
                            'tip': 'page_view = Automatic, scroll/file_download = Enhanced Measurement, whatsapp_click & brochure button = Custom.',
                        },
                    ],
                },
                {
                    'key': 'key_events',
                    'label': 'Key Event Selection Discipline',
                    'max': 25,
                    'pass_feedback': 'Great discipline — only true lead/revenue events marked as Key Events.',
                    'checks': [
                        {
                            'type': 'multi_match',
                            'field': 'key_events_pick',
                            'expected': ['generate_lead', 'purchase', 'whatsapp_click'],
                            'bad': ['page_view', 'session_start'],
                            'max_picks': 3,
                            'tip': 'Mark generate_lead, purchase, and whatsapp_click as Key Events — never page_view or session_start.',
                        },
                    ],
                },
                {
                    'key': 'naming',
                    'label': 'Custom Event & Parameter Naming',
                    'max': 25,
                    'pass_feedback': 'Clean GA4 snake_case event name with an informative parameter.',
                    'checks': [
                        {'type': 'length_range', 'field': 'custom_event_name', 'min': 6, 'max': 40, 'weight': 1, 'tip': 'Keep custom event names 6–40 characters.'},
                        {'type': 'contains_any', 'field': 'custom_event_name', 'terms': ['_'], 'min_hits': 1, 'weight': 1, 'tip': 'Use underscores (snake_case) like whatsapp_click or booking_submit.'},
                        {'type': 'excludes_any', 'field': 'custom_event_name', 'terms': [' '], 'weight': 1, 'tip': 'Remove spaces from GA4 event names — use underscores instead.'},
                        {'type': 'non_empty', 'field': 'event_param', 'min_chars': 4, 'weight': 1, 'tip': 'Add a descriptive parameter name like button_location or page_section.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm09-ga4-report-reader',
        'module_number': 9,
        'topic_title': 'GA4 Reports Tour',
        'order_index': 0,
        'title': 'GA4 Reports, Engagement & Search Console Reader',
        'lab_type': 'analyst',
        'estimated_minutes': 8,
        'preview_mode': 'ga4_funnel',
        'xp_reward': 60,
        'passing_score': 70,
        'guide_subtopics': [
            '9.6 Users & Sessions',
            '9.7 Engagement',
            '9.8 Acquisition',
            '9.10 Acquisition & Engagement Reports',
            '9.15 Google Search Console (with GA4)',
        ],
        'student_task_ref': 'Module 09 Student Task — Steps 1–3: Users, Sessions, Engagement & Channels',
        'scenario_brief': (
            'Open {brand}\'s simulated 28-day GA4 snapshot below. Compute Engagement Rate and '
            'Sessions per User, match each stakeholder question to the right GA4 report, '
            'and decide how to act when Google Search Console shows high clicks on an article '
            'but GA4 shows visitors leave quickly without subscribing.'
        ),
        'business_context': {
            'note': 'Simulated 28-day GA4 + Search Console snapshot (fictional practice data).',
            'items': [
                {'label': 'Total Users (28d)', 'value': '2,000'},
                {'label': 'Total Sessions (28d)', 'value': '3,000'},
                {'label': 'Engaged Sessions (28d)', 'value': '1,950'},
                {'label': 'Top Search query (GSC)', 'value': '"{business_type} in {city}" (high clicks)'},
                {'label': 'GA4 after-click issue', 'value': '24% engagement on that article'},
            ],
        },
        'tasks': [
            'Calculate Engagement Rate (%) = Engaged Sessions ÷ Total Sessions × 100.',
            'Calculate Sessions per User = Total Sessions ÷ Total Users.',
            'Match each marketing question to the right GA4 report.',
            'Choose the smartest combined GSC + GA4 fix for high search clicks with fast exits.',
        ],
        'inputs_schema': [
            {
                'id': 'engagement_rate_pct',
                'type': 'number',
                'label': 'Engagement Rate (%) — Engaged Sessions ÷ Total Sessions × 100',
                'hint': '1,950 ÷ 3,000 × 100.',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'sessions_per_user',
                'type': 'number',
                'label': 'Sessions per User — Total Sessions ÷ Total Users',
                'hint': '3,000 ÷ 2,000.',
                'min': 0,
                'max': 20,
                'step': 0.1,
            },
            {
                'id': 'report_map',
                'type': 'mapping',
                'label': 'Match each question to the right GA4 report',
                'rows': [
                    {'key': 'first_channel', 'label': 'How did NEW users first discover {brand}?'},
                    {'key': 'session_channel', 'label': 'Which channel brought each individual session & key event?'},
                    {'key': 'entry_page', 'label': 'Which FIRST page users landed on is losing paid ad traffic?'},
                    {'key': 'pre_click_queries', 'label': 'Which Google search queries & positions brought organic clicks?'},
                ],
                'options': [
                    {'value': 'user_acquisition', 'label': 'User Acquisition Report'},
                    {'value': 'traffic_acquisition', 'label': 'Traffic Acquisition Report'},
                    {'value': 'landing_page', 'label': 'Landing Page Report'},
                    {'value': 'search_console', 'label': 'Linked Search Console Report'},
                ],
            },
            {
                'id': 'gsc_ga4_fix',
                'type': 'single_choice',
                'label': 'GSC shows high clicks on your blog post, but GA4 shows 24% engagement and 0 leads. Best fix?',
                'options': [
                    {'value': 'fix_above_fold_lead_magnet', 'label': 'Improve page load/above-the-fold clarity and add a relevant lead magnet CTA'},
                    {'value': 'delete_ga4', 'label': 'Unlink GA4 so you only see the happy Search Console click count'},
                    {'value': 'ignore_article', 'label': 'Do nothing because search clicks automatically create sales'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'ga4_funnel', 'mode': 'reports'},
            'criteria': [
                {
                    'key': 'ga4_math',
                    'label': 'Engagement Rate & Sessions/User Math',
                    'max': 35,
                    'pass_feedback': 'Exact calculations: 65% engagement rate and 1.5 sessions per user.',
                    'checks': [
                        {'type': 'number_tolerance', 'field': 'engagement_rate_pct', 'expected': 65.0, 'tolerance': 0.5, 'partial_tolerance': 3.0, 'weight': 1.5, 'tip': 'Engagement Rate = 1,950 ÷ 3,000 × 100 = 65%.'},
                        {'type': 'number_tolerance', 'field': 'sessions_per_user', 'expected': 1.5, 'tolerance': 0.1, 'partial_tolerance': 0.3, 'weight': 1.0, 'tip': 'Sessions per User = 3,000 ÷ 2,000 = 1.5.'},
                    ],
                },
                {
                    'key': 'report_matching',
                    'label': 'GA4 Report Navigation',
                    'max': 40,
                    'pass_feedback': 'Every business question matched to the right GA4 or Search Console report.',
                    'checks': [
                        {
                            'type': 'mapping_match',
                            'field': 'report_map',
                            'expected': {
                                'first_channel': 'user_acquisition',
                                'session_channel': 'traffic_acquisition',
                                'entry_page': 'landing_page',
                                'pre_click_queries': 'search_console',
                            },
                            'tip': 'New user discovery = User Acquisition, per-session source = Traffic Acquisition, entry page = Landing Page, search queries = Search Console.',
                        },
                    ],
                },
                {
                    'key': 'gsc_action',
                    'label': 'Pre-Click + Post-Click Insight Action',
                    'max': 25,
                    'pass_feedback': 'Spot on — linking GSC and GA4 turns raw clicks into real subscriber growth.',
                    'checks': [
                        {'type': 'equals', 'field': 'gsc_ga4_fix', 'expected': 'fix_above_fold_lead_magnet', 'tip': 'Fix above-the-fold clarity/speed and add a relevant lead magnet inside the high-traffic article.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm09-funnel-dropoff-analyst',
        'module_number': 9,
        'topic_title': 'Reading Funnels and Conversions',
        'order_index': 0,
        'title': 'GA4 Funnel Drop-Off & Landing Page Analyst',
        'lab_type': 'analyst',
        'estimated_minutes': 9,
        'preview_mode': 'ga4_funnel',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '9.11 Conversion Analysis',
            '9.12 Landing Page Analysis',
            '9.13 Campaign Analysis',
        ],
        'student_task_ref': 'Module 09 Student Task — Step 4: Spot Drop-Off & Compare Landing Pages',
        'scenario_brief': (
            '{brand}\'s GA4 Funnel Exploration shows 10,000 product/offer views, 2,400 '
            'Add-to-Cart/Start Form actions, 1,200 Checkout/Review steps, and only 240 '
            'completed conversions. Find the biggest drop-off step, calculate its drop-off %, '
            'compare Landing Page A vs Landing Page B, and prescribe the highest-impact fix.'
        ),
        'business_context': {
            'note': 'Simulated GA4 funnel exploration (fictional practice data).',
            'items': [
                {'label': 'Step 1 · View Offer', 'value': '10,000 users'},
                {'label': 'Step 2 · Start Form / Cart', 'value': '2,400 users (76% drop)'},
                {'label': 'Step 3 · Begin Checkout', 'value': '1,200 users (50% drop)'},
                {'label': 'Step 4 · Complete Action', 'value': '240 users (check drop %!)'},
                {'label': 'Landing A vs Landing B', 'value': 'A: 2,000 → 30 leads | B: 1,800 → 90 leads'},
            ],
        },
        'tasks': [
            'Order the 4 GA4 funnel stages from first view to final Key Event.',
            'Calculate Step 3 → Step 4 drop-off %: (1,200 − 240) ÷ 1,200 × 100.',
            'Pick which landing page wins on conversion rate (A or B) and calculate Page B\'s CVR %.',
            'Write a concise 1–2 sentence fix recommendation for {brand} referencing the checkout leak.',
        ],
        'inputs_schema': [
            {
                'id': 'funnel_order',
                'type': 'ordering',
                'label': 'Order the 4 GA4 conversion funnel events',
                'items': [
                    {'id': 'purchase', 'label': 'purchase / generate_lead (completed)'},
                    {'id': 'view_item', 'label': 'view_item (landing / offer view)'},
                    {'id': 'begin_checkout', 'label': 'begin_checkout (review / fee step)'},
                    {'id': 'add_to_cart', 'label': 'add_to_cart / start_form'},
                ],
            },
            {
                'id': 'checkout_dropoff_pct',
                'type': 'number',
                'label': 'Drop-off % from Begin Checkout (1,200) to Complete (240)',
                'hint': 'Formula: (1,200 − 240) ÷ 1,200 × 100.',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'winning_page',
                'type': 'single_choice',
                'label': 'Which landing page converts better?',
                'options': [
                    {'value': 'page_b', 'label': 'Page B (90 leads from 1,800 sessions — higher CVR)'},
                    {'value': 'page_a', 'label': 'Page A (30 leads from 2,000 sessions — more sessions)'},
                ],
            },
            {
                'id': 'page_b_cvr_pct',
                'type': 'number',
                'label': 'Page B Conversion Rate (%) — 90 ÷ 1,800 × 100',
                'unit': '%',
                'min': 0,
                'max': 100,
                'step': 0.1,
            },
            {
                'id': 'fix_action',
                'type': 'textarea',
                'label': 'Recommend one concrete fix for the 80% checkout drop-off at {brand}',
                'hint': 'Think: surprise fees, mobile form friction, slow load, or missing payment/trust proof.',
                'placeholder': 'e.g. Show total pricing and delivery fees upfront before checkout at {brand}, add mobile UPI/trust badges, and simplify the final form step.',
                'rows': 3,
                'minChars': 35,
                'maxChars': 220,
            },
        ],
        'scoring_key': {
            'simulation': {
                'kind': 'ga4_funnel',
                'mode': 'funnel',
                'stages': [
                    {'label': 'View Offer', 'count': 10000},
                    {'label': 'Start Form / Cart', 'count': 2400},
                    {'label': 'Begin Checkout', 'count': 1200},
                    {'label': 'Completed Key Event', 'count': 240},
                ],
            },
            'criteria': [
                {
                    'key': 'funnel_seq',
                    'label': 'Funnel Stage Ordering',
                    'max': 20,
                    'pass_feedback': 'Accurate 4-step GA4 funnel sequence.',
                    'checks': [
                        {
                            'type': 'ordering_match',
                            'field': 'funnel_order',
                            'expected': ['view_item', 'add_to_cart', 'begin_checkout', 'purchase'],
                            'tip': 'Order: view_item → add_to_cart → begin_checkout → purchase.',
                        },
                    ],
                },
                {
                    'key': 'dropoff_math',
                    'label': 'Drop-Off & Landing Page CVR Math',
                    'max': 40,
                    'pass_feedback': 'Exact math: 80% checkout drop-off and 5.0% CVR on winning Page B.',
                    'checks': [
                        {'type': 'number_tolerance', 'field': 'checkout_dropoff_pct', 'expected': 80.0, 'tolerance': 0.5, 'partial_tolerance': 3.0, 'weight': 1.5, 'tip': 'Drop-off = (1,200 − 240) ÷ 1,200 × 100 = 80%.'},
                        {'type': 'equals', 'field': 'winning_page', 'expected': 'page_b', 'weight': 1, 'tip': 'Page B (5.0% CVR) outperforms Page A (1.5% CVR) by more than 3×.'},
                        {'type': 'number_tolerance', 'field': 'page_b_cvr_pct', 'expected': 5.0, 'tolerance': 0.2, 'partial_tolerance': 1.0, 'weight': 1, 'tip': 'Page B CVR = 90 ÷ 1,800 × 100 = 5.0%.'},
                    ],
                },
                {
                    'key': 'fix_recommendation',
                    'label': 'Actionable Checkout Fix Plan',
                    'max': 40,
                    'pass_feedback': 'Clear, high-impact recommendation targeting checkout friction and trust.',
                    'checks': [
                        {'type': 'length_range', 'field': 'fix_action', 'min': 35, 'max': 220, 'weight': 1, 'tip': 'Write a focused 1–2 sentence fix (35–220 chars).'},
                        {'type': 'contains_any', 'field': 'fix_action', 'terms': ['fee', 'price', 'pricing', 'delivery', 'charge', 'mobile', 'speed', 'trust', 'upi', 'form', 'checkout', 'payment', 'simplify', 'upfront', 'review', 'page b'], 'min_hits': 2, 'weight': 2, 'tip': 'Mention concrete fixes like upfront fees, mobile speed, simpler form, payment options, or trust proof.'},
                    ],
                },
            ],
        },
    },
    {
        'slug': 'm09-utm-roas-roi-builder',
        'module_number': 9,
        'topic_title': 'UTM Tracking and Attribution',
        'order_index': 0,
        'title': 'UTM Campaign URL Builder & ROAS/ROI Allocator',
        'lab_type': 'allocator',
        'estimated_minutes': 9,
        'preview_mode': 'ga4_funnel',
        'xp_reward': 65,
        'passing_score': 70,
        'guide_subtopics': [
            '9.9 Traffic Sources & UTM Parameters',
            '9.13 Campaign Analysis',
            '9.14 ROI & ROAS',
        ],
        'student_task_ref': 'Module 09 Student Task — Steps 5–6: UTM Links & ROAS / ROI Calculations',
        'scenario_brief': (
            '{brand} shares the same offer link across Instagram, WhatsApp, and Email — so GA4 '
            'lumps them together as Direct/Unassigned! Build a clean lowercase UTM link (watch it '
            'assemble live on the right), verify UTM tagging rules, compute exact ROAS and ROI '
            'for the guide\'s campaign scenario (₹40,000 ad spend, ₹1,60,000 revenue, ₹90,000 '
            'product/other costs), and split your monthly analytics focus.'
        ),
        'business_context': {
            'note': 'Simulated campaign economics (Student Task Module 09, fictional practice data).',
            'capstonePath': '/simulate/ga4',
            'capstoneLabel': 'Open full GA4 Analytics capstone simulator',
            'items': [
                {'label': 'Ad spend', 'value': '₹40,000'},
                {'label': 'Revenue earned', 'value': '₹1,60,000'},
                {'label': 'Product & other costs', 'value': '₹90,000'},
                {'label': 'Total cost (ads + product/other)', 'value': '₹1,30,000'},
            ],
        },
        'tasks': [
            'Enter clean lowercase utm_source, utm_medium, and utm_campaign tags for an Instagram Reel campaign.',
            'Tick the clean UTM tagging rules (consistent casing, underscores, never on internal links).',
            'Calculate ROAS = Revenue ÷ Ad Spend.',
            'Calculate ROI (%) = (Revenue − Total Cost) ÷ Total Cost × 100.',
            'Allocate 100% of your weekly analytics review time across key growth lenses.',
        ],
        'inputs_schema': [
            {
                'id': 'utm_source',
                'type': 'text',
                'label': 'utm_source (where traffic comes from)',
                'hint': 'Lowercase, no spaces (e.g. instagram, whatsapp, newsletter).',
                'placeholder': 'instagram',
                'minChars': 3,
                'maxChars': 25,
            },
            {
                'id': 'utm_medium',
                'type': 'text',
                'label': 'utm_medium (channel type)',
                'hint': 'Lowercase, no spaces (e.g. paid_social, social, email, cpc).',
                'placeholder': 'paid_social',
                'minChars': 3,
                'maxChars': 25,
            },
            {
                'id': 'utm_campaign',
                'type': 'text',
                'label': 'utm_campaign (specific campaign name)',
                'hint': 'Lowercase with underscores/hyphens (e.g. launch_offer_2026 or diwali_sale).',
                'placeholder': 'launch_offer_2026',
                'minChars': 5,
                'maxChars': 40,
            },
            {
                'id': 'utm_rules',
                'type': 'checklist',
                'label': 'Tick every accurate UTM tagging rule',
                'items': [
                    {'id': 'lowercase_consistent', 'label': 'Keep tags lowercase and consistent (instagram vs Instagram splits reports)'},
                    {'id': 'no_spaces', 'label': 'Use underscores or hyphens instead of spaces'},
                    {'id': 'external_only', 'label': 'Use UTMs on external campaign links only (never internal menu links)'},
                    {'id': 'internal_links', 'label': 'Add UTMs to internal navbar links on your own website'},
                    {'id': 'put_passwords', 'label': 'Include customer phone numbers or passwords inside utm_campaign'},
                ],
            },
            {
                'id': 'roas_x',
                'type': 'number',
                'label': 'ROAS (x) — Revenue ÷ Ad Spend',
                'hint': '₹1,60,000 ÷ ₹40,000.',
                'unit': 'x',
                'min': 0,
                'max': 50,
                'step': 0.1,
            },
            {
                'id': 'roi_pct',
                'type': 'number',
                'label': 'ROI (%) — (Revenue − Total Cost) ÷ Total Cost × 100',
                'hint': 'Total cost = ₹40,000 + ₹90,000 = ₹1,30,000.',
                'unit': '%',
                'min': -100,
                'max': 500,
                'step': 0.1,
            },
            {
                'id': 'analytics_split',
                'type': 'allocation',
                'label': 'Allocate 100% of your weekly GA4 analytics review time',
                'target': 100,
                'defaults': {'acquisition_utm': 25, 'funnel_cro': 25, 'campaign_roas': 25, 'search_console': 25},
                'channels': [
                    {'key': 'acquisition_utm', 'label': 'Acquisition & UTM Campaign Tracking'},
                    {'key': 'funnel_cro', 'label': 'Funnel Drop-Off & Landing Page CVR'},
                    {'key': 'campaign_roas', 'label': 'Key Events, Revenue & ROAS/ROI'},
                    {'key': 'search_console', 'label': 'Search Console Queries & Post-Click'},
                ],
            },
        ],
        'scoring_key': {
            'simulation': {'kind': 'ga4_funnel', 'mode': 'utm'},
            'criteria': [
                {
                    'key': 'utm_tags',
                    'label': 'Clean UTM Link Parameters',
                    'max': 30,
                    'pass_feedback': 'Clean, lowercase, GA4-ready UTM link that keeps campaign attribution crisp.',
                    'checks': [
                        {'type': 'contains_any', 'field': 'utm_source', 'terms': ['instagram', 'ig', 'meta', 'facebook', 'whatsapp', 'email', 'newsletter'], 'min_hits': 1, 'weight': 1, 'tip': 'Use a clean lowercase utm_source such as instagram, whatsapp, or email.'},
                        {'type': 'excludes_any', 'field': 'utm_source', 'terms': [' '], 'weight': 0.5, 'tip': 'Remove spaces from utm_source.'},
                        {'type': 'contains_any', 'field': 'utm_medium', 'terms': ['social', 'paid_social', 'cpc', 'email', 'whatsapp', 'broadcast', 'reel', 'reels'], 'min_hits': 1, 'weight': 1, 'tip': 'Use a standard utm_medium like paid_social, social, email, or cpc.'},
                        {'type': 'excludes_any', 'field': 'utm_medium', 'terms': [' '], 'weight': 0.5, 'tip': 'Remove spaces from utm_medium.'},
                        {'type': 'length_range', 'field': 'utm_campaign', 'min': 5, 'max': 40, 'weight': 1, 'tip': 'Name utm_campaign clearly (5–40 chars).'},
                        {'type': 'excludes_any', 'field': 'utm_campaign', 'terms': [' '], 'weight': 0.5, 'tip': 'Use underscores or hyphens instead of spaces in utm_campaign.'},
                    ],
                },
                {
                    'key': 'utm_hygiene',
                    'label': 'UTM Governance Checklist',
                    'max': 20,
                    'pass_feedback': 'Great UTM hygiene — lowercase, no spaces, external links only, zero PII.',
                    'checks': [
                        {
                            'type': 'checklist_score',
                            'field': 'utm_rules',
                            'good': ['lowercase_consistent', 'no_spaces', 'external_only'],
                            'bad': ['internal_links', 'put_passwords'],
                            'tip': 'Keep UTMs lowercase, spaceless, and external-only — never put personal data or internal links in UTMs.',
                        },
                    ],
                },
                {
                    'key': 'roas_roi_math',
                    'label': 'ROAS & ROI Calculations',
                    'max': 30,
                    'pass_feedback': 'Spot-on! 4.0× ROAS and ~23.1% true business ROI.',
                    'checks': [
                        {'type': 'number_tolerance', 'field': 'roas_x', 'expected': 4.0, 'tolerance': 0.1, 'partial_tolerance': 0.5, 'weight': 1.5, 'tip': 'ROAS = ₹1,60,000 ÷ ₹40,000 = 4.0 (4x).'},
                        {'type': 'number_tolerance', 'field': 'roi_pct', 'expected': 23.1, 'tolerance': 0.6, 'partial_tolerance': 3.0, 'weight': 1.5, 'tip': 'ROI = (1,60,000 − 1,30,000) ÷ 1,30,000 × 100 ≈ 23.1%.'},
                    ],
                },
                {
                    'key': 'review_split',
                    'label': 'Weekly Analytics Time Allocation',
                    'max': 20,
                    'pass_feedback': 'Balanced weekly review across acquisition, funnels, ROI, and search.',
                    'checks': [
                        {'type': 'allocation_sum', 'field': 'analytics_split', 'target': 100, 'tolerance': 1, 'weight': 1, 'tip': 'Make sure your weekly review time totals 100%.'},
                        {
                            'type': 'allocation_targets',
                            'field': 'analytics_split',
                            'ranges': {'acquisition_utm': [15, 35], 'funnel_cro': [20, 40], 'campaign_roas': [20, 40], 'search_console': [10, 30]},
                            'weight': 1.5,
                            'tip': 'Give meaningful focus to funnels (20–40%) and ROI (20–40%), plus acquisition & Search Console.',
                        },
                    ],
                },
            ],
        },
    },
]
