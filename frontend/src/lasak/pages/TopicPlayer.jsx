import React, { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import AppShell from '../components/AppShell';
import KeywordPractice from '../components/KeywordPractice';
import TutorHelp from '../components/TutorHelp';
import {
  Button, Chip, ErrorState, GlassCard, LoadingSkeleton,
} from '../components/primitives';
import {
  completeLearn, completePractice, getTopicPlayer, saveLearnPosition,
  startSimAttempt,
} from '../services/lasakApi';

// v3 Phase 5 topic player: compulsory A. Learn -> B. Practice ->
// C. Simulate stepper. Gating and progress are server-owned; Learn
// position resumes from the server after logout/device change.
const SECTIONS = [
  { key: 'learn', letter: 'A', label: 'Learn', icon: 'bi-book' },
  { key: 'practice', letter: 'B', label: 'Practice', icon: 'bi-tools' },
  { key: 'simulate', letter: 'C', label: 'Simulate', icon: 'bi-rocket-takeoff' },
];

export default function TopicPlayer() {
  const { assignmentId, topicId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [section, setSection] = useState('learn');
  const [position, setPosition] = useState(0);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');

  const load = useCallback(async () => {
    setError(null);
    try {
      const payload = await getTopicPlayer(assignmentId, topicId);
      setData(payload);
      setPosition(payload.learn.position || 0);
      if (payload.sections.practice.status !== 'locked'
        && payload.sections.learn.status === 'completed') {
        setSection(payload.sections.simulate.status === 'locked'
          ? 'practice' : 'simulate');
      }
    } catch (err) {
      setError(err);
    }
  }, [assignmentId, topicId]);

  useEffect(() => { load(); }, [load]);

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

  const blocks = data.learn.blocks;
  const block = blocks[Math.min(position, blocks.length - 1)];
  const move = async (next) => {
    const clamped = Math.max(0, Math.min(next, blocks.length - 1));
    setPosition(clamped);
    try {
      await saveLearnPosition(assignmentId, topicId, clamped);
    } catch { setNotice('Position could not be saved; check connection.'); }
  };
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

      {(section === 'learn' || section === 'practice') && (
        <div className="tw-mb-4 tw-flex tw-justify-end">
          <TutorHelp topicId={Number(topicId)}
            moduleId={data.topic.moduleId} section={section}
            topicTitle={data.topic.title} />
        </div>
      )}

      {notice && (
        <p role="status" className="tw-mb-4 tw-text-sm tw-font-semibold">
          {notice}
        </p>
      )}

      {section === 'learn' && block && (
        <GlassCard>
          <p className="tw-text-xs tw-font-semibold tw-text-muted">
            Block {position + 1} of {blocks.length}
            {data.learn.position > 0 && position === data.learn.position
              ? ' · resumed where you stopped' : ''}
          </p>
          <div className="tw-h-2 tw-rounded-full tw-bg-[#EEF2FF] tw-my-3"
            role="progressbar" aria-valuenow={position + 1}
            aria-valuemin={1} aria-valuemax={blocks.length}
            aria-label="Learn progress">
            <div className="tw-h-2 tw-rounded-full tw-bg-primary"
              style={{ width: `${((position + 1) / blocks.length) * 100}%` }} />
          </div>
          <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-2">
            {block.title}
          </h2>
          {block.body && block.body.split('\n\n').map((para, i) => (
            <p key={i} className="tw-mb-3 tw-leading-relaxed">{para}</p>
          ))}
          {block.items.length > 0 && (
            <ul className="tw-list-disc tw-pl-5 tw-grid tw-gap-1.5 tw-mb-3">
              {block.items.map((item, i) => <li key={i}>{item}</li>)}
            </ul>
          )}
          {data.learn.missingMaterial.length > 0 && (
            <p className="tw-text-xs tw-text-muted tw-mb-3">
              Not yet available for this topic (flagged for staff):{' '}
              {data.learn.missingMaterial.join(', ')}
            </p>
          )}
          <div className="tw-flex tw-flex-wrap tw-gap-2 tw-justify-between">
            <Button variant="ghost" disabled={position === 0}
              onClick={() => move(position - 1)}>
              ← Previous
            </Button>
            {position < blocks.length - 1 ? (
              <Button onClick={() => move(position + 1)}>Next →</Button>
            ) : data.sections.learn.status === 'completed' ? (
              <Button onClick={() => setSection('practice')}>
                Go to Practice →
              </Button>
            ) : (
              <Button disabled={busy}
                onClick={() => act(completeLearn, 'practice',
                  'Learn complete — Practice is open.')}>
                Finish Learn ✓
              </Button>
            )}
          </div>
        </GlassCard>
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
          {data.sections.practice.keywordPractice && (
            <div className="tw-mb-5">
              <KeywordPractice assignmentId={assignmentId}
                topicId={topicId}
                onComplete={() => load()} />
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
                <Button to={lab.href}>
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
              onClick={() => act(completePractice, 'simulate',
                'Practice complete — Simulate is open.')}>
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
              try {
                const attempt = await startSimAttempt(topicId);
                navigate(`/sim/${topicId}/${attempt.attemptId}`);
              } catch (err) { setNotice(err.message); }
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
