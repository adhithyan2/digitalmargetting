import React, { useId, useMemo, useRef } from 'react';
import {
  Chip,
  Field,
  GlassCard,
  Notice,
  Select,
  TextArea,
  TextInput,
} from '../primitives';

const CATEGORY_META = {
  objective: {
    id: 'objective',
    title: 'Objective & setup',
    shortTitle: 'Objective',
    icon: 'bi-bullseye',
  },
  audience: {
    id: 'audience',
    title: 'Audience & targeting',
    shortTitle: 'Audience',
    icon: 'bi-people',
  },
  budget: {
    id: 'budget',
    title: 'Budget & schedule',
    shortTitle: 'Budget',
    icon: 'bi-wallet2',
  },
  copy: {
    id: 'copy',
    title: 'Ad copy & creative',
    shortTitle: 'Copy',
    icon: 'bi-megaphone',
  },
  other: {
    id: 'other',
    title: 'Additional details',
    shortTitle: 'Other',
    icon: 'bi-sliders',
  },
};

const CATEGORY_ORDER = ['objective', 'audience', 'budget', 'copy', 'other'];

function formatModeLabel(mode) {
  const value = String(mode || 'simulate').trim().toLowerCase();
  if (value === 'readonly') return 'Read-only';
  if (value === 'simulate') return 'Simulate mode';
  return `${value.charAt(0).toUpperCase()}${value.slice(1)} mode`;
}

function classifyField(field) {
  const text = `${field?.id || ''} ${field?.label || ''}`.toLowerCase();
  if (/\b(budget|bid|bidding|spend|cost|daily|lifetime|cpc|cpm|cpa|roas|schedule|duration|pacing|currency|cap)\b|budget|spend|daily_|lifetime_|bid_/.test(text)) {
    return 'budget';
  }
  if (/\b(headline|subhead|copy|caption|body|creative|cta|hook|offer|landing|url|link|hashtag|hashtags|visual|message|media|script|slogan)\b|primary[_\s-]?text|ad[_\s-]?text|post[_\s-]?text|ad[_\s-]?description|display[_\s-]?path|call[_\s-]?to[_\s-]?action/.test(text)) {
    return 'copy';
  }
  if (/\b(audience|target|targeting|location|locations|geo|city|region|country|demographic|demographics|age|gender|interest|interests|segment|keyword|keywords|placement|placements|device|persona|lookalike|retarget|exclude)\b|audience|target_|keyword/.test(text)) {
    return 'audience';
  }
  if (/\b(objective|goal|campaign|platform|channel|format|funnel|kpi|conversion|strategy|name|type|network)\b|objective|campaign|goal|platform|channel/.test(text)) {
    return 'objective';
  }
  if (/\b(title|description|text)\b/.test(text)) {
    return 'copy';
  }
  return 'other';
}

function normalizeOptions(options) {
  if (!Array.isArray(options)) return [];
  return options.map((opt) => {
    if (opt && typeof opt === 'object') {
      const value = opt.value ?? '';
      return { value: String(value), label: opt.label ?? String(value) };
    }
    return { value: String(opt ?? ''), label: String(opt ?? '') };
  });
}

function getRawValue(draft, fieldId) {
  if (!fieldId || !draft || typeof draft !== 'object') return '';
  return draft[fieldId] ?? '';
}

function hasEnteredValue(value) {
  if (value === null || value === undefined) return false;
  if (typeof value === 'number') return Number.isFinite(value);
  return String(value).trim().length > 0;
}

function formatDisplayValue(field, rawValue) {
  if (!hasEnteredValue(rawValue)) return '';
  if (field?.kind === 'select') {
    const options = normalizeOptions(field.options);
    const match = options.find((opt) => opt.value === String(rawValue));
    return match ? match.label : String(rawValue);
  }
  return String(rawValue);
}

function findPreviewField(fields, pattern) {
  return fields.find((field) => {
    const text = `${field?.id || ''} ${field?.label || ''}`.toLowerCase();
    return pattern.test(text);
  }) || null;
}

export default function AdsSimulatorWorkspace({
  config = {},
  draft = {},
  onChange,
  mode = 'simulate',
}) {
  const idPrefix = useId();
  const isReadOnly = mode === 'readonly';

  const safeConfig = config && typeof config === 'object' ? config : {};
  const safeDraft = draft && typeof draft === 'object' ? draft : {};
  const draftRef = useRef(safeDraft);
  draftRef.current = safeDraft;

  const fields = useMemo(
    () => (Array.isArray(safeConfig.fields) ? safeConfig.fields.filter((f) => f && f.id) : []),
    [safeConfig.fields],
  );
  const scenario = safeConfig.scenario && typeof safeConfig.scenario === 'object'
    ? safeConfig.scenario
    : {};
  const title = safeConfig.title || 'Ads Campaign Simulator';
  const modeLabel = formatModeLabel(mode);

  const groupedFields = useMemo(() => {
    const buckets = {
      objective: [],
      audience: [],
      budget: [],
      copy: [],
      other: [],
    };
    fields.forEach((field) => {
      buckets[classifyField(field)].push(field);
    });
    return CATEGORY_ORDER
      .map((key) => ({ ...CATEGORY_META[key], fields: buckets[key] }))
      .filter((group) => group.fields.length > 0);
  }, [fields]);

  const previewSlots = useMemo(() => {
    const headlineField = findPreviewField(
      fields,
      /headline|ad[_\s-]?title|\btitle\b/,
    );
    const bodyField = findPreviewField(
      fields,
      /primary[_\s-]?text|ad[_\s-]?text|post[_\s-]?text|caption|ad[_\s-]?description|\bcopy\b|\bbody\b|\bmessage\b/,
    ) || findPreviewField(fields, /\bdescription\b/);
    const urlField = findPreviewField(
      fields,
      /landing|url|link|display[_\s-]?path/,
    );
    const ctaField = findPreviewField(
      fields,
      /\bcta\b|call[_\s-]?to[_\s-]?action/,
    );
    const platformField = findPreviewField(
      fields,
      /\bplatform\b|\bchannel\b|\bnetwork\b/,
    );
    return {
      headlineField,
      bodyField,
      urlField,
      ctaField,
      platformField,
    };
  }, [fields]);

  const filledCount = fields.reduce(
    (count, field) => (hasEnteredValue(getRawValue(safeDraft, field.id)) ? count + 1 : count),
    0,
  );

  const handleFieldChange = (fieldId, value) => {
    if (isReadOnly || typeof onChange !== 'function') return;
    const next = { ...draftRef.current, [fieldId]: value };
    draftRef.current = next;
    onChange(next);
  };

  const renderControl = (field) => {
    const fieldId = `${idPrefix}-field-${field.id}`;
    const helpId = field.help ? `${fieldId}-help` : undefined;
    const value = getRawValue(safeDraft, field.id);
    const label = field.label || field.id;
    const kind = field.kind || 'text';

    if (kind === 'textarea') {
      return (
        <TextArea
          id={fieldId}
          name={field.id}
          rows={4}
          placeholder={field.placeholder || ''}
          value={value}
          disabled={isReadOnly}
          aria-label={label}
          aria-describedby={helpId}
          onChange={(e) => handleFieldChange(field.id, e.target.value)}
        />
      );
    }

    if (kind === 'select') {
      const options = normalizeOptions(field.options);
      return (
        <Select
          id={fieldId}
          name={field.id}
          value={value}
          disabled={isReadOnly}
          aria-label={label}
          aria-describedby={helpId}
          onChange={(e) => handleFieldChange(field.id, e.target.value)}
        >
          <option value="">{field.placeholder || 'Select an option…'}</option>
          {options.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </Select>
      );
    }

    if (kind === 'number') {
      return (
        <TextInput
          id={fieldId}
          name={field.id}
          type="number"
          placeholder={field.placeholder || ''}
          value={value}
          disabled={isReadOnly}
          aria-label={label}
          aria-describedby={helpId}
          onChange={(e) => handleFieldChange(field.id, e.target.value)}
        />
      );
    }

    return (
      <TextInput
        id={fieldId}
        name={field.id}
        type="text"
        placeholder={field.placeholder || ''}
        value={value}
        disabled={isReadOnly}
        aria-label={label}
        aria-describedby={helpId}
        onChange={(e) => handleFieldChange(field.id, e.target.value)}
      />
    );
  };

  const headlineText = previewSlots.headlineField
    ? formatDisplayValue(previewSlots.headlineField, getRawValue(safeDraft, previewSlots.headlineField.id))
    : '';
  const bodyText = previewSlots.bodyField
    ? formatDisplayValue(previewSlots.bodyField, getRawValue(safeDraft, previewSlots.bodyField.id))
    : '';
  const urlText = previewSlots.urlField
    ? formatDisplayValue(previewSlots.urlField, getRawValue(safeDraft, previewSlots.urlField.id))
    : '';
  const ctaText = previewSlots.ctaField
    ? formatDisplayValue(previewSlots.ctaField, getRawValue(safeDraft, previewSlots.ctaField.id))
    : '';
  const platformText = previewSlots.platformField
    ? formatDisplayValue(previewSlots.platformField, getRawValue(safeDraft, previewSlots.platformField.id))
    : '';

  const hasAdMockupFields = Boolean(
    previewSlots.headlineField || previewSlots.bodyField || previewSlots.urlField || previewSlots.ctaField,
  );

  return (
    <div
      className="tw-min-h-screen tw-w-full tw-bg-canvas tw-text-ink"
      data-mode={mode}
    >
      <header className="tw-bg-surface/90 tw-border-b tw-border-solid tw-border-outlineVariant tw-px-4 sm:tw-px-6 tw-py-4">
        <div className="tw-max-w-shell tw-mx-auto tw-flex tw-flex-col tw-gap-3">
          <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-3">
            <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2.5">
              <h1 className="tw-font-display tw-text-2xl tw-font-bold tw-text-ink">
                {title}
              </h1>
              <Chip icon={isReadOnly ? 'bi-lock' : 'bi-joystick'}>
                {modeLabel}
              </Chip>
              <Chip
                icon="bi-flask"
                tone="tw-text-tertiary tw-border-tertiaryContainer tw-bg-[#F0FDF9]"
              >
                Simulated data
              </Chip>
            </div>

            {fields.length > 0 && (
              <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-text-xs tw-text-muted">
                <span className="tw-font-semibold tw-text-ink">Fields completed:</span>
                <span className="tw-font-mono tw-tabular-nums">
                  {filledCount}/{fields.length}
                </span>
              </div>
            )}
          </div>

          {(scenario.business || scenario.brief || scenario.dataLabel) && (
            <div className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-px-4 tw-py-3 tw-grid tw-gap-1">
              {scenario.business && (
                <p className="tw-text-sm tw-font-semibold tw-text-ink">
                  Scenario: {scenario.business}
                </p>
              )}
              {scenario.brief && (
                <p className="tw-text-sm tw-text-muted">{scenario.brief}</p>
              )}
              {scenario.dataLabel && (
                <p className="tw-text-xs tw-text-muted">
                  <i className="bi bi-info-circle tw-mr-1.5" aria-hidden="true" />
                  {scenario.dataLabel}
                </p>
              )}
            </div>
          )}

          {isReadOnly && (
            <Notice tone="info">
              Read-only view — campaign fields are locked for review.
            </Notice>
          )}
        </div>
      </header>

      <main className="tw-max-w-shell tw-mx-auto tw-px-4 sm:tw-px-6 tw-py-6">
        <div className="tw-grid lg:tw-grid-cols-12 tw-gap-6 tw-items-start">
          {/* Left column: campaign builder fields grouped in one card */}
          <div className="lg:tw-col-span-7 tw-min-w-0">
            <GlassCard aria-labelledby={`${idPrefix}-builder-heading`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-5">
                <div className="tw-flex tw-items-center tw-gap-2.5">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-xl tw-bg-[#EEF2FF] tw-text-primary tw-text-sm"
                    aria-hidden="true"
                  >
                    <i className="bi bi-sliders2" />
                  </span>
                  <div>
                    <h2
                      id={`${idPrefix}-builder-heading`}
                      className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink"
                    >
                      Campaign builder
                    </h2>
                    <p className="tw-text-xs tw-text-muted">
                      Configure your campaign settings and ad copy below. The preview updates live.
                    </p>
                  </div>
                </div>
                {platformText && (
                  <Chip icon="bi-broadcast">{platformText}</Chip>
                )}
              </div>

              {fields.length === 0 ? (
                <div className="tw-rounded-xl tw-border tw-border-dashed tw-border-outlineVariant tw-bg-containerLow tw-p-6 tw-text-center">
                  <i className="bi bi-layout-text-window tw-text-2xl tw-text-muted" aria-hidden="true" />
                  <p className="tw-text-sm tw-font-semibold tw-text-ink tw-mt-2">
                    No campaign fields configured
                  </p>
                  <p className="tw-text-xs tw-text-muted tw-mt-1">
                    Add fields in the simulator configuration to start building a campaign.
                  </p>
                </div>
              ) : (
                <div className="tw-grid tw-gap-6">
                  {groupedFields.map((group, groupIndex) => (
                    <fieldset
                      key={group.id}
                      className={`tw-grid tw-gap-4 tw-min-w-0 tw-p-0 tw-m-0 ${
                        groupIndex > 0
                          ? 'tw-pt-5 tw-border-x-0 tw-border-b-0 tw-border-t tw-border-solid tw-border-outlineVariant'
                          : 'tw-border-0'
                      }`}
                    >
                      <legend className="tw-float-none tw-flex tw-items-center tw-gap-2 tw-w-full tw-p-0 tw-mb-1">
                        <span
                          className="tw-inline-flex tw-items-center tw-justify-center tw-w-6 tw-h-6 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-xs tw-font-bold"
                          aria-hidden="true"
                        >
                          {groupIndex + 1}
                        </span>
                        <span className="tw-font-display tw-text-sm tw-font-semibold tw-text-ink">
                          {group.title}
                        </span>
                      </legend>

                      <div className="tw-grid sm:tw-grid-cols-2 tw-gap-4">
                        {group.fields.map((field) => {
                          const fieldId = `${idPrefix}-field-${field.id}`;
                          const helpId = field.help ? `${fieldId}-help` : undefined;
                          const label = field.label || field.id;
                          const isFullWidth = field.kind === 'textarea';
                          return (
                            <div
                              key={field.id}
                              className={isFullWidth ? 'sm:tw-col-span-2 tw-min-w-0' : 'tw-min-w-0'}
                            >
                              <Field label={label} htmlFor={fieldId}>
                                {renderControl(field)}
                                {field.help && (
                                  <p id={helpId} className="tw-text-xs tw-text-muted">
                                    {field.help}
                                  </p>
                                )}
                              </Field>
                            </div>
                          );
                        })}
                      </div>
                    </fieldset>
                  ))}
                </div>
              )}
            </GlassCard>
          </div>

          {/* Right column / below: live Campaign preview */}
          <div className="lg:tw-col-span-5 lg:tw-sticky lg:tw-top-6 tw-min-w-0">
            <GlassCard as="aside" aria-labelledby={`${idPrefix}-preview-heading`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-4">
                <div className="tw-flex tw-items-center tw-gap-2">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-xl tw-bg-[#EEF2FF] tw-text-primary tw-text-sm"
                    aria-hidden="true"
                  >
                    <i className="bi bi-eye" />
                  </span>
                  <h2
                    id={`${idPrefix}-preview-heading`}
                    className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink"
                  >
                    Campaign preview
                  </h2>
                </div>
                <Chip
                  icon="bi-flask"
                  tone="tw-text-tertiary tw-border-tertiaryContainer tw-bg-[#F0FDF9]"
                >
                  Simulated data
                </Chip>
              </div>

              {scenario.dataLabel && (
                <p className="tw-text-xs tw-text-muted tw-mb-4">
                  <i className="bi bi-info-circle tw-mr-1.5" aria-hidden="true" />
                  {scenario.dataLabel}
                </p>
              )}

              {hasAdMockupFields && (
                <div
                  className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-p-4 tw-mb-5 tw-grid tw-gap-2"
                  aria-label="Live ad copy preview"
                >
                  <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2">
                    <span className="tw-inline-flex tw-items-center tw-gap-1.5 tw-text-xs tw-font-semibold tw-text-muted">
                      <span className="tw-px-1.5 tw-py-0.5 tw-rounded tw-bg-container tw-text-ink tw-font-bold">
                        Ad
                      </span>
                      <span>{platformText || scenario.business || 'Sponsored preview'}</span>
                    </span>
                    {urlText && (
                      <span className="tw-text-xs tw-text-tertiary tw-break-all">
                        {urlText}
                      </span>
                    )}
                  </div>

                  <p className={`tw-font-display tw-text-base tw-font-semibold tw-break-words ${headlineText ? 'tw-text-primary' : 'tw-text-muted tw-italic'}`}>
                    {headlineText || 'Headline not entered yet'}
                  </p>

                  {previewSlots.bodyField && (
                    <p className={`tw-text-sm tw-whitespace-pre-wrap tw-break-words ${bodyText ? 'tw-text-ink' : 'tw-text-muted tw-italic'}`}>
                      {bodyText || 'Ad copy not entered yet'}
                    </p>
                  )}

                  {previewSlots.ctaField && (
                    <div className="tw-pt-1">
                      <span className={`tw-inline-flex tw-items-center tw-gap-1.5 tw-px-3 tw-py-1.5 tw-rounded-lg tw-border tw-border-solid tw-text-xs tw-font-semibold ${
                        ctaText
                          ? 'tw-bg-[#EEF2FF] tw-border-[#BFDBFE] tw-text-primary'
                          : 'tw-bg-containerLow tw-border-outlineVariant tw-text-muted tw-italic'
                      }`}
                      >
                        {ctaText || 'CTA not selected'}
                      </span>
                    </div>
                  )}
                </div>
              )}

              {groupedFields.length === 0 ? (
                <p className="tw-text-sm tw-text-muted">
                  Your objective, audience, budget, and copy selections will appear here as you edit.
                </p>
              ) : (
                <div className="tw-grid tw-gap-4" aria-live="polite">
                  {groupedFields.map((group) => (
                    <div
                      key={group.id}
                      className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-2.5"
                    >
                      <div className="tw-flex tw-items-center tw-gap-2">
                        <i className={`bi ${group.icon} tw-text-primary tw-text-sm`} aria-hidden="true" />
                        <h3 className="tw-text-xs tw-font-bold tw-uppercase tw-tracking-wide tw-text-muted">
                          {group.shortTitle}
                        </h3>
                      </div>

                      <dl className="tw-grid tw-gap-2 tw-m-0">
                        {group.fields.map((field) => {
                          const displayValue = formatDisplayValue(
                            field,
                            getRawValue(safeDraft, field.id),
                          );
                          return (
                            <div
                              key={field.id}
                              className="tw-grid tw-gap-0.5 tw-border-x-0 tw-border-b-0 tw-border-t tw-border-solid tw-border-outlineVariant/70 first:tw-border-t-0 tw-pt-2 first:tw-pt-0"
                            >
                              <dt className="tw-text-xs tw-font-semibold tw-text-muted">
                                {field.label || field.id}
                              </dt>
                              <dd className={`tw-text-sm tw-m-0 tw-whitespace-pre-wrap tw-break-words ${
                                displayValue
                                  ? 'tw-text-ink tw-font-medium'
                                  : 'tw-text-muted tw-italic'
                              }`}
                              >
                                {displayValue || 'Not set'}
                              </dd>
                            </div>
                          );
                        })}
                      </dl>
                    </div>
                  ))}
                </div>
              )}

              <p className="tw-text-xs tw-text-muted tw-mt-4">
                Preview reflects only the values you entered — no simulated reach, clicks, or performance scores are generated here.
              </p>
            </GlassCard>
          </div>
        </div>
      </main>
    </div>
  );
}
