# Topic Simulator Labs (Chunks 1–3: Modules 01–09)

Reusable hands-on topic lab engine where students do real marketing work in real time using their own **practice brand**, see live simulated outcomes, receive deterministic rubric scores, and earn XP without double-awarding.

All lab scenarios and metrics are **draft content pending trainer verification** and use clearly labelled **simulated practice data**.

## Architecture

### Models (`backend/lasak_labs_models.py`, migration `0011_topic_labs`)
- `lasak_practice_brands`: one editable practice brand per student (`name`, `business_type`, `city`, `audience`, optional `offer`, `price_range`, `description`).
- `lasak_topic_labs`: declarative lab definition (`slug`, `module_id`, `topic_id`, `lab_type`, `scenario_brief`, `business_context`, `guide_subtopics`, `student_task_ref`, `tasks`, `inputs_schema`, server-only `scoring_key`, `preview_mode`, `passing_score`, `xp_reward`, `content_status`).
- `lasak_lab_attempts`: server-scored attempt history (`submission`, `score`, `passed`, `rubric`, `simulated_metrics`, `feedback`, `xp_awarded`, `engine_version`).

### Deterministic Engine (`backend/lasak_labs_engine.py`)
Pure Python with zero randomness, zero `eval`/`exec`, and zero network calls.
- Supports all 7 lab types: `builder`, `allocator`, `editor`, `writer`, `analyst`, `planner`, `checker`.
- Safe placeholder substitution via plain `str.replace`: `{brand}`, `{business_type}`, `{city}`, `{audience}`, `{offer}`, `{price_range}`.
- Check primitives: `non_empty`, `length_range`, `word_count`, `contains_any`, `contains_count`, `contains_brand`, `contains_city`, `contains_number`, `excludes_any`, `url_slug_check`, `equals`, `in_set`, `multi_match`, `mapping_match`, `ordering_match`, `number_tolerance`, `allocation_sum`, `allocation_targets`, `checklist_score`, `distinct_fields`, `field_count_filled`, `boolean_equals`.
- Live simulated preview modes: `seo_serp`, `landing_page`, `cro_form`, `speed_audit`, `channel_alloc`, `funnel`, `content_calendar`, `social_reel`, `search_ad_preview`, `meta_ad_preview`, `email_seq`, `ga4_funnel`, `metrics`.

### XP & Locking (`backend/lasak_labs_service.py`)
- Sequential unlocking reuses `lasak_service.compute_states()` — labs inherit their module/topic lock state.
- **Improvement-delta XP (no double XP)**:
  - `target_xp = round(lab.xp_reward * score / 100)`
  - Current earned XP is read from the append-only `lasak_xp_transactions` ledger (`source_type='topic_lab'`, `source_id=lab.id`).
  - Only `max(0, target_xp - prev_xp)` is awarded, using idempotency key `xp:student:<student_id>:lab:<lab_id>:ceiling:<target_xp>`.
  - Retrying with a lower or equal score awards `0 XP`. Client-sent `score`, `xp`, and `student_id` are ignored.

### APIs (`backend/routes/lasak_labs.py`, mounted under `/api/lasak`)
- `GET /api/lasak/practice-brand` — get current student's practice brand.
- `PUT /api/lasak/practice-brand` — create/update current student's practice brand.
- `GET /api/lasak/labs` — list published labs (optional `moduleId`, `moduleNumber`, `topicId`, `labType`) with lock/completion/bestScore/XP state.
- `GET /api/lasak/topics/<topic_id>/labs` — list labs for one topic.
- `GET /api/lasak/labs/<slug_or_id>` — lab detail personalized to practice brand (`scoring_key` never exposed).
- `POST /api/lasak/labs/<slug_or_id>/preview` — live simulated metrics preview (non-spoiler checks only).
- `POST /api/lasak/labs/<slug_or_id>/attempts` — server-scored attempt submission + delta XP award.
- `GET /api/lasak/labs/<slug_or_id>/attempts` — current student's attempt history and best score.
- `GET /api/lasak/labs/attempts/<attempt_id>` — single attempt (owner student or assigned staff/platform admin).

### Frontend
- `frontend/src/lasak/components/PracticeBrandCard.jsx` — reusable practice brand create/edit card (shown in Module 01, lab player, and simulations hub).
- `frontend/src/lasak/pages/TopicLab.jsx` — `/labs/:slug` player with brief, ordered task steps, interactive inputs, live simulated results panel, rubric breakdown, attempt history, and retry-to-improve flow.
- Linked from `TopicShell.jsx` (per-topic Hands-On Labs section) and `Simulations.jsx` (Topic Practice Labs with module filter chips).

## Labs Included in Chunk 1 (Modules 01–03, 14 Labs)

| Module | Topic | Slug | Type | XP |
| --- | --- | --- | --- | --- |
| 01 | What Digital Marketing Is | `m01-ecosystem-channel-builder` | `builder` | 50 |
| 01 | What Digital Marketing Is | `m01-practice-brand-positioning` | `writer` | 50 |
| 01 | Channels and Funnels | `m01-funnel-mapper-leak-finder` | `planner` | 55 |
| 01 | Audiences and Personas | `m01-buyer-persona-builder` | `builder` | 55 |
| 01 | Audiences and Personas | `m01-competitor-teardown` | `analyst` | 50 |
| 01 | Setting Marketing Goals and KPIs | `m01-smart-goal-budget-planner` | `allocator` | 60 |
| 02 | Landing Page Anatomy | `m02-landing-page-fixer` | `editor` | 55 |
| 02 | Calls to Action | `m02-headline-cta-copy-lab` | `writer` | 50 |
| 02 | Lead Forms and CRO Basics | `m02-lead-form-cro-sim` | `allocator` | 55 |
| 02 | Trust, Mobile and Page Performance | `m02-mobile-trust-speed-audit` | `checker` | 55 |
| 03 | How Search Engines Work | `m03-crawl-index-serp-diagnostic` | `analyst` | 55 |
| 03 | Keywords and Search Intent | `m03-keyword-intent-sorter` | `builder` | 60 |
| 03 | On-Page SEO Basics | `m03-onpage-seo-ranking-sim` | `editor` | 65 |
| 03 | Technical SEO and Site Audits | `m03-technical-offpage-audit` | `checker` | 55 |

## Labs Included in Chunk 2 (Modules 04–06, 12 Labs)

| Module | Topic | Slug | Type | Preview | XP |
| --- | --- | --- | --- | --- | --- |
| 04 | Content Strategy | `m04-content-funnel-planner` | `planner` | `metrics` | 55 |
| 04 | Planning a Content Calendar | `m04-weekly-content-calendar` | `builder` | `content_calendar` | 55 |
| 04 | Writing That Converts | `m04-converting-blog-story-writer` | `writer` | `metrics` | 60 |
| 04 | Repurposing and Distribution | `m04-repurposing-distribution-allocator` | `allocator` | `channel_alloc` | 55 |
| 05 | Choosing Platforms | `m05-platform-audience-matcher` | `analyst` | `metrics` | 55 |
| 05 | Content Pillars | `m05-content-pillar-hashtag-builder` | `builder` | `content_calendar` | 55 |
| 05 | Reels and Short Video | `m05-reel-hook-caption-fixer` | `editor` | `social_reel` | 60 |
| 05 | Engagement and Community | `m05-community-reply-analyst` | `checker` | `metrics` | 55 |
| 06 | How Google Ads Works | `m06-account-structure-builder` | `planner` | `search_ad_preview` | 55 |
| 06 | Keywords and Match Types | `m06-search-intent-match-sorter` | `builder` | `search_ad_preview` | 60 |
| 06 | Writing Search Ads | `m06-rsa-headline-copy-lab` | `writer` | `search_ad_preview` | 65 |
| 06 | Budgets, Bidding and Conversions | `m06-bidding-budget-allocator` | `allocator` | `channel_alloc` | 65 |

`m06-bidding-budget-allocator` links directly into the existing Google Ads capstone simulator (`/simulate/google-ads`) via `business_context.capstonePath`.

## Labs Included in Chunk 3 (Modules 07–09, 12 Labs)

| Module | Topic | Slug | Type | Preview | XP |
| --- | --- | --- | --- | --- | --- |
| 07 | Meta Ads Manager Tour | `m07-campaign-structure-objective` | `planner` | `meta_ad_preview` | 55 |
| 07 | Audiences and Targeting | `m07-audience-builder` | `builder` | `meta_ad_preview` | 60 |
| 07 | Creative That Stops the Scroll | `m07-creative-hook-copy-lab` | `writer` | `meta_ad_preview` | 65 |
| 07 | Budgets and Optimisation | `m07-budget-pixel-optimizer` | `allocator` | `meta_ad_preview` | 65 |
| 08 | Building a List Ethically | `m08-list-lead-magnet-checker` | `checker` | `email_seq` | 55 |
| 08 | Welcome Sequences | `m08-welcome-sequence-planner` | `planner` | `email_seq` | 60 |
| 08 | Nurture Campaigns | `m08-subject-whatsapp-broadcast-lab` | `writer` | `email_seq` | 65 |
| 08 | Opens, Clicks and Deliverability | `m08-deliverability-metrics-analyst` | `analyst` | `email_seq` | 65 |
| 09 | Measurement Foundations | `m09-ga4-event-parameter-builder` | `builder` | `ga4_funnel` | 55 |
| 09 | GA4 Reports Tour | `m09-ga4-report-reader` | `analyst` | `ga4_funnel` | 60 |
| 09 | Reading Funnels and Conversions | `m09-funnel-dropoff-analyst` | `analyst` | `ga4_funnel` | 65 |
| 09 | UTM Tracking and Attribution | `m09-utm-roas-roi-builder` | `allocator` | `ga4_funnel` | 65 |

Capstone links wired via `business_context.capstonePath`:
- `m07-budget-pixel-optimizer` → `/simulate/meta_ads`
- `m08-deliverability-metrics-analyst` → `/simulate/email`
- `m09-utm-roas-roi-builder` → `/simulate/ga4`

## How to Add Labs for Modules 10–18 Next

1. Create `backend/lasak_content/labs_07_09.py` exporting `LABS_07_09 = [...]` using the exact same dictionary shape as `labs_01_03.py` and `labs_04_06.py`:
   - `slug` (unique, e.g. `m07-meta-audience-builder`)
   - `module_number` (int 7–18) and `topic_title` (exact match to `lasak_seed_data.PHASES`)
   - `lab_type` (`builder|allocator|editor|writer|analyst|planner|checker`)
   - `scenario_brief`, `business_context`, `guide_subtopics`, `student_task_ref`, `tasks`
   - `inputs_schema` (public controls only — never put answers here)
   - `scoring_key` (`{'simulation': {'kind': ...}, 'criteria': [...]}` summing to 100)
   - `xp_reward` (recommended 50–70 XP for 5–10 minute topic labs)
2. Import and extend the list in `_load_lab_definitions()` inside `backend/lasak_labs_service.py`.
3. Optionally add a domain-specific live preview branch inside `_simulate_metrics()` in `backend/lasak_labs_engine.py` (e.g. `email_seq`, `meta_budget`, `ga4_funnel`, `prompt_rubric`, `security_risk`) and a matching card block in `LivePreviewPanel` inside `TopicLab.jsx`.
4. Run `cd backend && python seed_lasak.py` (idempotent — updates draft labs, skips trainer-verified labs).
5. Add determinism, leak-check, lock, and XP-delta tests in `backend/tests/test_topic_labs.py` (or `test_topic_labs_04_06.py`).
