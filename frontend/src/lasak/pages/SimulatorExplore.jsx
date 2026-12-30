import React, { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import AppShell from '../components/AppShell';
import {
  Button, Chip, EmptyState, ErrorState, GlassCard, LoadingSkeleton,
  Notice, Select, SimulatedDataBadge, StatusChip, TextInput,
} from '../components/primitives';
import {
  getLabs, getSimulationRegistry, getSimulations,
} from '../services/lasakApi';
import {
  BudgetScenarioPanel, SearchTermsPanel,
} from './GoogleAdsTeamPanels';
import { M01StrategyPanel, MessageMatchPanel } from './Increment23Panels';

// Increment 24: Simulator Explore — every simulator, topic lab, tool and
// team-port practice in ONE searchable/filterable place. Clicking a card
// opens that practice on its own page (existing routes; panel-only team
// ports get dedicated /simulators/practice/:key pages below).

const KINDS = [
  ['module-simulation', 'Module Simulations', 'bi-joystick'],
  ['topic-lab', 'Topic Practice Labs', 'bi-flask'],
  ['tool', 'Tools', 'bi-tools'],
  ['team-port', 'Team Simulator Practices', 'bi-people'],
  ['ai', 'AI', 'bi-robot'],
  ['content', 'Content', 'bi-camera-video'],
];
const KIND_LABEL = Object.fromEntries(KINDS.map(([k, label]) => [k, label]));
const ICONS = {
  'google-ads': 'bi-bullseye', ga4: 'bi-bar-chart-line', seo: 'bi-search',
  meta_ads: 'bi-megaphone', social_content: 'bi-camera-reels',
  email: 'bi-envelope', 'budget-calculator': 'bi-calculator',
  'optimisation-challenge': 'bi-graph-up-arrow',
  'search-terms': 'bi-binoculars', 'm01-strategy-lab': 'bi-compass',
  'message-match-checker': 'bi-link-45deg',
};
const iconFor = (e) => ICONS[e.key]
  || (e.kind === 'topic-lab' ? 'bi-flask'
    : e.kind === 'tool' ? 'bi-tools' : 'bi-joystick');

function FilterChips({ label, value, onChange, options }) {
  return (
    <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-1.5" role="group" aria-label={label}>
      <span className="tw-text-xs tw-font-bold tw-text-muted tw-mr-1">{label}</span>
      {options.map(([key, text]) => (
        <button key={key} type="button" onClick={() => onChange(key)}
          aria-pressed={value === key}
          className={`tw-px-3 tw-py-1.5 tw-min-h-[36px] tw-rounded-full tw-text-xs tw-font-semibold tw-border tw-border-solid ${value === key ? 'tw-bg-primary tw-text-white tw-border-primary' : 'tw-bg-surface tw-text-muted tw-border-outlineVariant hover:tw-text-ink'}`}>
          {text}
        </button>
      ))}
    </div>
  );
}

export function SimulatorExplore() {
  const [state, setState] = useState({ status: 'loading' });
  const [query, setQuery] = useState('');
  const [kind, setKind] = useState('all');
  const [phase, setPhase] = useState('all');
  const [moduleNum, setModuleNum] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');

  const load = React.useCallback(() => {
    setState({ status: 'loading' });
    Promise.allSettled([getSimulationRegistry(), getLabs(), getSimulations()])
      .then(([reg, labs, sims]) => {
        if (reg.status !== 'fulfilled') {
          setState({ status: 'error', error: reg.reason });
          return;
        }
        // Merge per-student best score / locked state where available.
        const labBySlug = new Map(
          (labs.status === 'fulfilled' ? labs.value.labs || [] : [])
            .map((l) => [l.slug, l]));
        const simBySlug = new Map(
          (sims.status === 'fulfilled' ? sims.value.simulations || [] : [])
            .map((s) => [s.slug, s]));
        const entries = (reg.value.entries || []).map((e) => {
          const extra = labBySlug.get(e.key) || simBySlug.get(e.key) || {};
          return {
            ...e,
            bestScore: extra.bestScore ?? null,
            locked: Boolean(extra.locked),
            lockMessage: extra.lockMessage || '',
            completed: Boolean(extra.completed || extra.passed),
          };
        });
        setState({ status: 'ready', entries, summary: reg.value.summary || {} });
      });
  }, []);
  useEffect(load, [load]);

  const entries = state.entries || [];
  const modules = useMemo(
    () => [...new Set(entries.map((e) => e.moduleNumber).filter((n) => n != null))]
      .sort((a, b) => a - b),
    [entries]);
  const visible = entries.filter((e) => {
    const q = query.trim().toLowerCase();
    return (kind === 'all' || e.kind === kind)
      && (phase === 'all' || String(e.phase) === phase)
      && (moduleNum === 'all' || String(e.moduleNumber) === moduleNum)
      && (statusFilter === 'all' || e.status === statusFilter
        || (statusFilter === 'locked' && e.locked)
        || (statusFilter === 'completed' && e.completed))
      && (!q || `${e.name} ${e.note || ''} ${KIND_LABEL[e.kind] || e.kind} module ${e.moduleNumber || ''}`
        .toLowerCase().includes(q));
  });
  const groups = KINDS
    .map(([k, label, icon]) => ({
      kind: k, label, icon, items: visible.filter((e) => e.kind === k),
    }))
    .filter((g) => g.items.length > 0);

  if (state.status === 'loading') {
    return <AppShell><LoadingSkeleton rows={5} label="Loading simulators" /></AppShell>;
  }
  if (state.status === 'error') {
    return (
      <AppShell>
        <ErrorState message={state.error?.message || 'Could not load simulators.'} onRetry={load} />
      </AppShell>
    );
  }
  const s = state.summary;
  return (
    <AppShell>
      <div className="tw-flex tw-flex-wrap tw-items-start tw-gap-3 tw-mb-5">
        <div className="tw-flex-1 tw-min-w-[220px]">
          <h1 className="tw-font-display tw-text-3xl sm:tw-text-4xl tw-font-bold">Simulator Explore</h1>
          <p className="tw-text-muted tw-mt-1">
            Ella simulators-um ore edathula — every simulator, lab and tool in
            one place. Click any card to practise it on its own page.
          </p>
        </div>
        <SimulatedDataBadge />
      </div>

      <p className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mb-5" aria-label="Simulator counts">
        <Chip icon="bi-collection">{s.total} total</Chip>
        <Chip icon="bi-joystick">{s.moduleSimulations} module sims</Chip>
        <Chip icon="bi-flask">{s.topicLabs} topic labs</Chip>
        <Chip icon="bi-tools">{s.tools} tools</Chip>
        <Chip icon="bi-people">{s.teamPorts} team practices</Chip>
        <Chip icon="bi-play-circle">{s.playable} playable</Chip>
      </p>

      <GlassCard aria-label="Search and filter simulators" className="tw-mb-6">
        <div className="tw-grid tw-gap-3">
          <label className="tw-text-sm tw-font-semibold" htmlFor="sim-explore-search">
            Search simulators
            <TextInput id="sim-explore-search" type="search" value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g. google ads, SEO, prompt, budget…" />
          </label>
          <FilterChips label="Type" value={kind} onChange={setKind}
            options={[['all', 'All'], ...KINDS.slice(0, 4).map(([k, l]) => [k, l])]} />
          <div className="tw-flex tw-flex-wrap tw-gap-x-6 tw-gap-y-3">
            <FilterChips label="Phase" value={phase} onChange={setPhase}
              options={[['all', 'All phases'], ['1', 'Phase 1'], ['2', 'Phase 2'],
                ['3', 'Phase 3'], ['4', 'Phase 4']]} />
            <FilterChips label="Status" value={statusFilter} onChange={setStatusFilter}
              options={[['all', 'All'], ['playable', 'Playable'], ['draft', 'Draft'],
                ['locked', 'Locked'], ['completed', 'Completed']]} />
            <label className="tw-flex tw-items-center tw-gap-2 tw-text-xs tw-font-bold tw-text-muted">
              Module
              <Select aria-label="Filter by module" value={moduleNum}
                onChange={(e) => setModuleNum(e.target.value)} className="tw-w-auto">
                <option value="all">All modules</option>
                {modules.map((n) => (
                  <option key={n} value={n}>Module {String(n).padStart(2, '0')}</option>
                ))}
              </Select>
            </label>
          </div>
          <p className="tw-text-xs tw-text-muted" role="status">
            Showing {visible.length} of {entries.length} simulators
          </p>
        </div>
      </GlassCard>

      {visible.length === 0 ? (
        <GlassCard>
          <EmptyState icon="bi-search" title="No simulators match"
            message="Try a different search or clear the filters."
            action={(
              <Button variant="ghost" onClick={() => {
                setQuery(''); setKind('all'); setPhase('all');
                setModuleNum('all'); setStatusFilter('all');
              }}>Clear filters</Button>
            )} />
        </GlassCard>
      ) : groups.map((group) => (
        <section key={group.kind} className="tw-mb-8" aria-label={group.label}>
          <h2 className="tw-font-display tw-text-2xl tw-font-bold tw-mb-3">
            <i className={`bi ${group.icon} tw-text-primary tw-mr-2`} aria-hidden="true" />
            {group.label}
            <span className="tw-text-sm tw-font-semibold tw-text-muted tw-ml-2">
              {group.items.length}
            </span>
          </h2>
          <div className="tw-grid tw-gap-4 sm:tw-grid-cols-2 lg:tw-grid-cols-3 tw-items-stretch">
            {group.items.map((e) => (
              <GlassCard key={`${e.kind}-${e.key}`}
                className="tw-flex tw-flex-col tw-gap-2.5" aria-label={e.name}>
                <p className="tw-flex tw-items-center tw-gap-2">
                  <span className="tw-flex tw-items-center tw-justify-center tw-w-11 tw-h-11 tw-rounded-xl tw-bg-[#EEF2FF] tw-text-primary tw-text-xl shrink-0" aria-hidden="true">
                    <i className={`bi ${e.locked ? 'bi-lock-fill' : iconFor(e)}`} />
                  </span>
                  <span className="tw-flex tw-flex-wrap tw-gap-1.5">
                    {e.moduleNumber != null && (
                      <Chip icon="bi-collection">M{String(e.moduleNumber).padStart(2, '0')}</Chip>
                    )}
                    <Chip>{KIND_LABEL[e.kind] || e.kind}</Chip>
                    {e.difficulty && <Chip icon="bi-speedometer">{e.difficulty}</Chip>}
                  </span>
                </p>
                <h3 className="tw-font-display tw-text-lg tw-font-bold">{e.name}</h3>
                {e.note && <p className="tw-text-sm tw-text-muted tw-flex-1">{e.note}</p>}
                <p className="tw-flex tw-flex-wrap tw-items-center tw-gap-1.5">
                  <SimulatedDataBadge />
                  <StatusChip status={e.locked ? 'locked'
                    : e.completed ? 'passed'
                      : e.status === 'draft' ? 'draft' : 'available'} />
                  {e.bestScore != null && <Chip icon="bi-trophy">Best {e.bestScore}%</Chip>}
                </p>
                {e.locked ? (
                  <p className="tw-text-xs tw-text-muted">
                    {e.lockMessage || 'Complete earlier topics to unlock.'}
                  </p>
                ) : (
                  <div>
                    <Button to={e.href} aria-label={`Practise ${e.name}`}>
                      <i className="bi bi-play-fill" aria-hidden="true" /> Practise
                    </Button>
                  </div>
                )}
              </GlassCard>
            ))}
          </div>
        </section>
      ))}
      <Notice tone="info">
        All data is simulated for learning — no real ad spend or accounts.
        Content is draft pending trainer verification.
      </Notice>
    </AppShell>
  );
}

// --- Dedicated practice pages for panel-only team ports ---------------------

const PRACTICE = {
  'budget-calculator': {
    title: 'Budget Scenario Calculator', module: 6,
    blurb: 'Plan a Google Ads budget: conservative, expected and optimistic '
      + 'outcomes with break-even CPA/ROAS before you spend a rupee.',
    render: () => <BudgetScenarioPanel monthlyBudget={20000} biddingStrategy="maximize_conversions" />,
  },
  'search-terms': {
    title: 'Search Terms Preview', module: 6,
    blurb: 'See which fictional searches example keywords would match — and '
      + 'which ones negative keywords block.',
    render: () => (
      <SearchTermsPanel
        keywords={[
          { text: 'cotton kurtis for women', matchType: 'phrase' },
          { text: 'buy t-shirts online', matchType: 'broad' },
          { text: 'urbanthread clothing', matchType: 'exact' },
        ]}
        negativeKeywords={['free', 'jobs', 'wholesale']}
      />
    ),
  },
  'message-match-checker': {
    title: 'Landing Page Message-Match Checker', module: 2,
    blurb: 'Module 02 × 06: does the landing page repeat the promise in the '
      + 'ad keywords and headlines? Edit the page copy and check.',
    render: () => (
      <MessageMatchPanel
        keywords={['cotton kurtis for women', 'cotton t-shirts']}
        headlines={['Cotton T-Shirts from ₹499', 'Free Shipping on Orders Over ₹999']}
        objective="sales"
      />
    ),
  },
  'm01-strategy-lab': {
    title: 'Module 01 Business Strategy Lab', module: 1,
    blurb: 'Ten stages for your practice brand, scored per stage with '
      + 'cross-stage consistency checks.',
    render: () => <M01StrategyPanel />,
  },
  'optimisation-challenge': {
    title: 'Optimisation Challenge', module: 6,
    blurb: 'Diagnose your own Google Ads run, choose fixes with written '
      + 'reasons, re-simulate and compare before/after for reasoning XP.',
    render: () => (
      <GlassCard aria-label="Optimisation challenge practice">
        <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-2">
          Practise on your latest Google Ads run
        </h2>
        <p className="tw-text-sm tw-text-muted tw-mb-4">
          The challenge diagnoses a completed campaign run, so it lives on
          your results page: run the Google Ads simulator, open your result,
          then apply fixes and re-simulate.
        </p>
        <div className="tw-flex tw-flex-wrap tw-gap-2">
          <Button to="/simulate/google-ads">
            <i className="bi bi-bullseye" aria-hidden="true" /> Open Google Ads simulator
          </Button>
          <Button to="/simulators" variant="ghost">Back to Simulator Explore</Button>
        </div>
      </GlassCard>
    ),
  },
};

export function SimulatorPractice() {
  const { key } = useParams();
  const practice = PRACTICE[key];
  if (!practice) {
    return (
      <AppShell>
        <GlassCard>
          <EmptyState icon="bi-joystick" title="Practice not found"
            message="This simulator practice does not exist."
            action={<Button to="/simulators">Explore all simulators</Button>} />
        </GlassCard>
      </AppShell>
    );
  }
  return (
    <AppShell>
      <p className="tw-mb-3">
        <Link to="/simulators" className="tw-text-sm tw-font-semibold tw-text-primary">
          <i className="bi bi-arrow-left tw-mr-1.5" aria-hidden="true" />
          All simulators
        </Link>
      </p>
      <div className="tw-flex tw-flex-wrap tw-items-start tw-gap-3 tw-mb-5">
        <div className="tw-flex-1 tw-min-w-[220px]">
          <h1 className="tw-font-display tw-text-3xl sm:tw-text-4xl tw-font-bold">
            {practice.title}
          </h1>
          <p className="tw-text-muted tw-mt-1">{practice.blurb}</p>
          <p className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mt-3">
            <Chip icon="bi-collection">
              Module {String(practice.module).padStart(2, '0')}
            </Chip>
            <Chip icon="bi-people">Team Simulator Practice</Chip>
            <SimulatedDataBadge />
          </p>
        </div>
      </div>
      {practice.render()}
    </AppShell>
  );
}
