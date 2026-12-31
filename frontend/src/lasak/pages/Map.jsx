import React, { useEffect, useState } from 'react';
import { useNavigate, useParams, useSearchParams } from 'react-router-dom';
import AppShell from '../components/AppShell';
import { PhaseCard, TopicPanel } from '../components/mapComponents';
import ModuleWorldMap from '../components/ModuleWorldMap';
import {
  Button, Chip, DataSourceBadge, EmptyState, ErrorState, GlassCard,
  LoadingSkeleton, ProgressBar,
} from '../components/primitives';
import { useLasakData } from '../hooks/useLasakData';
import { getJourneyAssignmentMap, getMap } from '../services/lasakApi';

// Shared map body: phase cards + topic panel, auto-selecting the current
// module on desktop so the side panel is never empty (mobile keeps the
// bottom sheet closed until a tap).
function MapBody({ phases }) {
  const [selected, setSelected] = useState(null);
  useEffect(() => {
    if (!phases || selected) return;
    if (typeof window !== 'undefined' && !window.matchMedia('(min-width: 1024px)').matches) return;
    const modules = phases.flatMap((ph) => ph.modules || []);
    const current = modules.find((m) => m.state === 'current' || m.state === 'boss')
      || modules.find((m) => m.state !== 'locked' && m.state !== 'completed')
      || modules.find((m) => m.state !== 'locked') || modules[0];
    if (current) setSelected(current);
  }, [phases, selected]);

  return (
    <div className="tw-grid tw-gap-4 lg:tw-grid-cols-[minmax(0,1fr)_380px] tw-items-start">
      <div className="tw-grid tw-gap-8 tw-min-w-0">
        {(!phases || phases.length === 0) && (
          <GlassCard><EmptyState icon="bi-map" title="No course map yet" message="Phases and modules will appear here once the course is published." /></GlassCard>
        )}
        {(phases || []).map((phase) => (
          <PhaseCard key={phase.id} phase={phase} selectedId={selected?.id} onSelect={setSelected} />
        ))}
      </div>
      {/* Desktop: sticky side panel. Below lg: bottom sheet drawer when a
          module is selected, lifted above the student bottom nav. */}
      <div className={selected
        ? 'tw-fixed tw-inset-x-3 tw-bottom-24 tw-z-40 tw-max-h-[72vh] tw-overflow-y-auto lg:tw-static lg:tw-max-h-none lg:tw-overflow-visible lg:tw-sticky lg:tw-top-[92px]'
        : 'tw-hidden lg:tw-block lg:tw-sticky lg:tw-top-[92px]'}>
        <TopicPanel module={selected} onClose={selected ? () => setSelected(null) : undefined} />
      </div>
    </div>
  );
}

// Standalone World Map. Students are redirected to /assignments (v3 Phase 3);
// staff/admin keep this page, and the assignment journey map below reuses it.
export default function Map() {
  const { status, data, error, retry } = useLasakData(getMap);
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
      <MapBody phases={data.phases} />
    </AppShell>
  );
}

// Assignment journey map (/assignments/:id/map): the existing Map components
// with assignment context (title, progress, current topic, due date) from
// GET /api/lasak/journey/assignments/<id>/map.
export function AssignmentMap() {
  const { assignmentId } = useParams();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const auto = searchParams.get('auto') === '1';
  const { status, data, error, retry } = useLasakData(
    () => getJourneyAssignmentMap(assignmentId),
    [assignmentId],
  );
  // Automation: refetch on focus/return so a passed topic updates
  // module completion, stars and the current module without refresh.
  useEffect(() => {
    const onFocus = () => retry();
    window.addEventListener('focus', onFocus);
    return () => window.removeEventListener('focus', onFocus);
  }, [retry]);
  if (status === 'loading') {
    return (
      <AppShell>
        <LoadingSkeleton rows={4} label="Loading assignment map" />
      </AppShell>
    );
  }
  if (status === 'error') {
    return (
      <AppShell>
        <Button to="/assignments" variant="ghost" className="tw-mb-4">
          <i className="bi bi-arrow-left" aria-hidden="true" /> All assignments
        </Button>
        <ErrorState title={typeof navigator !== 'undefined' && !navigator.onLine
          ? 'You appear to be offline' : 'Could not load this assignment map'}
          message={typeof navigator !== 'undefined' && !navigator.onLine
            ? 'Reconnect to the internet, then retry — your progress is saved on the server.'
            : error?.message} onRetry={retry} />
      </AppShell>
    );
  }

  const { assignment } = data;
  return (
    <AppShell>
      <h1 className="tw-sr-only">{assignment.title} — world map</h1>
      <ModuleWorldMap phases={assignment.phases} assignmentId={assignment.id}
        auto={auto}
        onStopAuto={() => setSearchParams({ auto: '0' }, { replace: true })}
        onAutoArrive={(module) => {
          if (module.currentTopicId) {
            navigate(`/assignments/${assignment.id}/topics/`
              + `${module.currentTopicId}?auto=1`);
          } else {
            setSearchParams({ auto: '0' }, { replace: true });
          }
        }}
        onSelectModule={(module) => navigate(
          `/assignments/${assignment.id}/modules/${module.id}`)} />
    </AppShell>
  );
}
