import React, {
  useCallback, useEffect, useRef, useState,
} from 'react';
import { Button, Chip } from './primitives';
import TutorialOverlay from './TutorialOverlay';
import {
  getKeywordPractice, saveKeywordDraft, saveTutorialProgress,
  searchKeywords, submitKeywordPractice,
} from '../services/lasakApi';

// v3 Phase 6: Keyword Research practice workspace (Module 03).
// Real workspace + guided tutorial on it; simulated dataset labelled;
// draft autosaves to the server; unlimited retries; Practice
// completes on server-verified required actions even if the tutorial
// was skipped.
export default function KeywordPractice({
  assignmentId, topicId, onComplete,
}) {
  const [config, setConfig] = useState(null);
  const [draft, setDraft] = useState({});
  const [results, setResults] = useState([]);
  const [feedback, setFeedback] = useState({});
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [tutorialOn, setTutorialOn] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [submitted, setSubmitted] = useState(false);
  const [justSubmitted, setJustSubmitted] = useState(false);
  const [saveState, setSaveState] = useState('');
  const draftRef = useRef(draft);
  draftRef.current = draft;
  const saveTimer = useRef(null);

  const persistTutorial = useCallback((status, step, extra = {}) => {
    if (!config) return;
    saveTutorialProgress(topicId, {
      tutorialKey: config.tutorial.key,
      tutorialVersion: config.tutorial.version,
      status, currentStep: step, ...extra,
    }).catch(() => {});
  }, [config, topicId]);

  useEffect(() => {
    getKeywordPractice(assignmentId, topicId).then((payload) => {
      setConfig(payload);
      setDraft(payload.draft || {});
      setFeedback(payload.feedback || {});
      setSubmitted(payload.status === 'submitted');
      const { status, currentStep } = payload.tutorial;
      // Never auto-show a completed/skipped tutorial again.
      if (status === 'not_started' || status === 'in_progress') {
        setStepIndex(Math.min(currentStep || 0,
          payload.tutorial.steps.length - 1));
        setTutorialOn(true);
      }
    }).catch((err) => setError(err.message || 'Could not load practice'));
  }, [assignmentId, topicId]);

  const autosave = useCallback((next) => {
    setSaveState('Saving…');
    clearTimeout(saveTimer.current);
    saveTimer.current = setTimeout(() => {
      saveKeywordDraft(assignmentId, topicId, next).then((res) => {
        setFeedback(res.feedback || {});
        setSaveState('Autosaved ✓');
      }).catch(() => setSaveState('Autosave failed — check connection'));
    }, 600);
  }, [assignmentId, topicId]);

  const update = (patch) => {
    const next = { ...draftRef.current, ...patch };
    setDraft(next);
    autosave(next);
  };

  const runSearch = async () => {
    try {
      const res = await searchKeywords(
        assignmentId, topicId, draftRef.current.query || '');
      setResults(res.results);
      update({ searched: true });
      setNotice(res.results.length
        ? `${res.results.length} simulated keyword(s) found.`
        : 'No simulated keywords match — try "cake" or "bakery".');
    } catch (err) {
      setNotice(err.message || 'Search failed');
    }
  };

  const submit = async () => {
    try {
      const res = await submitKeywordPractice(
        assignmentId, topicId, draftRef.current);
      setSubmitted(true);
      setJustSubmitted(true);
      setFeedback(res.feedback || {});
      setNotice('Mapping submitted ✓ Practice complete — '
        + 'Simulate is open. You can retry any time.');
      if (onComplete) onComplete();
    } catch (err) {
      setNotice(err.message || 'Not complete yet');
      // Refresh specific feedback from the server.
      saveKeywordDraft(assignmentId, topicId, draftRef.current)
        .then((res) => setFeedback(res.feedback || {})).catch(() => {});
    }
  };

  const validateStep = useCallback((step) => {
    const d = draftRef.current;
    const focused = document.activeElement?.dataset?.tutorialId;
    switch (step.id) {
      case 'kw-01':
        return { ok: focused === 'keyword-search-input' };
      case 'kw-02': {
        const ok = (d.query || '').trim().length >= 3;
        return { ok, attempted: !!d.query,
          message: ok ? '' : 'Type at least 3 characters, e.g. "cake".' };
      }
      case 'kw-03':
        return { ok: !!d.searched };
      case 'kw-04':
        return { ok: !!d.primaryKeyword };
      case 'kw-05':
        return { ok: !!d.intent };
      case 'kw-06':
        return { ok: !!d.mappedPage };
      case 'kw-07':
        return { ok: justSubmitted };
      default:
        return { ok: false };
    }
  }, [justSubmitted]);

  const advance = useCallback((index) => {
    const next = index + 1;
    if (next >= (config?.tutorial.steps.length || 0)) {
      setTutorialOn(false);
      persistTutorial('completed', index);
      setNotice('Tutorial complete 🎉 Keep practising freely.');
    } else {
      setStepIndex(next);
      persistTutorial('in_progress', next);
    }
  }, [config, persistTutorial]);

  const skip = useCallback(() => {
    setTutorialOn(false);
    persistTutorial('skipped', stepIndex);
    setNotice('Tutorial skipped — complete the required actions to '
      + 'finish Practice.');
  }, [persistTutorial, stepIndex]);

  const replay = () => {
    setStepIndex(0);
    setTutorialOn(true);
    persistTutorial('in_progress', 0, { replay: true });
  };

  if (error) return <p className="tw-text-muted">{error}</p>;
  if (!config) return <p className="tw-text-muted">Loading workspace…</p>;

  const fb = (key) => (feedback[key] && feedback[key] !== 'ok'
    ? <p className="tw-text-sm tw-mt-1" role="status">{feedback[key]}</p>
    : feedback[key] === 'ok'
      ? <p className="tw-text-sm tw-mt-1 tw-text-green-700">✓ Looks good</p>
      : null);

  return (
    <div>
      <div className="tw-flex tw-flex-wrap tw-gap-2 tw-items-center tw-mb-3">
        <h3 className="tw-font-display tw-text-lg tw-font-bold">
          Keyword Research workspace
        </h3>
        <Chip icon="bi-database">Simulated data</Chip>
        {submitted && <Chip icon="bi-check-circle">Submitted ✓</Chip>}
        <span className="tw-text-xs tw-text-muted">{saveState}</span>
        {!tutorialOn && (
          <button type="button" onClick={replay}
            className="tw-text-sm tw-font-semibold tw-text-primary tw-underline">
            Replay Tutorial
          </button>
        )}
      </div>
      <p className="tw-text-sm tw-mb-1">
        <strong>{config.scenario.business}</strong>
      </p>
      <p className="tw-text-muted tw-mb-1">{config.scenario.brief}</p>
      <p className="tw-text-xs tw-text-muted tw-mb-4">
        {config.scenario.dataLabel}
      </p>

      <label className="tw-block tw-font-semibold tw-text-sm" htmlFor="kw-query">
        Research keywords
      </label>
      <div className="tw-flex tw-gap-2 tw-mt-1">
        <input id="kw-query" data-tutorial-id="keyword-search-input"
          className="tw-flex-1 tw-border tw-border-solid tw-border-outlineVariant tw-rounded-xl tw-px-3 tw-py-2 tw-bg-surface"
          placeholder='e.g. cake'
          value={draft.query || ''}
          onChange={(e) => update({ query: e.target.value, searched: false })} />
        <span data-tutorial-id="keyword-search-button">
          <Button onClick={runSearch}>Search</Button>
        </span>
      </div>
      {fb('query')}{fb('searched')}

      {results.length > 0 && (
        <div data-tutorial-id="keyword-results" className="tw-mt-4">
          <p className="tw-font-semibold tw-text-sm tw-mb-2">
            Simulated results — choose your primary keyword
          </p>
          <div className="tw-grid tw-gap-2">
            {results.map((r) => (
              <label key={r.keyword}
                className="tw-flex tw-flex-wrap tw-gap-2 tw-items-center tw-border tw-border-solid tw-border-outlineVariant tw-rounded-xl tw-p-3 tw-cursor-pointer">
                <input type="radio" name="primaryKeyword"
                  checked={draft.primaryKeyword === r.keyword}
                  onChange={() => update({ primaryKeyword: r.keyword })} />
                <span className="tw-font-semibold">{r.keyword}</span>
                <span className="tw-text-sm tw-text-muted">
                  {r.volume.toLocaleString()}/mo · difficulty {r.difficulty}
                  {' '}· {r.tail} (simulated)
                </span>
              </label>
            ))}
          </div>
          {fb('primaryKeyword')}
        </div>
      )}

      <div className="tw-grid sm:tw-grid-cols-2 tw-gap-3 tw-mt-4">
        <div>
          <label className="tw-block tw-font-semibold tw-text-sm" htmlFor="kw-intent">
            Search intent
          </label>
          <select id="kw-intent" data-tutorial-id="keyword-intent"
            className="tw-w-full tw-mt-1 tw-border tw-border-solid tw-border-outlineVariant tw-rounded-xl tw-px-3 tw-py-2 tw-bg-surface"
            value={draft.intent || ''}
            onChange={(e) => update({ intent: e.target.value })}>
            <option value="">Select intent…</option>
            {config.intents.map((i) => (
              <option key={i} value={i}>
                {i[0].toUpperCase() + i.slice(1)}
              </option>
            ))}
          </select>
          {fb('intent')}
        </div>
        <div>
          <label className="tw-block tw-font-semibold tw-text-sm" htmlFor="kw-page">
            Map to page
          </label>
          <select id="kw-page" data-tutorial-id="keyword-page"
            className="tw-w-full tw-mt-1 tw-border tw-border-solid tw-border-outlineVariant tw-rounded-xl tw-px-3 tw-py-2 tw-bg-surface"
            value={draft.mappedPage || ''}
            onChange={(e) => update({ mappedPage: e.target.value })}>
            <option value="">Select page…</option>
            {config.pages.map((p) => (
              <option key={p.id} value={p.id}>{p.label}</option>
            ))}
          </select>
          {fb('mappedPage')}
        </div>
      </div>

      {notice && (
        <p className="tw-mt-4 tw-text-sm tw-font-semibold" role="status">
          {notice}
        </p>
      )}
      <span data-tutorial-id="keyword-submit" className="tw-inline-block tw-mt-4">
        <Button onClick={submit}>
          {submitted ? 'Submit mapping again' : 'Submit keyword mapping'}
        </Button>
      </span>
      <p className="tw-text-xs tw-text-muted tw-mt-2">
        Unlimited retries. Your draft autosaves on the server.
      </p>

      {tutorialOn && (
        <TutorialOverlay
          steps={config.tutorial.steps}
          stepIndex={stepIndex}
          validate={validateStep}
          onAdvance={advance}
          onSkip={skip}
          hintAfterFails={config.tutorial.hintAfterFails}
          hintAfterIdleSeconds={config.tutorial.hintAfterIdleSeconds}
        />
      )}
    </div>
  );
}
