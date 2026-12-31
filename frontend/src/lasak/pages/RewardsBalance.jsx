import React from 'react';
import AppShell from '../components/AppShell';
import {
  Chip, EmptyState, ErrorState, GlassCard, LoadingSkeleton, StatCard,
} from '../components/primitives';
import { useLasakData } from '../hooks/useLasakData';
import { getRewardsBalance } from '../services/lasakApi';

// Rewards Balance (v3 Phase 3): points earned + history from
// GET /api/lasak/rewards/balance. XP is a separate figure, shown read-only.
// There are no payments and nothing to spend points on — earn-only display.
function formatDate(value) {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  return date.toLocaleDateString(undefined, {
    day: 'numeric', month: 'short', year: 'numeric',
  });
}

function humanizeReason(reasonCode) {
  if (!reasonCode) return 'Reward earned';
  const text = String(reasonCode).replace(/[_-]+/g, ' ').trim();
  return text.charAt(0).toUpperCase() + text.slice(1);
}

export default function RewardsBalance() {
  const { status, data, error, retry } = useLasakData(getRewardsBalance);
  if (status === 'loading') {
    return (
      <AppShell>
        <LoadingSkeleton rows={3} label="Loading rewards balance" />
      </AppShell>
    );
  }
  if (status === 'error') {
    return (
      <AppShell>
        <ErrorState title="Could not load your rewards balance"
          message={error?.message} onRetry={retry} />
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="tw-mb-6">
        <h1 className="tw-font-display tw-text-3xl sm:tw-text-4xl tw-font-bold">Rewards Balance</h1>
        <p className="tw-text-muted tw-mt-1">
          Points you have earned for your learning. Points are a record of
          achievement — there is nothing to buy and no payment involved.
        </p>
      </div>

      <div className="tw-grid tw-gap-4 sm:tw-grid-cols-2 tw-mb-4">
        <StatCard icon="bi-coin" label="Rewards balance"
          value={`${data.balance.toLocaleString()} ${data.unit}`}
          hint="Earned points, kept separate from XP" />
        <StatCard icon="bi-stars" label="XP (separate)"
          value={`${data.xp.toLocaleString()} XP`}
          hint="XP tracks learning progress and levels — it is not points" />
      </div>

      <GlassCard aria-label="Rewards history">
        <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-3">History</h2>
        {data.history.length === 0 ? (
          <EmptyState icon="bi-coin" title="No rewards yet"
            message="When staff award you reward points, each award will be listed here with its reason." />
        ) : (
          <ul className="tw-grid tw-gap-1">
            {data.history.map((entry) => (
              <li key={entry.id}
                className="tw-flex tw-flex-wrap tw-items-center tw-gap-x-3 tw-gap-y-1 tw-py-3 tw-border-b tw-border-solid tw-border-outlineVariant last:tw-border-b-0">
                <span className="tw-flex tw-shrink-0 tw-items-center tw-justify-center tw-w-10 tw-h-10 tw-rounded-xl tw-bg-[#FFFBEB] tw-text-[#B45309]" aria-hidden="true">
                  <i className="bi bi-coin" />
                </span>
                <span className="tw-flex-1 tw-min-w-[180px]">
                  <span className="tw-block tw-font-semibold tw-text-sm tw-text-ink">
                    {humanizeReason(entry.reasonCode)}
                  </span>
                  {entry.note && (
                    <span className="tw-block tw-text-sm tw-text-muted">{entry.note}</span>
                  )}
                  {formatDate(entry.createdAt) && (
                    <span className="tw-block tw-text-xs tw-text-muted">{formatDate(entry.createdAt)}</span>
                  )}
                </span>
                <Chip icon="bi-plus-circle"
                  tone="tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]">
                  <span className="tw-tabular-nums">+{entry.amount.toLocaleString()}</span>
                  {' '}{data.unit}
                </Chip>
              </li>
            ))}
          </ul>
        )}
      </GlassCard>
    </AppShell>
  );
}
