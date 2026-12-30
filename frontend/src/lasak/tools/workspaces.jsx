import React from 'react';
import {
  Button, Chip, Field, GlassCard, ProgressBar, Select, TextArea, TextInput,
} from '../components/primitives';

// Increment 18 simulated tool workspaces. Original interfaces, all data
// simulated/deterministic and labelled by the page. State is owned by
// ToolWorkspace and saved per student via the tools API.

const hash = (s) => [...String(s)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7);
const inr = (n) => `₹${Math.round(n).toLocaleString('en-IN')}`;
function Row({ children }) {
  return <div className="tw-grid tw-gap-4 lg:tw-grid-cols-2 tw-items-start">{children}</div>;
}
function Log({ lines }) {
  return (
    <div className="tw-rounded-lasak tw-bg-containerLow tw-p-3 tw-font-mono tw-text-xs tw-grid tw-gap-1"
      aria-label="Simulated log">
      {(lines || []).length === 0
        ? <span className="tw-text-muted">No activity yet — run something.</span>
        : lines.map((line, i) => <span key={i}>{line}</span>)}
    </div>
  );
}
function Bars({ data }) {
  const max = Math.max(...data.map((d) => d.value), 1);
  return (
    <div className="tw-grid tw-gap-2" aria-label="Simulated chart">
      {data.map((d) => (
        <div key={d.label} className="tw-grid tw-grid-cols-[110px_1fr_70px] tw-items-center tw-gap-2 tw-text-sm">
          <span className="tw-text-muted">{d.label}</span>
          <span className="tw-h-4 tw-rounded tw-bg-containerLow tw-overflow-hidden">
            <span className="tw-block tw-h-full tw-bg-primary" style={{ width: `${(d.value / max) * 100}%` }} />
          </span>
          <span className="tw-font-mono">{d.display ?? d.value}</span>
        </div>
      ))}
    </div>
  );
}
const slider = (label, value, min, max, onChange, suffix = '') => (
  <Field label={`${label}: ${value}${suffix}`} htmlFor={`slider-${label}`}>
    <input id={`slider-${label}`} type="range" min={min} max={max} value={value}
      className="tw-w-full" onChange={(e) => onChange(Number(e.target.value))} />
  </Field>
);

export function WebsiteBuilder({ state, set }) {
  const s = { headline: 'Fresh bakes, delivered daily', sub: 'Order by 9 AM for same-day delivery in Coimbatore.', cta: 'Order now', color: '#2563EB', showReviews: true, showPricing: false, ...state };
  const score = [s.headline.length >= 12, s.sub.length >= 30, s.cta.length >= 3, s.showReviews, s.showPricing]
    .filter(Boolean).length * 20;
  return (
    <Row>
      <GlassCard aria-label="Landing page editor">
        <div className="tw-grid tw-gap-3">
          <Field label="Headline" htmlFor="wb-headline"><TextInput id="wb-headline" value={s.headline} onChange={(e) => set({ ...s, headline: e.target.value })} /></Field>
          <Field label="Sub-headline" htmlFor="wb-sub"><TextArea id="wb-sub" rows={2} value={s.sub} onChange={(e) => set({ ...s, sub: e.target.value })} /></Field>
          <Field label="CTA button" htmlFor="wb-cta"><TextInput id="wb-cta" value={s.cta} onChange={(e) => set({ ...s, cta: e.target.value })} /></Field>
          <Field label="Brand colour" htmlFor="wb-color"><input id="wb-color" type="color" value={s.color} onChange={(e) => set({ ...s, color: e.target.value })} /></Field>
          <label className="tw-flex tw-gap-2 tw-text-sm"><input type="checkbox" checked={s.showReviews} onChange={(e) => set({ ...s, showReviews: e.target.checked })} /> Reviews section</label>
          <label className="tw-flex tw-gap-2 tw-text-sm"><input type="checkbox" checked={s.showPricing} onChange={(e) => set({ ...s, showPricing: e.target.checked })} /> Pricing section</label>
          <ProgressBar percent={score} label={`Landing readiness ${score}%`} ariaLabel="Landing readiness" />
        </div>
      </GlassCard>
      <GlassCard aria-label="Live preview">
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-p-6 tw-text-center">
          <h3 className="tw-font-display tw-text-2xl tw-font-bold">{s.headline || 'Your headline'}</h3>
          <p className="tw-text-muted tw-mt-2">{s.sub}</p>
          <button type="button" className="tw-mt-4 tw-px-5 tw-py-2 tw-rounded-full tw-text-white tw-font-semibold"
            style={{ background: s.color }}>{s.cta || 'CTA'}</button>
          {s.showReviews && <p className="tw-mt-5 tw-text-sm">★★★★★ “Best sourdough in town” — Priya (simulated review)</p>}
          {s.showPricing && <p className="tw-mt-3 tw-text-sm">Plans from {inr(499)}/month (simulated)</p>}
        </div>
      </GlassCard>
    </Row>
  );
}

export function PostDesigner({ state, set }) {
  const s = { text: 'Weekend offer: 20% off all cakes', bg: '#7C3AED', size: 28, template: 'offer', caption: '', ...state };
  return (
    <Row>
      <GlassCard aria-label="Post designer controls">
        <div className="tw-grid tw-gap-3">
          <Field label="Post text" htmlFor="pd-text"><TextArea id="pd-text" rows={2} value={s.text} onChange={(e) => set({ ...s, text: e.target.value })} /></Field>
          <Field label="Template" htmlFor="pd-template">
            <Select id="pd-template" value={s.template} onChange={(e) => set({ ...s, template: e.target.value })}>
              <option value="offer">Offer</option><option value="quote">Quote</option><option value="announcement">Announcement</option>
            </Select>
          </Field>
          <Field label="Background" htmlFor="pd-bg"><input id="pd-bg" type="color" value={s.bg} onChange={(e) => set({ ...s, bg: e.target.value })} /></Field>
          {slider('Font size', s.size, 16, 44, (v) => set({ ...s, size: v }), 'px')}
          <Field label="Caption + hashtags" htmlFor="pd-caption"><TextArea id="pd-caption" rows={2} value={s.caption} placeholder="#bakery #coimbatore" onChange={(e) => set({ ...s, caption: e.target.value })} /></Field>
          <p className="tw-text-sm tw-text-muted">Hashtags: {(s.caption.match(/#\w+/g) || []).length} · Caption chars: {s.caption.length}/2200</p>
        </div>
      </GlassCard>
      <GlassCard aria-label="Post preview">
        <div className="tw-aspect-square tw-rounded-lasak tw-flex tw-flex-col tw-items-center tw-justify-center tw-text-center tw-p-6 tw-text-white"
          style={{ background: `linear-gradient(135deg, ${s.bg}, #111827)` }}>
          <span className="tw-text-xs tw-uppercase tw-tracking-widest">{s.template}</span>
          <p className="tw-font-display tw-font-bold tw-mt-2" style={{ fontSize: s.size }}>{s.text}</p>
        </div>
        {s.caption && <p className="tw-text-sm tw-mt-3">{s.caption}</p>}
      </GlassCard>
    </Row>
  );
}

export function WhatsAppSim({ state, set }) {
  const s = { template: 'Hi {{name}}, your order is ready for pickup!', audience: 250, sent: null, ...state };
  const send = () => {
    const h = hash(s.template + s.audience);
    set({ ...s, sent: { delivered: Math.round(s.audience * (0.9 + (h % 9) / 100)), read: Math.round(s.audience * (0.55 + (h % 20) / 100)), replies: Math.round(s.audience * (0.04 + (h % 8) / 100)) } });
  };
  return (
    <Row>
      <GlassCard aria-label="WhatsApp broadcast">
        <div className="tw-grid tw-gap-3">
          <Field label="Message template" htmlFor="wa-template"><TextArea id="wa-template" rows={3} value={s.template} onChange={(e) => set({ ...s, template: e.target.value })} /></Field>
          {slider('Audience size', s.audience, 10, 2000, (v) => set({ ...s, audience: v }))}
          <Button onClick={send}>Send simulated broadcast</Button>
          {s.sent && <Bars data={[
            { label: 'Delivered', value: s.sent.delivered }, { label: 'Read', value: s.sent.read },
            { label: 'Replies', value: s.sent.replies }]} />}
        </div>
      </GlassCard>
      <GlassCard aria-label="Chat preview">
        <div className="tw-grid tw-gap-2 tw-text-sm">
          <p className="tw-justify-self-end tw-bg-[#DCF8C6] tw-text-ink tw-rounded-lasak tw-p-3 tw-max-w-[85%]">
            {s.template.replace('{{name}}', 'Priya')}</p>
          {s.sent && <p className="tw-justify-self-start tw-bg-containerLow tw-rounded-lasak tw-p-3 tw-max-w-[85%]">
            Thank you! Coming at 6 PM. (simulated reply)</p>}
        </div>
      </GlassCard>
    </Row>
  );
}

const STAGES = ['New', 'Contacted', 'Qualified', 'Won'];
export function CrmKanban({ state, set }) {
  const s = { leads: [
    { name: 'Priya — bakery chain', value: 45000, stage: 0 },
    { name: 'Rahul — cafe', value: 18000, stage: 1 },
    { name: 'Meena — cloud kitchen', value: 72000, stage: 2 },
  ], newName: '', newValue: 10000, ...state };
  const move = (i, dir) => set({ ...s, leads: s.leads.map((l, j) => (j === i
    ? { ...l, stage: Math.min(3, Math.max(0, l.stage + dir)) } : l)) });
  return (
    <div className="tw-grid tw-gap-4">
      <GlassCard aria-label="Add lead">
        <div className="tw-flex tw-flex-wrap tw-gap-3 tw-items-end">
          <Field label="Lead name" htmlFor="crm-name"><TextInput id="crm-name" value={s.newName} onChange={(e) => set({ ...s, newName: e.target.value })} /></Field>
          <Field label="Value ₹" htmlFor="crm-value"><TextInput id="crm-value" type="number" value={s.newValue} onChange={(e) => set({ ...s, newValue: Number(e.target.value) })} /></Field>
          <Button disabled={!s.newName.trim()} onClick={() => set({ ...s, newName: '', leads: [...s.leads, { name: s.newName, value: s.newValue || 0, stage: 0 }] })}>Add lead</Button>
          <Chip>Pipeline {inr(s.leads.reduce((a, l) => a + l.value, 0))} · Won {inr(s.leads.filter((l) => l.stage === 3).reduce((a, l) => a + l.value, 0))}</Chip>
        </div>
      </GlassCard>
      <div className="tw-grid tw-gap-3 md:tw-grid-cols-4">
        {STAGES.map((stage, si) => (
          <GlassCard key={stage} aria-label={`${stage} leads`}>
            <h3 className="tw-font-bold tw-mb-2">{stage} ({s.leads.filter((l) => l.stage === si).length})</h3>
            <div className="tw-grid tw-gap-2">
              {s.leads.map((lead, i) => lead.stage === si && (
                <div key={i} className="tw-rounded-lasak tw-bg-containerLow tw-p-3 tw-text-sm">
                  <p className="tw-font-semibold">{lead.name}</p>
                  <p className="tw-text-muted">{inr(lead.value)}</p>
                  <p className="tw-flex tw-gap-2 tw-mt-2">
                    <Button variant="ghost" disabled={si === 0} onClick={() => move(i, -1)}>← Back</Button>
                    <Button variant="ghost" disabled={si === 3} onClick={() => move(i, 1)}>Next →</Button>
                  </p>
                </div>
              ))}
            </div>
          </GlassCard>
        ))}
      </div>
    </div>
  );
}

export function TagManager({ state, set }) {
  const s = { tags: [
    { name: 'GA4 Page View', trigger: 'All pages', on: true },
    { name: 'Ads Conversion', trigger: 'Purchase', on: true },
    { name: 'Meta Pixel Lead', trigger: 'Form submit', on: false },
  ], log: [], ...state };
  const test = (event) => {
    const fired = s.tags.filter((t) => t.on && (t.trigger === 'All pages' || t.trigger === event));
    set({ ...s, log: [`Event "${event}": ${fired.length ? fired.map((t) => t.name).join(', ') : 'no tags fired'} (simulated)`, ...s.log].slice(0, 8) });
  };
  return (
    <Row>
      <GlassCard aria-label="Tags">
        <div className="tw-grid tw-gap-2">
          {s.tags.map((tag, i) => (
            <label key={tag.name} className="tw-flex tw-gap-2 tw-items-center tw-text-sm">
              <input type="checkbox" checked={tag.on}
                onChange={(e) => set({ ...s, tags: s.tags.map((t, j) => (j === i ? { ...t, on: e.target.checked } : t)) })} />
              <span className="tw-font-semibold">{tag.name}</span>
              <Chip>{tag.trigger}</Chip>
            </label>
          ))}
          <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-2">
            {['All pages', 'Purchase', 'Form submit'].map((event) => (
              <Button key={event} variant="ghost" onClick={() => test(event)}>Test: {event}</Button>
            ))}
          </div>
        </div>
      </GlassCard>
      <GlassCard aria-label="Tag test log"><Log lines={s.log} /></GlassCard>
    </Row>
  );
}

export function ImageGen({ state, set }) {
  const s = { prompt: 'A cozy bakery storefront at sunrise, warm light', style: 'photo', seed: 1, ...state };
  const h = hash(s.prompt + s.style + s.seed);
  const hues = [h % 360, (h * 7) % 360, (h * 13) % 360];
  return (
    <Row>
      <GlassCard aria-label="Image prompt">
        <div className="tw-grid tw-gap-3">
          <Field label="Prompt" htmlFor="ig-prompt"><TextArea id="ig-prompt" rows={3} value={s.prompt} onChange={(e) => set({ ...s, prompt: e.target.value })} /></Field>
          <Field label="Style" htmlFor="ig-style">
            <Select id="ig-style" value={s.style} onChange={(e) => set({ ...s, style: e.target.value })}>
              <option value="photo">Photorealistic</option><option value="illustration">Illustration</option>
              <option value="3d">3D render</option><option value="minimal">Minimal flat</option>
            </Select>
          </Field>
          <Button onClick={() => set({ ...s, seed: s.seed + 1 })}>Generate variation (simulated)</Button>
          <p className="tw-text-sm tw-text-muted">Simulated preview only — no real image model is called. Prompt quality: {Math.min(100, s.prompt.split(/\s+/).length * 8)}%</p>
        </div>
      </GlassCard>
      <GlassCard aria-label="Generated preview">
        <div className="tw-aspect-[4/3] tw-rounded-lasak tw-flex tw-items-end tw-p-4 tw-text-white tw-font-semibold"
          style={{ background: `linear-gradient(135deg, hsl(${hues[0]} 70% 45%), hsl(${hues[1]} 70% 35%) 55%, hsl(${hues[2]} 70% 25%))` }}>
          {s.style} · variation {s.seed} · simulated
        </div>
      </GlassCard>
    </Row>
  );
}

export function PromptTesting({ state, set }) {
  const s = { prompt: 'Write a 2-line ad for {{product}} targeting {{audience}}. Include one benefit and a CTA.', result: null, ...state };
  const run = () => {
    const checks = [
      ['Has variables', /\{\{\w+\}\}/.test(s.prompt)],
      ['States output length/format', /\d+\s*(line|word|sentence)/i.test(s.prompt)],
      ['Names audience', /audience|target/i.test(s.prompt)],
      ['Asks for CTA/benefit', /cta|benefit|call to action/i.test(s.prompt)],
      ['Specific, not vague', s.prompt.length >= 60],
    ];
    set({ ...s, result: { checks, score: checks.filter((c) => c[1]).length * 20 } });
  };
  return (
    <Row>
      <GlassCard aria-label="Prompt under test">
        <div className="tw-grid tw-gap-3">
          <Field label="Prompt" htmlFor="pt-prompt"><TextArea id="pt-prompt" rows={4} value={s.prompt} onChange={(e) => set({ ...s, prompt: e.target.value })} /></Field>
          <Button onClick={run}>Run evaluation (simulated)</Button>
        </div>
      </GlassCard>
      <GlassCard aria-label="Evaluation result">
        {s.result ? (
          <div className="tw-grid tw-gap-2">
            <ProgressBar percent={s.result.score} label={`Prompt score ${s.result.score}/100`} ariaLabel="Prompt score" />
            {s.result.checks.map(([label, ok]) => (
              <p key={label} className="tw-text-sm">{ok ? '✓' : '✗'} {label}</p>
            ))}
          </div>
        ) : <p className="tw-text-muted tw-text-sm">Run the evaluation to score this prompt.</p>}
      </GlassCard>
    </Row>
  );
}

export function ModelConfig({ state, set }) {
  const s = { model: 'balanced', temperature: 70, maxTokens: 800, requests: 1000, ...state };
  const per1k = { fast: 0.4, balanced: 1.2, quality: 4.5 }[s.model];
  const cost = (s.maxTokens / 1000) * per1k * s.requests;
  return (
    <Row>
      <GlassCard aria-label="Model settings">
        <div className="tw-grid tw-gap-3">
          <Field label="Model tier (simulated)" htmlFor="mc-model">
            <Select id="mc-model" value={s.model} onChange={(e) => set({ ...s, model: e.target.value })}>
              <option value="fast">Fast / low cost</option><option value="balanced">Balanced</option><option value="quality">Highest quality</option>
            </Select>
          </Field>
          {slider('Temperature', s.temperature, 0, 100, (v) => set({ ...s, temperature: v }), '%')}
          {slider('Max output tokens', s.maxTokens, 100, 4000, (v) => set({ ...s, maxTokens: v }))}
          {slider('Requests / month', s.requests, 100, 20000, (v) => set({ ...s, requests: v }))}
        </div>
      </GlassCard>
      <GlassCard aria-label="Cost estimate">
        <p className="tw-text-3xl tw-font-display tw-font-bold">{inr(cost)}<span className="tw-text-sm tw-text-muted"> / month (simulated)</span></p>
        <p className="tw-text-sm tw-text-muted tw-mt-2">
          Temperature {(s.temperature / 100).toFixed(2)}: {s.temperature < 35 ? 'focused, consistent answers — good for reports'
            : s.temperature > 75 ? 'creative, varied answers — good for ad copy, verify facts'
              : 'balanced creativity and consistency'}.
        </p>
      </GlassCard>
    </Row>
  );
}

export function WebhookTester({ state, set }) {
  const s = { url: 'https://example.com/hooks/lead', payload: '{\n  "name": "Priya",\n  "phone": "9876543210",\n  "source": "landing-page"\n}', log: [], ...state };
  const send = () => {
    let line;
    try {
      const body = JSON.parse(s.payload);
      line = body.name && body.phone
        ? `POST ${s.url} → 200 OK {"received":true,"leadId":"sim-${hash(s.payload) % 9000 + 1000}"} (simulated)`
        : `POST ${s.url} → 422 Unprocessable: name and phone are required (simulated)`;
    } catch {
      line = `POST ${s.url} → 400 Bad Request: invalid JSON (simulated)`;
    }
    set({ ...s, log: [line, ...s.log].slice(0, 8) });
  };
  return (
    <Row>
      <GlassCard aria-label="Webhook request">
        <div className="tw-grid tw-gap-3">
          <Field label="Webhook URL" htmlFor="wh-url"><TextInput id="wh-url" value={s.url} onChange={(e) => set({ ...s, url: e.target.value })} /></Field>
          <Field label="JSON payload" htmlFor="wh-payload"><TextArea id="wh-payload" rows={6} value={s.payload} onChange={(e) => set({ ...s, payload: e.target.value })} /></Field>
          <Button onClick={send}>Send test webhook (simulated)</Button>
        </div>
      </GlassCard>
      <GlassCard aria-label="Webhook log"><Log lines={s.log} /></GlassCard>
    </Row>
  );
}

export function AgentMonitoring({ state, set }) {
  const s = { log: [], runs: 0, ...state };
  const run = () => {
    const n = s.runs + 1;
    const steps = ['fetch campaign data', 'analyse anomalies', 'draft summary', 'await approval', 'send report'];
    const h = hash(`run${n}`);
    set({ ...s, runs: n, log: [
      `Run #${n} finished in ${8 + (h % 20)}s · ${steps.length} steps · 0 errors (simulated)`,
      ...steps.map((step, i) => `  step ${i + 1}: ${step} ✓`),
      ...s.log].slice(0, 14) });
  };
  return (
    <Row>
      <GlassCard aria-label="Agent runs">
        <div className="tw-grid tw-gap-3">
          <p className="tw-text-sm">Weekly Report Agent · runs so far: <strong>{s.runs}</strong></p>
          <Button onClick={run}>Run agent now (simulated)</Button>
          <Bars data={[{ label: 'Success', value: 92 + (s.runs % 5), display: `${92 + (s.runs % 5)}%` },
            { label: 'Avg time', value: 14, display: '14s' }, { label: 'Approvals', value: s.runs }]} />
        </div>
      </GlassCard>
      <GlassCard aria-label="Execution log"><Log lines={s.log} /></GlassCard>
    </Row>
  );
}

export function SecurityApprovals({ state, set }) {
  const s = { items: [
    { action: 'Send WhatsApp broadcast to 250 leads', risk: 'medium', status: 'pending' },
    { action: 'Increase Google Ads budget by 20%', risk: 'high', status: 'pending' },
    { action: 'Publish weekly report to team', risk: 'low', status: 'pending' },
  ], ...state };
  const decide = (i, status) => set({ ...s, items: s.items.map((it, j) => (j === i ? { ...it, status } : it)) });
  return (
    <GlassCard aria-label="Approval queue">
      <div className="tw-grid tw-gap-3">
        {s.items.map((item, i) => (
          <div key={i} className="tw-flex tw-flex-wrap tw-gap-3 tw-items-center tw-rounded-lasak tw-bg-containerLow tw-p-3">
            <span className="tw-flex-1 tw-min-w-[220px] tw-text-sm tw-font-semibold">{item.action}</span>
            <Chip>{item.risk} risk</Chip><Chip>{item.status}</Chip>
            {item.status === 'pending' && (
              <>
                <Button onClick={() => decide(i, 'approved')}>Approve</Button>
                <Button variant="ghost" onClick={() => decide(i, 'rejected')}>Reject</Button>
              </>
            )}
          </div>
        ))}
        <p className="tw-text-sm tw-text-muted">Nothing executes without approval — simulated queue, decisions are saved to your workspace.</p>
      </div>
    </GlassCard>
  );
}

export function CommandCentre({ state, set }) {
  const s = { budget: 50000, ...state };
  const channels = [['Google Ads', 0.4, 3.3], ['Meta Ads', 0.3, 2.6], ['SEO/Content', 0.2, 4.1], ['Email/WhatsApp', 0.1, 5.2]];
  return (
    <div className="tw-grid tw-gap-4">
      <GlassCard aria-label="Budget control">
        {slider('Monthly budget ₹', s.budget, 5000, 200000, (v) => set({ ...s, budget: v }))}
      </GlassCard>
      <Row>
        <GlassCard aria-label="Channel mix">
          <Bars data={channels.map(([name, share, roas]) => ({
            label: name, value: s.budget * share, display: inr(s.budget * share),
          }))} />
        </GlassCard>
        <GlassCard aria-label="Projected results">
          <Bars data={channels.map(([name, share, roas]) => ({
            label: name, value: s.budget * share * roas, display: `${roas}× ROAS`,
          }))} />
          <p className="tw-text-sm tw-mt-3">Projected revenue {inr(channels.reduce((a, [, share, roas]) => a + s.budget * share * roas, 0))} (simulated)</p>
        </GlassCard>
      </Row>
    </div>
  );
}

export function MultiAgent({ state, set }) {
  const s = { agents: [
    { name: 'Research Agent', on: true }, { name: 'Copy Agent', on: true },
    { name: 'Ads Agent', on: true }, { name: 'Analytics Agent', on: false },
  ], log: [], ...state };
  const run = () => {
    const active = s.agents.filter((a) => a.on);
    set({ ...s, log: active.length
      ? [...active.map((a, i) => `${i + 1}. ${a.name} → output handed to next agent ✓`),
        `Pipeline complete: ${active.length} agents, simulated end-to-end.`]
      : ['No agents enabled — turn at least one on.'] });
  };
  return (
    <Row>
      <GlassCard aria-label="Agent pipeline">
        <div className="tw-grid tw-gap-2">
          {s.agents.map((agent, i) => (
            <label key={agent.name} className="tw-flex tw-gap-2 tw-items-center tw-text-sm">
              <input type="checkbox" checked={agent.on}
                onChange={(e) => set({ ...s, agents: s.agents.map((a, j) => (j === i ? { ...a, on: e.target.checked } : a)) })} />
              <span className="tw-font-semibold">{i + 1}. {agent.name}</span>
            </label>
          ))}
          <Button onClick={run}>Run pipeline (simulated)</Button>
        </div>
      </GlassCard>
      <GlassCard aria-label="Pipeline log"><Log lines={s.log} /></GlassCard>
    </Row>
  );
}

export function PerformanceDashboard({ state, set }) {
  const s = { range: '30', channel: 'all', ...state };
  const base = { 'Google Ads': [42000, 138600], 'Meta Ads': [31000, 80600], SEO: [12000, 49200], Email: [6000, 31200] };
  const factor = Number(s.range) / 30;
  const rows = Object.entries(base).filter(([name]) => s.channel === 'all' || s.channel === name);
  return (
    <div className="tw-grid tw-gap-4">
      <GlassCard aria-label="Report filters">
        <div className="tw-flex tw-flex-wrap tw-gap-3">
          <Field label="Date range" htmlFor="perf-range">
            <Select id="perf-range" value={s.range} onChange={(e) => set({ ...s, range: e.target.value })}>
              <option value="7">Last 7 days</option><option value="30">Last 30 days</option><option value="90">Last 90 days</option>
            </Select>
          </Field>
          <Field label="Channel" htmlFor="perf-channel">
            <Select id="perf-channel" value={s.channel} onChange={(e) => set({ ...s, channel: e.target.value })}>
              <option value="all">All channels</option>
              {Object.keys(base).map((name) => <option key={name} value={name}>{name}</option>)}
            </Select>
          </Field>
        </div>
      </GlassCard>
      <GlassCard aria-label="Performance by channel">
        <Bars data={rows.map(([name, [spend, revenue]]) => ({
          label: name, value: revenue * factor, display: `${(revenue / spend).toFixed(1)}×`,
        }))} />
        <p className="tw-text-sm tw-mt-3">
          Spend {inr(rows.reduce((a, [, [spend]]) => a + spend * factor, 0))} ·
          Revenue {inr(rows.reduce((a, [, [, revenue]]) => a + revenue * factor, 0))} (simulated)
        </p>
      </GlassCard>
    </div>
  );
}

export const WORKSPACES = {
  'website-builder': WebsiteBuilder,
  'post-designer': PostDesigner,
  whatsapp: WhatsAppSim,
  'crm-kanban': CrmKanban,
  'tag-manager': TagManager,
  'image-gen': ImageGen,
  'prompt-testing': PromptTesting,
  'model-config': ModelConfig,
  'webhook-tester': WebhookTester,
  'agent-monitoring': AgentMonitoring,
  'security-approvals': SecurityApprovals,
  'command-centre': CommandCentre,
  'multi-agent': MultiAgent,
  'performance-dashboard': PerformanceDashboard,
};
