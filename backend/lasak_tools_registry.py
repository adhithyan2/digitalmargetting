"""31 simulated tool interfaces (Increment 18, Project Scope Summary).

Original simulated interfaces inspired by professional workflows —
no third-party branding, logos or layouts copied. ``kind`` is
'reused' when an existing lab/simulation/page genuinely covers the
tool (href links there) or 'new' for a dedicated simulated workspace
under /tools/<key> (workspace = frontend component type).
"""

# key, name, modules, kind, href-or-workspace, blurb
_TOOLS = [
    ('website-builder', 'Website Builder / Landing Editor', [2],
     'new', 'website-builder', 'Build a landing page with live preview'),
    ('seo-research', 'SEO Research', [3], 'reused',
     '/labs/m03-keyword-intent-sorter', 'Keyword intent research lab'),
    ('seo-audit', 'SEO Audit Dashboard', [3], 'reused',
     '/simulate/seo', 'Site audit simulation'),
    ('content-studio', 'Content Creation Studio', [4], 'reused',
     '/labs/m04-converting-blog-story-writer', 'Blog/story writer lab'),
    ('social-dashboard', 'Social Media Management Dashboard', [5],
     'reused', '/simulate/social_content', 'Content calendar studio'),
    ('post-designer', 'Social Post Designer', [5], 'new',
     'post-designer', 'Design a social post with live canvas'),
    ('google-ads', 'Google Ads Search Simulator', [6], 'reused',
     '/simulate/google-ads', 'Search campaign simulator'),
    ('meta-ads', 'Meta Ads Simulator', [7], 'reused',
     '/simulate/meta_ads', 'Meta campaign builder simulation'),
    ('email-builder', 'Email Campaign Builder', [8], 'reused',
     '/simulate/email', 'Email nurture sequence lab'),
    ('whatsapp', 'WhatsApp Marketing Simulator', [8], 'new',
     'whatsapp', 'Broadcast template + simulated chat'),
    ('crm', 'CRM / Lead Dashboard', [8, 16], 'new', 'crm-kanban',
     'Lead pipeline kanban board'),
    ('analytics', 'Analytics Dashboard (GA4-style)', [9], 'reused',
     '/simulate/ga4', 'GA4 analytics lab'),
    ('tag-manager', 'Tag Manager Simulator', [6, 9], 'new',
     'tag-manager', 'Tags, triggers and test events'),
    ('ai-chat', 'AI Chat Assistant', [10], 'reused', '/tutor',
     'LASAK AI tutor'),
    ('image-gen', 'AI Image Generation Workspace', [10], 'new',
     'image-gen', 'Simulated image generation from prompts'),
    ('ai-tool-comparison', 'AI Tool Comparison', [10], 'reused',
     '/labs/m10-ai-tool-picker-scorecard', 'AI tool picker scorecard'),
    ('prompt-studio', 'Prompt Engineering Studio', [11], 'reused',
     '/labs/m11-prompt-anatomy-builder', 'Prompt anatomy builder lab'),
    ('prompt-testing', 'Prompt Testing / Evaluation', [11], 'new',
     'prompt-testing', 'Score prompts against test cases'),
    ('prompt-catalogue', 'Prompt Template Catalogue', [11], 'reused',
     '/prompts', 'Prompt library catalogue'),
    ('prompt-library', 'Personal Prompt Library', [11], 'reused',
     '/prompts', 'Your saved prompts'),
    ('agent-builder', 'AI Agent Builder', [12], 'reused',
     '/labs/m12-agent-workflow-mapper', 'Agent workflow mapper lab'),
    ('model-config', 'AI Model Configuration Dashboard', [12], 'new',
     'model-config', 'Temperature, tokens and cost simulator'),
    ('workflow-builder', 'Visual Workflow Automation Builder',
     [13, 14], 'reused', '/workflows', 'Workflow builder'),
    ('webhook-tester', 'API Integration / Webhook Tester', [14],
     'new', 'webhook-tester', 'Simulated webhook requests + logs'),
    ('ai-reporting', 'AI Marketing Analytics / Reporting', [15],
     'reused', '/labs/m15-weekly-report-builder',
     'Weekly report builder lab'),
    ('crm-agent', 'AI CRM Agent Workspace', [16], 'reused',
     '/labs/m16-lead-scoring-builder', 'Lead scoring builder lab'),
    ('agent-monitoring', 'AI Agent Monitoring / Execution Logs',
     [17], 'new', 'agent-monitoring', 'Simulated agent run logs'),
    ('security-approvals', 'AI Security / Approval Dashboard', [17],
     'new', 'security-approvals', 'Approve/reject agent actions'),
    ('command-centre', 'Integrated AI Marketing Command Centre',
     [18], 'new', 'command-centre', 'All-channel KPI command view'),
    ('multi-agent', 'Multi-Agent Workflow Orchestrator', [18],
     'new', 'multi-agent', 'Chain agents into a pipeline'),
    ('performance-dashboard', 'Marketing Performance Dashboard',
     [18], 'new', 'performance-dashboard',
     'Channel performance reporting'),
]

PHASES = [(1, 'Digital Marketing', range(1, 10)),
          (2, 'AI Tools & Prompting', range(10, 12)),
          (3, 'AI Agents & Automation', range(12, 18)),
          (4, 'Capstone', range(18, 19))]


def _phase(modules):
    for number, _title, module_range in PHASES:
        if modules[0] in module_range:
            return number
    return 1


TOOLS = [{
    'key': key, 'name': name, 'modules': modules, 'kind': kind,
    'href': target if kind == 'reused' else f'/tools/{key}',
    'workspace': None if kind == 'reused' else target,
    'blurb': blurb, 'phase': _phase(modules), 'simulated': True,
} for key, name, modules, kind, target, blurb in _TOOLS]

TOOL_KEYS = {tool['key'] for tool in TOOLS}
