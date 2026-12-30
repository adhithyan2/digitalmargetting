// Mirror of backend/lasak_tools_registry.py (31 simulated tools).
export const TOOL_PHASES = [
  {
    "number": 1,
    "title": "Digital Marketing"
  },
  {
    "number": 2,
    "title": "AI Tools & Prompting"
  },
  {
    "number": 3,
    "title": "AI Agents & Automation"
  },
  {
    "number": 4,
    "title": "Capstone"
  }
];
export const TOOLS = [
  {
    "key": "website-builder",
    "name": "Website Builder / Landing Editor",
    "modules": [
      2
    ],
    "kind": "new",
    "href": "/tools/website-builder",
    "workspace": "website-builder",
    "blurb": "Build a landing page with live preview",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "seo-research",
    "name": "SEO Research",
    "modules": [
      3
    ],
    "kind": "reused",
    "href": "/labs/m03-keyword-intent-sorter",
    "workspace": null,
    "blurb": "Keyword intent research lab",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "seo-audit",
    "name": "SEO Audit Dashboard",
    "modules": [
      3
    ],
    "kind": "reused",
    "href": "/simulate/seo",
    "workspace": null,
    "blurb": "Site audit simulation",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "content-studio",
    "name": "Content Creation Studio",
    "modules": [
      4
    ],
    "kind": "reused",
    "href": "/labs/m04-converting-blog-story-writer",
    "workspace": null,
    "blurb": "Blog/story writer lab",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "social-dashboard",
    "name": "Social Media Management Dashboard",
    "modules": [
      5
    ],
    "kind": "reused",
    "href": "/simulate/social_content",
    "workspace": null,
    "blurb": "Content calendar studio",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "post-designer",
    "name": "Social Post Designer",
    "modules": [
      5
    ],
    "kind": "new",
    "href": "/tools/post-designer",
    "workspace": "post-designer",
    "blurb": "Design a social post with live canvas",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "google-ads",
    "name": "Google Ads Search Simulator",
    "modules": [
      6
    ],
    "kind": "reused",
    "href": "/simulate/google-ads",
    "workspace": null,
    "blurb": "Search campaign simulator",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "meta-ads",
    "name": "Meta Ads Simulator",
    "modules": [
      7
    ],
    "kind": "reused",
    "href": "/simulate/meta_ads",
    "workspace": null,
    "blurb": "Meta campaign builder simulation",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "email-builder",
    "name": "Email Campaign Builder",
    "modules": [
      8
    ],
    "kind": "reused",
    "href": "/simulate/email",
    "workspace": null,
    "blurb": "Email nurture sequence lab",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "whatsapp",
    "name": "WhatsApp Marketing Simulator",
    "modules": [
      8
    ],
    "kind": "new",
    "href": "/tools/whatsapp",
    "workspace": "whatsapp",
    "blurb": "Broadcast template + simulated chat",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "crm",
    "name": "CRM / Lead Dashboard",
    "modules": [
      8,
      16
    ],
    "kind": "new",
    "href": "/tools/crm",
    "workspace": "crm-kanban",
    "blurb": "Lead pipeline kanban board",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "analytics",
    "name": "Analytics Dashboard (GA4-style)",
    "modules": [
      9
    ],
    "kind": "reused",
    "href": "/simulate/ga4",
    "workspace": null,
    "blurb": "GA4 analytics lab",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "tag-manager",
    "name": "Tag Manager Simulator",
    "modules": [
      6,
      9
    ],
    "kind": "new",
    "href": "/tools/tag-manager",
    "workspace": "tag-manager",
    "blurb": "Tags, triggers and test events",
    "phase": 1,
    "simulated": true
  },
  {
    "key": "ai-chat",
    "name": "AI Chat Assistant",
    "modules": [
      10
    ],
    "kind": "reused",
    "href": "/tutor",
    "workspace": null,
    "blurb": "LASAK AI tutor",
    "phase": 2,
    "simulated": true
  },
  {
    "key": "image-gen",
    "name": "AI Image Generation Workspace",
    "modules": [
      10
    ],
    "kind": "new",
    "href": "/tools/image-gen",
    "workspace": "image-gen",
    "blurb": "Simulated image generation from prompts",
    "phase": 2,
    "simulated": true
  },
  {
    "key": "ai-tool-comparison",
    "name": "AI Tool Comparison",
    "modules": [
      10
    ],
    "kind": "reused",
    "href": "/labs/m10-ai-tool-picker-scorecard",
    "workspace": null,
    "blurb": "AI tool picker scorecard",
    "phase": 2,
    "simulated": true
  },
  {
    "key": "prompt-studio",
    "name": "Prompt Engineering Studio",
    "modules": [
      11
    ],
    "kind": "reused",
    "href": "/labs/m11-prompt-anatomy-builder",
    "workspace": null,
    "blurb": "Prompt anatomy builder lab",
    "phase": 2,
    "simulated": true
  },
  {
    "key": "prompt-testing",
    "name": "Prompt Testing / Evaluation",
    "modules": [
      11
    ],
    "kind": "new",
    "href": "/tools/prompt-testing",
    "workspace": "prompt-testing",
    "blurb": "Score prompts against test cases",
    "phase": 2,
    "simulated": true
  },
  {
    "key": "prompt-catalogue",
    "name": "Prompt Template Catalogue",
    "modules": [
      11
    ],
    "kind": "reused",
    "href": "/prompts",
    "workspace": null,
    "blurb": "Prompt library catalogue",
    "phase": 2,
    "simulated": true
  },
  {
    "key": "prompt-library",
    "name": "Personal Prompt Library",
    "modules": [
      11
    ],
    "kind": "reused",
    "href": "/prompts",
    "workspace": null,
    "blurb": "Your saved prompts",
    "phase": 2,
    "simulated": true
  },
  {
    "key": "agent-builder",
    "name": "AI Agent Builder",
    "modules": [
      12
    ],
    "kind": "reused",
    "href": "/labs/m12-agent-workflow-mapper",
    "workspace": null,
    "blurb": "Agent workflow mapper lab",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "model-config",
    "name": "AI Model Configuration Dashboard",
    "modules": [
      12
    ],
    "kind": "new",
    "href": "/tools/model-config",
    "workspace": "model-config",
    "blurb": "Temperature, tokens and cost simulator",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "workflow-builder",
    "name": "Visual Workflow Automation Builder",
    "modules": [
      13,
      14
    ],
    "kind": "reused",
    "href": "/workflows",
    "workspace": null,
    "blurb": "Workflow builder",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "webhook-tester",
    "name": "API Integration / Webhook Tester",
    "modules": [
      14
    ],
    "kind": "new",
    "href": "/tools/webhook-tester",
    "workspace": "webhook-tester",
    "blurb": "Simulated webhook requests + logs",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "ai-reporting",
    "name": "AI Marketing Analytics / Reporting",
    "modules": [
      15
    ],
    "kind": "reused",
    "href": "/labs/m15-weekly-report-builder",
    "workspace": null,
    "blurb": "Weekly report builder lab",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "crm-agent",
    "name": "AI CRM Agent Workspace",
    "modules": [
      16
    ],
    "kind": "reused",
    "href": "/labs/m16-lead-scoring-builder",
    "workspace": null,
    "blurb": "Lead scoring builder lab",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "agent-monitoring",
    "name": "AI Agent Monitoring / Execution Logs",
    "modules": [
      17
    ],
    "kind": "new",
    "href": "/tools/agent-monitoring",
    "workspace": "agent-monitoring",
    "blurb": "Simulated agent run logs",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "security-approvals",
    "name": "AI Security / Approval Dashboard",
    "modules": [
      17
    ],
    "kind": "new",
    "href": "/tools/security-approvals",
    "workspace": "security-approvals",
    "blurb": "Approve/reject agent actions",
    "phase": 3,
    "simulated": true
  },
  {
    "key": "command-centre",
    "name": "Integrated AI Marketing Command Centre",
    "modules": [
      18
    ],
    "kind": "new",
    "href": "/tools/command-centre",
    "workspace": "command-centre",
    "blurb": "All-channel KPI command view",
    "phase": 4,
    "simulated": true
  },
  {
    "key": "multi-agent",
    "name": "Multi-Agent Workflow Orchestrator",
    "modules": [
      18
    ],
    "kind": "new",
    "href": "/tools/multi-agent",
    "workspace": "multi-agent",
    "blurb": "Chain agents into a pipeline",
    "phase": 4,
    "simulated": true
  },
  {
    "key": "performance-dashboard",
    "name": "Marketing Performance Dashboard",
    "modules": [
      18
    ],
    "kind": "new",
    "href": "/tools/performance-dashboard",
    "workspace": "performance-dashboard",
    "blurb": "Channel performance reporting",
    "phase": 4,
    "simulated": true
  }
];
