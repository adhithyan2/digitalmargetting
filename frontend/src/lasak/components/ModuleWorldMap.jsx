import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { EmptyState, GlassCard } from './primitives';

// Module-level winding S-curve world map (bottom-up: START at bottom, FINISH
// at top via flex-col-reverse so DOM/screen-reader order stays 1 -> 18).
// Decorative SVG path connects actual circle centers behind the DOM nodes.
const MODULE_ICONS = {
  1: 'bi-compass', 2: 'bi-window-stack', 3: 'bi-search',
  4: 'bi-pencil-square', 5: 'bi-share', 6: 'bi-google',
  7: 'bi-meta', 8: 'bi-envelope-heart', 9: 'bi-graph-up-arrow',
  10: 'bi-stars', 11: 'bi-chat-square-text', 12: 'bi-robot',
  13: 'bi-diagram-3', 14: 'bi-diagram-2', 15: 'bi-file-earmark-bar-graph',
  16: 'bi-people', 17: 'bi-shield-lock', 18: 'bi-trophy',
};

const OFFSET_PATTERN = [0, 1, 0, -1];

const STATE_META = {
  completed: {
    label: 'Completed',
    chip: 'tw-bg-[#F0FDF4] tw-text-[#15803D] tw-border-[#BBF7D0]',
    circle: 'tw-bg-white tw-border-success tw-text-success tw-shadow-[0_6px_18px_rgba(22,163,74,0.18)]',
    ring: 'tw-ring-4 tw-ring-[#DCFCE7]',
  },
  current: {
    label: 'In progress',
    chip: 'tw-bg-[#EEF2FF] tw-text-primary tw-border-[#C7D2FE]',
    circle: 'tw-bg-primary tw-border-primary tw-text-white tw-shadow-[0_8px_22px_rgba(79,70,229,0.34)]',
    ring: '',
  },
  available: {
    label: 'Available',
    chip: 'tw-bg-[#F5F3FF] tw-text-primary tw-border-[#DDD6FE]',
    circle: 'tw-bg-white tw-border-primary tw-text-primary tw-shadow-[0_4px_14px_rgba(79,70,229,0.14)]',
    ring: 'tw-ring-4 tw-ring-[#EEF2FF]',
  },
  locked: {
    label: 'Locked',
    chip: 'tw-bg-[#F1F5F9] tw-text-[#64748B] tw-border-[#E2E8F0]',
    circle: 'tw-bg-[#F1F5F9] tw-border-[#CBD5E1] tw-text-[#94A3B8]',
    ring: '',
  },
};

function formatModuleCode(mod, fallbackIndex) {
  if (mod.number != null && Number.isFinite(Number(mod.number))) {
    return String(mod.number).padStart(2, '0');
  }
  if (mod.code != null && String(mod.code).trim() !== '') {
    return String(mod.code).trim();
  }
  return String(fallbackIndex + 1).padStart(2, '0');
}

function buildCurvePath(points) {
  if (points.length < 2) return '';
  const parts = [`M ${points[0].x.toFixed(1)} ${points[0].y.toFixed(1)}`];
  for (let i = 1; i < points.length; i += 1) {
    const prev = points[i - 1];
    const curr = points[i];
    const midY = (prev.y + curr.y) / 2;
    parts.push(`C ${prev.x.toFixed(1)} ${midY.toFixed(1)}, ${curr.x.toFixed(1)} ${midY.toFixed(1)}, ${curr.x.toFixed(1)} ${curr.y.toFixed(1)}`);
  }
  return parts.join(' ');
}

function StarsRow({ stars }) {
  const filled = Math.max(0, Math.min(3, Number(stars) || 0));
  return (
    <span aria-label={`${filled} of 3 stars`} className="tw-inline-flex tw-items-end tw-justify-center tw-gap-1">
      {[0, 1, 2].map((i) => (
        <i key={i} aria-hidden="true"
          className={`bi ${i < filled ? 'bi-star-fill tw-text-[#F59E0B]' : 'bi-star tw-text-[#CBD5E1]'} ${i === 1 ? 'tw-text-[17px] -tw-translate-y-0.5' : 'tw-text-[13px]'}`} />
      ))}
    </span>
  );
}

function ModuleNode({ module: mod, seqIndex, offsetPx, onSelectModule, registerCircleRef }) {
  const state = STATE_META[mod.state] ? mod.state : 'locked';
  const meta = STATE_META[state];
  const isLocked = state === 'locked';
  const isCurrent = state === 'current';
  const isCompleted = state === 'completed';

  const moduleNum = formatModuleCode(mod, seqIndex);
  const iconClass = isCompleted ? 'bi-check-lg'
    : isLocked ? 'bi-lock-fill'
      : MODULE_ICONS[Number(mod.number)] || 'bi-compass';
  const totalTopics = mod.totalTopics != null ? mod.totalTopics
    : Array.isArray(mod.topics) ? mod.topics.length : 0;
  const completedTopics = mod.completedTopics != null ? mod.completedTopics : 0;
  const xpReward = mod.xpReward != null ? mod.xpReward : 0;
  const lockedNote = mod.lockedRequirement || 'Complete the previous module to unlock';
  const reqId = `module-world-lock-${mod.id ?? seqIndex}`;

  const ariaParts = [
    `Module ${moduleNum}: ${mod.title}`, meta.label,
    `${completedTopics} of ${totalTopics} topics`, `${xpReward} XP`,
  ];
  if (mod.estimatedMinutes) ariaParts.push(`about ${mod.estimatedMinutes} minutes`);
  if (isLocked) ariaParts.push(lockedNote);

  const handleClick = (event) => {
    if (isLocked) { event.preventDefault(); return; }
    onSelectModule?.(mod);
  };

  return (
    <li className="tw-relative tw-z-10 tw-flex tw-justify-center tw-py-4">
      <div className="tw-flex tw-flex-col tw-items-center"
        style={offsetPx ? { transform: `translateX(${offsetPx}px)` } : undefined}>
        <button type="button" data-module-node="" data-state={state}
          data-current={isCurrent ? 'true' : undefined}
          aria-disabled={isLocked ? 'true' : undefined}
          aria-describedby={isLocked ? reqId : undefined}
          aria-label={ariaParts.join('. ')}
          onClick={handleClick}
          className={`tw-group tw-relative tw-flex tw-flex-col tw-items-center tw-text-center tw-w-[184px] tw-p-1 tw-rounded-2xl tw-bg-transparent tw-transition-transform tw-duration-150 focus-visible:tw-outline-none focus-visible:tw-ring-4 focus-visible:tw-ring-primary/30 ${
            isLocked ? 'tw-cursor-not-allowed' : 'tw-cursor-pointer hover:-tw-translate-y-0.5'
          }`}>
          {isCurrent && (
            <span className="tw-mb-2 tw-inline-flex tw-items-center tw-gap-1 tw-rounded-full tw-bg-primary tw-text-white tw-text-[11px] tw-font-bold tw-px-2.5 tw-py-0.5 tw-shadow-sm tw-whitespace-nowrap">
              <i className="bi bi-geo-alt-fill" aria-hidden="true" /> You are here
            </span>
          )}
          {isCompleted && (
            <span className="tw-mb-1.5">
              <StarsRow stars={mod.stars != null ? mod.stars : 3} />
            </span>
          )}
          <span ref={(el) => registerCircleRef(mod.id ?? seqIndex, el)}
            className="tw-relative tw-grid tw-place-items-center tw-w-[76px] tw-h-[76px] tw-shrink-0">
            {isCurrent && (
              <span aria-hidden="true"
                className="tw-absolute -tw-inset-2 tw-rounded-full tw-bg-primary/25 tw-ring-4 tw-ring-primary/30 tw-animate-pulse" />
            )}
            <span aria-hidden="true"
              className={`tw-relative tw-grid tw-place-items-center tw-w-[76px] tw-h-[76px] tw-rounded-full tw-border-[3px] tw-border-solid tw-text-[28px] tw-transition-transform tw-duration-150 ${meta.circle} ${meta.ring} ${
                isLocked ? '' : 'group-hover:tw-scale-105'
              }`}>
              <i className={`bi ${iconClass}`} />
            </span>
          </span>
          <span className="tw-mt-2.5 tw-px-2.5 tw-py-1.5 tw-rounded-xl tw-bg-white/95 tw-flex tw-flex-col tw-items-center tw-gap-1 tw-max-w-full">
            <span className="tw-text-[11px] tw-font-bold tw-uppercase tw-tracking-wider tw-text-[#64748B]">
              Module {moduleNum}
            </span>
            <span className={`tw-text-sm tw-font-semibold tw-leading-snug ${isLocked ? 'tw-text-[#64748B]' : 'tw-text-ink'}`}>
              {mod.title}
            </span>
            <span className={`tw-inline-flex tw-items-center tw-gap-1 tw-px-2 tw-py-0.5 tw-rounded-full tw-border tw-border-solid tw-text-[11px] tw-font-semibold ${meta.chip}`}>
              {meta.label}
            </span>
            {isCurrent && (
              <span className="tw-mt-0.5">
                <StarsRow stars={mod.stars} />
              </span>
            )}
            <span className="tw-text-[11px] tw-font-medium tw-text-[#64748B] tw-tabular-nums">
              {completedTopics}/{totalTopics} topics · {xpReward} XP
            </span>
            {isLocked && (
              <span id={reqId} className="tw-text-[11px] tw-leading-tight tw-text-[#94A3B8] tw-mt-0.5">
                {lockedNote}
              </span>
            )}
          </span>
        </button>
      </div>
    </li>
  );
}

export default function ModuleWorldMap({ phases = [], assignmentId, onSelectModule }) {
  const rootRef = useRef(null);
  const trackRef = useRef(null);
  const startRef = useRef(null);
  const finishRef = useRef(null);
  const circleRefs = useRef(new Map());

  const [trackSize, setTrackSize] = useState({ width: 0, height: 0 });
  const [paths, setPaths] = useState({ base: '', progress: '' });

  const { safePhases, orderedModules, currentId } = useMemo(() => {
    const list = (Array.isArray(phases) ? phases : []).filter(
      (phase) => phase && Array.isArray(phase.modules) && phase.modules.length > 0
    );
    const flat = list.flatMap((phase) => phase.modules);
    const currentMod = flat.find((mod) => mod.state === 'current');
    return {
      safePhases: list,
      orderedModules: flat,
      currentId: currentMod ? currentMod.id : undefined,
    };
  }, [phases]);

  const registerCircleRef = useCallback((key, el) => {
    if (el) circleRefs.current.set(key, el);
    else circleRefs.current.delete(key);
  }, []);

  // Scale horizontal S-curve with track width; collapse to vertical on mobile.
  useEffect(() => {
    const trackEl = trackRef.current;
    if (!trackEl) return undefined;
    const updateSize = () => {
      const rect = trackEl.getBoundingClientRect();
      setTrackSize((prev) => (
        Math.abs(prev.width - rect.width) > 2 || Math.abs(prev.height - rect.height) > 2
          ? { width: rect.width, height: rect.height }
          : prev
      ));
    };
    updateSize();
    if (typeof ResizeObserver === 'function') {
      const observer = new ResizeObserver(updateSize);
      observer.observe(trackEl);
      return () => observer.disconnect();
    }
    window.addEventListener('resize', updateSize);
    return () => window.removeEventListener('resize', updateSize);
  }, [orderedModules.length]);

  // Alternating offsets on every viewport (mobile included) so the
  // dashed path visibly winds in an S-curve through the node centers.
  const maxOffset = trackSize.width < 460
    ? Math.max(34, Math.min(62, (trackSize.width - 200) / 2))
    : Math.min(165, Math.max(70, (trackSize.width - 220) / 2));

  // Measure circle centers and build decorative dashed SVG path segments.
  useLayoutEffect(() => {
    let raf = 0;
    const measure = () => {
    const trackEl = trackRef.current;
    if (!trackEl || !orderedModules.length) {
      setPaths({ base: '', progress: '' });
      return;
    }
    const trackRect = trackEl.getBoundingClientRect();
    const centerOf = (el) => {
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: r.left - trackRect.left + r.width / 2, y: r.top - trackRect.top + r.height / 2 };
    };

    const startPt = centerOf(startRef.current);
    const finishPt = centerOf(finishRef.current);
    const modPts = orderedModules.map((mod, idx) => centerOf(circleRefs.current.get(mod.id ?? idx)));
    const base = buildCurvePath([startPt, ...modPts, finishPt].filter(Boolean));

    let lastReached = -1;
    let allCompleted = orderedModules.length > 0;
    orderedModules.forEach((mod, idx) => {
      if (mod.state === 'completed' || mod.state === 'current') lastReached = idx;
      if (mod.state !== 'completed') allCompleted = false;
    });

    const progress = allCompleted ? base
      : lastReached >= 0
        ? buildCurvePath([startPt, ...modPts.slice(0, lastReached + 1)].filter(Boolean))
        : '';
    setPaths((prev) => (prev.base === base && prev.progress === progress
      ? prev : { base, progress }));
    };
    raf = requestAnimationFrame(measure);
    return () => cancelAnimationFrame(raf);
  }, [orderedModules, trackSize.width, trackSize.height, maxOffset]);

  // Auto-scroll current node into view (respect reduced motion); focus if ?focus=current.
  useEffect(() => {
    const el = rootRef.current?.querySelector('[data-current="true"]');
    if (!el) return;
    const reduced = typeof window !== 'undefined'
      && typeof window.matchMedia === 'function'
      && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' });
    try {
      if (new URLSearchParams(window.location.search).get('focus') === 'current') {
        el.focus({ preventScroll: true });
      }
    } catch {
      // Ignore environments without a valid location search string.
    }
  }, [currentId]);

  // Visual order ascends bottom-up, so ArrowUp moves forward and ArrowDown back.
  const handleKeyDown = (event) => {
    if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return;
    const nodes = [...(rootRef.current?.querySelectorAll('[data-module-node]') || [])];
    const index = nodes.indexOf(document.activeElement);
    if (index < 0) return;
    event.preventDefault();
    const delta = event.key === 'ArrowUp' ? 1 : -1;
    nodes[Math.max(0, Math.min(nodes.length - 1, index + delta))]?.focus();
  };

  if (!orderedModules.length) {
    return (
      <GlassCard className="tw-bg-white">
        <EmptyState icon="bi-map" title="No modules available yet"
          message="Your course world map will appear here once modules are published." />
      </GlassCard>
    );
  }

  let runningIndex = 0;

  return (
    <div ref={rootRef} data-assignment-id={assignmentId || undefined} onKeyDown={handleKeyDown}
      role="region" aria-label="Course module world map, ordered bottom to top"
      className="tw-relative tw-bg-white tw-rounded-3xl tw-border tw-border-solid tw-border-outlineVariant tw-shadow-glass tw-px-4 tw-py-8 sm:tw-px-8 sm:tw-py-10 tw-overflow-x-clip">
      <div ref={trackRef} className="tw-relative tw-mx-auto tw-max-w-[760px]">
        <svg aria-hidden="true"
          width={trackSize.width || '100%'} height={trackSize.height || '100%'}
          viewBox={trackSize.width > 0 && trackSize.height > 0 ? `0 0 ${trackSize.width} ${trackSize.height}` : undefined}
          className="tw-pointer-events-none tw-absolute tw-inset-0 tw-z-0 tw-overflow-visible">
          {paths.base && (
            <path data-map-path="" d={paths.base} fill="none" stroke="#C7D2FE" strokeWidth="4"
              strokeDasharray="10 10" strokeLinecap="round" />
          )}
          {paths.progress && (
            <path d={paths.progress} fill="none" stroke="#16A34A" strokeWidth="4"
              strokeDasharray="10 10" strokeLinecap="round" />
          )}
        </svg>

        <div className="tw-relative tw-z-10 tw-flex tw-flex-col-reverse tw-gap-6">
          <div className="tw-flex tw-flex-col tw-items-center tw-gap-2 tw-pt-2" aria-label="Journey start">
            <span ref={startRef} aria-hidden="true"
              className="tw-grid tw-place-items-center tw-w-14 tw-h-14 tw-rounded-full tw-bg-success tw-text-white tw-text-xl tw-ring-4 tw-ring-[#DCFCE7] tw-shadow-sm">
              <i className="bi bi-flag-fill" />
            </span>
            <span className="tw-inline-flex tw-items-center tw-px-3 tw-py-0.5 tw-rounded-full tw-bg-[#F0FDF4] tw-border tw-border-solid tw-border-[#BBF7D0] tw-text-[#15803D] tw-text-[11px] tw-font-extrabold tw-uppercase tw-tracking-widest">
              Start
            </span>
          </div>

          {safePhases.map((phase, phaseIndex) => (
            <section key={phase.id ?? `phase-${phaseIndex + 1}`}
              aria-label={`Phase ${phaseIndex + 1}: ${phase.title}`}
              className="tw-flex tw-flex-col-reverse tw-gap-3">
              <div className="tw-relative tw-z-10 tw-flex tw-justify-center tw-my-2">
                <span className="tw-inline-flex tw-items-center tw-gap-2 tw-px-4 tw-py-1.5 tw-rounded-full tw-bg-[#EEF2FF] tw-border tw-border-solid tw-border-[#C7D2FE] tw-text-primary tw-text-[11px] tw-font-bold tw-uppercase tw-tracking-widest tw-shadow-sm">
                  <i className="bi bi-signpost-2-fill" aria-hidden="true" />
                  Phase {phaseIndex + 1} · {phase.title}
                </span>
              </div>
              <ol className="tw-flex tw-flex-col-reverse tw-gap-2">
                {phase.modules.map((mod) => {
                  const seqIndex = runningIndex;
                  runningIndex += 1;
                  const offsetPx = Math.round(OFFSET_PATTERN[seqIndex % OFFSET_PATTERN.length] * maxOffset);
                  return (
                    <ModuleNode key={mod.id ?? `module-${seqIndex + 1}`}
                      module={mod} seqIndex={seqIndex} offsetPx={offsetPx}
                      onSelectModule={onSelectModule} registerCircleRef={registerCircleRef} />
                  );
                })}
              </ol>
            </section>
          ))}

          <div className="tw-flex tw-flex-col-reverse tw-items-center tw-gap-2 tw-pb-2" aria-label="Journey finish">
            <span ref={finishRef} aria-hidden="true"
              className="tw-grid tw-place-items-center tw-w-16 tw-h-16 tw-rounded-full tw-bg-[#F59E0B] tw-text-white tw-text-2xl tw-ring-4 tw-ring-[#FEF3C7] tw-shadow-sm">
              <i className="bi bi-trophy-fill" />
            </span>
            <span className="tw-inline-flex tw-items-center tw-px-3 tw-py-0.5 tw-rounded-full tw-bg-[#FFFBEB] tw-border tw-border-solid tw-border-[#FDE68A] tw-text-[#B45309] tw-text-[11px] tw-font-extrabold tw-uppercase tw-tracking-widest">
              Finish
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
