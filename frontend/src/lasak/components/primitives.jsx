import React from 'react';
import { Link } from 'react-router-dom';

export function GlassCard({ children, className = '', as: Tag = 'section', ...rest }) {
  return <Tag className={`lasak-glass tw-rounded-2xl tw-shadow-glass tw-p-5 sm:tw-p-6 tw-min-w-0 ${className}`} {...rest}>{children}</Tag>;
}

export function Button({ children, to, variant = 'primary', className = '', ...rest }) {
  const styles = {
    primary: 'tw-bg-primary tw-text-white tw-shadow-glass hover:tw-bg-[#1D4ED8]',
    ghost: 'tw-bg-surface tw-border tw-border-solid tw-border-outlineVariant tw-text-ink hover:tw-border-[#BFDBFE] hover:tw-bg-[#EEF2FF] hover:tw-text-primary',
    gold: 'tw-bg-gold tw-text-white hover:tw-bg-[#B45309]',
  }[variant];
  const cls = `tw-inline-flex tw-items-center tw-justify-center tw-gap-2 tw-min-h-[44px] tw-px-5 tw-py-2 tw-rounded-xl tw-font-semibold tw-text-sm tw-transition-colors tw-duration-state disabled:tw-opacity-50 ${styles} ${className}`;
  return to ? <Link to={to} className={cls} {...rest}>{children}</Link> : <button type="button" className={cls} {...rest}>{children}</button>;
}

export function Chip({ icon, children, tone = 'tw-text-primary tw-border-[#BFDBFE] tw-bg-[#EEF2FF]' }) {
  return (
    <span className={`tw-inline-flex tw-items-center tw-gap-1.5 tw-px-3 tw-py-1 tw-rounded-full tw-border tw-border-solid tw-text-xs tw-font-semibold ${tone}`}>
      {icon && <i className={`bi ${icon}`} aria-hidden="true" />}{children}
    </span>
  );
}

export function SimulatedDataBadge({ fallbackReason } = {}) {
  return (
    <span title={fallbackReason ? `Live data unavailable (${fallbackReason}); showing demo data.` : undefined}>
      <Chip icon="bi-flask" tone="tw-text-tertiary tw-border-tertiaryContainer tw-bg-[#F0FDF9]">Simulated demo data</Chip>
    </span>
  );
}

export function LiveProgressChip() {
  return <Chip icon="bi-broadcast" tone="tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#F0FDF4]">Live progress</Chip>;
}

// Shows the simulated badge only for demo data; real API data gets a subtle
// "Live progress" chip instead.
export function DataSourceBadge({ simulated, fallbackReason }) {
  return simulated
    ? <SimulatedDataBadge fallbackReason={fallbackReason} />
    : <LiveProgressChip />;
}

export function StatCard({ icon, label, value, hint }) {
  return (
    <GlassCard className="tw-flex tw-items-center tw-gap-4">
      <span className="tw-flex tw-shrink-0 tw-items-center tw-justify-center tw-w-11 tw-h-11 tw-rounded-xl tw-bg-[#EEF2FF] tw-text-primary tw-text-xl" aria-hidden="true"><i className={`bi ${icon}`} /></span>
      <span className="tw-min-w-0">
        <span className="tw-block tw-text-xs tw-font-semibold tw-text-muted">{label}</span>
        <span className="tw-block tw-font-display tw-text-2xl tw-font-bold tw-text-ink tw-tabular-nums tw-leading-tight">{value}</span>
        {hint && <span className="tw-block tw-text-xs tw-text-muted">{hint}</span>}
      </span>
    </GlassCard>
  );
}

export function ProgressBar({ percent, label, ariaLabel, tone = 'tw-bg-primary' }) {
  const clamped = Math.max(0, Math.min(100, percent));
  return (
    <div>
      {label && <div className="tw-flex tw-justify-between tw-gap-2 tw-text-xs tw-text-muted tw-mb-1.5"><span>{label}</span><span className="tw-font-semibold tw-text-ink tw-tabular-nums">{clamped}%</span></div>}
      <div className="tw-h-2 tw-rounded-full tw-bg-containerHigh tw-overflow-hidden" role="progressbar" aria-valuenow={clamped} aria-valuemin={0} aria-valuemax={100} aria-label={ariaLabel || label || 'Progress'}>
        <div className={`lasak-bar tw-h-full tw-rounded-full ${tone}`} style={{ width: `${clamped}%` }} />
      </div>
    </div>
  );
}

export function SkillScore({ skill }) {
  const tone = skill.score >= 65 ? 'tw-bg-success' : skill.score >= 40 ? 'tw-bg-primary' : 'tw-bg-gold';
  const components = Array.isArray(skill.components) ? skill.components : [];
  const hasEvidence = skill.evidenceCount != null;
  return (
    <div>
      <ProgressBar percent={skill.score} label={skill.label} tone={tone} />
      {(skill.weak || hasEvidence) && (
        <p className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mt-1.5">
          {skill.weak && <Chip icon="bi-exclamation-circle" tone="tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FFFBEB]">Weak — focus here</Chip>}
          {hasEvidence && (
            <Chip icon="bi-clipboard-data">
              {skill.evidenceCount} evidence item{skill.evidenceCount === 1 ? '' : 's'}
            </Chip>
          )}
        </p>
      )}
      {components.length > 0 && (
        <ul className="tw-grid tw-gap-1 tw-mt-2" aria-label={`${skill.label} score components`}>
          {components.map((c) => (
            <li key={c.key} className="tw-flex tw-flex-wrap tw-gap-x-2 tw-text-xs tw-text-muted">
              <span className="tw-font-semibold tw-text-ink">{c.label}</span>
              {c.score != null && <span className="tw-font-mono tw-tabular-nums">{c.score}%</span>}
              {c.weight != null && <span>weight {c.weight}</span>}
              {c.evidenceCount != null && <span>{c.evidenceCount} evidence</span>}
            </li>
          ))}
        </ul>
      )}
      {skill.formula && <p className="tw-text-xs tw-text-muted tw-mt-1.5">How this score is calculated: {skill.formula}</p>}
    </div>
  );
}

export function SkillFormulaNote({ formula }) {
  if (!formula) return null;
  return (
    <p className="tw-text-xs tw-text-muted tw-mt-3">
      <i className="bi bi-info-circle tw-mr-1.5" aria-hidden="true" />
      How skill scores are calculated: {formula}
    </p>
  );
}

export function BadgeChip({ badge }) {
  return (
    <span className={`tw-inline-flex tw-items-center tw-gap-2 tw-px-3 tw-py-2 tw-rounded-xl tw-border tw-border-solid tw-text-sm tw-font-semibold ${badge.earned ? 'tw-border-[#FDE68A] tw-text-[#B45309] tw-bg-[#FFFBEB]' : 'tw-border-outlineVariant tw-text-muted tw-bg-containerLow'}`} aria-label={`${badge.label}${badge.earned ? ', earned' : ', not earned yet'}`}>
      <i className={`bi ${badge.earned ? badge.icon : 'bi-lock'}`} aria-hidden="true" />{badge.label}
    </span>
  );
}

export function LoadingSkeleton({ rows = 3, label = 'Loading' }) {
  return (
    <div role="status" aria-label={label} className="tw-grid tw-gap-4">
      {Array.from({ length: rows }).map((_, i) => <div key={i} className="lasak-skeleton tw-h-28" aria-hidden="true" />)}
      <span className="tw-sr-only">{label}…</span>
    </div>
  );
}

export function EmptyState({ icon = 'bi-inbox', title, message, action }) {
  return (
    <div className="tw-text-center tw-py-8 tw-px-4">
      <i className={`bi ${icon} tw-text-3xl tw-text-muted`} aria-hidden="true" />
      <p className="tw-font-display tw-font-semibold tw-mt-2">{title}</p>
      {message && <p className="tw-text-sm tw-text-muted tw-mt-1">{message}</p>}
      {action && <div className="tw-mt-4">{action}</div>}
    </div>
  );
}

export function ErrorState({ title = 'Could not load', message = 'Something went wrong loading this page.', onRetry }) {
  return (
    <GlassCard className="tw-text-center tw-py-10" role="alert">
      <i className="bi bi-exclamation-triangle tw-text-3xl tw-text-error" aria-hidden="true" />
      <p className="tw-font-display tw-font-semibold tw-text-lg tw-mt-2">{title}</p>
      <p className="tw-text-sm tw-text-muted tw-mt-1 tw-mb-4">{message}</p>
      {onRetry && <Button onClick={onRetry}><i className="bi bi-arrow-clockwise" aria-hidden="true" /> Try again</Button>}
    </GlassCard>
  );
}

// --- Increment 3 form / status primitives -----------------------------------
const inputCls = 'tw-w-full tw-min-h-[44px] tw-px-3 tw-py-2 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-text-ink tw-text-sm focus:tw-border-primary';

export function Field({ label, htmlFor, hint, children }) {
  return (
    <div className="tw-grid tw-gap-1.5">
      <label htmlFor={htmlFor} className="tw-text-sm tw-font-semibold">{label}</label>
      {children}
      {hint && <p className="tw-text-xs tw-text-muted">{hint}</p>}
    </div>
  );
}

export function TextInput({ className = '', ...rest }) {
  return <input className={`${inputCls} ${className}`} {...rest} />;
}

export function TextArea({ className = '', rows = 5, ...rest }) {
  return <textarea rows={rows} className={`${inputCls} ${className}`} {...rest} />;
}

export function Select({ className = '', children, ...rest }) {
  return <select className={`${inputCls} ${className}`} {...rest}>{children}</select>;
}

export function Notice({ tone = 'error', children }) {
  const styles = tone === 'success'
    ? 'tw-border-[#BBF7D0] tw-text-[#15803D] tw-bg-[#F0FDF4]'
    : tone === 'info'
      ? 'tw-border-[#BFDBFE] tw-text-primary tw-bg-[#EEF2FF]'
      : 'tw-border-[#FECACA] tw-text-[#B91C1C] tw-bg-[#FEF2F2]';
  return (
    <div role={tone === 'error' ? 'alert' : 'status'}
      className={`tw-rounded-xl tw-border tw-border-solid tw-px-4 tw-py-3 tw-text-sm tw-font-semibold ${styles}`}>
      <i className={`bi ${tone === 'error' ? 'bi-exclamation-triangle' : tone === 'success' ? 'bi-check-circle' : 'bi-info-circle'} tw-mr-2`} aria-hidden="true" />
      {children}
    </div>
  );
}

export function Stars({ count = 0, max = 3, label }) {
  const filled = Math.max(0, Math.min(max, Math.round(count)));
  return (
    <span role="img" aria-label={label || `${filled} of ${max} stars`} className="tw-inline-flex tw-gap-0.5 tw-text-gold">
      {Array.from({ length: max }).map((_, i) => (
        <i key={i} className={`bi ${i < filled ? 'bi-star-fill' : 'bi-star'}`} aria-hidden="true" />
      ))}
    </span>
  );
}

// Status pills (Increment 12 reference style): light tinted background,
// darker same-hue text, soft border — green completed, amber in progress /
// revision, gray locked/draft, blue submitted/current, red rejected.
const PILL = {
  green: 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]',
  amber: 'tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FEF3C7]',
  gray: 'tw-text-muted tw-border-outlineVariant tw-bg-container',
  blue: 'tw-text-primary tw-border-[#BFDBFE] tw-bg-[#DBEAFE]',
  red: 'tw-text-[#B91C1C] tw-border-[#FECACA] tw-bg-[#FEE2E2]',
};
const STATUS_LABELS = {
  not_submitted: ['Not submitted', PILL.gray, 'bi-pencil'],
  draft: ['Draft', PILL.gray, 'bi-pencil'],
  submitted: ['Submitted', PILL.blue, 'bi-send-check'],
  under_review: ['Under review', PILL.blue, 'bi-eye'],
  approved: ['Approved', PILL.green, 'bi-check-circle-fill'],
  passed: ['Passed', PILL.green, 'bi-check-circle-fill'],
  revision_required: ['Revision required', PILL.amber, 'bi-arrow-repeat'],
  revision: ['Revision required', PILL.amber, 'bi-arrow-repeat'],
  rejected: ['Rejected', PILL.red, 'bi-x-circle'],
  failed: ['Not passed yet', PILL.red, 'bi-x-circle'],
  locked: ['Locked', PILL.gray, 'bi-lock-fill'],
  available: ['Available', PILL.green, 'bi-play-fill'],
  completed: ['Completed', PILL.green, 'bi-check-circle-fill'],
  current: ['Current', PILL.amber, 'bi-play-fill'],
  in_progress: ['In progress', PILL.amber, 'bi-play-fill'],
  verified: ['Verified', PILL.green, 'bi-patch-check-fill'],
  published: ['Published', PILL.green, 'bi-globe'],
  in_review: ['In review', PILL.blue, 'bi-eye'],
  archived: ['Archived', PILL.gray, 'bi-archive'],
  active: ['Active', PILL.green, 'bi-check-circle'],
  inactive: ['Inactive', PILL.gray, 'bi-pause-circle'],
};

export function StatusChip({ status }) {
  const key = String(status || '').toLowerCase();
  const [label, tone, icon] = STATUS_LABELS[key]
    || [key ? key.replace(/_/g, ' ') : 'Unknown', PILL.gray, 'bi-info-circle'];
  return <Chip icon={icon} tone={tone}>{label}</Chip>;
}

// Horizontally scrollable region for wide tables/canvas on small screens:
// keyboard-focusable, labelled, and contained so the page itself never
// scrolls sideways at 390px.
export function ScrollRegion({ label, className = '', children }) {
  return (
    <div className={`lasak-scroll-x tw-max-w-full ${className}`}
      role="region" aria-label={label} tabIndex={0}>
      {children}
    </div>
  );
}

// Client-side pagination controls (Increment 7 admin lists). Renders nothing
// for a single page; announces the visible range.
export function Pagination({ page, pageCount, total, pageSize, onPage, label = 'List pages' }) {
  if (!total) return null;
  const from = (page - 1) * pageSize + 1;
  const to = Math.min(total, page * pageSize);
  return (
    <nav aria-label={label} className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-mt-3">
      <span className="tw-text-sm tw-text-muted tw-flex-1" role="status">
        Showing <span className="tw-font-mono tw-tabular-nums">{from}–{to}</span> of{' '}
        <span className="tw-font-mono tw-tabular-nums">{total}</span>
      </span>
      {pageCount > 1 && (
        <>
          <Button variant="ghost" disabled={page <= 1} onClick={() => onPage(page - 1)}
            aria-label={`Previous page of ${label.toLowerCase()}`}>
            <i className="bi bi-chevron-left" aria-hidden="true" /> Previous
          </Button>
          <span className="tw-text-sm tw-text-muted" aria-label={`Page ${page} of ${pageCount}`}>
            Page <span className="tw-font-mono tw-tabular-nums">{page}</span> /{' '}
            <span className="tw-font-mono tw-tabular-nums">{pageCount}</span>
          </span>
          <Button variant="ghost" disabled={page >= pageCount} onClick={() => onPage(page + 1)}
            aria-label={`Next page of ${label.toLowerCase()}`}>
            Next <i className="bi bi-chevron-right" aria-hidden="true" />
          </Button>
        </>
      )}
    </nav>
  );
}

export function paginate(items, page, pageSize) {
  const pageCount = Math.max(1, Math.ceil(items.length / pageSize));
  const safePage = Math.min(Math.max(1, page), pageCount);
  return {
    page: safePage,
    pageCount,
    pageItems: items.slice((safePage - 1) * pageSize, safePage * pageSize),
  };
}

// Arrow-key navigation for role=tablist containers (roving focus; selection
// follows focus for these simple tab sets).
export function handleTabListKeyDown(event) {
  if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(event.key)) return;
  const tabs = [...event.currentTarget.querySelectorAll('[role="tab"]:not([disabled])')];
  const index = tabs.indexOf(document.activeElement);
  if (index < 0 || tabs.length === 0) return;
  event.preventDefault();
  const next = event.key === 'Home' ? 0
    : event.key === 'End' ? tabs.length - 1
      : (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
  tabs[next].focus();
  tabs[next].click();
}
