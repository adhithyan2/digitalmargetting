# Topic Simulator Labs: Modules 13–15

Nine original draft hands-on labs covering **every seed topic** in Modules 13, 14, and 15, mapped directly to the Student Learning Guide subtopics and Student Tasks.

- **Status:** Draft content pending trainer verification (`content_status='draft'`).
- **Safety boundary:** Strictly **simulated practice data**. No arbitrary code execution, no live LLM calls, no live webhooks/APIs/emails, and no live workflow runs. Every workflow and agent lab includes explicit **human approval checkpoints**.
- **Engine reuse:** Uses the existing deterministic `topic-lab-v1` engine and `preview_mode='metrics'` with zero changes to `lasak_labs_engine.py`, database migrations, or `TopicLab.jsx`.

## Lab Inventory (9 Labs, 560 XP Total)

| Module | Seed Topic | Slug | Lab Type | Preview | XP | Guide Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| 13 | Agent Use Cases in Marketing | `m13-agent-use-case-picker` | `analyst` | `metrics` | 60 | 13.1–13.7, Student Task Step 1 |
| 13 | Tools and Memory | `m13-tool-memory-designer` | `builder` | `metrics` | 60 | 13.1, 13.2, 13.6, 13.8, Student Task Step 2 |
| 13 | Guardrails and Approvals | `m13-agent-brief-guardrails` | `writer` | `metrics` | 65 | 13.4, 13.8, Student Task Steps 4–6 |
| 14 | Trigger to Action Thinking | `m14-workflow-builder-lab` | `planner` | `metrics` | 60 | 14.1–14.3, 14.5–14.8, 14.11, Student Task Steps 1–5 |
| 14 | Connecting Steps Safely | `m14-error-fallback-planner` | `builder` | `metrics` | 60 | 14.4, 14.8–14.10, 14.12, Student Task Step 6 |
| 14 | Testing a Workflow | `m14-automation-fixer-lab` | `editor` | `metrics` | 65 | 14.10–14.12, Student Task Step 6 |
| 15 | Defining the Weekly Report | `m15-weekly-report-builder` | `allocator` | `metrics` | 60 | 15.1, 15.2, 15.7, 15.8, Student Task Steps 1–3 |
| 15 | Gathering Channel Data | `m15-anomaly-analyst` | `checker` | `metrics` | 65 | 15.1, 15.3, 15.5, Student Task Steps 1–3 |
| 15 | Reviewing Agent Drafts | `m15-insight-writer` | `writer` | `metrics` | 65 | 15.4, 15.6–15.8, Student Task Step 5 |

All 7 lab types (`builder`, `allocator`, `editor`, `writer`, `analyst`, `planner`, `checker`) are covered within Modules 13–15.

## What Students Practice

### Module 13 — AI Agents for Digital Marketing
- **Use-Case Picker (`m13-agent-use-case-picker`)**: Sort real marketing jobs into AI Agent vs Simple Automation vs Human Only, assign risk tiers (low/medium/high), select safe pilot agents, and weigh time saved against human verification cost.
- **Tools & Memory Designer (`m13-tool-memory-designer`)**: Classify working, episodic, semantic, and document memory; enforce least-privilege tool permissions (read/draft only); order the 5-step manual simulation loop; write a stale-memory expiry rule.
- **Agent Brief & Guardrails (`m13-agent-brief-guardrails`)**: Write a bounded Agent Instructions Brief with a human-approval stop; select allowlist, spend cap, audit log, and kill switch; route actions across auto-draft/approval/banned; define a prompt-injection defence rule.

### Module 14 — AI Agent Workflow Automation
- **Simulated Lead Workflow Builder (`m14-workflow-builder-lab`)**: Order `trigger → AI classify → condition router → Sheet log → human approval → approved follow-up`, match event/webhook/schedule/sheet-status triggers, choose Hot/Warm/Cold routing logic, and define the Sheet Status approval gate.
- **Error Handling & Fallback Planner (`m14-error-fallback-planner`)**: Select idempotency/dedup key, capped backoff retries, backup Sheet dead-letter queue, and admin alert; match 4 failure modes (`duplicate webhook`, `503`, `401`, `malformed AI JSON`); set retry cap; write a recovery plan.
- **Automation Fixer (`m14-automation-fixer-lab`)**: Diagnose Step 4 (`CRM Upsert` HTTP 401 expired token) in simulated run log `#WF-104`, choose a safe remediation (refresh token + restore Step 5 error alert + sandbox re-test), select 4 sandbox test cases, and document post-fix verification.

### Module 15 — AI Agent for Marketing Analytics & Reporting
- **Weekly Report Builder (`m15-weekly-report-builder`)**: Calculate W2 WoW Sessions change (`+20%`), CPL (`₹240`), and CVR (`3.3%`); pick 5 decision-tied KPIs; allocate report focus summing to 100%; write the Monday scheduled brief with alert threshold and human check.
- **Data Freshness & Anomaly Analyst (`m15-anomaly-analyst`)**: Triage normal Sunday dip vs real deploy regression vs sub-threshold noise vs stale/expired Meta Ads feed; pick pre-analysis data validation checks; mark missing feeds unavailable (never zero); write a data-warning callout.
- **Insight Writer & Draft Reviewer (`m15-insight-writer`)**: Verify mobile CVR (`1.0%`) and upside at `2.0%` (`120` total leads); reject unsupported causal/guarantee claims; rewrite a 4-part insight (`Observation → Possible reason → Impact → Action`) using uncertainty language; gate stakeholder email and budget shifts behind human approval.

## Files Added / Changed
- Added: `backend/lasak_content/labs_13_15.py`
- Wired: `backend/lasak_labs_service.py` (imports and appends `LABS_13_15`)
- Added: `backend/tests/test_topic_labs_13_15.py`
- Updated: `backend/tests/test_topic_labs.py` (relaxed hardcoded `== 38` assertions to `>= 38` for branch merge compatibility)
- Added: `docs/TOPIC_LABS_13_15.md`

## Known Limitations
- Previews use the generic `metrics` live preview mode (`Inputs Completed`, `Draft Completeness`, and live format checks) rather than bespoke workflow-graph or report-table SVG cards.
- No live Zapier/Make/n8n export, real GA4 pull, or real AI chat execution is performed inside the simulator.
- All scenarios, numbers, and feedback are draft content awaiting trainer verification.
