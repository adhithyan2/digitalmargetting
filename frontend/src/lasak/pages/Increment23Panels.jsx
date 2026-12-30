import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Button, Chip, GlassCard, ProgressBar, SimulatedDataBadge, TextArea,
  TextInput,
} from '../components/primitives';
import {
  evaluateM01Strategy, evaluateMessageMatch, getSimulationRegistry,
} from '../services/lasakApi';

// Increment 23: landing-page message-match cross-check, Module 01
// 10-stage business-strategy lab and simulation registry honesty —
// concepts ported from the team simulator (SANJEEVNATHCP/project-1).

export function MessageMatchPanel({ keywords = [], headlines = [], objective = '' }) {
  const [landing, setLanding] = useState({
    landingHeadline: 'Cotton T-Shirts & Kurtis for Indian Weather',
    landingOffer: 'Free shipping over ₹999 · Easy 7-day returns',
    landingCta: 'Shop Now',
  });
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const set = (k) => (e) => setLanding((s) => ({ ...s, [k]: e.target.value }));
  const run = async () => {
    setError('');
    try {
      setResult(await evaluateMessageMatch({
        keywords, headlines, objective, ...landing,
      }));
    } catch (err) { setError(err.message || 'Message-match check unavailable'); }
  };
  return (
    <GlassCard aria-label="Landing page message match" className="tw-mt-4">
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
        <h2 className="tw-font-display tw-text-xl tw-font-bold tw-flex-1">
          Landing page message-match check
        </h2>
        <SimulatedDataBadge />
        {result && <Chip icon="bi-bullseye">{result.score}/100 · {result.grade}</Chip>}
      </div>
      <p className="tw-text-sm tw-text-muted tw-mb-3">
        Module 02 × 06: does your landing page repeat the promise in your
        keywords and RSA headlines? Edit the page copy, then check the
        cross-match — keyword relevance, headline mirror, offer
        consistency and CTA alignment.
      </p>
      <p className="tw-text-xs tw-text-muted tw-mb-3">
        Checking {keywords.length} keyword(s) and {headlines.length} headline(s)
        {keywords.length === 0 && headlines.length === 0
          ? ' — select keywords/headlines above first.' : '.'}
      </p>
      <div className="tw-grid tw-gap-3 sm:tw-grid-cols-3">
        {[['landingHeadline', 'Landing headline (H1)'],
          ['landingOffer', 'Landing offer'],
          ['landingCta', 'CTA button text']].map(([k, label]) => (
          <label key={k} className="tw-text-sm">{label}
            <TextInput value={landing[k]} onChange={set(k)} aria-label={label} />
          </label>
        ))}
      </div>
      <Button onClick={run} className="tw-mt-3"
        disabled={keywords.length === 0 && headlines.length === 0}>
        Check message match
      </Button>
      {error && <p role="alert" className="tw-text-sm tw-text-error tw-mt-2">{error}</p>}
      {result && (
        <div className="tw-mt-4" aria-label="Message match result">
          <div className="tw-grid tw-gap-3">
            {result.breakdown.map((row) => (
              <div key={row.key}>
                <ProgressBar
                  percent={Math.round((row.score / row.max) * 100)}
                  label={`${row.label} · ${row.score}/${row.max}`}
                  tone={row.score / row.max >= 0.7 ? 'tw-bg-success' : 'tw-bg-primary'}
                />
                <p className="tw-text-xs tw-text-muted tw-mt-1">{row.feedback}</p>
              </div>
            ))}
          </div>
          {result.flags.length > 0 && (
            <ul className="tw-grid tw-gap-1.5 tw-mt-4" aria-label="Message match flags">
              {result.flags.map((f) => (
                <li key={f.code} className="tw-text-sm tw-text-gold">
                  <i className="bi bi-exclamation-triangle tw-mr-2" aria-hidden="true" />
                  {f.message}
                </li>
              ))}
            </ul>
          )}
          <ul className="tw-grid tw-gap-1 tw-text-sm tw-text-muted tw-mt-3">
            {result.feedback.map((line, i) => <li key={i}>• {line}</li>)}
          </ul>
          <p className="tw-text-xs tw-text-muted tw-mt-2">{result.note}</p>
        </div>
      )}
    </GlassCard>
  );
}

const M01_FIELDS = [
  ['discovery', '1 · Business discovery', 'What it sells, where, price range…'],
  ['product_offer', '2 · Product & offer', 'Main product and the offer that makes people act…'],
  ['audience', '3 · Target audience', 'Age, location, behaviour — who exactly?'],
  ['persona', '4 · Buyer persona', 'Name, goals, problems, favourite apps…'],
  ['competitors', '5 · Competitors & SWOT', 'Two competitors, strengths, your edge…'],
  ['positioning', '6 · Positioning', 'For whom, what, why you — one line…'],
  ['objective', '7 · Objective (SMART)', 'Measurable objective with numbers and deadline…'],
  ['channels', '8 · Channels', 'Three channels and why each fits the persona…'],
  ['budget', '9 · Budget split', 'Monthly budget ₹ and split across channels…'],
  ['kpis', '10 · KPIs & integrated strategy', 'KPIs with target numbers, how it all connects…'],
];

export function M01StrategyPanel() {
  const [stages, setStages] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const run = async () => {
    setError('');
    try { setResult(await evaluateM01Strategy({ stages })); }
    catch (err) { setError(err.message || 'Strategy scoring unavailable'); }
  };
  return (
    <GlassCard aria-label="Module 01 business strategy lab" className="tw-mb-8" >
      <div id="m01-strategy" className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
        <h2 className="tw-font-display tw-text-2xl tw-font-bold tw-flex-1">
          Module 01 Business Strategy Lab
        </h2>
        <SimulatedDataBadge />
        <Chip icon="bi-pencil">Draft</Chip>
        {result && <Chip icon="bi-trophy">{result.score}/100 · {result.grade}</Chip>}
      </div>
      <p className="tw-text-sm tw-text-muted tw-mb-4">
        Ten stages for your practice brand: discovery → product/offer →
        audience → persona → competitors/SWOT → positioning → objective →
        channels → budget → KPIs. Scored per stage with consistency checks.
      </p>
      <div className="tw-grid tw-gap-3 sm:tw-grid-cols-2">
        {M01_FIELDS.map(([key, label, placeholder]) => (
          <label key={key} className="tw-text-sm tw-font-semibold">{label}
            <TextArea
              rows={3}
              aria-label={label}
              placeholder={placeholder}
              value={stages[key] || ''}
              onChange={(e) => setStages((s) => ({ ...s, [key]: e.target.value }))}
            />
          </label>
        ))}
      </div>
      <Button onClick={run} className="tw-mt-4">Score my strategy</Button>
      {error && <p role="alert" className="tw-text-sm tw-text-error tw-mt-2">{error}</p>}
      {result && (
        <div className="tw-mt-4" aria-label="Strategy lab result">
          <p className="tw-text-sm tw-mb-3">
            {result.completedStages}/10 stages with real depth · {result.grade}
          </p>
          <div className="tw-grid tw-gap-3 sm:tw-grid-cols-2">
            {result.stages.map((row) => (
              <div key={row.key}>
                <ProgressBar
                  percent={Math.round((row.score / row.max) * 100)}
                  label={`${row.label} · ${row.score}/${row.max}`}
                  tone={row.score >= 7 ? 'tw-bg-success' : 'tw-bg-primary'}
                />
                <p className="tw-text-xs tw-text-muted tw-mt-1">{row.feedback}</p>
              </div>
            ))}
          </div>
          {result.consistencyNotes.length > 0 && (
            <ul className="tw-grid gap-1 tw-text-sm tw-text-gold tw-mt-4">
              {result.consistencyNotes.map((note, i) => <li key={i}>• {note}</li>)}
            </ul>
          )}
          <p className="tw-text-xs tw-text-muted tw-mt-2">{result.note}</p>
        </div>
      )}
    </GlassCard>
  );
}

export function SimulationRegistryPanel() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('all');
  useEffect(() => {
    let cancelled = false;
    getSimulationRegistry()
      .then((res) => { if (!cancelled) setData(res); })
      .catch((err) => { if (!cancelled) setError(err.message || 'Registry unavailable'); });
    return () => { cancelled = true; };
  }, []);
  const entries = (data?.entries || []).filter(
    (e) => filter === 'all' || e.kind === filter || e.status === filter);
  return (
    <GlassCard aria-label="Simulation registry" className="tw-mt-8">
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
        <h2 className="tw-font-display tw-text-2xl tw-font-bold tw-flex-1">
          Simulation Registry — honest status
        </h2>
        <SimulatedDataBadge />
      </div>
      <p className="tw-text-sm tw-text-muted tw-mb-3">
        Every simulation, topic lab and tool with its real status.
        Playable = usable now with simulated data; all content is draft
        pending trainer verification.
      </p>
      {error && <p role="alert" className="tw-text-sm tw-text-error">{error}</p>}
      {!data && !error && <p className="tw-text-sm tw-text-muted">Loading registry…</p>}
      {data && (
        <>
          <p className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mb-3">
            <Chip icon="bi-collection">{data.summary.total} total</Chip>
            <Chip icon="bi-play-circle">{data.summary.playable} playable</Chip>
            <Chip icon="bi-pencil">{data.summary.draft} draft</Chip>
            <Chip>{data.summary.moduleSimulations} module sims</Chip>
            <Chip>{data.summary.topicLabs} topic labs</Chip>
            <Chip>{data.summary.tools} tools</Chip>
            <Chip>{data.summary.teamPorts} team practices</Chip>
          </p>
          <div className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mb-3">
            {[['all', 'All'], ['module-simulation', 'Module sims'],
              ['topic-lab', 'Topic labs'], ['tool', 'Tools'], ['team-port', 'Team practices'],
              ['draft', 'Draft only']].map(([key, label]) => (
              <button key={key} type="button" onClick={() => setFilter(key)}
                className={`tw-px-3 tw-py-1.5 tw-rounded-full tw-text-xs tw-font-semibold tw-border tw-border-solid ${filter === key ? 'tw-bg-primaryContainer tw-text-white tw-border-primary' : 'tw-bg-container tw-text-muted tw-border-outlineVariant'}`}>
                {label}
              </button>
            ))}
          </div>
          <ul className="tw-grid tw-gap-1.5 tw-max-h-96 tw-overflow-y-auto tw-pr-1">
            {entries.map((e) => (
              <li key={`${e.kind}-${e.key}`}
                className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-text-sm tw-border-b tw-border-solid tw-border-outlineVariant tw-pb-1.5">
                <Link to={e.href} className="tw-font-semibold tw-flex-1 tw-min-w-[200px]">
                  {e.name}
                </Link>
                {e.moduleNumber != null && <Chip>M{String(e.moduleNumber).padStart(2, '0')}</Chip>}
                <Chip>{e.kind}</Chip>
                <Chip icon={e.status === 'playable' ? 'bi-play-circle' : 'bi-pencil'}>
                  {e.status}
                </Chip>
                <span className="tw-text-xs tw-text-muted">content: {e.contentStatus}</span>
              </li>
            ))}
          </ul>
          <p className="tw-text-xs tw-text-muted tw-mt-3">{data.note}</p>
        </>
      )}
    </GlassCard>
  );
}
