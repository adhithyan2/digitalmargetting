import React, {
  useCallback, useEffect, useMemo, useRef, useState,
} from 'react';
import { useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { SIMULATOR_REGISTRY } from '../components/simulator/registry';
import ResultView from '../components/simulator/ResultView';
import {
  getSimAttempt, saveSimDraft, searchSimKeywords, startSimAttempt,
  submitSimAttempt,
} from '../services/lasakApi';

// v3 Phase 7: full-screen simulation shell /sim/:topicId/:attemptId.
// Own layout — no dashboard sidebar/header, no tutorial overlay.
// Brief stays visible (left panel; tab on mobile). Autosave to the
// server with revision check (multi-tab), resume after refresh,
// confirm exit/submit, submitted attempts immutable.
const REQUIRED = [
  ['businessDescription', 'Business description', (v) => (v || '').trim().length >= 20],
  ['audience', 'Audience', (v) => (v || '').trim().length >= 10],
  ['primaryKeyword', 'Primary keyword', (v) => !!v],
  ['primaryIntent', 'Primary intent', (v) => !!v],
  ['mappedPage', 'Page mapping', (v) => !!v],
  ['strategy', 'Strategy', (v) => (v || '').trim().length >= 40],
];

export default function SimulationShell() {
  const { topicId, attemptId } = useParams();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const auto = searchParams.get('auto') === '1';
  const assignmentId = searchParams.get('assignmentId');
  const autoReturnedRef = useRef(false);
  const [data, setData] = useState(null);
  const [draft, setDraft] = useState({});
  const [error, setError] = useState(null);
  const [saveState, setSaveState] = useState('saved');
  const [confirm, setConfirm] = useState(null); // 'exit' | 'submit'
  const [tab, setTab] = useState('workspace');
  const [notice, setNotice] = useState('');
  const revisionRef = useRef(null);
  const timerRef = useRef(null);
  const submitted = data?.status === 'submitted';

  const load = useCallback(async () => {
    setError(null);
    try {
      const payload = await getSimAttempt(topicId, attemptId);
      setData(payload);
      setDraft(payload.draft || {});
      revisionRef.current = payload.revision;
    } catch (err) {
      setError(err);
    }
  }, [topicId, attemptId]);

  useEffect(() => { load(); }, [load]);

  // Automated journey: pass -> result shows ~2s -> world map
  // animates to the next level -> next practice opens by itself.
  // Fail / pending review stays here for retry/review.
  useEffect(() => {
    if (!auto || !assignmentId || autoReturnedRef.current) return undefined;
    if (data?.status !== 'submitted'
      || data?.result?.outcome !== 'completed') return undefined;
    const timer = setTimeout(() => {
      autoReturnedRef.current = true;
      navigate(`/assignments/${assignmentId}/map?auto=1`);
    }, 2000);
    return () => clearTimeout(timer);
  }, [auto, assignmentId, data, navigate]);

  const autosave = useCallback((next) => {
    if (submitted) return;
    setSaveState('saving');
    clearTimeout(timerRef.current);
    timerRef.current = setTimeout(async () => {
      try {
        const res = await saveSimDraft(topicId, attemptId, next,
          revisionRef.current);
        revisionRef.current = res.revision;
        setSaveState('saved');
      } catch (err) {
        setSaveState('error');
        setNotice(err.status === 409
          ? 'Draft changed in another tab — reload to get the latest.'
          : `Autosave failed: ${err.message}`);
      }
    }, 800);
  }, [topicId, attemptId, submitted]);

  const onChange = (next) => {
    setDraft(next);
    autosave(next);
  };

  const progress = useMemo(() => {
    // Phase 12: generic types report progress from server fields.
    if (data?.fields?.length) {
      const done = data.fields.filter((f) => {
        const v = draft[f.id];
        return v !== undefined && v !== null && v !== ''
          && (f.kind === 'select' || f.kind === 'number'
            || String(v).trim().length >= (f.minLen || 1));
      }).length;
      return { done, total: data.fields.length };
    }
    const done = REQUIRED.filter(([k, , ok]) => ok(draft[k])).length;
    return { done, total: REQUIRED.length };
  }, [draft, data]);

  const doSubmit = async () => {
    setConfirm(null);
    try {
      const payload = await submitSimAttempt(topicId, attemptId,
        draft, revisionRef.current);
      setData(payload);
      revisionRef.current = payload.revision;
      setNotice(payload.result ? `Evaluated: ${payload.result.total}/100 — ${payload.result.outcome}` : 'Submitted.');
    } catch (err) {
      setNotice(err.message);
    }
  };

  if (error) {
    return (
      <main className="tw-min-h-screen tw-bg-bg tw-p-6">
        <h1 className="tw-text-2xl tw-font-bold">Simulation</h1>
        <p className="tw-mt-3 tw-text-muted" role="alert">
          {error.message}
        </p>
        <button type="button" onClick={load}
          className="tw-mt-4 tw-rounded-lg tw-bg-primary tw-px-4 tw-py-2 tw-text-white">
          Retry
        </button>
      </main>
    );
  }
  if (!data) {
    return (
      <main className="tw-min-h-screen tw-bg-bg tw-p-6"
        aria-busy="true">
        Loading simulation…
      </main>
    );
  }

  const plugin = SIMULATOR_REGISTRY[data.workspaceType];
  const Workspace = plugin?.Workspace;
  const config = {
    fields: data.fields || [], title: data.title,
    intents: data.intents, pages: data.pages,
    scenario: {
      business: data.brief.business, brief: data.brief.scenario,
      dataLabel: data.brief.dataLabel,
    },
    onSearch: (query) => searchSimKeywords(topicId, query),
  };

  const briefPanel = (
    <aside aria-label="Client brief"
      className="tw-rounded-xl tw-border tw-border-border tw-bg-surface tw-p-4">
      <h2 className="tw-font-bold">Client brief</h2>
      <p className="tw-mt-2 tw-font-semibold">{data.brief.business}</p>
      <p className="tw-mt-1 tw-text-muted">{data.brief.scenario}</p>
      <h3 className="tw-mt-4 tw-font-semibold">Deliverables</h3>
      <ul className="tw-mt-1 tw-list-disc tw-pl-5 tw-text-muted">
        {data.brief.deliverables.map((d) => <li key={d}>{d}</li>)}
      </ul>
      <p className="tw-mt-4 tw-text-sm tw-text-muted">
        {data.brief.dataLabel}
      </p>
    </aside>
  );

  return (
    <div className="tw-flex tw-min-h-screen tw-flex-col tw-bg-bg">
      <header className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-border-b tw-border-border tw-bg-surface tw-px-4 tw-py-3">
        <h1 className="tw-text-lg tw-font-bold">
          {data.title} — {data.topicTitle}
        </h1>
        <span className="tw-text-sm tw-text-muted"
          aria-label="Deliverables progress">
          {progress.done}/{progress.total} deliverables
        </span>
        <span className="tw-text-sm tw-text-muted" role="status">
          {submitted ? 'Submitted'
            : saveState === 'saving' ? 'Saving…'
              : saveState === 'error' ? 'Save failed' : 'Autosaved ✓'}
        </span>
        {auto && (
          <button type="button" data-stop-auto=""
            onClick={() => setSearchParams(
              assignmentId ? { assignmentId } : {}, { replace: true })}
            className="tw-rounded-lg tw-bg-[#0F172A] tw-text-white tw-font-semibold tw-px-3 tw-py-1.5">
            Stop auto
          </button>
        )}
        <button type="button" onClick={() => setConfirm('exit')}
          className="tw-ml-auto tw-rounded-lg tw-border tw-border-border tw-px-3 tw-py-1.5">
          Exit Simulation
        </button>
      </header>

      <div className="tw-flex tw-gap-2 tw-px-4 tw-pt-3 lg:tw-hidden"
        role="tablist" aria-label="Simulation panels">
        {['brief', 'workspace'].map((t) => (
          <button key={t} type="button" role="tab"
            aria-selected={tab === t} onClick={() => setTab(t)}
            className={`tw-rounded-lg tw-px-3 tw-py-1.5 tw-capitalize ${tab === t ? 'tw-bg-primary tw-text-white' : 'tw-border tw-border-border'}`}>
            {t === 'brief' ? 'Brief' : 'Workspace'}
          </button>
        ))}
      </div>

      <main className="tw-grid tw-flex-1 tw-gap-4 tw-p-4 lg:tw-grid-cols-[320px_1fr]">
        <div className={tab === 'brief' ? '' : 'tw-hidden lg:tw-block'}>
          {briefPanel}
        </div>
        <section aria-label="Simulation workspace"
          className={tab === 'workspace' ? '' : 'tw-hidden lg:tw-block'}>
          {submitted ? (
            <ResultView result={data.result}
              onRetry={async () => {
                try {
                  const next = await startSimAttempt(topicId);
                  navigate(`/sim/${topicId}/${next.attemptId}`);
                } catch (err) { setNotice(err.message); }
              }}
              onBackToMap={() => navigate('/assignments')} />
          ) : Workspace ? (
            <Workspace config={config} draft={draft}
              onChange={onChange} mode="simulate" />
          ) : (
            <p role="alert">Workspace not yet available for this topic.</p>
          )}
        </section>
      </main>

      {notice && (
        <p className="tw-px-4 tw-pb-2 tw-text-sm" role="status">{notice}</p>
      )}

      <footer className="tw-flex tw-justify-end tw-gap-3 tw-border-t tw-border-border tw-bg-surface tw-px-4 tw-py-3">
        <button type="button" disabled={submitted}
          onClick={() => autosave(draft)}
          className="tw-rounded-lg tw-border tw-border-border tw-px-4 tw-py-2 disabled:tw-opacity-50">
          Save
        </button>
        <button type="button" disabled={submitted}
          onClick={() => setConfirm('submit')}
          className="tw-rounded-lg tw-bg-primary tw-px-4 tw-py-2 tw-text-white disabled:tw-opacity-50">
          Submit
        </button>
      </footer>

      {confirm && (
        <div className="tw-fixed tw-inset-0 tw-z-50 tw-flex tw-items-center tw-justify-center tw-bg-black/40"
          role="dialog" aria-modal="true"
          aria-label={confirm === 'exit' ? 'Exit simulation?' : 'Submit simulation?'}>
          <div className="tw-w-[min(420px,92vw)] tw-rounded-xl tw-bg-surface tw-p-5">
            <h2 className="tw-font-bold">
              {confirm === 'exit' ? 'Exit simulation?' : 'Submit simulation?'}
            </h2>
            <p className="tw-mt-2 tw-text-muted">
              {confirm === 'exit'
                ? 'Your draft is autosaved on the server. You can resume this attempt later.'
                : 'Submitted attempts cannot be edited. Evaluation is decided by the server rubric.'}
            </p>
            <div className="tw-mt-4 tw-flex tw-justify-end tw-gap-2">
              <button type="button" onClick={() => setConfirm(null)}
                className="tw-rounded-lg tw-border tw-border-border tw-px-3 tw-py-1.5">
                Cancel
              </button>
              <button type="button"
                onClick={confirm === 'exit'
                  ? () => navigate('/assignments') : doSubmit}
                className="tw-rounded-lg tw-bg-primary tw-px-3 tw-py-1.5 tw-text-white">
                {confirm === 'exit' ? 'Exit' : 'Submit'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
