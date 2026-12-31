import React, { useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import AppShell from '../components/AppShell';
import {
  Button, Chip, ErrorState, GlassCard, LoadingSkeleton, ProgressBar,
} from '../components/primitives';
import { useLasakData } from '../hooks/useLasakData';
import { getJourneyAssignmentMap } from '../services/lasakApi';

// Module page opened from the module-level world map: Guided Simulator
// Practice + Staff Assignment cards, then this module's topics with
// server states. Clicking a topic opens the Learn/Practice/Simulate
// TopicPlayer. Data is the same journey map payload (automated).
const STATE_LABEL = {
  locked: 'Locked', available: 'Available', learning: 'Learning',
  learn_done: 'Learn done', practice_done: 'Practice done',
  simulating: 'Simulating', submitted: 'Submitted',
  pending_review: 'Pending review', failed: 'Retry needed',
  completed: 'Completed',
};

export default function ModuleTopics() {
  const { assignmentId, moduleId } = useParams();
  const { status, data, error, retry } = useLasakData(
    () => getJourneyAssignmentMap(assignmentId), [assignmentId]);

  // Automation: refetch when returning to this tab/page so completion
  // from a simulation shows without a manual refresh.
  useEffect(() => {
    const onFocus = () => retry();
    window.addEventListener('focus', onFocus);
    return () => window.removeEventListener('focus', onFocus);
  }, [retry]);

  if (status === 'loading' && !data) {
    return <AppShell><LoadingSkeleton rows={4} label="Loading module" /></AppShell>;
  }
  if (status === 'error') {
    return (
      <AppShell>
        <ErrorState message={error?.message} onRetry={retry} />
      </AppShell>
    );
  }
  const assignment = data.assignment;
  const module = (assignment.phases || [])
    .flatMap((ph) => ph.modules || [])
    .find((m) => String(m.id) === String(moduleId));
  if (!module) {
    return (
      <AppShell>
        <ErrorState title="Module not found"
          message="This module is not part of the assignment journey."
          onRetry={retry} />
      </AppShell>
    );
  }
  const currentTopic = module.topics.find(
    (t) => t.id === module.currentTopicId)
    || module.topics.find((t) => t.state !== 'locked'
      && t.state !== 'completed') || module.topics[0];
  const topicHref = (t) => `/assignments/${assignmentId}/topics/${t.id}`;
  const percent = module.totalTopics
    ? Math.round((module.completedTopics / module.totalTopics) * 100) : 0;

  return (
    <AppShell>
      <Link to={`/assignments/${assignmentId}/map?focus=current`}
        className="tw-text-primary tw-font-semibold tw-text-sm">
        ← World map
      </Link>
      <div className="tw-mt-2 tw-mb-5">
        <p className="tw-text-xs tw-font-bold tw-tracking-wide tw-text-primary tw-uppercase">
          Module {module.code}
        </p>
        <h1 className="tw-font-display tw-text-3xl tw-font-bold tw-text-ink tw-mt-1">
          {module.title}
        </h1>
        {module.description && (
          <p className="tw-text-muted tw-mt-1">{module.description}</p>
        )}
        <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-3">
          <Chip icon="bi-check-circle">
            {module.completedTopics}/{module.totalTopics} topics
          </Chip>
          <Chip icon="bi-lightning-charge-fill">{module.xpReward} XP</Chip>
          <Chip icon="bi-clock">{module.estimatedMinutes} min</Chip>
          <Chip icon="bi-star-fill">
            {module.stars} of 3 stars
          </Chip>
        </div>
        <div className="tw-mt-3">
          <ProgressBar percent={percent}
            label={`${module.completedTopics} of ${module.totalTopics} topics completed`}
            ariaLabel={`Module ${module.code} progress`} />
        </div>
      </div>

      <div className="tw-grid tw-gap-4 md:tw-grid-cols-2 tw-mb-6">
        <GlassCard aria-label="Guided simulator practice">
          <h2 className="tw-font-bold tw-text-ink tw-flex tw-items-center tw-gap-2">
            <i className="bi bi-controller tw-text-primary" aria-hidden="true" />
            Guided Simulator Practice
          </h2>
          <p className="tw-text-sm tw-text-muted tw-mt-1">
            Practise hands-on in the guided workspace for
            {' '}{currentTopic ? `“${currentTopic.title}”` : 'this module'},
            then simulate and get scored.
          </p>
          {currentTopic && currentTopic.state !== 'locked' ? (
            <Button to={topicHref(currentTopic)} className="tw-mt-3">
              {module.completedTopics === 0
                && currentTopic.state === 'available'
                ? 'Start lesson' : 'Continue lesson'}{' '}
              <i className="bi bi-arrow-right" aria-hidden="true" />
            </Button>
          ) : (
            <p className="tw-text-sm tw-text-muted tw-mt-3">
              <i className="bi bi-lock-fill" aria-hidden="true" />{' '}
              {module.lockedRequirement}
            </p>
          )}
        </GlassCard>
        <GlassCard aria-label="Staff assignment">
          <h2 className="tw-font-bold tw-text-ink tw-flex tw-items-center tw-gap-2">
            <i className="bi bi-clipboard-check tw-text-primary" aria-hidden="true" />
            Staff Assignment
          </h2>
          <p className="tw-text-sm tw-text-muted tw-mt-1">
            {assignment.title}
            {assignment.dueDate
              ? ` · due ${new Date(assignment.dueDate).toLocaleDateString()}`
              : ' · no due date'}
            . Your trainer reviews submitted work and pending reviews.
          </p>
          <Button to="/assignments" variant="ghost" className="tw-mt-3">
            View assignments
          </Button>
        </GlassCard>
      </div>

      <h2 className="tw-text-lg tw-font-bold tw-text-ink tw-mb-3">
        Topics in this module
      </h2>
      <ol className="tw-grid tw-gap-3">
        {module.topics.map((topic, index) => {
          const locked = topic.state === 'locked';
          const completed = topic.state === 'completed';
          const isCurrent = currentTopic && topic.id === currentTopic.id
            && !completed;
          return (
            <li key={topic.id}>
              <GlassCard className="tw-flex tw-flex-wrap tw-items-center tw-gap-3">
                <span aria-hidden="true"
                  className={`tw-w-11 tw-h-11 tw-rounded-full tw-grid tw-place-items-center tw-border-2 tw-border-solid ${completed
                    ? 'tw-bg-success tw-border-success tw-text-white'
                    : locked
                      ? 'tw-bg-[#E2E8F0] tw-border-[#CBD5E1] tw-text-muted'
                      : 'tw-bg-white tw-border-primary tw-text-primary'}`}>
                  <i className={`bi ${completed ? 'bi-check-lg'
                    : locked ? 'bi-lock-fill' : 'bi-play-fill'}`} />
                </span>
                <div className="tw-flex-1 tw-min-w-[200px]">
                  <p className="tw-text-xs tw-font-bold tw-text-muted">
                    Topic {index + 1}
                    {isCurrent ? ' · You are here' : ''}
                  </p>
                  <h3 className="tw-font-semibold tw-text-ink">{topic.title}</h3>
                  <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-1">
                    <Chip>{STATE_LABEL[topic.state] || topic.state}</Chip>
                    <Chip icon="bi-lightning-charge-fill">{topic.xpReward} XP</Chip>
                    <Chip icon="bi-clock">{topic.estimatedMinutes} min</Chip>
                    {completed && topic.bestScore != null && (
                      <Chip icon="bi-star-fill">
                        Score {Math.round(topic.bestScore)}
                      </Chip>
                    )}
                  </div>
                  {locked && (
                    <p className="tw-text-sm tw-text-muted tw-mt-1">
                      {topic.lockedRequirement}
                    </p>
                  )}
                </div>
                {locked ? (
                  <button type="button" aria-disabled="true"
                    onClick={(e) => e.preventDefault()}
                    aria-label={`${topic.title} is locked`}
                    className="tw-inline-flex tw-items-center tw-gap-2 tw-rounded-full tw-bg-[#E2E8F0] tw-text-muted tw-font-semibold tw-px-4 tw-py-2">
                    <i className="bi bi-lock-fill" aria-hidden="true" /> Locked
                  </button>
                ) : (
                  <Button to={topicHref(topic)}>
                    {isCurrent
                      ? (topic.state === 'available'
                        ? 'Start lesson' : 'Continue lesson')
                      : completed ? 'Revisit' : 'Open topic'}
                  </Button>
                )}
              </GlassCard>
            </li>
          );
        })}
      </ol>
    </AppShell>
  );
}
