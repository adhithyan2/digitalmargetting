# Topic Simulator Labs (Chunk 4: Modules 10–12)

Hands-on practice-brand personalized labs for **every topic** in Modules 10, 11, and 12 (9 draft labs, 70–60 XP each, reusing the existing `metrics` live preview mode and deterministic `rubric_v1` scoring engine).

All scenarios, AI outputs, tool scorecards, prompt benchmarks, and agent blueprints are **draft content pending trainer verification** and use clearly labelled **simulated practice data**.

## Wiring

- Definitions: `backend/lasak_content/labs_10_12.py` (`LABS_10_12`)
- Loader: imported and appended in `_load_lab_definitions()` inside `backend/lasak_labs_service.py`
- Tests: `backend/tests/test_topic_labs_10_12.py`
- Zero edits to `TopicLab.jsx`, `lasak_labs_engine.py`, or existing migrations/routes (minimized merge-conflict surface with parallel M07–09 branch).

## Labs Included (9 Labs, All 7 Lab Types Covered)

| Module | Topic | Slug | Type | Preview | XP |
| --- | --- | --- | --- | --- | --- |
| 10 | Surveying AI Marketing Tools | `m10-ai-tool-picker-scorecard` | `analyst` | `metrics` | 60 |
| 10 | Verifying AI Output | `m10-ai-output-fact-checker` | `checker` | `metrics` | 65 |
| 10 | Fact-Check Challenge | `m10-fact-check-copy-brief-lab` | `writer` | `metrics` | 65 |
| 11 | Prompt Patterns for Marketers | `m11-prompt-anatomy-builder` | `builder` | `metrics` | 65 |
| 11 | Reusable Templates | `m11-prompt-template-library-lab` | `planner` | `metrics` | 65 |
| 11 | Testing and Refining Prompts | `m11-prompt-fixer-refiner` | `editor` | `metrics` | 65 |
| 12 | What an Agent Is | `m12-agent-vs-automation-designer` | `builder` | `metrics` | 65 |
| 12 | Mapping Inputs and Outputs | `m12-agent-workflow-mapper` | `planner` | `metrics` | 70 |
| 12 | Human-in-the-Loop Design | `m12-human-approval-planner` | `allocator` | `metrics` | 70 |

## Notes

- Prompt template variables taught to students in `m11-prompt-template-library-lab` use double braces (`{{product}}`, `{{target_group}}`, `{{offer_facts}}`, `{{tone}}`, `{{channel}}`, etc.) so they never collide with single-brace practice-brand placeholders (`{brand}`, `{business_type}`, `{city}`, `{audience}`, `{offer}`, `{price_range}`).
- The `contains_count` checks in `m11-prompt-template-library-lab` match closing suffixes (`product}}`, `target_group}}`, etc.) to stay compatible with `_term_in()`'s `\b` word-boundary regex without editing `lasak_labs_engine.py`.
- All 9 labs reuse `preview_mode='metrics'` (simulated completion/readiness metrics + rubric score after submission). No domain-specific preview cards (e.g., prompt-diff viewer, interactive agent flowchart canvas) were added to keep shared UI/engine files untouched.
