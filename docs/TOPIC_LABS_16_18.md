# Topic Simulator Labs (Chunk 6: Modules 16–18)

Hands-on practice-brand personalized labs for **every topic** in Modules 16, 17, and 18 (9 draft labs, 65–70 XP each, reusing the existing `metrics` live preview mode and deterministic `rubric_v1` scoring engine).

All CRM records, lead scores, threat scenarios, permissions audits, budgets, ROAS figures, and pitch contexts are **draft content pending trainer verification** and use clearly labelled **simulated practice data**.

## Wiring

- Definitions: `backend/lasak_content/labs_16_18.py` (`LABS_16_18`)
- Loader: imported and appended in `_load_lab_definitions()` inside `backend/lasak_labs_service.py`
- Tests: `backend/tests/test_topic_labs_16_18.py`
- Zero edits to `TopicLab.jsx`, `lasak_labs_engine.py`, or existing migrations/routes (minimized merge-conflict surface with parallel M13–15 branch).

## Labs Included (9 Labs, All 7 Lab Types Covered)

| Module | Topic | Slug | Type | Preview | XP |
| --- | --- | --- | --- | --- | --- |
| 16 | Lead Stages and Scoring | `m16-lead-scoring-builder` | `builder` | `metrics` | 65 |
| 16 | Routing and Follow-Up | `m16-followup-sequence-planner` | `planner` | `metrics` | 65 |
| 16 | Privacy and Consent | `m16-crm-pipeline-privacy-fixer` | `editor` | `metrics` | 65 |
| 17 | Threats and Failure Modes | `m17-data-privacy-threat-checker` | `checker` | `metrics` | 65 |
| 17 | Permissions and Secrets | `m17-risky-permissions-fixer` | `editor` | `metrics` | 70 |
| 17 | Your Risk Plan | `m17-incident-response-planner` | `allocator` | `metrics` | 70 |
| 18 | Capstone Brief and Plan | `m18-capstone-plan-builder` | `planner` | `metrics` | 70 |
| 18 | Build Your Marketing Agent | `m18-portfolio-readiness-checker` | `analyst` | `metrics` | 70 |
| 18 | Demo and Reflection | `m18-demo-pitch-writer` | `writer` | `metrics` | 70 |

## Notes

- All three Module 18 labs link directly to the existing Final Capstone Workspace (`/capstone`) via `business_context.capstonePath` and `business_context.capstoneLabel`, which `TopicLab.jsx` renders with zero frontend changes.
- Allocation labs (`m17-incident-response-planner`, `m18-capstone-plan-builder`) use 5%-step defaults summing to 100% to match the slider UI in `TopicLab.jsx`.
- All labs enforce DPDP/GDPR-aligned consent, opt-out sync, data minimisation, least-privilege permissions, secret hygiene, human approval gates, kill-switch incident response, and explicit simulated-data honesty.
