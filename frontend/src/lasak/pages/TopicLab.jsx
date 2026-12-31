import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import AppShell from '../components/AppShell';
import PracticeBrandCard from '../components/PracticeBrandCard';
import TutorialOverlay from '../components/TutorialOverlay';
import {
  Button, Chip, ErrorState, Field, GlassCard, LoadingSkeleton, Notice,
  ProgressBar, Select, SimulatedDataBadge, StatusChip, TextArea, TextInput,
} from '../components/primitives';
import { getLab, getLabDraft, previewLab, saveLabDraft, submitLabAttempt } from '../services/lasakApi';

const TYPE_META = {
  builder: { label: 'Builder Lab', icon: 'bi-hammer' },
  allocator: { label: 'Allocator Lab', icon: 'bi-sliders' },
  editor: { label: 'Editor / Fixer Lab', icon: 'bi-wrench-adjustable' },
  writer: { label: 'Writer Lab', icon: 'bi-pencil-square' },
  analyst: { label: 'Analyst Lab', icon: 'bi-graph-up-arrow' },
  planner: { label: 'Planner Lab', icon: 'bi-diagram-3' },
  checker: { label: 'Audit / Checker Lab', icon: 'bi-shield-check' },
};

function isFilled(value) {
  if (Array.isArray(value)) return value.length > 0;
  if (value && typeof value === 'object') return Object.values(value).some((v) => v !== '' && v != null && v !== false);
  if (typeof value === 'number') return Number.isFinite(value);
  return String(value || '').trim().length > 0;
}

function LabInputControl({ input, value, onChange, disabled }) {
  const { id, type, label, hint, placeholder } = input;

  if (type === 'text') {
    const str = String(value ?? '');
    const minC = input.minChars;
    const maxC = input.maxChars;
    const countOk = (!minC || str.length >= minC) && (!maxC || str.length <= maxC);
    return (
      <Field label={label} htmlFor={`lab-in-${id}`} hint={hint}>
        <TextInput id={`lab-in-${id}`} value={str} disabled={disabled} placeholder={placeholder}
          onChange={(e) => onChange(e.target.value)} />
        {(minC || maxC) && (
          <p className={`tw-text-xs tw-font-mono tw-tabular-nums ${str.length === 0 ? 'tw-text-muted' : countOk ? 'tw-text-success' : 'tw-text-gold'}`}>
            {str.length} chars{minC || maxC ? ` · target ${minC || 0}–${maxC || '∞'}` : ''}
          </p>
        )}
      </Field>
    );
  }

  if (type === 'textarea') {
    const str = String(value ?? '');
    const words = str.trim() ? str.trim().split(/\s+/).length : 0;
    const minC = input.minChars;
    const maxC = input.maxChars;
    const countOk = (!minC || str.length >= minC) && (!maxC || str.length <= maxC);
    return (
      <Field label={label} htmlFor={`lab-in-${id}`} hint={hint}>
        <TextArea id={`lab-in-${id}`} rows={input.rows || 3} value={str} disabled={disabled}
          placeholder={placeholder} onChange={(e) => onChange(e.target.value)} />
        <p className={`tw-text-xs tw-font-mono tw-tabular-nums ${str.length === 0 ? 'tw-text-muted' : countOk ? 'tw-text-success' : 'tw-text-gold'}`}>
          {str.length} chars · {words} words{minC || maxC ? ` · target ${minC || 0}–${maxC || '∞'} chars` : ''}
        </p>
      </Field>
    );
  }

  if (type === 'number') {
    return (
      <Field label={label} htmlFor={`lab-in-${id}`}
        hint={[hint, input.unit ? `Unit: ${input.unit}` : null].filter(Boolean).join(' · ') || undefined}>
        <TextInput id={`lab-in-${id}`} type="number" inputMode="decimal" disabled={disabled}
          min={input.min ?? undefined} max={input.max ?? undefined} step={input.step ?? 'any'}
          value={value ?? ''}
          onChange={(e) => onChange(e.target.value === '' ? '' : Number(e.target.value))} />
      </Field>
    );
  }

  if (type === 'single_choice') {
    return (
      <fieldset className="tw-grid tw-gap-2">
        <legend className="tw-text-sm tw-font-semibold tw-mb-1">{label}</legend>
        {hint && <p className="tw-text-xs tw-text-muted">{hint}</p>}
        {(input.options || []).map((opt) => {
          const checked = value === opt.value;
          return (
            <label key={opt.value}
              className={`tw-flex tw-items-start tw-gap-3 tw-rounded-lasak tw-border tw-border-solid tw-p-3 tw-min-h-[44px] tw-cursor-pointer ${checked ? 'tw-border-primary tw-bg-container' : 'tw-border-outlineVariant tw-bg-containerLow'}`}>
              <input type="radio" name={`lab-${id}`} className="tw-w-4 tw-h-4 tw-mt-1 tw-shrink-0"
                checked={checked} disabled={disabled} onChange={() => onChange(opt.value)} />
              <span className="tw-text-sm">{opt.label}</span>
            </label>
          );
        })}
      </fieldset>
    );
  }

  if (type === 'multi_choice' || type === 'checklist') {
    const selected = Array.isArray(value) ? value : [];
    const options = type === 'checklist' ? (input.items || []) : (input.options || []);
    const toggle = (itemVal) => {
      if (selected.includes(itemVal)) {
        onChange(selected.filter((x) => x !== itemVal));
      } else {
        if (input.maxSelections && selected.length >= input.maxSelections) return;
        onChange([...selected, itemVal]);
      }
    };
    return (
      <fieldset className="tw-grid tw-gap-2">
        <legend className="tw-text-sm tw-font-semibold tw-mb-1">
          {label}
          {input.maxSelections ? <span className="tw-text-xs tw-font-normal tw-text-muted"> (up to {input.maxSelections})</span> : null}
        </legend>
        {hint && <p className="tw-text-xs tw-text-muted">{hint}</p>}
        {options.map((opt) => {
          const val = opt.value ?? opt.id;
          const checked = selected.includes(val);
          const atMax = Boolean(input.maxSelections && !checked && selected.length >= input.maxSelections);
          return (
            <label key={val}
              className={`tw-flex tw-items-start tw-gap-3 tw-rounded-lasak tw-border tw-border-solid tw-p-3 tw-min-h-[44px] tw-cursor-pointer ${checked ? 'tw-border-primary tw-bg-container' : 'tw-border-outlineVariant tw-bg-containerLow'} ${atMax ? 'tw-opacity-60' : ''}`}>
              <input type="checkbox" className="tw-w-4 tw-h-4 tw-mt-1 tw-shrink-0"
                checked={checked} disabled={disabled || atMax} onChange={() => toggle(val)} />
              <span className="tw-text-sm">{opt.label}</span>
            </label>
          );
        })}
      </fieldset>
    );
  }

  if (type === 'mapping') {
    const current = value && typeof value === 'object' ? value : {};
    return (
      <fieldset className="tw-grid tw-gap-2.5">
        <legend className="tw-text-sm tw-font-semibold tw-mb-1">{label}</legend>
        {hint && <p className="tw-text-xs tw-text-muted">{hint}</p>}
        {(input.rows || []).map((row) => (
          <div key={row.key}
            className="tw-grid tw-gap-2 sm:tw-grid-cols-[1fr_200px] tw-items-center tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
            <label htmlFor={`lab-map-${id}-${row.key}`} className="tw-text-sm">{row.label}</label>
            <Select id={`lab-map-${id}-${row.key}`} disabled={disabled}
              value={current[row.key] || ''}
              onChange={(e) => onChange({ ...current, [row.key]: e.target.value })}>
              <option value="">Choose…</option>
              {(input.options || []).map((opt) => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </Select>
          </div>
        ))}
      </fieldset>
    );
  }

  if (type === 'ordering') {
    const items = input.items || [];
    const byId = Object.fromEntries(items.map((it) => [it.id, it]));
    const order = Array.isArray(value) && value.length === items.length
      ? value : items.map((it) => it.id);
    const move = (idx, dir) => {
      const target = idx + dir;
      if (target < 0 || target >= order.length) return;
      const next = [...order];
      [next[idx], next[target]] = [next[target], next[idx]];
      onChange(next);
    };
    return (
      <fieldset className="tw-grid tw-gap-2">
        <legend className="tw-text-sm tw-font-semibold tw-mb-1">{label}</legend>
        {hint && <p className="tw-text-xs tw-text-muted">{hint}</p>}
        <ol className="tw-grid tw-gap-2">
          {order.map((itemId, idx) => (
            <li key={itemId}
              className="tw-flex tw-items-center tw-gap-3 tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
              <span className="tw-flex tw-items-center tw-justify-center tw-w-7 tw-h-7 tw-rounded-full tw-bg-primaryContainer tw-text-white tw-text-xs tw-font-bold tw-shrink-0">
                {idx + 1}
              </span>
              <span className="tw-text-sm tw-flex-1">{byId[itemId]?.label || itemId}</span>
              <div className="tw-flex tw-gap-1">
                <button type="button" disabled={disabled || idx === 0}
                  aria-label={`Move ${byId[itemId]?.label || itemId} up`}
                  onClick={() => move(idx, -1)}
                  className="tw-min-w-[36px] tw-min-h-[36px] tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-text-ink disabled:tw-opacity-40">
                  <i className="bi bi-arrow-up" aria-hidden="true" />
                </button>
                <button type="button" disabled={disabled || idx === order.length - 1}
                  aria-label={`Move ${byId[itemId]?.label || itemId} down`}
                  onClick={() => move(idx, 1)}
                  className="tw-min-w-[36px] tw-min-h-[36px] tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-text-ink disabled:tw-opacity-40">
                  <i className="bi bi-arrow-down" aria-hidden="true" />
                </button>
              </div>
            </li>
          ))}
        </ol>
      </fieldset>
    );
  }

  if (type === 'allocation') {
    const current = value && typeof value === 'object' ? value : (input.defaults || {});
    const target = input.target ?? 100;
    const total = Math.round(
      Object.values(current).reduce((sum, v) => sum + (Number.isFinite(Number(v)) ? Number(v) : 0), 0) * 10,
    ) / 10;
    const ok = Math.abs(total - target) <= 1;
    return (
      <fieldset className="tw-grid tw-gap-3">
        <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
          <legend className="tw-text-sm tw-font-semibold tw-flex-1">{label}</legend>
          <Chip icon={ok ? 'bi-check-circle-fill' : 'bi-exclamation-circle'}
            tone={ok ? 'tw-text-success tw-border-outlineVariant' : 'tw-text-error tw-border-error'}>
            Total {total}% / {target}%
          </Chip>
        </div>
        {hint && <p className="tw-text-xs tw-text-muted">{hint}</p>}
        {(input.channels || []).map((ch) => {
          const val = Number(current[ch.key] ?? 0);
          return (
            <div key={ch.key}
              className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3 tw-grid tw-gap-2">
              <div className="tw-flex tw-justify-between tw-items-center tw-text-sm">
                <label htmlFor={`lab-alloc-${id}-${ch.key}`} className="tw-font-semibold">{ch.label}</label>
                <span className="tw-font-mono tw-tabular-nums">{val}%</span>
              </div>
              <input id={`lab-alloc-${id}-${ch.key}`} type="range" min={0} max={100} step={5}
                value={val} disabled={disabled}
                onChange={(e) => onChange({ ...current, [ch.key]: Number(e.target.value) })}
                className="tw-w-full tw-accent-blue-600" />
            </div>
          );
        })}
      </fieldset>
    );
  }

  return null;
}

function LivePreviewPanel({ preview, loading }) {
  if (!preview) return null;
  const metrics = Array.isArray(preview.metrics) ? preview.metrics : [];
  const card = preview.previewCard || {};
  const liveChecks = Array.isArray(preview.liveChecks) ? preview.liveChecks : [];

  const toneClass = (tone) => (
    tone === 'good' ? 'tw-text-success'
      : tone === 'bad' ? 'tw-text-error'
        : tone === 'warn' ? 'tw-text-gold' : 'tw-text-ink'
  );

  return (
    <GlassCard aria-label="Live simulated results" className="tw-grid tw-gap-4">
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
        <h2 className="tw-font-display tw-text-lg tw-font-bold tw-flex-1">
          <i className="bi bi-activity tw-text-primary tw-mr-1.5" aria-hidden="true" />
          Live Simulated Results
        </h2>
        <SimulatedDataBadge />
      </div>
      {loading && <p className="tw-text-xs tw-text-muted">Updating simulation…</p>}

      {metrics.length > 0 && (
        <div className="tw-grid tw-grid-cols-2 tw-gap-2.5">
          {metrics.map((m) => (
            <div key={m.key} className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
              <p className={`tw-font-mono tw-text-lg tw-font-bold tw-tabular-nums ${toneClass(m.tone)}`}>
                {m.value}
              </p>
              <p className="tw-text-xs tw-text-muted">{m.label}</p>
            </div>
          ))}
        </div>
      )}

      {card.type === 'serp' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5" aria-label="Simulated Google SERP preview">
          <p className="tw-text-xs tw-text-muted tw-mb-1">Simulated Google Search Preview</p>
          <p className="tw-text-xs tw-text-success tw-truncate">{card.url}</p>
          <p className="tw-text-base tw-font-semibold tw-text-primary tw-mt-0.5">{card.title}</p>
          <p className="tw-text-xs tw-text-muted tw-mt-1">{card.meta}</p>
          <p className="tw-text-xs tw-text-muted tw-mt-2 tw-pt-2 tw-border-t tw-border-solid tw-border-outlineVariant">
            H1: <span className="tw-text-ink tw-font-semibold">{card.h1}</span> · FAQ: {card.faqWords} words
          </p>
        </div>
      )}

      {card.type === 'landing_page' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-4 tw-text-center" aria-label="Simulated landing page hero preview">
          <p className="tw-text-[11px] tw-uppercase tw-tracking-wider tw-text-muted">{card.brand} · Above the fold preview</p>
          <p className="tw-font-display tw-text-lg tw-font-bold tw-mt-2">{card.headline}</p>
          <p className="tw-text-xs tw-text-muted tw-mt-1">{card.subheadline}</p>
          <div className="tw-mt-3">
            <span className="tw-inline-flex tw-px-4 tw-py-2 tw-rounded-lasak tw-bg-primaryContainer tw-text-white tw-text-xs tw-font-semibold">
              {card.cta}
            </span>
          </div>
          <p className="tw-text-xs tw-text-muted tw-mt-3">{card.trust}</p>
        </div>
      )}

      {card.type === 'form_preview' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5">
          <p className="tw-text-xs tw-font-semibold tw-mb-2">{card.offer}</p>
          <div className="tw-grid tw-gap-1.5">
            {(card.fields || []).length === 0 ? (
              <p className="tw-text-xs tw-text-muted">Select form fields to preview…</p>
            ) : (card.fields || []).map((f) => (
              <div key={f} className="tw-rounded tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-px-2.5 tw-py-1.5 tw-text-xs tw-text-muted">
                {f.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
              </div>
            ))}
          </div>
        </div>
      )}

      {card.type === 'audit_gauges' && (
        <div className="tw-grid tw-gap-2.5">
          <ProgressBar percent={card.speed} label="Simulated Mobile PageSpeed"
            tone={card.speed >= 75 ? 'tw-bg-success' : card.speed >= 55 ? 'tw-bg-primary' : 'tw-bg-secondary'} />
          <ProgressBar percent={card.trust} label="Simulated Trust Score"
            tone={card.trust >= 70 ? 'tw-bg-success' : 'tw-bg-primary'} />
        </div>
      )}

      {card.type === 'allocation' && Array.isArray(card.bars) && (
        <div className="tw-grid tw-gap-2">
          {card.bars.map((b) => (
            <ProgressBar key={b.key} percent={b.pct}
              label={`${b.label} (₹${Number(b.spend || 0).toLocaleString()})`} />
          ))}
        </div>
      )}

      {card.type === 'funnel' && Array.isArray(card.stages) && (
        <div className="tw-grid tw-gap-2">
          {card.stages.map((st, idx) => (
            <ProgressBar key={st.label} percent={[100, 42, 16, 6][idx] || 10}
              label={`${st.label}: ${st.count.toLocaleString()}`} />
          ))}
        </div>
      )}

      {card.type === 'content_calendar' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-2.5" aria-label="Simulated content calendar preview">
          <div className="tw-flex tw-items-center tw-justify-between tw-gap-2">
            <p className="tw-text-xs tw-font-semibold tw-text-muted">
              {card.mode === 'pillars' ? 'Simulated Pillar Mix Preview' : 'Simulated Weekly Calendar Preview'}
            </p>
            <span className="tw-text-[11px] tw-text-muted">{card.brand}</span>
          </div>
          {card.theme && <p className="tw-text-xs tw-font-semibold tw-text-ink">{card.theme}</p>}
          {Array.isArray(card.slots) && card.slots.length > 0 && (
            <div className="tw-grid tw-gap-1.5">
              {card.slots.map((slot) => (
                <div key={slot.day} className="tw-flex tw-items-center tw-justify-between tw-gap-2 tw-rounded tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-px-2.5 tw-py-1.5 tw-text-xs">
                  <span className="tw-font-semibold tw-text-ink">{slot.day}</span>
                  <span className={slot.filled ? 'tw-text-primary tw-font-medium' : 'tw-text-muted'}>{slot.value}</span>
                </div>
              ))}
            </div>
          )}
          {Array.isArray(card.pillars) && card.pillars.length > 0 && (
            <div className="tw-grid tw-gap-2">
              {card.pillars.map((p) => (
                <ProgressBar key={p.key} percent={p.pct} label={`${p.label} (${p.pct}%)`} />
              ))}
            </div>
          )}
          {Array.isArray(card.hashtags) && card.hashtags.length > 0 && (
            <p className="tw-flex tw-flex-wrap tw-gap-1 tw-pt-1">
              {card.hashtags.map((tag) => (
                <span key={tag} className="tw-text-[11px] tw-px-2 tw-py-0.5 tw-rounded-full tw-bg-container tw-border tw-border-solid tw-border-outlineVariant tw-text-primary">
                  {tag}
                </span>
              ))}
            </p>
          )}
        </div>
      )}

      {card.type === 'social_reel' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-2.5" aria-label="Simulated social reel preview">
          <div className="tw-flex tw-items-center tw-justify-between tw-text-xs">
            <span className="tw-font-semibold tw-text-ink">
              <i className="bi bi-camera-reels tw-text-primary tw-mr-1" aria-hidden="true" />
              {card.handle}
            </span>
            <span className="tw-text-[11px] tw-text-muted">9:16 Reel Preview</span>
          </div>
          <div className="tw-rounded-lasak tw-bg-slate-900 tw-text-white tw-p-3.5 tw-grid tw-gap-2">
            <span className="tw-inline-flex tw-w-fit tw-px-2 tw-py-0.5 tw-rounded tw-bg-amber-400 tw-text-slate-950 tw-text-[10px] tw-font-bold tw-uppercase">
              0–3s Hook
            </span>
            <p className="tw-font-display tw-text-sm tw-font-bold tw-leading-snug">{card.hook}</p>
            <p className="tw-text-xs tw-text-slate-200 tw-leading-relaxed">{card.body}</p>
            <div className="tw-pt-1 tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2">
              <span className="tw-inline-flex tw-px-2.5 tw-py-1 tw-rounded tw-bg-primaryContainer tw-text-white tw-text-[11px] tw-font-semibold">
                {card.cta}
              </span>
              {card.hasCaptions && (
                <span className="tw-text-[10px] tw-px-1.5 tw-py-0.5 tw-rounded tw-bg-white/15 tw-text-white">CC On</span>
              )}
            </div>
          </div>
          <p className="tw-text-xs tw-text-muted">{card.caption}</p>
          {Array.isArray(card.hashtags) && card.hashtags.length > 0 && (
            <p className="tw-text-[11px] tw-text-primary">{card.hashtags.join(' ')}</p>
          )}
        </div>
      )}

      {card.type === 'search_ad' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-1.5" aria-label="Simulated Google search ad preview">
          <div className="tw-flex tw-items-center tw-justify-between tw-gap-2">
            <span className="tw-text-[11px] tw-font-bold tw-text-ink">Sponsored</span>
            <span className="tw-text-[11px] tw-text-muted">Ad strength: {card.adStrength}</span>
          </div>
          <p className="tw-text-xs tw-text-success tw-truncate">{card.url}</p>
          <p className="tw-text-sm tw-font-semibold tw-text-primary tw-leading-snug">
            {(card.headlines || []).slice(0, 3).map((h) => h.text).join(' | ')}
          </p>
          {(card.headlines || []).length > 3 && (
            <p className="tw-text-[11px] tw-text-muted">
              +{card.headlines.length - 3} more headlines rotate in
              combinations{(card.headlines || []).some((h) => h.pinned)
                ? ' · pinned headlines always lead' : ''}
            </p>
          )}
          {(card.descriptions || []).slice(0, 2).map((d, idx) => (
            <p key={idx} className="tw-text-xs tw-text-muted tw-leading-snug">{d.text}</p>
          ))}
          {Array.isArray(card.assets) && card.assets.length > 0 && (
            <div className="tw-flex tw-flex-wrap tw-gap-1.5 tw-pt-1.5 tw-border-t tw-border-solid tw-border-outlineVariant">
              {card.assets.map((asset) => (
                <span key={asset} className="tw-text-[11px] tw-text-primary tw-underline">{asset}</span>
              ))}
            </div>
          )}
          <div className="tw-flex tw-flex-wrap tw-gap-x-3 tw-gap-y-1 tw-pt-1 tw-text-[11px] tw-text-muted tw-font-mono">
            {(card.headlines || []).filter((h) => h.len > 0).map((h, i) => (
              <span key={`hl-${i}`} className={h.ok ? 'tw-text-success' : 'tw-text-error'}>
                H{i + 1}: {h.len}/30
              </span>
            ))}
            {(card.descriptions || []).filter((d) => d.len > 0).map((d, i) => (
              <span key={`dl-${i}`} className={d.ok ? 'tw-text-success' : 'tw-text-error'}>
                D{i + 1}: {d.len}/90
              </span>
            ))}
          </div>
        </div>
      )}

      {card.type === 'meta_ad' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-2.5" aria-label="Simulated Meta feed ad preview">
          <div className="tw-flex tw-items-center tw-gap-2">
            <span className="tw-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-full tw-bg-primaryContainer tw-text-white tw-text-xs tw-font-bold">
              {String(card.brand || 'B').slice(0, 1).toUpperCase()}
            </span>
            <div className="tw-flex-1 tw-min-w-0">
              <p className="tw-text-xs tw-font-semibold tw-text-ink tw-truncate">{card.brand}</p>
              <p className="tw-text-[11px] tw-text-muted">Sponsored · {card.format}</p>
            </div>
            <span className="tw-text-[10px] tw-px-2 tw-py-0.5 tw-rounded-full tw-border tw-border-solid tw-border-outlineVariant tw-text-muted">
              {card.handle}
            </span>
          </div>
          <p className="tw-text-xs tw-text-ink tw-leading-relaxed">{card.primaryText}</p>
          <div className="tw-rounded tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-p-3 tw-flex tw-items-center tw-justify-between tw-gap-2">
            <div className="tw-min-w-0">
              <p className="tw-text-[10px] tw-uppercase tw-tracking-wider tw-text-muted">Meta Feed &amp; Reels Preview</p>
              <p className="tw-text-xs tw-font-bold tw-text-ink tw-truncate">{card.headline}</p>
            </div>
            <span className="tw-inline-flex tw-px-2.5 tw-py-1 tw-rounded tw-bg-primaryContainer tw-text-white tw-text-[11px] tw-font-semibold tw-shrink-0">
              {card.cta}
            </span>
          </div>
          {Array.isArray(card.bars) && card.bars.length > 0 && (
            <div className="tw-grid tw-gap-2 tw-pt-1">
              {card.bars.map((b) => (
                <ProgressBar key={b.key} percent={b.pct}
                  label={`${b.label} (₹${Number(b.spend || 0).toLocaleString()})`} />
              ))}
            </div>
          )}
          {Array.isArray(card.placements) && card.placements.length > 0 && (
            <p className="tw-flex tw-flex-wrap tw-gap-1">
              {card.placements.map((p) => (
                <span key={p} className="tw-text-[10px] tw-px-2 tw-py-0.5 tw-rounded-full tw-bg-container tw-border tw-border-solid tw-border-outlineVariant tw-text-muted">
                  {p}
                </span>
              ))}
            </p>
          )}
        </div>
      )}

      {card.type === 'email_seq' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-2.5" aria-label="Simulated email and WhatsApp sequence preview">
          <div className="tw-rounded tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-p-3 tw-grid tw-gap-1">
            <div className="tw-flex tw-items-center tw-justify-between tw-gap-2 tw-text-[11px] tw-text-muted">
              <span className="tw-truncate">
                <i className="bi bi-envelope tw-text-primary tw-mr-1" aria-hidden="true" />
                {card.sender}
              </span>
              <span>Inbox preview</span>
            </div>
            <p className="tw-text-xs tw-font-bold tw-text-ink">{card.subject}</p>
            <p className="tw-text-[11px] tw-text-muted tw-leading-snug">{card.preheader}</p>
          </div>
          {Array.isArray(card.steps) && card.steps.length > 0 && (
            <div className="tw-grid tw-gap-1">
              <p className="tw-text-[11px] tw-font-semibold tw-text-muted">Sequence timeline</p>
              <div className="tw-flex tw-flex-wrap tw-gap-1">
                {card.steps.map((st, idx) => (
                  <span key={`${st}-${idx}`} className="tw-text-[10px] tw-px-2 tw-py-0.5 tw-rounded-full tw-bg-container tw-border tw-border-solid tw-border-outlineVariant tw-text-ink">
                    {idx + 1}. {st}
                  </span>
                ))}
              </div>
            </div>
          )}
          {card.whatsapp && (
            <div className="tw-rounded tw-border tw-border-solid tw-border-outlineVariant tw-bg-emerald-50/70 tw-p-2.5 tw-grid tw-gap-1">
              <div className="tw-flex tw-items-center tw-justify-between tw-text-[10px]">
                <span className="tw-font-semibold tw-text-emerald-800">
                  <i className="bi bi-whatsapp tw-mr-1" aria-hidden="true" />WhatsApp Broadcast Preview
                </span>
                <span className={card.hasOptOut ? 'tw-text-success tw-font-semibold' : 'tw-text-error tw-font-semibold'}>
                  {card.hasOptOut ? 'Opt-out detected' : 'Missing opt-out'}
                </span>
              </div>
              <p className="tw-text-xs tw-text-slate-800 tw-leading-snug">{card.whatsapp}</p>
            </div>
          )}
          {Array.isArray(card.bars) && card.bars.length > 0 && (
            <div className="tw-grid tw-gap-2 tw-pt-1">
              {card.bars.map((b) => (
                <ProgressBar key={b.key} percent={b.pct} label={`${b.label} (${b.pct}%)`} />
              ))}
            </div>
          )}
        </div>
      )}

      {card.type === 'ga4_funnel' && (
        <div className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-2.5" aria-label="Simulated GA4 analytics preview">
          <div className="tw-flex tw-items-center tw-justify-between tw-gap-2">
            <p className="tw-text-xs tw-font-semibold tw-text-muted">
              <i className="bi bi-bar-chart-line tw-text-primary tw-mr-1" aria-hidden="true" />
              {card.mode === 'utm' ? 'Simulated UTM Link Builder'
                : card.mode === 'events' ? 'Simulated GA4 Event Tag'
                  : 'Simulated GA4 Funnel / Report Bars'}
            </p>
            <span className="tw-text-[11px] tw-text-muted">{card.brand}</span>
          </div>
          {card.utmUrl && (
            <div className="tw-rounded tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-p-2.5">
              <p className={`tw-font-mono tw-text-[11px] tw-break-all ${card.hasSpaces ? 'tw-text-error' : 'tw-text-primary'}`}>
                {card.utmUrl}
              </p>
              {card.hasSpaces && (
                <p className="tw-text-[11px] tw-text-error tw-mt-1">Spaces detected — replace with underscores or hyphens.</p>
              )}
            </div>
          )}
          {card.eventName && (
            <div className="tw-rounded tw-border tw-border-solid tw-border-outlineVariant tw-bg-container tw-p-2.5 tw-font-mono tw-text-[11px] tw-text-ink">
              gtag(&apos;event&apos;, &apos;{card.eventName}&apos;, &#123; {card.eventParam}: &apos;hero&apos; &#125;);
            </div>
          )}
          {Array.isArray(card.stages) && card.stages.length > 0 && (
            <div className="tw-grid tw-gap-2">
              {card.stages.map((st) => (
                <ProgressBar key={st.label} percent={st.pct}
                  label={`${st.label}: ${Number(st.count || 0).toLocaleString()} (${st.pct}%)`} />
              ))}
            </div>
          )}
        </div>
      )}

      {liveChecks.length > 0 && (
        <div className="tw-grid tw-gap-1">
          <p className="tw-text-xs tw-font-semibold tw-text-muted">Live format checks</p>
          {liveChecks.map((ch) => (
            <p key={ch.field} className={`tw-text-xs tw-flex tw-items-center tw-gap-1.5 ${ch.ok ? 'tw-text-success' : 'tw-text-muted'}`}>
              <i className={`bi ${ch.ok ? 'bi-check-circle-fill' : 'bi-circle'}`} aria-hidden="true" />
              {ch.label}
            </p>
          ))}
        </div>
      )}

      <p className="tw-text-[11px] tw-text-muted">
        Simulated practice estimates only — real campaign outcomes vary.
      </p>
    </GlassCard>
  );
}

export default function TopicLab() {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const auto = searchParams.get('auto') === '1';
  const autoAssignmentId = searchParams.get('assignmentId');
  const autoTopicId = searchParams.get('topicId');
  const [state, setState] = useState({ status: 'loading', lab: null, error: null });
  const [inputs, setInputs] = useState({});
  const [preview, setPreview] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [notice, setNotice] = useState(null);
  const [difficulty, setDifficulty] = useState('intermediate');
  const [tutorialStep, setTutorialStep] = useState(0);
  const [tutorialDone, setTutorialDone] = useState(false);
  const debounceRef = useRef(null);
  const startedAtRef = useRef(new Date().toISOString());

  const loadLab = () => {
    setState({ status: 'loading', lab: null, error: null });
    getLab(slug)
      .then((res) => {
        const lab = res.lab;
        setState({ status: 'ready', lab, error: null });
        const latest = lab.attempts?.[0]?.submission;
        setInputs(latest && Object.keys(latest).length ? latest : (lab.defaultInputs || {}));
        getLabDraft(lab.slug).then((r) => {
          if (r.draft?.answers && Object.keys(r.draft.answers).length) {
            setInputs(r.draft.answers);
            if (r.draft.difficulty) setDifficulty(r.draft.difficulty);
            setNotice({ tone: 'info', message: 'Saved draft restored — continue where you left off.' });
          }
        }).catch(() => {});
        setPreview(lab.initialPreview || null);
      })
      .catch((err) => setState({ status: 'error', lab: null, error: err }));
  };

  useEffect(() => {
    startedAtRef.current = new Date().toISOString();
    setResult(null);
    setNotice(null);
    loadLab();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [slug]);

  useEffect(() => {
    if (state.status !== 'ready' || !state.lab) return undefined;
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => {
      setPreviewLoading(true);
      previewLab(state.lab.slug, inputs)
        .then((p) => setPreview(p))
        .catch(() => { /* keep previous preview */ })
        .finally(() => setPreviewLoading(false));
    }, 350);
    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, [inputs, state.status, state.lab]);

  const filledCount = useMemo(() => {
    const schema = state.lab?.inputsSchema || [];
    return schema.filter((inp) => isFilled(inputs[inp.id])).length;
  }, [state.lab, inputs]);

  // Generic avatar tutorial (owner): in auto mode the student's
  // avatar teaches every lab step in a speech bubble - "click
  // here / type this" - spotlighting each input, then submit.
  const tutorialSteps = useMemo(() => {
    const schema = state.lab?.inputsSchema || [];
    const verb = (inp) => {
      if (inp.type === 'text' || inp.type === 'textarea') return `Type here: ${inp.label}.${inp.placeholder ? ` For example: ${inp.placeholder}` : ''}`;
      if (inp.type === 'number') return `Type a number here: ${inp.label}.`;
      if (inp.type === 'allocation') return `Drag the sliders here: ${inp.label}. Make the total 100%.`;
      if (inp.type === 'ordering') return `Use the up/down arrows here to put these in order: ${inp.label}.`;
      if (inp.type === 'mapping') return `Click each dropdown here and choose: ${inp.label}.`;
      return `Click here and choose: ${inp.label}.`;
    };
    return [
      ...schema.map((inp) => ({
        id: `lab-${inp.id}`, targetId: `lab-input-${inp.id}`,
        instruction: verb(inp), inputId: inp.id, inputType: inp.type,
        rowCount: (inp.rows || []).length,
        hints: [inp.hint || 'Use the client brief above - there is no single perfect answer, just your best decision.'],
      })),
      { id: 'lab-submit', targetId: 'lab-submit',
        instruction: 'Great work! Now click "Submit & score lab" here. Then your assignment simulator opens automatically.',
        inputId: null, hints: ['Submitting scores your practice on the server.'] },
    ];
  }, [state.lab]);

  const validateTutorial = (step) => {
    if (!step) return { ok: false };
    if (step.inputId == null) return { ok: Boolean(result) };
    const val = inputs[step.inputId];
    const ok = step.inputType === 'mapping'
      ? Object.values(val || {}).filter(Boolean).length >= (step.rowCount || 1)
      : step.inputType === 'allocation'
        ? Math.abs(Object.values(val || {}).reduce((a, b) => a + (Number(b) || 0), 0) - 100) <= 1
        : isFilled(val);
    return { ok, attempted: !ok,
      message: ok ? '' : 'Fill this highlighted part first, then I will take you to the next step.' };
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting || !state.lab) return;
    setSubmitting(true);
    setNotice(null);
    try {
      const res = await submitLabAttempt(state.lab.slug, inputs, difficulty, startedAtRef.current);
      setResult(res);
      if (res.attempt?.simulatedMetrics) setPreview(res.attempt.simulatedMetrics);
      // Update local lab stats & attempt history
      setState((prev) => ({
        ...prev,
        lab: prev.lab ? {
          ...prev.lab,
          bestScore: res.bestScore,
          xpEarned: res.xpEarnedTotal,
          attemptsCount: res.attemptsCount,
          completed: res.completed,
          attempts: [res.attempt, ...(prev.lab.attempts || [])].slice(0, 10),
        } : prev.lab,
      }));
      if (auto && autoAssignmentId && autoTopicId) {
        // Automated journey: practice attempt recorded on the
        // server -> back to the topic, which auto-opens the
        // assignment simulator. Brief pause so the score shows.
        setTimeout(() => navigate(
          `/assignments/${autoAssignmentId}/topics/${autoTopicId}?auto=1`,
        ), 1500);
      }
      setNotice({
        tone: res.attempt.passed ? 'success' : 'info',
        message: res.xpAwarded > 0
          ? `Scored ${res.attempt.score}% — +${res.xpAwarded} XP awarded (${res.xpEarnedTotal}/${res.xpMax} XP earned on this lab).`
          : `Scored ${res.attempt.score}% — no extra XP awarded (beat your best score of ${res.bestScore}% to earn more XP).`,
      });
    } catch (err) {
      setNotice({ tone: 'error', message: err?.message || 'Could not submit lab attempt.' });
    } finally {
      setSubmitting(false);
    }
  };

  if (state.status === 'loading') {
    return <AppShell><LoadingSkeleton rows={4} label="Loading topic lab" /></AppShell>;
  }
  if (state.status === 'error') {
    return (
      <AppShell>
        <ErrorState
          title={state.error?.status === 403 ? 'Lab locked' : 'Could not load lab'}
          message={state.error?.message}
          onRetry={state.error?.status === 403 ? undefined : loadLab}
        />
        <div className="tw-mt-4 tw-flex tw-gap-2">
          <Button to="/simulations" variant="ghost">Back to simulations &amp; labs</Button>
          <Button to="/map" variant="ghost">World Map</Button>
        </div>
      </AppShell>
    );
  }

  const lab = state.lab;
  const meta = TYPE_META[lab.labType] || { label: 'Hands-on Lab', icon: 'bi-flask' };
  const schema = lab.inputsSchema || [];
  const attempts = lab.attempts || [];

  return (
    <AppShell>
      <p className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-mb-3 tw-text-sm">
        <Link to={`/learn/${lab.moduleId}?topicId=${encodeURIComponent(lab.topicId)}`} className="tw-font-semibold tw-text-primary">
          <i className="bi bi-arrow-left tw-mr-1" aria-hidden="true" />Module {lab.moduleCode}: {lab.topicTitle}
        </Link>
        <span className="tw-text-muted">·</span>
        <Link to="/simulations" className="tw-text-muted hover:tw-text-primary">All labs &amp; simulations</Link>
      </p>

      <div className="tw-flex tw-flex-wrap tw-items-start tw-gap-3 tw-mb-5">
        <div className="tw-flex-1 tw-min-w-[240px]">
          <p className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-mb-2">
            <Chip icon={meta.icon}>{meta.label}</Chip>
            <Chip icon="bi-clock">{lab.estimatedMinutes} min</Chip>
            <Chip icon="bi-stars">{lab.xpEarned}/{lab.xpReward} XP</Chip>
            {lab.bestScore != null && <Chip icon="bi-trophy">Best {lab.bestScore}%</Chip>}
            <StatusChip status={lab.completed ? 'passed' : 'available'} />
            <Chip icon="bi-pencil">Draft</Chip>
          </p>
          <h1 className="tw-font-display tw-text-3xl sm:tw-text-4xl tw-font-bold">{lab.title}</h1>
        </div>
        <SimulatedDataBadge />
      </div>

      <PracticeBrandCard brand={lab.practiceBrand} compact onSaved={() => loadLab()} />

      {notice && <div className="tw-mb-4"><Notice tone={notice.tone}>{notice.message}</Notice></div>}

      <div className="tw-grid tw-gap-4 lg:tw-grid-cols-[1fr_360px] tw-items-start">
        <div className="tw-grid tw-gap-4">
          {lab.workspace?.clientBrief && (
            <GlassCard aria-label="Client brief">
              <h2 className="tw-font-display tw-text-lg tw-font-bold tw-mb-2">
                <i className="bi bi-briefcase tw-text-primary tw-mr-1.5" aria-hidden="true" />Client Brief
              </h2>
              <div className="tw-grid tw-gap-2 sm:tw-grid-cols-2 tw-text-sm">
                <p><span className="tw-text-muted">Business:</span> <strong>{lab.workspace.clientBrief.business}</strong> ({lab.workspace.clientBrief.businessType}, {lab.workspace.clientBrief.city})</p>
                <p><span className="tw-text-muted">Audience:</span> {lab.workspace.clientBrief.audience}</p>
                {lab.workspace.clientBrief.offer && <p><span className="tw-text-muted">Offer:</span> {lab.workspace.clientBrief.offer}</p>}
                <p><span className="tw-text-muted">Topic:</span> {lab.workspace.clientBrief.topicTitle}</p>
              </div>
              <p className="tw-text-sm tw-mt-3 tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
                <span className="tw-font-semibold">Objective:</span> {lab.workspace.clientBrief.objective}
              </p>
            </GlassCard>
          )}

          {(result?.hints?.length > 0 || lab.hints?.length > 0) && !result?.attempt?.passed && (
            <GlassCard aria-label="Retry hints">
              <h2 className="tw-font-display tw-text-lg tw-font-bold tw-mb-2">
                <i className="bi bi-lightbulb tw-text-gold tw-mr-1.5" aria-hidden="true" />Hints for your retry
              </h2>
              <ul className="tw-grid tw-gap-1.5">
                {(result?.hints?.length ? result.hints : lab.hints).map((h, i) => (
                  <li key={i} className="tw-text-sm tw-text-muted">
                    {h.criterion && <strong className="tw-text-ink">{h.criterion}: </strong>}{h.hint}
                  </li>
                ))}
              </ul>
            </GlassCard>
          )}

          <GlassCard aria-label="Scenario brief">
            <h2 className="tw-font-display tw-text-xl tw-font-bold tw-mb-2">Scenario Brief</h2>
            <p className="tw-text-sm tw-text-muted">{lab.scenarioBrief}</p>

            {Array.isArray(lab.businessContext?.items) && lab.businessContext.items.length > 0 && (
              <div className="tw-mt-4">
                <p className="tw-text-xs tw-font-semibold tw-text-muted tw-mb-2">
                  {lab.businessContext.note || 'Simulated business data'}
                </p>
                <div className="tw-grid tw-gap-2 sm:tw-grid-cols-2">
                  {lab.businessContext.items.map((item, idx) => (
                    <div key={idx} className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
                      <p className="tw-text-xs tw-text-muted">{item.label}</p>
                      <p className="tw-text-sm tw-font-semibold tw-mt-0.5">{item.value}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {Array.isArray(lab.guideSubtopics) && lab.guideSubtopics.length > 0 && (
              <p className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mt-4">
                {lab.guideSubtopics.map((s) => (
                  <Chip key={s} icon="bi-journal-bookmark">{s}</Chip>
                ))}
              </p>
            )}

            {lab.businessContext?.capstonePath && (
              <div className="tw-mt-4 tw-pt-3 tw-border-t tw-border-solid tw-border-outlineVariant tw-flex tw-flex-wrap tw-items-center tw-gap-2">
                <span className="tw-text-xs tw-text-muted tw-flex-1">
                  Ready for the full multi-step simulation after completing this topic lab?
                </span>
                <Button to={lab.businessContext.capstonePath} variant="ghost">
                  <i className="bi bi-rocket-takeoff" aria-hidden="true" />
                  {lab.businessContext.capstoneLabel || 'Open module capstone simulator'}
                </Button>
              </div>
            )}
          </GlassCard>

          <GlassCard aria-label="Ordered tasks">
            <div className="tw-flex tw-items-center tw-gap-2 tw-mb-3">
              <h2 className="tw-font-display tw-text-lg tw-font-bold tw-flex-1">Task Steps</h2>
              <span className="tw-text-xs tw-font-mono tw-text-muted">{filledCount}/{schema.length} inputs filled</span>
            </div>
            <ol className="tw-grid tw-gap-2">
              {(lab.tasks || []).map((task, idx) => {
                const done = schema.length > 0
                  && filledCount >= Math.ceil(((idx + 1) / (lab.tasks.length || 1)) * schema.length);
                return (
                <li key={idx} className="tw-flex tw-items-start tw-gap-2.5 tw-text-sm tw-text-muted">
                  <span className={`tw-flex tw-items-center tw-justify-center tw-w-6 tw-h-6 tw-rounded-full tw-text-xs tw-font-bold tw-shrink-0 ${done ? 'tw-bg-success tw-text-white' : 'tw-bg-containerHigh tw-text-primary'}`}>
                    {done ? <i className="bi bi-check" aria-hidden="true" /> : idx + 1}
                  </span>
                  <span className={done ? 'tw-text-ink' : ''}>{task}</span>
                  <span className="tw-ml-auto tw-text-xs">{done ? 'Done' : 'Pending'}</span>
                </li>
                );
              })}
            </ol>
            {(lab.workspace?.inputChecklist || []).length > 0 && (
              <ul className="tw-grid tw-gap-1.5 tw-mt-4 tw-pt-3 tw-border-t tw-border-solid tw-border-outlineVariant" aria-label="Input checklist">
                {lab.workspace.inputChecklist.map((item) => {
                  const done = isFilled(inputs[item.id]);
                  return (
                    <li key={item.id} className={`tw-text-xs tw-flex tw-items-center tw-gap-1.5 ${done ? 'tw-text-success' : 'tw-text-muted'}`}>
                      <i className={`bi ${done ? 'bi-check-circle-fill' : 'bi-circle'}`} aria-hidden="true" />
                      {item.label}
                    </li>
                  );
                })}
              </ul>
            )}
          </GlassCard>

          <GlassCard aria-label="Lab workspace">
            <form onSubmit={handleSubmit} className="tw-grid tw-gap-5">
              <h2 className="tw-font-display tw-text-xl tw-font-bold">Your Work</h2>
              {schema.map((inp) => (
                <div key={inp.id} data-tutorial-id={`lab-input-${inp.id}`}>
                <LabInputControl
                  input={inp}
                  value={inputs[inp.id]}
                  disabled={submitting}
                  onChange={(next) => setInputs((prev) => ({ ...prev, [inp.id]: next }))}
                />
                </div>
              ))}
              <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-pt-2">
                <label className="tw-text-sm tw-font-semibold">Difficulty
                  <select aria-label="Lab difficulty" value={difficulty}
                    onChange={(e) => setDifficulty(e.target.value)}
                    className="tw-ml-2 tw-min-h-[44px] tw-px-2 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant">
                    <option value="beginner">Beginner (pass 60%)</option>
                    <option value="intermediate">Intermediate (pass 70%)</option>
                    <option value="advanced">Advanced (pass 80%)</option>
                    <option value="professional">Professional (pass 90%)</option>
                  </select>
                </label>
                <Button type="button" variant="ghost" onClick={async () => {
                  try { await saveLabDraft(state.lab.slug, inputs, difficulty);
                    setNotice({ tone: 'success', message: 'Progress saved — resume anytime.' });
                  } catch (err) { setNotice({ tone: 'error', message: err?.message || 'Could not save draft.' }); }
                }}>Save progress</Button>
                <span data-tutorial-id="lab-submit" className="tw-inline-flex">
                <Button type="submit" disabled={submitting}>
                  <i className={`bi ${submitting ? 'bi-arrow-repeat tw-animate-spin' : 'bi-send-check'}`} aria-hidden="true" />
                  {submitting ? 'Scoring…' : result ? 'Resubmit to improve score' : 'Submit & score lab'}
                </Button>
                </span>
                <span className="tw-text-xs tw-text-muted">
                  Pass mark: {lab.passingScore}% · XP awards improvement delta only (max {lab.xpReward} XP)
                </span>
              </div>
            </form>
          </GlassCard>

          {result && (
            <GlassCard aria-label="Rubric breakdown">
              <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-mb-4">
                <div className="tw-flex-1">
                  <p className="tw-text-xs tw-text-muted">Latest scored attempt</p>
                  <h2 className="tw-font-display tw-text-2xl tw-font-bold tw-tabular-nums">
                    {result.attempt.score}% — {result.attempt.passed ? 'Passed' : 'Keep iterating'}
                  </h2>
                </div>
                <Chip icon="bi-stars" tone={result.xpAwarded > 0 ? 'tw-text-success tw-border-outlineVariant' : 'tw-text-muted tw-border-outlineVariant'}>
                  {result.xpAwarded > 0 ? `+${result.xpAwarded} XP` : '+0 XP (no improvement over best)'}
                </Chip>
              </div>
              <div className="tw-grid tw-gap-3">
                {(result.attempt.rubric || []).map((crit) => (
                  <div key={crit.key} className="tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
                    <ProgressBar
                      percent={crit.percent}
                      label={`${crit.label} (${crit.score}/${crit.max})`}
                      tone={crit.percent >= 80 ? 'tw-bg-success' : crit.percent >= 50 ? 'tw-bg-primary' : 'tw-bg-secondary'}
                    />
                    {crit.feedback && <p className="tw-text-xs tw-text-muted tw-mt-1.5">{crit.feedback}</p>}
                  </div>
                ))}
              </div>
              {Array.isArray(result.attempt.feedback) && result.attempt.feedback.length > 0 && (
                <div className="tw-mt-4">
                  <h3 className="tw-font-display tw-font-bold tw-text-sm tw-mb-2">Actionable feedback to improve</h3>
                  <ul className="tw-grid tw-gap-1.5">
                    {result.attempt.feedback.map((tip, idx) => (
                      <li key={idx} className="tw-text-sm tw-text-muted tw-flex tw-gap-2">
                        <i className="bi bi-lightbulb tw-text-gold tw-mt-0.5" aria-hidden="true" />
                        <span>{tip}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {result.attempt.evaluation && (
                <div className="tw-grid tw-gap-4 tw-mt-4 md:tw-grid-cols-3">
                  <div>
                    <h3 className="tw-font-display tw-font-bold tw-text-sm tw-mb-2 tw-text-success">Correct actions</h3>
                    {(result.attempt.evaluation.correctActions || []).length === 0
                      ? <p className="tw-text-xs tw-text-muted">None yet — use the hints and retry.</p>
                      : <ul className="tw-grid tw-gap-1.5">{result.attempt.evaluation.correctActions.map((c, i) => (
                          <li key={i} className="tw-text-xs tw-text-muted"><strong className="tw-text-ink">{c.criterion}:</strong> {c.detail}</li>))}</ul>}
                  </div>
                  <div>
                    <h3 className="tw-font-display tw-font-bold tw-text-sm tw-mb-2 tw-text-error">Mistakes to fix</h3>
                    {(result.attempt.evaluation.mistakes || []).length === 0
                      ? <p className="tw-text-xs tw-text-muted">No critical mistakes.</p>
                      : <ul className="tw-grid tw-gap-1.5">{result.attempt.evaluation.mistakes.map((m, i) => (
                          <li key={i} className="tw-text-xs tw-text-muted"><strong className="tw-text-ink">{m.criterion}:</strong> {m.explanation}</li>))}</ul>}
                  </div>
                  <div>
                    <h3 className="tw-font-display tw-font-bold tw-text-sm tw-mb-2 tw-text-primary">Improve next</h3>
                    {(result.attempt.evaluation.improvements || []).length === 0
                      ? <p className="tw-text-xs tw-text-muted">Keep this standard.</p>
                      : <ul className="tw-grid tw-gap-1.5">{result.attempt.evaluation.improvements.map((m, i) => (
                          <li key={i} className="tw-text-xs tw-text-muted"><strong className="tw-text-ink">{m.criterion}:</strong> {m.suggestion}</li>))}</ul>}
                  </div>
                </div>
              )}
              {(result.remedial || []).length > 0 && (
                <div className="tw-mt-4 tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3" aria-label="Recommended remedial practice">
                  <h3 className="tw-font-display tw-font-bold tw-text-sm tw-mb-2">Recommended remedial practice</h3>
                  <ul className="tw-grid tw-gap-2">
                    {result.remedial.map((r) => (
                      <li key={r.labSlug + r.kind} className="tw-text-sm">
                        <Link to={r.path} className="tw-font-semibold tw-text-primary">{r.title}</Link>
                        <span className="tw-block tw-text-xs tw-text-muted">{r.reason}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              <div className="tw-mt-4">
                <Button variant="ghost" onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}>
                  <i className="bi bi-arrow-repeat" aria-hidden="true" /> Retry to improve
                </Button>
              </div>
            </GlassCard>
          )}
        </div>

        <aside className="tw-grid tw-gap-4 lg:tw-sticky lg:tw-top-28">
          <LivePreviewPanel preview={preview} loading={previewLoading} />

          {lab.referenceMaterial && (
            <GlassCard aria-label="Reference material">
              <h2 className="tw-font-display tw-text-lg tw-font-bold tw-mb-1">
                <i className="bi bi-journal-bookmark tw-text-primary tw-mr-1.5" aria-hidden="true" />Reference Material
              </h2>
              <p className="tw-text-[11px] tw-text-muted tw-mb-3">{lab.referenceMaterial.label}</p>
              {(lab.referenceMaterial.subtopics || []).length > 0 && (
                <p className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mb-3">
                  {lab.referenceMaterial.subtopics.slice(0, 8).map((s) => <Chip key={s}>{s}</Chip>)}
                </p>
              )}
              {(lab.referenceMaterial.keyTakeaways || []).length > 0 && (
                <>
                  <h3 className="tw-text-sm tw-font-bold tw-mb-1.5">Key takeaways</h3>
                  <ul className="tw-grid tw-gap-1.5 tw-mb-3">
                    {lab.referenceMaterial.keyTakeaways.map((t, i) => (
                      <li key={i} className="tw-text-xs tw-text-muted tw-flex tw-gap-1.5">
                        <i className="bi bi-check2 tw-text-success" aria-hidden="true" /><span>{t}</span>
                      </li>
                    ))}
                  </ul>
                </>
              )}
              {lab.referenceMaterial.aiAgentConnection && (
                <p className="tw-text-xs tw-text-muted"><strong className="tw-text-ink">AI Agent Connection:</strong> {lab.referenceMaterial.aiAgentConnection}</p>
              )}
            </GlassCard>
          )}

          <GlassCard aria-label="Attempt history">
            <h2 className="tw-font-display tw-text-lg tw-font-bold tw-mb-2">Attempt History</h2>
            {attempts.length === 0 ? (
              <p className="tw-text-sm tw-text-muted">No attempts yet. Complete the tasks and submit to see your rubric breakdown and earn XP.</p>
            ) : (
              <ul className="tw-grid tw-gap-2">
                {attempts.map((a) => (
                  <li key={a.id} className="tw-flex tw-items-center tw-gap-2 tw-text-sm tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-px-3 tw-py-2">
                    <span className="tw-font-mono tw-font-bold tw-tabular-nums">{a.score}%</span>
                    <StatusChip status={a.passed ? 'passed' : 'failed'} />
                    {a.xpAwarded > 0 && <span className="tw-text-xs tw-text-success tw-font-semibold">+{a.xpAwarded} XP</span>}
                    <span className="tw-text-xs tw-text-muted tw-ml-auto tw-text-right">
                      {a.submittedAt ? new Date(a.submittedAt).toLocaleDateString() : ''}
                      {a.durationSeconds != null && (
                        <span className="tw-block">{Math.max(1, Math.round(a.durationSeconds / 60))} min</span>
                      )}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </GlassCard>
        </aside>
      </div>
      {auto && !tutorialDone && tutorialSteps.length > 0 && (
        <TutorialOverlay
          steps={tutorialSteps}
          stepIndex={Math.min(tutorialStep, tutorialSteps.length - 1)}
          validate={validateTutorial}
          onAdvance={(i) => {
            if (i + 1 >= tutorialSteps.length) setTutorialDone(true);
            else setTutorialStep(i + 1);
          }}
          onSkip={() => setTutorialDone(true)}
        />
      )}
    </AppShell>
  );
}
