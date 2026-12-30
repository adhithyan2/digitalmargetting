import React, { useState } from 'react';
import { Button, GlassCard, SimulatedDataBadge, TextInput } from '../components/primitives';
import {
  calculateBudgetScenarios, diagnoseGoogleAdsCampaign, simulateSearchTerms,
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

export function OptimisationDiagnosisPanel({ metrics, summary }) {
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const run = async () => {
    setError('');
    try { setResult(await diagnoseGoogleAdsCampaign({ metrics, summary })); }
    catch (err) { setError(err.message || 'Diagnosis unavailable'); }
  };
  return (
    <GlassCard aria-label="Optimisation challenge" className="tw-mb-4">
      <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-1">Optimisation challenge</h2>
      <p className="tw-text-sm tw-text-muted tw-mb-3">
        Diagnose this run: evidence-backed problems and the actions that fix
        them. Pick actions, then retry the simulation and compare.
      </p>
      <Button onClick={run}>Diagnose my campaign</Button>
      {error && <p role="alert" className="tw-text-sm tw-text-error tw-mt-2">{error}</p>}
      {result && (
        <ul className="tw-grid tw-gap-3 tw-mt-4">
          {result.problems.map((p) => (
            <li key={p.code} className="tw-border tw-border-solid tw-border-outlineVariant tw-rounded-lasak tw-p-3">
              <p className="tw-font-semibold">{p.title}</p>
              <p className="tw-text-sm tw-text-muted">{p.evidence}</p>
              <p className="tw-text-sm tw-mt-1">
                Actions: {p.availableActions.map((a) => a.label).join(' · ')}
              </p>
            </li>
          ))}
        </ul>
      )}
    </GlassCard>
  );
}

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
