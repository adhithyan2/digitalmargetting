import React, { useEffect, useState } from 'react';
import {
  Button, Chip, GlassCard, ProgressBar, Select, SimulatedDataBadge,
  TextArea, TextInput,
} from '../components/primitives';
import {
  calculateBudgetScenarios, getOptimisationChallenge,
  simulateSearchTerms, submitOptimisationChallenge,
} from '../services/lasakApi';

// Increment 21: budget-scenario calculator, optimisation diagnosis and
// search-terms preview — concepts ported from the team simulator
// (SANJEEVNATHCP/project-1), implemented in LASAK's stack.
const fmt = (v, d = 0) => Number(v || 0).toLocaleString(undefined, {
  minimumFractionDigits: d, maximumFractionDigits: d,
});

export function BudgetScenarioPanel({ monthlyBudget, biddingStrategy }) {
  const [inputs, setInputs] = useState({ avgCpc: 25, estimatedCtrPercent: 4, estimatedCvrPercent: 4, aov: 1499, grossMarginPercent: 50 });
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const set = (k) => (e) => setInputs((s) => ({ ...s, [k]: e.target.value }));
  const run = async () => {
    setError('');
    try {
      setResult(await calculateBudgetScenarios({
        ...inputs, monthlyBudget: Number(monthlyBudget) || 20000, biddingStrategy,
      }));
    } catch (err) { setError(err.message || 'Calculator unavailable'); }
  };
  return (
    <GlassCard aria-label="Budget scenario calculator" className="tw-mt-4">
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
        <h2 className="tw-font-display tw-text-xl tw-font-bold tw-flex-1">Budget scenario calculator</h2>
        <SimulatedDataBadge />
      </div>
      <p className="tw-text-sm tw-text-muted tw-mb-3">
        Before you spend: conservative / expected / optimistic outcomes and
        break-even CPA for your budget. Educational estimates only.
      </p>
      <div className="tw-grid tw-gap-3 sm:tw-grid-cols-5">
        {[['avgCpc', 'Avg CPC ₹'], ['estimatedCtrPercent', 'CTR %'], ['estimatedCvrPercent', 'CVR %'],
          ['aov', 'AOV ₹'], ['grossMarginPercent', 'Margin %']].map(([k, label]) => (
          <label key={k} className="tw-text-sm">{label}
            <TextInput type="number" value={inputs[k]} onChange={set(k)} aria-label={label} />
          </label>
        ))}
      </div>
      <Button onClick={run} className="tw-mt-3">Calculate scenarios</Button>
      {error && <p role="alert" className="tw-text-sm tw-text-error tw-mt-2">{error}</p>}
      {result && (
        <div className="tw-mt-4 tw-overflow-x-auto">
          <p className="tw-text-sm tw-mb-2">
            Daily budget ₹{fmt(result.dailyBudget, 2)} · Break-even CPA ₹{fmt(result.breakEvenCpa, 2)}
            {' '}· Break-even ROAS {fmt(result.breakEvenRoas, 2)}×
            {result.biddingGuidance ? ` · ${result.biddingGuidance}` : ''}
          </p>
          <table className="tw-w-full tw-text-sm">
            <thead><tr>{['Scenario', 'Clicks', 'Conversions', 'CPA ₹', 'ROAS', 'Profitable?'].map((h) => (
              <th key={h} className="tw-text-left tw-py-1 tw-pr-3">{h}</th>))}</tr></thead>
            <tbody>
              {Object.values(result.scenarios).map((s) => (
                <tr key={s.label}>
                  <td className="tw-py-1 tw-pr-3 tw-font-semibold">{s.label}</td>
                  <td className="tw-pr-3">{fmt(s.estimatedClicks)}</td>
                  <td className="tw-pr-3">{fmt(s.estimatedConversions, 1)}</td>
                  <td className="tw-pr-3">{fmt(s.estimatedCpa, 2)}</td>
                  <td className="tw-pr-3">{fmt(s.estimatedRoas, 2)}×</td>
                  <td>{s.isProfitable ? 'Yes' : 'No'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </GlassCard>
  );
}

const fmtMetric = (key, value) => {
  if (value == null) return '—';
  if (key === 'ctr' || key === 'conversionRate') return `${fmt(value * 100, 2)}%`;
  if (key === 'roas') return `${fmt(value, 2)}×`;
  return fmt(value, Number.isInteger(value) ? 0 : 2);
};

// Increment 22: full optimisation-challenge loop — diagnose the stored
// run, choose a fix per problem with a written reason, re-simulate,
// compare before/after, reasoning rubric + improvement-delta XP.
export function OptimisationChallengePanel({ attemptId }) {
  const [state, setState] = useState(null);
  const [choices, setChoices] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let cancelled = false;
    if (!attemptId) return undefined;
    getOptimisationChallenge(attemptId)
      .then((data) => { if (!cancelled) setState(data); })
      .catch((err) => { if (!cancelled) setError(err.message || 'Optimisation challenge unavailable'); });
    return () => { cancelled = true; };
  }, [attemptId]);

  const problems = state?.diagnosis?.problems || [];
  const setChoice = (code, patch) => setChoices((c) => ({
    ...c, [code]: { actionId: '', reason: '', ...c[code], ...patch },
  }));
  const ready = problems.length > 0 && problems.every((p) => {
    const c = choices[p.code];
    return c?.actionId && (c.reason || '').trim().length >= 15;
  });

  const submit = async () => {
    setBusy(true); setError('');
    try {
      const decisions = problems.map((p) => ({
        problemCode: p.code,
        actionId: choices[p.code].actionId,
        reason: choices[p.code].reason.trim(),
      }));
      const data = await submitOptimisationChallenge(attemptId, decisions);
      setResult(data);
      setState((s) => ({ ...s, history: data.history, bestScore: Math.max(s?.bestScore || 0, data.attempt.score || 0) }));
    } catch (err) { setError(err.message || 'Challenge submission failed'); }
    setBusy(false);
  };

  const attempt = result?.attempt;
  return (
    <GlassCard aria-label="Optimisation challenge" className="tw-mb-4">
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
        <h2 className="tw-font-display tw-text-xl tw-font-bold tw-flex-1">Optimisation challenge</h2>
        <SimulatedDataBadge />
        {state?.bestScore != null && <Chip icon="bi-trophy">Best reasoning {fmt(state.bestScore)}/100</Chip>}
      </div>
      <p className="tw-text-sm tw-text-muted tw-mb-3">
        Diagnose this run, pick a fix for each problem and explain why with
        evidence. Your fixes are applied and re-simulated — graded on
        reasoning, with before/after comparison. Up to {state?.maxXp || 100} XP
        (improvement only, no double XP).
      </p>
      {error && <p role="alert" className="tw-text-sm tw-text-error tw-mb-3">{error}</p>}
      {!state && !error && <p className="tw-text-sm tw-text-muted">Loading diagnosis…</p>}
      {problems.length > 0 && (
        <div className="tw-grid tw-gap-3">
          {problems.map((p) => (
            <fieldset key={p.code} className="tw-border tw-border-solid tw-border-outlineVariant tw-rounded-lasak tw-p-3">
              <legend className="tw-font-semibold tw-px-1">{p.title}</legend>
              <p className="tw-text-sm tw-text-muted">{p.evidence}</p>
              <p className="tw-text-xs tw-text-muted tw-mt-1">
                Possible causes: {p.possibleCauses.join(' · ')}
              </p>
              <label className="tw-text-sm tw-block tw-mt-2">Your fix
                <Select
                  aria-label={`Fix for ${p.title}`}
                  value={choices[p.code]?.actionId || ''}
                  onChange={(e) => setChoice(p.code, { actionId: e.target.value })}
                >
                  <option value="">Choose a fix…</option>
                  {p.availableActions.map((a) => (
                    <option key={a.id} value={a.id}>{a.label}</option>
                  ))}
                </Select>
              </label>
              <label className="tw-text-sm tw-block tw-mt-2">Why? Cite the evidence
                <TextArea
                  rows={3}
                  aria-label={`Reason for ${p.title}`}
                  placeholder="e.g. CPA is ₹900 vs break-even ₹750 because broad keywords waste spend, so negatives should cut cost per purchase…"
                  value={choices[p.code]?.reason || ''}
                  onChange={(e) => setChoice(p.code, { reason: e.target.value })}
                />
              </label>
            </fieldset>
          ))}
        </div>
      )}
      {problems.length > 0 && (
        <Button onClick={submit} disabled={!ready || busy} className="tw-mt-4">
          {busy ? 'Re-simulating…' : 'Apply fixes & re-simulate'}
        </Button>
      )}
      {attempt && (
        <div className="tw-mt-5" aria-label="Optimisation challenge result">
          <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-mb-3">
            <h3 className="tw-font-display tw-text-lg tw-font-bold tw-flex-1">
              Reasoning score {fmt(attempt.score)}/100
            </h3>
            <Chip icon="bi-stars">+{fmt(result.xpAwarded)} XP</Chip>
            <Chip icon="bi-graph-up-arrow">
              Campaign {fmt(attempt.beforeScore, 1)} → {fmt(attempt.afterScore, 1)}
            </Chip>
          </div>
          <ul className="tw-grid tw-gap-1 tw-text-sm tw-text-muted tw-mb-3">
            {attempt.appliedFixes.map((note, i) => <li key={i}>• {note}</li>)}
          </ul>
          <div className="tw-overflow-x-auto tw-mb-3">
            <table className="tw-w-full tw-text-sm" aria-label="Before and after comparison">
              <thead>
                <tr>{['Metric', 'Before', 'After', 'Change'].map((h) => (
                  <th key={h} className="tw-text-left tw-py-1 tw-pr-3">{h}</th>))}
                </tr>
              </thead>
              <tbody>
                {attempt.comparison.rows.map((row) => (
                  <tr key={row.key}>
                    <td className="tw-py-1 tw-pr-3 tw-font-semibold">{row.label}</td>
                    <td className="tw-pr-3">{fmtMetric(row.key, row.before)}</td>
                    <td className="tw-pr-3">{fmtMetric(row.key, row.after)}</td>
                    <td className={row.improved === true ? 'tw-text-success tw-font-semibold'
                      : row.improved === false ? 'tw-text-error tw-font-semibold' : ''}>
                      {row.delta == null ? '—'
                        : `${row.delta > 0 ? '+' : ''}${fmtMetric(row.key, row.delta)}${row.deltaPct != null ? ` (${row.deltaPct > 0 ? '+' : ''}${fmt(row.deltaPct, 1)}%)` : ''}`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {attempt.comparison.notes.map((note, i) => (
            <p key={i} className="tw-text-sm tw-mb-1">{note}</p>
          ))}
          <div className="tw-grid tw-gap-3 tw-mt-4" aria-label="Reasoning rubric">
            {attempt.rubric.breakdown.map((row) => (
              <ProgressBar
                key={row.key}
                percent={Math.round((row.score / row.max) * 100)}
                label={`${row.label} · ${fmt(row.score, 1)}/${row.max}`}
                tone={row.score / row.max >= 0.7 ? 'tw-bg-success' : 'tw-bg-primary'}
              />
            ))}
          </div>
          {attempt.rubric.feedback.length > 0 && (
            <ul className="tw-grid tw-gap-1 tw-text-sm tw-text-muted tw-mt-3">
              {attempt.rubric.feedback.map((line, i) => <li key={i}>• {line}</li>)}
            </ul>
          )}
        </div>
      )}
      {state?.history?.length > 0 && (
        <div className="tw-mt-5" aria-label="Optimisation challenge history">
          <h3 className="tw-font-semibold tw-mb-2">Your challenge attempts</h3>
          <ul className="tw-grid tw-gap-1.5 tw-text-sm">
            {state.history.map((h) => (
              <li key={h.id} className="tw-flex tw-flex-wrap tw-gap-2">
                <span className="tw-font-semibold">Reasoning {fmt(h.score)}/100</span>
                <span className="tw-text-muted">
                  Campaign {fmt(h.beforeScore, 1)} → {fmt(h.afterScore, 1)} · +{fmt(h.xpAwarded)} XP
                  {h.createdAt ? ` · ${new Date(h.createdAt).toLocaleString()}` : ''}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </GlassCard>
  );
}

export const OptimisationDiagnosisPanel = OptimisationChallengePanel;

export function SearchTermsPanel({ keywords, negativeKeywords }) {
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const run = async () => {
    setError('');
    try { setResult(await simulateSearchTerms({ keywords, negativeKeywords })); }
    catch (err) { setError(err.message || 'Search-terms preview unavailable'); }
  };
  return (
    <GlassCard aria-label="Search terms preview" className="tw-mt-4">
      <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-1">Search terms preview</h2>
      <p className="tw-text-sm tw-text-muted tw-mb-3">
        Which fictional searches would your keywords match — and which do
        your negative keywords block?
      </p>
      <Button onClick={run} disabled={!keywords.length}>Preview search terms</Button>
      {error && <p role="alert" className="tw-text-sm tw-text-error tw-mt-2">{error}</p>}
      {result && (
        <ul className="tw-grid tw-gap-2 tw-mt-4">
          {result.searchTerms.map((r) => (
            <li key={r.searchTerm} className="tw-text-sm">
              <span className="tw-font-semibold">{r.searchTerm}</span>
              {' — '}{r.outcome}. <span className="tw-text-muted">{r.explanation}</span>
            </li>
          ))}
        </ul>
      )}
    </GlassCard>
  );
}
