import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import AppShell from '../components/AppShell';
import KeywordPractice from '../components/KeywordPractice';
import TutorHelp from '../components/TutorHelp';
import {
  Button, Chip, ErrorState, GlassCard, LoadingSkeleton,
} from '../components/primitives';
import {
  completePractice, getTopicPlayer, startSimAttempt,
} from '../services/lasakApi';

// Automated journey (owner 2026-12-31): Learn lessons removed from
// the student flow. A. Practice Tutorial -> B. Assignment Simulator,
// auto-opening in auto mode; gating stays server-owned.
const SECTIONS = [
  { key: 'practice', letter: 'A', label: 'Practice Tutorial', icon: 'bi-tools' },
  { key: 'simulate', letter: 'B', label: 'Assignment Simulator', icon: 'bi-rocket-takeoff' },
];

export default function TopicPlayer() {
  const { assignmentId, topicId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [section, setSection] = useState('practice');
  const [searchParams, setSearchParams] = useSearchParams();
  const auto = searchParams.get('auto') === '1';
  const autoActedRef = useRef(false);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');

  const load = useCallback(async () => {
    setError(null);
    try {
      const payload = await getTopicPlayer(assignmentId, topicId);
      setData(payload);
      setSection(payload.sections.practice.status === 'completed'
        ? 'simulate' : 'practice');
    } catch (err) {
      setError(err);
    }
  }, [assignmentId, topicId]);

  useEffect(() => { load(); }, [load]);

  const openSimulator = useCallback(async () => {
    const attempt = await startSimAttempt(topicId);
    navigate(`/sim/${topicId}/${attempt.attemptId}`
      + `?assignmentId=${assignmentId}&auto=${auto ? '1' : '0'}`);
  }, [topicId, assignmentId, auto, navigate]);

  const finishPracticeAndSimulate = useCallback(async () => {
    setBusy(true); setNotice('Practice complete — opening your '
      + 'assignment simulator automatically…');
    try {
      await completePractice(assignmentId, topicId);
      await openSimulator();
    } catch (err) {
      setNotice(err.message || 'Practice is not complete yet.');
      setBusy(false);
    }
  }, [assignmentId, topicId, openSimulator]);

  // Auto mode: practice workspace opens by itself; once a real
  // attempt exists the simulator opens by itself. No clicking.
  useEffect(() => {
    if (!auto || !data || autoActedRef.current) return;
    const practice = data.sections.practice;
    if (practice.status === 'completed') {
      autoActedRef.current = true;
      openSimulator().catch((err) => setNotice(err.message));
    } else if (!practice.keywordPractice && practice.labs.length) {
      autoActedRef.current = true;
      if (practice.labs.some((lab) => lab.attempts > 0)) {
        finishPracticeAndSimulate();
      } else {
        navigate(`${practice.labs[0].href}?auto=1`
          + `&assignmentId=${assignmentId}&topicId=${topicId}`);
      }
    }
    // Keyword practice: tutorial auto-starts in the workspace;
    // onComplete below auto-opens the simulator.
  }, [auto, data, assignmentId, topicId, navigate,
    openSimulator, finishPracticeAndSimulate]);

  if (error) {
    return (
      <AppShell>
        <ErrorState title={error.status === 403
          ? 'This topic is locked' : 'Could not load this topic'}
          message={error.message} onRetry={load} />
        <p className="tw-mt-4 tw-text-center">
          <Link to={`/assignments/${assignmentId}/map?focus=current`}
            className="tw-text-primary tw-font-semibold">
            ← Back to journey map
          </Link>
        </p>
      </AppShell>
    );
  }
  if (!data) {
    return (
      <AppShell>
        <LoadingSkeleton rows={3} label="Loading topic" />
      </AppShell>
    );
  }

  const act = async (fn, nextSection, done) => {
    setBusy(true); setNotice('');
    try {
      await fn(assignmentId, topicId);
      await load();
      setSection(nextSection);
      setNotice(done);
    } catch (err) {
      setNotice(err.message || 'That step is not ready yet.');
    } finally { setBusy(false); }
  };

  return (
    <AppShell>
      <Link to={`/assignments/${assignmentId}/map?focus=current`}
        className="tw-text-primary tw-font-semibold tw-text-sm">
        ← Journey map
      </Link>
      <div className="tw-mt-2 tw-mb-5">
        <p className="tw-text-sm tw-text-muted">
          Module {data.topic.moduleCode} · {data.topic.moduleTitle}
        </p>
        <h1 className="tw-font-display tw-text-3xl tw-font-bold">
          {data.topic.title}
        </h1>
        <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-2">
          <Chip icon="bi-clock">{data.topic.estimatedMinutes} min</Chip>
          <Chip icon="bi-stars">{data.topic.xpReward} XP</Chip>
          <Chip icon="bi-file-text">
            Draft content — trainer verification pending
          </Chip>
        </div>
        <p className="tw-text-xs tw-text-muted tw-mt-2">
          Source: {data.topic.sourceReference}
        </p>
      </div>

      <ol className="tw-flex tw-gap-2 tw-mb-5" aria-label="Topic sections">
        {SECTIONS.map(({ key, letter, label, icon }) => {
          const status = data.sections[key].status;
          const locked = status === 'locked';
          return (
            <li key={key} className="tw-flex-1">
              <button type="button" disabled={locked}
                aria-current={section === key ? 'step' : undefined}
                onClick={() => setSection(key)}
                className={`tw-w-full tw-min-h-[52px] tw-rounded-xl tw-border tw-border-solid tw-px-3 tw-py-2 tw-text-left tw-font-semibold tw-text-sm ${section === key
                  ? 'tw-bg-primary tw-text-white tw-border-primary'
                  : 'tw-bg-surface tw-border-outlineVariant'} ${locked ? 'tw-opacity-60' : ''}`}>
                <i className={`bi ${locked ? 'bi-lock' : status === 'completed' ? 'bi-check-circle' : icon} tw-mr-1`} aria-hidden="true" />
                {letter}. {label}
                <span className="tw-block tw-text-xs tw-font-normal">
                  {status === 'completed' ? 'Completed'
                    : locked ? 'Locked' : 'Open'}
                </span>
              </button>
            </li>
          );
        })}
      </ol>

      {section === 'practice' && (
        <div className="tw-mb-4 tw-flex tw-justify-end">
          <TutorHelp topicId={Number(topicId)}
            moduleId={data.topic.moduleId} section={section}
            topicTitle={data.topic.title} />
        </div>
      )}

      {auto && (
        <div className="tw-mb-4 tw-flex tw-items-center tw-gap-3" role="status">
          <span className="tw-text-sm tw-font-semibold">
            Auto journey on — practice, then simulator, opens by itself.
          </span>
          <button type="button" data-stop-auto=""
            onClick={() => setSearchParams({}, { replace: true })}
            className="tw-rounded-full tw-bg-[#0F172A] tw-text-white tw-font-semibold tw-px-4 tw-py-2">
            Stop auto
          </button>
        </div>
      )}
      {notice && (
        <p role="status" className="tw-mb-4 tw-text-sm tw-font-semibold">
          {notice}
        </p>
      )}

      {section === 'practice' && (
        <GlassCard>
          <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-2">
            Practice workspace
          </h2>
          <p className="tw-text-muted tw-mb-4">
            Do the hands-on task for this topic, then mark Practice
            complete. Completion is checked against your recorded
            attempt on the server.
          </p>
          {!data.sections.practice.keywordPractice && (
            <details open={auto} className="tw-mb-5 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-p-4">
              <summary className="tw-font-semibold tw-cursor-pointer">
                Guided practice tutorial
              </summary>
              <ol className="tw-list-decimal tw-pl-5 tw-mt-2 tw-grid tw-gap-1.5 tw-text-muted">
                <li>Read the client brief in the practice workspace.</li>
                <li>Do the hands-on task for {data.topic.title}.</li>
                <li>Submit it — your attempt is scored on the server.</li>
                <li>The assignment simulator then opens automatically.</li>
              </ol>
            </details>
          )}
          {data.sections.practice.keywordPractice && (
            <div className="tw-mb-5">
              <KeywordPractice assignmentId={assignmentId}
                topicId={topicId}
                onComplete={() => (auto
                  ? finishPracticeAndSimulate() : load())} />
            </div>
          )}
          <div className="tw-grid tw-gap-3">
            {data.sections.practice.labs.map((lab) => (
              <div key={lab.slug}
                className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-border tw-border-solid tw-border-outlineVariant tw-rounded-xl tw-p-4">
                <div>
                  <p className="tw-font-semibold">{lab.title}</p>
                  <p className="tw-text-sm tw-text-muted">
                    {lab.estimatedMinutes} min · {lab.attempts} attempt(s)
                    {lab.bestScore != null
                      ? ` · best ${Math.round(lab.bestScore)}%` : ''}
                  </p>
                </div>
                <Button to={auto
                  ? `${lab.href}?auto=1&assignmentId=${assignmentId}&topicId=${topicId}`
                  : lab.href}>
                  {lab.attempts ? 'Practice again' : 'Open practice'}
                </Button>
              </div>
            ))}
            {data.sections.practice.labs.length === 0 && (
              <p className="tw-text-muted">
                No practice workspace is configured for this topic yet —
                flagged for staff.
              </p>
            )}
          </div>
          {data.sections.practice.status !== 'completed' && (
            <Button className="tw-mt-4" disabled={busy}
              onClick={() => (auto ? finishPracticeAndSimulate()
                : act(completePractice, 'simulate',
                  'Practice complete — Simulate is open.'))}>
              Mark Practice complete
            </Button>
          )}
        </GlassCard>
      )}

      {section === 'simulate' && (
        <GlassCard>
          <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-2">
            Simulate
          </h2>
          <p className="tw-text-muted tw-mb-4">
            {data.sections.simulate.note} Simulated data is labelled
            inside the workspace; your score is decided by the server.
          </p>
          {data.sections.simulate.fullScreen ? (
            <Button disabled={busy} onClick={async () => {
              setBusy(true);
              try { await openSimulator(); }
              catch (err) { setNotice(err.message); }
              setBusy(false);
            }}>
              Start full-screen simulation →
            </Button>
          ) : data.sections.simulate.href ? (
            <Button to={data.sections.simulate.href}>
              Open {data.sections.simulate.label} →
            </Button>
          ) : (
            <p className="tw-text-muted">
              No simulation workspace is configured for this topic yet —
              flagged for staff.
            </p>
          )}
        </GlassCard>
      )}
    </AppShell>
  );
}
