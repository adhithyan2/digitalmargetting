import React, { useEffect, useMemo, useRef, useState } from 'react';
import { EmptyState, GlassCard } from './primitives';
import StudentAvatar from './StudentAvatar';

// Exact-match module world map (owner reference video): full-width white,
// huge vertical spacing, 72px white circles with thin outline, 3 small
// amber stars + title below, SOLID light-grey wide S-curve through node
// centers (x pattern 32% -> 55% -> 75% -> 55% repeating, bottom-up),
// small monospace phase label at far left, minimal START/FINISH dots.
// DOM order stays module 1 -> 18 for screen readers/keyboard.
const MODULE_ICONS = {
  1: 'bi-compass', 2: 'bi-window-stack', 3: 'bi-search',
  4: 'bi-pencil-square', 5: 'bi-share', 6: 'bi-google',
  7: 'bi-meta', 8: 'bi-envelope-heart', 9: 'bi-graph-up-arrow',
  10: 'bi-stars', 11: 'bi-chat-square-text', 12: 'bi-robot',
  13: 'bi-diagram-3', 14: 'bi-diagram-2', 15: 'bi-file-earmark-bar-graph',
  16: 'bi-people', 17: 'bi-shield-lock', 18: 'bi-trophy',
};
const X_PATTERN = [32, 55, 75, 55];
const X_PATTERN_MOBILE = [30, 50, 70, 50];
const SPACING = 185;
const TOP_PAD = 110;
const BOTTOM_PAD = 150;

const STATE_META = {
  completed: { label: 'Completed', border: '#22C55E', color: '#22C55E', title: '#334155' },
  current: { label: 'In progress', border: '#4F46E5', color: '#4F46E5', title: '#0F172A' },
  available: { label: 'Available', border: '#A5B4FC', color: '#4F46E5', title: '#334155' },
  locked: { label: 'Locked', border: '#CBD5E1', color: '#94A3B8', title: '#94A3B8' },
};

function buildCurvePath(points) {
  if (points.length < 2) return '';
  const parts = [`M ${points[0].x.toFixed(1)} ${points[0].y.toFixed(1)}`];
  for (let i = 1; i < points.length; i += 1) {
    const prev = points[i - 1];
    const curr = points[i];
    const dy = (curr.y - prev.y) * 0.55;
    parts.push(
      `C ${prev.x.toFixed(1)} ${(prev.y + dy).toFixed(1)}, `
      + `${curr.x.toFixed(1)} ${(curr.y - dy).toFixed(1)}, `
      + `${curr.x.toFixed(1)} ${curr.y.toFixed(1)}`,
    );
  }
  return parts.join(' ');
}

function StarsRow({ stars, locked }) {
  const filled = Math.max(0, Math.min(3, Number(stars) || 0));
  return (
    <span aria-label={`${filled} of 3 stars`}
      className="tw-inline-flex tw-items-center tw-justify-center tw-gap-[2px] tw-leading-none">
      {[0, 1, 2].map((i) => (
        <i key={i} aria-hidden="true"
          className={`bi ${i < filled && !locked ? 'bi-star-fill' : 'bi-star'} tw-text-[11px]`}
          style={{ color: i < filled && !locked ? '#F59E0B' : '#CBD5E1' }} />
      ))}
    </span>
  );
}

export default function ModuleWorldMap({
  phases = [], assignmentId, onSelectModule,
  auto = false, onAutoArrive, onStopAuto,
}) {
  const rootRef = useRef(null);
  const pathRef = useRef(null);
  const arrivedRef = useRef(false);
  const [width, setWidth] = useState(0);
  const [marker, setMarker] = useState(null);

  const { orderedModules, phaseStarts, currentId } = useMemo(() => {
    const list = (Array.isArray(phases) ? phases : []).filter(
      (p) => p && Array.isArray(p.modules) && p.modules.length > 0,
    );
    const flat = [];
    const starts = [];
    list.forEach((phase, phaseIndex) => {
      starts.push({ phase, phaseIndex, seqIndex: flat.length });
      phase.modules.forEach((mod) => flat.push(mod));
    });
    const current = flat.find((m) => m.state === 'current');
    return { orderedModules: flat, phaseStarts: starts, currentId: current?.id };
  }, [phases]);

  useEffect(() => {
    const el = rootRef.current;
    if (!el) return undefined;
    const update = () => setWidth(el.getBoundingClientRect().width);
    update();
    if (typeof ResizeObserver === 'function') {
      const ro = new ResizeObserver(update);
      ro.observe(el);
      return () => ro.disconnect();
    }
    window.addEventListener('resize', update);
    return () => window.removeEventListener('resize', update);
  }, [orderedModules.length]);

  // Auto-scroll current node into view; focus if ?focus=current.
  useEffect(() => {
    const el = rootRef.current?.querySelector('[data-current="true"]');
    if (!el) return;
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' });
    try {
      if (new URLSearchParams(window.location.search).get('focus') === 'current') {
        el.focus({ preventScroll: true });
      }
    } catch { /* ignore */ }
  }, [currentId, width > 0]);

  // Automated journey (owner): marker travels the S-curve from the
  // previous node (or START) to the current level over ~2s, camera
  // follows, then practice opens automatically. Reduced motion skips
  // the travel but still auto-opens. Stop auto cancels.
  useEffect(() => {
    if (!auto || !width || !orderedModules.length || arrivedRef.current) {
      return undefined;
    }
    const seq = orderedModules.findIndex((m) => m.state === 'current');
    if (seq < 0) return undefined;
    const current = orderedModules[seq];
    const arrive = () => {
      if (arrivedRef.current) return;
      arrivedRef.current = true;
      onAutoArrive?.(current);
    };
    const reduced = window.matchMedia?.(
      '(prefers-reduced-motion: reduce)').matches;
    if (reduced) {
      const timer = setTimeout(arrive, 300);
      return () => clearTimeout(timer);
    }
    const mobileNow = width < 640;
    const pattern = mobileNow ? X_PATTERN_MOBILE : X_PATTERN;
    const spacing = mobileNow ? 175 : SPACING;
    const heightNow = TOP_PAD
      + (orderedModules.length - 1) * spacing + BOTTOM_PAD;
    const pt = (i) => ({
      x: (pattern[i % pattern.length] / 100) * width,
      y: TOP_PAD + (orderedModules.length - 1 - i) * spacing,
    });
    const fromPt = seq > 0 ? pt(seq - 1)
      : { x: 0.55 * width, y: heightNow - 42 };
    const toPt = pt(seq);
    let raf = 0;
    let startTs = null;
    const DURATION = 2000;
    // Hard fallback: even if rAF/path measurement lags or fails,
    // auto-entry happens at ~2.6s. Never block on animation.
    const fallback = setTimeout(arrive, 2600);
    // Precompute path lengths ONCE (sampling per frame caused the
    // stuck/janky travel). Per frame: one getPointAtLength only.
    let fromLen = null; let toLen = null;
    const path = pathRef.current;
    if (path?.getTotalLength) {
      try {
        const total = path.getTotalLength();
        const nearest = (target) => {
          let best = 0; let bestDist = Infinity;
          for (let s = 0; s <= 200; s += 1) {
            const len = (s / 200) * total;
            const q = path.getPointAtLength(len);
            const d = (q.x - target.x) ** 2 + (q.y - target.y) ** 2;
            if (d < bestDist) { bestDist = d; best = len; }
          }
          return best;
        };
        fromLen = nearest(fromPt);
        toLen = nearest(toPt);
      } catch { fromLen = null; toLen = null; }
    }
    const tick = (ts) => {
      if (startTs === null) startTs = ts;
      const raw = Math.min(1, (ts - startTs) / DURATION);
      const eased = raw < 0.5 ? 2 * raw * raw
        : 1 - ((-2 * raw + 2) ** 2) / 2;
      let pos = {
        x: fromPt.x + (toPt.x - fromPt.x) * eased,
        y: fromPt.y + (toPt.y - fromPt.y) * eased,
      };
      if (fromLen !== null && path?.getPointAtLength) {
        try {
          pos = path.getPointAtLength(
            fromLen + (toLen - fromLen) * eased);
        } catch { /* linear fallback above */ }
      }
      setMarker(pos);
      const root = rootRef.current;
      if (root) {
        const pageY = root.getBoundingClientRect().top
          + window.scrollY + pos.y;
        window.scrollTo({ top: pageY - window.innerHeight / 2,
          behavior: 'auto' });
      }
      if (raw < 1) { raf = requestAnimationFrame(tick); }
      else { clearTimeout(fallback); setTimeout(arrive, 200); }
    };
    setMarker(fromPt);
    const root0 = rootRef.current;
    if (root0) {
      window.scrollTo({
        top: root0.getBoundingClientRect().top + window.scrollY
          + fromPt.y - window.innerHeight / 2, behavior: 'auto',
      });
    }
    raf = requestAnimationFrame(tick);
    return () => { cancelAnimationFrame(raf); clearTimeout(fallback); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [auto, width, orderedModules.length]);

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

  const mobile = width > 0 && width < 640;
  const pattern = mobile ? X_PATTERN_MOBILE : X_PATTERN;
  const spacing = mobile ? 175 : SPACING;
  const height = TOP_PAD + (orderedModules.length - 1) * spacing + BOTTOM_PAD;
  const yFor = (seqIndex) => TOP_PAD + (orderedModules.length - 1 - seqIndex) * spacing;
  const xFor = (seqIndex) => (pattern[seqIndex % pattern.length] / 100) * (width || 1000);

  const startPt = { x: 0.55 * (width || 1000), y: height - 42 };
  const finishPt = { x: 0.55 * (width || 1000), y: 42 };
  const points = [
    startPt,
    ...orderedModules.map((_, i) => ({ x: xFor(i), y: yFor(i) })),
    finishPt,
  ];
  const pathD = width > 0 ? buildCurvePath(points) : '';

  return (
    <div ref={rootRef} data-assignment-id={assignmentId || undefined}
      onKeyDown={handleKeyDown} role="region"
      aria-label="Course module world map, ordered bottom to top"
      className="tw-relative tw-overflow-x-clip"
      style={{
        background: 'var(--surface, #FFFFFF)',
        width: '100vw',
        marginLeft: 'calc(50% - 50vw)', marginTop: '-1.5rem', marginBottom: '-1.5rem',
        height: `${height}px`,
      }}>
      {width > 0 && (
        <svg aria-hidden="true" width={width} height={height}
          viewBox={`0 0 ${width} ${height}`}
          className="tw-pointer-events-none tw-absolute tw-inset-0">
          <path ref={pathRef} data-map-path="" d={pathD} fill="none" stroke="#E2E8F0"
            strokeWidth="4" strokeLinecap="round" />
        </svg>
      )}

      {/* Phase labels: small monospace, far left, no band/pill. */}
      {phaseStarts.map(({ phase, phaseIndex, seqIndex }) => (
        <span key={phase.id ?? phaseIndex}
          className="tw-absolute tw-z-10 tw-uppercase"
          style={{
            left: mobile ? '14px' : '40px',
            top: `${yFor(seqIndex) + (mobile ? 118 : 78)}px`,
            fontFamily: 'ui-monospace, SFMono-Regular, Menlo, monospace',
            fontSize: '11px',
            letterSpacing: '0.14em',
            color: '#64748B',
            maxWidth: mobile ? '38vw' : 'none',
          }}>
          Phase {phaseIndex + 1} · {phase.title}
        </span>
      ))}

      {/* START / FINISH minimal dots */}
      <span className="tw-absolute tw-z-10 tw-inline-flex tw-items-center tw-gap-1.5"
        style={{ left: '55%', top: `${height - 50}px`, transform: 'translateX(-6px)' }}
        aria-label="Journey start">
        <span aria-hidden="true" className="tw-block tw-w-3 tw-h-3 tw-rounded-full"
          style={{ background: '#4F46E5' }} />
        <span className="tw-text-[11px] tw-font-semibold tw-uppercase tw-tracking-widest"
          style={{ color: '#334155' }}>Start</span>
      </span>
      <span className="tw-absolute tw-z-10 tw-inline-flex tw-items-center tw-gap-1.5"
        style={{ left: '55%', top: '34px', transform: 'translateX(-6px)' }}
        aria-label="Journey finish">
        <span aria-hidden="true" className="tw-block tw-w-3 tw-h-3 tw-rounded-full"
          style={{ background: '#F59E0B' }} />
        <span className="tw-text-[11px] tw-font-semibold tw-uppercase tw-tracking-widest"
          style={{ color: '#334155' }}>Finish</span>
      </span>

      <ol>
        {orderedModules.map((mod, seqIndex) => {
          const state = STATE_META[mod.state] ? mod.state : 'locked';
          const meta = STATE_META[state];
          const isLocked = state === 'locked';
          const isCurrent = state === 'current';
          const isCompleted = state === 'completed';
          const icon = isCompleted ? 'bi-check-lg'
            : isLocked ? 'bi-lock'
              : MODULE_ICONS[Number(mod.number)] || 'bi-compass';
          const aria = [
            `Module ${mod.number ?? seqIndex + 1}: ${mod.title}`, meta.label,
            mod.totalTopics != null
              ? `${mod.completedTopics ?? 0} of ${mod.totalTopics} topics` : null,
            isLocked ? (mod.lockedRequirement || 'Complete the previous module to unlock') : null,
          ].filter(Boolean).join('. ');
          return (
            <li key={mod.id ?? seqIndex} className="tw-absolute tw-z-10"
              style={{
                left: `${pattern[seqIndex % pattern.length]}%`,
                top: `${yFor(seqIndex)}px`,
                transform: 'translate(-50%, -50%)',
              }}>
              <button type="button" data-module-node="" data-state={state}
                data-current={isCurrent ? 'true' : undefined}
                aria-disabled={isLocked ? 'true' : undefined}
                aria-label={aria}
                onClick={(e) => { if (isLocked) { e.preventDefault(); return; } onSelectModule?.(mod); }}
                className={`tw-group tw-flex tw-flex-col tw-items-center tw-text-center tw-w-[180px] tw-bg-transparent focus-visible:tw-outline-none focus-visible:tw-ring-4 focus-visible:tw-ring-primary/30 tw-rounded-2xl ${isLocked ? 'tw-cursor-not-allowed' : 'tw-cursor-pointer'}`}>
                {isCurrent && (
                  <span className="tw-mb-1.5 tw-text-[11px] tw-font-bold tw-whitespace-nowrap"
                    style={{ color: '#4F46E5' }}>You are here</span>
                )}
                <span aria-hidden="true"
                  className={`tw-grid tw-place-items-center tw-w-[72px] tw-h-[72px] tw-rounded-full tw-shrink-0 ${isLocked ? '' : 'group-hover:tw-scale-105'} tw-transition-transform tw-duration-150`}
                  style={{
                    background: 'var(--surface, #FFFFFF)',
                    border: `2px solid ${meta.border}`,
                    color: meta.color,
                    fontSize: isCompleted ? '26px' : '24px',
                    boxShadow: isCurrent ? '0 0 0 6px rgba(79,70,229,0.12)' : 'none',
                  }}>
                  <i className={`bi ${icon}`} />
                </span>
                <span className="tw-mt-1.5"><StarsRow stars={mod.stars} locked={isLocked} /></span>
                <span className="tw-mt-1 tw-text-[14px] tw-leading-snug tw-max-w-[170px]"
                  style={{ color: meta.title, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                  {mod.title}
                </span>
              </button>
            </li>
          );
        })}
      </ol>

      {auto && marker && (
        <span data-auto-marker="" aria-hidden="true"
          className="tw-absolute tw-z-20 tw-pointer-events-none"
          style={{
            left: `${marker.x}px`, top: `${marker.y}px`,
            transform: 'translate(-50%, -96%)',
            willChange: 'left, top',
          }}>
          <span className="auto-avatar-bob tw-block">
            <StudentAvatar size={76} />
          </span>
        </span>
      )}
      {auto && (
        <div className="tw-fixed tw-bottom-24 tw-right-4 tw-z-50 lg:tw-bottom-6"
          role="status" aria-live="polite">
          <span className="tw-sr-only">
            Travelling to your current level, practice opens automatically.
          </span>
          <button type="button" data-stop-auto=""
            onClick={() => { arrivedRef.current = true; onStopAuto?.(); }}
            className="tw-rounded-full tw-bg-[#0F172A] tw-text-white tw-font-semibold tw-px-4 tw-py-2.5 tw-shadow-lg">
            <i className="bi bi-stop-circle tw-mr-1" aria-hidden="true" />
            Stop auto
          </button>
        </div>
      )}
    </div>
  );
}
