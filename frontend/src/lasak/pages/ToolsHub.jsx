import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import AppShell from '../components/AppShell';
import {
  Button, Chip, EmptyState, GlassCard, LoadingSkeleton, Notice, SimulatedDataBadge,
} from '../components/primitives';
import { getToolState, getTools, saveToolState } from '../services/lasakApi';
import { TOOLS, TOOL_PHASES } from '../tools/toolsRegistry';
import { WORKSPACES } from '../tools/workspaces';

// Increment 18: 31 simulated tool interfaces grouped by phase. Reused
// tools open the existing lab/simulation/page that covers them; new
// tools open a dedicated simulated workspace with per-student saved
// state. All data is simulated and labelled; XP comes from labs/sims.

export function ToolsHub() {
  const [tools, setTools] = useState(TOOLS);
  const [note, setNote] = useState('');
  useEffect(() => {
    getTools()
      .then((data) => { if (data.tools.length) setTools(data.tools); })
      .catch(() => setNote('Showing the built-in tool catalogue; live registry unavailable.'));
  }, []);
  return (
    <AppShell>
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-mb-2">
        <h1 className="tw-font-display tw-text-3xl tw-font-bold tw-flex-1">Tools Hub</h1>
        <SimulatedDataBadge />
      </div>
      <p className="tw-text-muted tw-mb-5">
        {tools.length} simulated marketing tool interfaces — practise real
        workflows safely. Simulated data only; nothing connects to live
        ad, analytics or CRM accounts.
      </p>
      {note && <div className="tw-mb-4"><Notice tone="info">{note}</Notice></div>}
      {TOOL_PHASES.map((phase) => (
        <section key={phase.number} aria-label={`Phase ${phase.number} tools`} className="tw-mb-6">
          <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-3">
            Phase {phase.number} · {phase.title}
          </h2>
          <div className="tw-grid tw-gap-3 sm:tw-grid-cols-2 lg:tw-grid-cols-3">
            {tools.filter((tool) => tool.phase === phase.number).map((tool) => (
              <GlassCard key={tool.key} aria-label={tool.name}>
                <h3 className="tw-font-semibold">{tool.name}</h3>
                <p className="tw-text-sm tw-text-muted tw-mt-1">{tool.blurb}</p>
                <p className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-3">
                  {tool.modules.map((m) => <Chip key={m}>Module {String(m).padStart(2, '0')}</Chip>)}
                  <Chip>{tool.kind === 'reused' ? 'Existing lab/sim' : 'New workspace'}</Chip>
                </p>
                <p className="tw-mt-4">
                  <Button to={tool.href}>Open tool</Button>
                </p>
              </GlassCard>
            ))}
          </div>
        </section>
      ))}
    </AppShell>
  );
}

export function ToolWorkspace() {
  const { toolKey } = useParams();
  const tool = TOOLS.find((t) => t.key === toolKey);
  const [state, setState] = useState(null);
  const [status, setStatus] = useState('loading');
  const [notice, setNotice] = useState(null);

  useEffect(() => {
    let cancelled = false;
    getToolState(toolKey)
      .then((saved) => { if (!cancelled) { setState(saved || {}); setStatus('ready'); } })
      .catch(() => { if (!cancelled) { setState({}); setStatus('ready'); } });
    return () => { cancelled = true; };
  }, [toolKey]);

  if (!tool || tool.kind !== 'new') {
    return (
      <AppShell>
        <EmptyState icon="bi-tools" title="Tool not found"
          message="This tool either does not exist or opens an existing lab/simulation from the Tools Hub."
          action={<Button to="/tools">Back to Tools Hub</Button>} />
      </AppShell>
    );
  }
  const Workspace = WORKSPACES[tool.workspace];
  const save = async () => {
    try {
      await saveToolState(toolKey, state || {});
      setNotice({ tone: 'success', message: 'Workspace saved to your account.' });
    } catch (error) {
      setNotice({ tone: 'error', message: `Save failed: ${error?.message || 'sign in as a student to save.'}` });
    }
  };
  return (
    <AppShell>
      <p className="tw-text-sm tw-mb-2"><Link to="/tools" className="tw-text-primary tw-font-semibold">← Tools Hub</Link></p>
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-mb-2">
        <h1 className="tw-font-display tw-text-3xl tw-font-bold tw-flex-1">{tool.name}</h1>
        <SimulatedDataBadge />
      </div>
      <p className="tw-text-muted tw-mb-4">
        {tool.blurb} · {tool.modules.map((m) => `Module ${String(m).padStart(2, '0')}`).join(', ')} ·
        simulated workspace, your work saves per student.
      </p>
      {notice && <div className="tw-mb-4"><Notice tone={notice.tone}>{notice.message}</Notice></div>}
      {status === 'loading' || state === null
        ? <LoadingSkeleton rows={3} label="Loading workspace" />
        : <Workspace state={state} set={setState} />}
      <p className="tw-mt-5">
        <Button onClick={save} disabled={status === 'loading'}>Save workspace</Button>
      </p>
    </AppShell>
  );
}
