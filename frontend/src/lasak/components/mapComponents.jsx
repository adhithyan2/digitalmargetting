import React from 'react';
import { Button, Chip, GlassCard, StatusChip } from './primitives';
import { BookmarkToggle, useBookmarks } from './StudentPolish';

const STATE_META = {
  completed: { icon: 'bi-check-lg', label: 'Completed', pill: 'completed', tile: 'tw-bg-[#DCFCE7] tw-text-[#15803D]' },
  current: { icon: 'bi-play-fill', label: 'Current module', pill: 'in_progress', tile: 'tw-bg-[#FEF3C7] tw-text-[#B45309] tw-animate-lasakPulse' },
  locked: { icon: 'bi-lock-fill', label: 'Locked', pill: 'locked', tile: 'tw-bg-container tw-text-muted' },
  // Backend contract: state 'boss' means the boss module is UNLOCKED/current
  // (selectable, Start Learning works). A locked boss module arrives as
  // state 'locked' with isBoss: true.
  boss: { icon: 'bi-trophy-fill', label: 'Boss challenge — unlocked', pill: 'in_progress', tile: 'tw-bg-[#FFFBEB] tw-text-gold tw-animate-lasakPulse' },
  lockedBoss: { icon: 'bi-trophy-fill', label: 'Locked boss challenge', pill: 'locked', tile: 'tw-bg-[#FFFBEB] tw-text-gold' },
};

export function LevelNode({ module: m, selected, onSelect }) {
  const locked = m.state === 'locked';
  const lockedBoss = locked && m.isBoss;
  const meta = lockedBoss ? STATE_META.lockedBoss : (STATE_META[m.state] || STATE_META.locked);
  const reason = lockedBoss
    ? 'Boss challenge unlocks after completing earlier modules.'
    : 'Complete the previous module to unlock this one.';
  return (
    <button type="button" disabled={locked} aria-disabled={locked || undefined}
      aria-label={`Module ${m.code}: ${m.title}. ${meta.label}.${locked ? ` ${reason}` : ''}`}
      title={locked ? reason : undefined}
      onClick={() => !locked && onSelect(m)}
      className={`tw-w-full tw-h-full tw-text-left tw-flex tw-flex-col tw-gap-2 tw-p-5 tw-rounded-2xl tw-border tw-border-solid tw-shadow-glass tw-transition-colors tw-duration-state ${selected ? 'tw-border-primary tw-bg-[#EEF2FF] tw-shadow-glow' : 'tw-border-outlineVariant tw-bg-surface'} ${locked ? '' : 'hover:tw-border-[#BFDBFE] hover:tw-bg-[#F8FAFF]'}`}>
      <span className="tw-flex tw-items-center tw-justify-between tw-gap-2">
        <span className={`tw-flex tw-shrink-0 tw-items-center tw-justify-center tw-w-11 tw-h-11 tw-rounded-xl tw-text-lg ${meta.tile}`} aria-hidden="true">
          <i className={`bi ${meta.icon}`} />
        </span>
        <StatusChip status={meta.pill} />
      </span>
      <span className="tw-block tw-text-xs tw-font-bold tw-tracking-wide tw-text-primary">Module {m.code}</span>
      <span className="tw-block tw-font-display tw-font-bold tw-text-ink tw-leading-snug">{m.title}</span>
      {m.subtitle && <span className="tw-block tw-text-sm tw-text-muted">{m.subtitle}</span>}
      <span className="tw-mt-auto tw-pt-2 tw-flex tw-items-center tw-justify-between tw-gap-2">
        <span className="tw-text-gold tw-text-sm" aria-label={`${m.stars} of 3 stars`}>
          {[1, 2, 3].map((s) => <i key={s} className={`bi ${s <= m.stars ? 'bi-star-fill' : 'bi-star'}`} aria-hidden="true" />)}
        </span>
        <span className="tw-text-xs tw-font-semibold tw-text-muted tw-tabular-nums">{m.xpReward} XP</span>
      </span>
    </button>
  );
}

export function PhaseCard({ phase, selectedId, onSelect }) {
  const done = phase.modules.filter((m) => m.state === 'completed').length;
  return (
    <section aria-label={`Phase ${phase.order}: ${phase.title}`}>
      <div className="tw-flex tw-flex-wrap tw-items-baseline tw-justify-between tw-gap-2 tw-mb-3">
        <h2 className="tw-font-display tw-text-lg tw-font-bold tw-text-ink"><span className="tw-text-primary tw-text-sm tw-font-bold tw-tracking-wide tw-mr-2">PHASE {phase.order}</span>{phase.title}</h2>
        <span className="tw-text-xs tw-text-muted tw-tabular-nums">{done}/{phase.modules.length} modules complete</span>
      </div>
      <ol className="lasak-map-path tw-grid tw-gap-4 sm:tw-grid-cols-2 sm:tw-gap-x-12">
        {phase.modules.map((m) => (
          <li key={m.id} data-state={m.state} className="tw-min-w-0"><LevelNode module={m} selected={m.id === selectedId} onSelect={onSelect} /></li>
        ))}
      </ol>
    </section>
  );
}

export function TopicPanel({ module: m, onClose }) {
  const bookmarksState = useBookmarks();
  if (!m) {
    return (
      <GlassCard className="tw-text-center tw-py-10">
        <i className="bi bi-cursor tw-text-3xl tw-text-muted" aria-hidden="true" />
        <p className="tw-font-display tw-font-semibold tw-mt-2">Select a module</p>
        <p className="tw-text-sm tw-text-muted tw-mt-1">Choose an unlocked module on the map to see its topics, objectives and XP.</p>
      </GlassCard>
    );
  }
  const topics = Array.isArray(m.topics) ? m.topics : [];
  const totalMinutes = topics.reduce((sum, t) => sum + (t.estMinutes || 0), 0);
  const locked = m.state === 'locked';
  const lockedReason = m.isBoss
    ? 'Boss challenge unlocks after completing earlier modules.'
    : 'Complete the previous module to unlock this one.';
  return (
    <GlassCard aria-label={`Module ${m.code} details`} className="tw-shadow-glass">
      <div className="tw-flex tw-items-start tw-justify-between tw-gap-3">
        <div>
          <p className="tw-text-xs tw-font-bold tw-tracking-wide tw-text-primary">Module {m.code}{m.subtitle ? ` · ${m.subtitle}` : ""}</p>
          <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-leading-snug tw-mt-1">{m.title}</h2>
        </div>
        {onClose && (
          <button type="button" onClick={onClose} aria-label="Close module details"
            className="tw-flex tw-shrink-0 tw-items-center tw-justify-center tw-w-11 tw-h-11 tw-rounded-xl tw-text-muted hover:tw-text-ink hover:tw-bg-container">
            <i className="bi bi-x-lg" aria-hidden="true" />
          </button>
        )}
      </div>
      <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-3">
        {totalMinutes > 0 && <Chip icon="bi-clock"><span className="tw-tabular-nums">~{totalMinutes}</span> min</Chip>}
        <Chip icon="bi-stars"><span className="tw-tabular-nums">{m.xpReward}</span> XP</Chip>
        <Chip icon="bi-list-check"><span className="tw-tabular-nums">{topics.length}</span> topics</Chip>
        {m.state === 'boss' && <Chip icon="bi-trophy-fill" tone="tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FFFBEB]">Boss challenge</Chip>}
      </div>
      {topics.length === 0 && <p className="tw-text-sm tw-text-muted tw-mt-4">No topics published for this module yet.</p>}
      <ol className="tw-grid tw-gap-4 tw-mt-5">
        {topics.map((t, i) => (
          <li key={t.id} className="tw-border-t tw-border-solid tw-border-outlineVariant tw-pt-3">
            <div className="tw-flex tw-flex-wrap tw-items-start tw-gap-2">
              <p className="tw-font-semibold tw-text-sm tw-flex-1 tw-min-w-[160px]">
                <span className="tw-font-bold tw-text-primary tw-mr-2">{i + 1}.</span>{t.title}
                <span className="tw-text-xs tw-font-semibold tw-text-muted tw-ml-2 tw-tabular-nums">{t.estMinutes ? `${t.estMinutes} min · ` : ''}{t.xpReward} XP</span>
              </p>
              <BookmarkToggle topicId={t.id} topicTitle={t.title}
                bookmarksState={bookmarksState} compact />
            </div>
            <ul className="tw-mt-1.5 tw-grid tw-gap-1">
              {(Array.isArray(t.objectives) ? t.objectives : []).map((o) => (
                <li key={o} className="tw-text-sm tw-text-muted tw-flex tw-gap-2">
                  <i className="bi bi-check2 tw-text-tertiary tw-mt-0.5" aria-hidden="true" /><span>{o}</span>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
      {locked ? (
        <>
          <button type="button" disabled aria-disabled="true" title={lockedReason}
            className="tw-w-full tw-mt-5 tw-inline-flex tw-items-center tw-justify-center tw-gap-2 tw-min-h-[44px] tw-px-5 tw-py-2 tw-rounded-xl tw-font-semibold tw-text-sm tw-bg-container tw-text-muted">
            <i className="bi bi-lock-fill" aria-hidden="true" /> Locked
          </button>
          <p className="tw-text-xs tw-text-muted tw-mt-2">{lockedReason}</p>
        </>
      ) : (
        <Button to={`/learn/${m.id}`} className="tw-w-full tw-mt-5">
          <i className="bi bi-play-fill" aria-hidden="true" /> {m.state === 'completed' ? 'Review Module' : 'Continue'}
        </Button>
      )}
    </GlassCard>
  );
}
