// v3 Phase 7/12 simulator plugin registry (frontend mirror of the
// backend registry in lasak_simulator.py). Contract per type:
// { type, Workspace({config, draft, onChange, mode}), draftSchema,
//   tutorialTargets } — tutorialTargets empty in Simulate mode:
// full-screen simulations never show tutorial overlays.
// Phase 12: every type is built. Keyword Research has its own
// workspace; the remaining 17 types are config-driven (fields come
// from the server attempt payload) across three distinct workspace
// components built with Antigravity.
import KeywordSimulatorWorkspace from './KeywordSimulatorWorkspace';
import AdsSimulatorWorkspace from './AdsSimulatorWorkspace';
import GrowthSimulatorWorkspace from './GrowthSimulatorWorkspace';
import AgentSimulatorWorkspace from './AgentSimulatorWorkspace';

const entry = (type, Workspace, draftSchema = []) => ({
  type, Workspace, draftSchema, tutorialTargets: [],
});

export const SIMULATOR_REGISTRY = {
  'keyword-research': entry('keyword-research',
    KeywordSimulatorWorkspace,
    ['businessDescription', 'audience', 'query', 'searched',
      'primaryKeyword', 'primaryIntent', 'secondaryKeywords',
      'mappedPage', 'strategy']),
  'business-brief': entry('business-brief', GrowthSimulatorWorkspace),
  'on-page-seo': entry('on-page-seo', GrowthSimulatorWorkspace),
  'seo-audit': entry('seo-audit', GrowthSimulatorWorkspace),
  'content-studio': entry('content-studio', GrowthSimulatorWorkspace),
  social: entry('social', AdsSimulatorWorkspace),
  'google-ads': entry('google-ads', AdsSimulatorWorkspace),
  'meta-ads': entry('meta-ads', AdsSimulatorWorkspace),
  'email-crm': entry('email-crm', GrowthSimulatorWorkspace),
  analytics: entry('analytics', GrowthSimulatorWorkspace),
  'ai-tools': entry('ai-tools', AgentSimulatorWorkspace),
  'prompt-studio': entry('prompt-studio', AgentSimulatorWorkspace),
  'agent-design': entry('agent-design', AgentSimulatorWorkspace),
  workflow: entry('workflow', AgentSimulatorWorkspace),
  reporting: entry('reporting', AgentSimulatorWorkspace),
  'lead-crm': entry('lead-crm', AgentSimulatorWorkspace),
  security: entry('security', AgentSimulatorWorkspace),
  'final-project': entry('final-project', AgentSimulatorWorkspace),
};

// Phase 12: no planned/unbuilt simulator types remain.
export const PLANNED_SIMULATOR_TYPES = [];
