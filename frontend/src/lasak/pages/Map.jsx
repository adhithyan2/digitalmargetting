import React, { useEffect, useState } from 'react';
import AppShell from '../components/AppShell';
import { PhaseCard, TopicPanel } from '../components/mapComponents';
import { DataSourceBadge, EmptyState, ErrorState, GlassCard, LoadingSkeleton } from '../components/primitives';
import { useLasakData } from '../hooks/useLasakData';
import { getMap } from '../services/lasakApi';

export default function Map() {
  const { status, data, error, retry } = useLasakData(getMap);
  const [selected, setSelected] = useState(null);
  // Auto-select current module so right panel is never empty (desktop;
  // mobile keeps bottom-sheet closed until a tap).
  useEffect(() => {
    if (!data?.phases || selected) return;
    if (typeof window !== 'undefined' && !window.matchMedia('(min-width: 1024px)').matches) return;
    const modules = data.phases.flatMap((ph) => ph.modules || []);
    const current = modules.find((m) => m.state === 'current' || m.state === 'boss')
      || modules.find((m) => m.state !== 'locked' && m.state !== 'completed')
      || modules.find((m) => m.state !== 'locked') || modules[0];
    if (current) setSelected(current);
  }, [data, selected]);
  if (status === 'loading') return <AppShell><LoadingSkeleton rows={4} label="Loading world map" /></AppShell>;
  if (status === 'error') return <AppShell><ErrorState message={error?.message} onRetry={retry} /></AppShell>;

  return (
    <AppShell student={data.student}>
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-mb-6">
        <div className="tw-flex-1 tw-min-w-[220px]">
          <h1 className="tw-font-display tw-text-3xl sm:tw-text-4xl tw-font-bold tw-text-ink">World Map</h1>
          <p className="tw-text-muted tw-mt-1">Four phases, eighteen modules. Select an unlocked module to preview its topics.</p>
        </div>
        <DataSourceBadge simulated={data.simulated} fallbackReason={data.fallbackReason} />
      </div>

      <div className="tw-grid tw-gap-4 lg:tw-grid-cols-[minmax(0,1fr)_380px] tw-items-start">
        <div className="tw-grid tw-gap-8 tw-min-w-0">
          {(!data.phases || data.phases.length === 0) && (
            <GlassCard><EmptyState icon="bi-map" title="No course map yet" message="Phases and modules will appear here once the course is published." /></GlassCard>
          )}
          {(data.phases || []).map((phase) => (
            <PhaseCard key={phase.id} phase={phase} selectedId={selected?.id} onSelect={setSelected} />
          ))}
        </div>
        {/* Desktop: sticky side panel. Below lg: bottom sheet drawer when a module is selected. */}
        <div className={selected
          ? 'tw-fixed tw-inset-x-3 tw-bottom-3 tw-z-40 tw-max-h-[72vh] tw-overflow-y-auto lg:tw-static lg:tw-max-h-none lg:tw-overflow-visible lg:tw-sticky lg:tw-top-[92px]'
          : 'tw-hidden lg:tw-block lg:tw-sticky lg:tw-top-[92px]'}>
          <TopicPanel module={selected} onClose={selected ? () => setSelected(null) : undefined} />
        </div>
      </div>
    </AppShell>
  );
}
