import React, { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { Chip, EmptyState, GlassCard } from './primitives';

// v3 Phase 4: interactive adventure World Map inside an assignment.
// One level node per topic (63), grouped into phase regions, on a
// connected winding path (SVG trail behind DOM nodes so every node
// stays interactive/keyboard reachable). State is server-owned
// (journey map API); this component only renders it. Original
// artwork only — icons are Bootstrap Icons, path is hand-drawn SVG.

const MODULE_ICONS = {
  1: 'bi-compass', 2: 'bi-window-stack', 3: 'bi-search',
  4: 'bi-pencil-square', 5: 'bi-share', 6: 'bi-google',
  7: 'bi-meta', 8: 'bi-envelope-heart', 9: 'bi-graph-up-arrow',
  10: 'bi-stars', 11: 'bi-chat-square-text', 12: 'bi-robot',
  13: 'bi-diagram-3', 14: 'bi-diagram-2', 15: 'bi-file-earmark-bar-graph',
  16: 'bi-people', 17: 'bi-shield-lock', 18: 'bi-trophy',
};
const PHASE_ICONS = ['bi-flag', 'bi-lightbulb', 'bi-cpu', 'bi-gem'];

const STATE_META = {
  locked: { label: 'Locked', icon: 'bi-lock-fill' },
  available: { label: 'Available', icon: 'bi-play-circle' },
  learning: { label: 'Learning', icon: 'bi-book' },
  learn_done: { label: 'Learn done', icon: 'bi-bookmark-check' },
  practice_done: { label: 'Practice done', icon: 'bi-tools' },
  simulating: { label: 'Simulating', icon: 'bi-controller' },
  submitted: { label: 'Submitted', icon: 'bi-send-check' },
  pending_review: { label: 'Pending review', icon: 'bi-hourglass-split' },
  failed: { label: 'Retry needed', icon: 'bi-arrow-repeat' },
  completed: { label: 'Completed', icon: 'bi-check-circle-fill' },
};

function Stars({ stars }) {
  const filled = Math.max(0, Math.min(3, stars || 0));
  return (
    <span aria-label={`${filled} of 3 stars`} className="tw-text-[#D97706] tw-text-sm">
      {[0, 1, 2].map((i) => (
        <i key={i} aria-hidden="true"
          className={`bi ${i < filled ? 'bi-star-fill' : 'bi-star'}`} />
      ))}
    </span>
  );
}

function TopicNode({ topic, module, level, assignmentId, isCurrent, side }) {
  const meta = STATE_META[topic.state] || STATE_META.locked;
  const locked = topic.state === 'locked';
  const completed = topic.state === 'completed';
  const href = `/assignments/${encodeURIComponent(assignmentId)}`
    + `/topics/${encodeURIComponent(topic.id)}`;
  const actionLabel = isCurrent ? 'Continue'
    : completed ? 'Revisit topic' : 'Open topic';
  return (
    <li className={`journey-node journey-node--${side}`}
      data-state={topic.state} data-current={isCurrent || undefined}>
      <article
        aria-label={`Level ${level}: ${topic.title}, ${meta.label}`}
        className={`tw-relative tw-rounded-2xl tw-border tw-border-solid tw-p-4 tw-shadow-sm ${
          isCurrent
            ? 'tw-border-primary tw-bg-[#EEF2FF] tw-ring-2 tw-ring-primary/30'
            : completed
              ? 'tw-border-[#BBF7D0] tw-bg-white'
              : locked
                ? 'tw-border-outlineVariant tw-bg-[#F8FAFC]'
                : 'tw-border-outlineVariant tw-bg-white'}`}>
        {isCurrent && (
          <span className="tw-absolute -tw-top-4 tw-left-4 tw-inline-flex tw-items-center tw-gap-1.5 tw-rounded-full tw-bg-primary tw-text-white tw-text-xs tw-font-bold tw-px-2.5 tw-py-1">
            <i className="bi bi-person-standing" aria-hidden="true" />
            You are here
          </span>
        )}
        <div className="tw-flex tw-items-start tw-gap-3">
          <span aria-hidden="true"
            className={`tw-shrink-0 tw-w-12 tw-h-12 tw-rounded-full tw-grid tw-place-items-center tw-text-xl tw-border-2 tw-border-solid ${
              completed
                ? 'tw-bg-success tw-border-success tw-text-white'
                : locked
                  ? 'tw-bg-[#E2E8F0] tw-border-[#CBD5E1] tw-text-muted'
                  : 'tw-bg-white tw-border-primary tw-text-primary'}`}>
            <i className={`bi ${completed ? 'bi-check-lg'
              : locked ? 'bi-lock-fill'
                : MODULE_ICONS[module.number] || 'bi-map'}`} />
          </span>
          <div className="tw-min-w-0 tw-flex-1">
            <p className="tw-text-xs tw-font-bold tw-text-muted">
              Level {level} · Module {module.code || module.number}
            </p>
            <h3 className="tw-font-semibold tw-text-ink tw-leading-snug">{topic.title}</h3>
            <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-mt-2">
              <Chip icon={meta.icon}>{meta.label}</Chip>
              <span className="tw-text-xs tw-font-semibold tw-text-[#B45309]">
                <i className="bi bi-lightning-charge-fill" aria-hidden="true" />
                {' '}{topic.xpReward} XP
              </span>
              <Stars stars={topic.stars} />
              {completed && topic.bestScore != null && (
                <span className="tw-text-xs tw-font-semibold tw-text-success">
                  Score {Math.round(topic.bestScore)}
                </span>
              )}
            </div>
            {locked ? (
              <>
                <p id={`locked-req-${topic.id}`}
                  className="tw-text-sm tw-text-muted tw-mt-2">
                  <i className="bi bi-key" aria-hidden="true" />{' '}
                  {topic.lockedRequirement || 'Complete the previous topic first'}
                </p>
                <button type="button" aria-disabled="true" data-journey-node
                  onClick={(e) => e.preventDefault()}
                  aria-describedby={`locked-req-${topic.id}`}
                  aria-label={`Level ${level}: ${topic.title} is locked`}
                  className="tw-mt-3 tw-inline-flex tw-items-center tw-gap-2 tw-rounded-full tw-bg-[#E2E8F0] tw-text-muted tw-font-semibold tw-px-4 tw-py-2">
                  <i className="bi bi-lock-fill" aria-hidden="true" /> Locked
                </button>
              </>
            ) : (
              <Link to={href} data-journey-node
                data-current-link={isCurrent || undefined}
                aria-label={`${actionLabel}: Level ${level}, ${topic.title}`}
                className={`tw-mt-3 tw-inline-flex tw-items-center tw-gap-2 tw-rounded-full tw-font-semibold tw-px-4 tw-py-2 ${
                  isCurrent
                    ? 'tw-bg-primary tw-text-white'
                    : 'tw-bg-[#EEF2FF] tw-text-primary'}`}>
                {actionLabel}
                <i className="bi bi-arrow-right" aria-hidden="true" />
              </Link>
            )}
          </div>
        </div>
      </article>
    </li>
  );
}

export default function JourneyMap({ phases, assignmentId, currentTopicId }) {
  const rootRef = useRef(null);
  const topics = (phases || []).flatMap((phase) => (phase.modules || [])
    .flatMap((module) => (module.topics || []).map((topic) => ({ topic, module }))));
  const currentId = currentTopicId
    || topics.find(({ topic }) => topic.state !== 'locked'
      && topic.state !== 'completed')?.topic.id;

  // Scroll to the current node on load (instant under reduced motion).
  useEffect(() => {
    const el = rootRef.current?.querySelector('[data-current="true"]');
    if (!el) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' });
  }, [currentId]);

  // Arrow keys move through nodes in journey order; Tab order is DOM order.
  const onKeyDown = (event) => {
    if (!['ArrowDown', 'ArrowUp'].includes(event.key)) return;
    const nodes = [...rootRef.current.querySelectorAll('[data-journey-node]')];
    const index = nodes.indexOf(document.activeElement);
    if (index < 0) return;
    event.preventDefault();
    const next = event.key === 'ArrowDown' ? index + 1 : index - 1;
    nodes[Math.max(0, Math.min(nodes.length - 1, next))]?.focus();
  };

  if (!topics.length) {
    return (
      <GlassCard>
        <EmptyState icon="bi-map" title="No topics in this journey yet"
          message="Topics will appear on the map once the course is published." />
      </GlassCard>
    );
  }

  let level = 0;
  return (
    <div ref={rootRef} onKeyDown={onKeyDown}
      aria-label="Journey map: topics in order">
      <div className="tw-flex tw-items-center tw-gap-3 tw-mb-2" aria-label="Journey start">
        <span aria-hidden="true"
          className="tw-w-11 tw-h-11 tw-rounded-full tw-grid tw-place-items-center tw-bg-success tw-text-white tw-text-lg">
          <i className="bi bi-flag-fill" />
        </span>
        <p className="tw-font-bold tw-text-ink">Start</p>
      </div>
      {(phases || []).map((phase, phaseIndex) => (
        <section key={phase.id} aria-label={`Phase ${phaseIndex + 1}: ${phase.title}`}
          className="journey-region tw-mt-8">
          <h2 className="tw-flex tw-items-center tw-gap-2 tw-text-lg tw-font-bold tw-text-ink">
            <i aria-hidden="true"
              className={`bi ${PHASE_ICONS[phaseIndex] || 'bi-map'} tw-text-primary`} />
            Phase {phaseIndex + 1} · {phase.title}
          </h2>
          <ol className="journey-path">
            {(phase.modules || []).flatMap((module) => (module.topics || [])
              .map((topic) => {
                level += 1;
                return (
                  <TopicNode key={topic.id} topic={topic} module={module}
                    level={level} assignmentId={assignmentId}
                    isCurrent={topic.id === currentId}
                    side={level % 2 ? 'left' : 'right'} />
                );
              }))}
          </ol>
        </section>
      ))}
      <div className="tw-flex tw-items-center tw-gap-3 tw-mt-8" aria-label="Journey finish">
        <span aria-hidden="true"
          className="tw-w-11 tw-h-11 tw-rounded-full tw-grid tw-place-items-center tw-bg-[#F59E0B] tw-text-white tw-text-lg">
          <i className="bi bi-flag-fill" />
        </span>
        <p className="tw-font-bold tw-text-ink">Finish — Final Capstone complete</p>
      </div>
    </div>
  );
}
