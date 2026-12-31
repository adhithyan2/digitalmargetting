import React, { useId, useRef } from 'react';
import {
  Chip,
  Field,
  GlassCard,
  Notice,
  Select,
  TextArea,
  TextInput,
} from '../primitives';

function formatModeLabel(mode) {
  if (mode === 'readonly') return 'Read-only mode';
  if (mode === 'simulate') return 'Simulate mode';
  const value = String(mode || '').trim();
  return value
    ? `${value.charAt(0).toUpperCase()}${value.slice(1)} mode`
    : 'Simulate mode';
}

function isFieldFilled(value) {
  if (value === null || value === undefined) return false;
  return String(value).trim().length > 0;
}

function formatCharCount(count) {
  return `${count.toLocaleString()} character${count === 1 ? '' : 's'}`;
}

function getOptionList(options) {
  if (!Array.isArray(options)) return [];
  return options.map((opt) => (
    opt && typeof opt === 'object'
      ? { value: opt.value ?? '', label: opt.label ?? String(opt.value ?? '') }
      : { value: String(opt ?? ''), label: String(opt ?? '') }
  ));
}

function getPreviewValue(field, rawValue) {
  if (!isFieldFilled(rawValue)) return '';
  if (field.kind === 'select') {
    const match = getOptionList(field.options).find(
      (opt) => String(opt.value) === String(rawValue),
    );
    return match ? match.label : String(rawValue);
  }
  return String(rawValue);
}

const DISABLED_INPUT_CLS = 'disabled:tw-bg-container disabled:tw-text-muted disabled:tw-cursor-not-allowed disabled:tw-opacity-75';

export default function GrowthSimulatorWorkspace({
  config = {},
  draft = {},
  onChange,
  mode = 'simulate',
}) {
  const idPrefix = useId();
  const safeConfig = config && typeof config === 'object' ? config : {};
  const safeDraft = draft && typeof draft === 'object' ? draft : {};
  const draftRef = useRef(safeDraft);
  draftRef.current = safeDraft;

  const fields = Array.isArray(safeConfig.fields) ? safeConfig.fields : [];
  const scenario = safeConfig.scenario && typeof safeConfig.scenario === 'object'
    ? safeConfig.scenario
    : {};
  const isReadonly = mode === 'readonly';
  const title = safeConfig.title || 'Growth Deliverable Workspace';
  const modeLabel = formatModeLabel(mode);

  const fieldEntries = fields.map((field) => {
    const rawValue = safeDraft[field.id] ?? '';
    const stringValue = rawValue === null || rawValue === undefined ? '' : String(rawValue);
    const filled = isFieldFilled(rawValue);
    return {
      field,
      rawValue,
      stringValue,
      filled,
      charCount: stringValue.length,
      previewValue: filled ? getPreviewValue(field, rawValue) : '',
    };
  });

  const totalCount = fieldEntries.length;
  const filledCount = fieldEntries.filter((entry) => entry.filled).length;
  const emptyCount = totalCount - filledCount;
  const hasScenarioBanner = Boolean(scenario.business || scenario.brief || scenario.dataLabel);

  const handleFieldChange = (fieldId, value) => {
    if (isReadonly || typeof onChange !== 'function') return;
    const next = { ...draftRef.current, [fieldId]: value };
    draftRef.current = next;
    onChange(next);
  };

  const renderControl = (entry, inputId) => {
    const { field, rawValue, charCount } = entry;
    const commonProps = {
      id: inputId,
      'aria-label': field.label,
      value: rawValue,
      placeholder: field.placeholder || undefined,
      disabled: isReadonly,
      className: DISABLED_INPUT_CLS,
      onChange: (e) => handleFieldChange(field.id, e.target.value),
    };

    if (field.kind === 'textarea') {
      return (
        <>
          <TextArea rows={5} {...commonProps} />
          <p className="tw-text-xs tw-text-muted tw-tabular-nums tw-text-right">
            {formatCharCount(charCount)}
          </p>
        </>
      );
    }

    if (field.kind === 'select') {
      const options = getOptionList(field.options);
      return (
        <Select
          id={inputId}
          aria-label={field.label}
          value={rawValue}
          disabled={isReadonly}
          className={DISABLED_INPUT_CLS}
          onChange={(e) => handleFieldChange(field.id, e.target.value)}
        >
          <option value="">{field.placeholder || 'Select an option…'}</option>
          {options.map((opt) => (
            <option key={String(opt.value)} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </Select>
      );
    }

    if (field.kind === 'number') {
      return <TextInput type="number" {...commonProps} />;
    }

    return <TextInput type="text" {...commonProps} />;
  };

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
              <Chip
                icon={isReadonly ? 'bi-lock' : 'bi-pencil-square'}
                tone={isReadonly
                  ? 'tw-text-muted tw-border-outlineVariant tw-bg-container'
                  : 'tw-text-primary tw-border-[#BFDBFE] tw-bg-[#EEF2FF]'}
              >
                {modeLabel}
              </Chip>
            </div>

            {totalCount > 0 && (
              <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-text-xs tw-text-muted">
                <span className="tw-inline-flex tw-items-center tw-gap-1 tw-font-semibold tw-text-ink tw-tabular-nums">
                  <i className="bi bi-check-circle-fill tw-text-success" aria-hidden="true" />
                  {filledCount} filled
                </span>
                <span aria-hidden="true">·</span>
                <span className="tw-inline-flex tw-items-center tw-gap-1 tw-tabular-nums">
                  <i className="bi bi-circle tw-text-outline" aria-hidden="true" />
                  {emptyCount} empty
                </span>
              </div>
            )}
          </div>

          {hasScenarioBanner && (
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
        </div>
      </header>

      <main className="tw-max-w-shell tw-mx-auto tw-px-4 sm:tw-px-6 tw-py-6">
        {isReadonly && (
          <div className="tw-mb-6">
            <Notice tone="info">
              Viewing in read-only mode. Fields are locked and cannot be edited.
            </Notice>
          </div>
        )}

        <div className="tw-grid lg:tw-grid-cols-12 tw-gap-6 tw-items-start">
          {/* Left column: Deliverable editor / audit fields */}
          <div className="lg:tw-col-span-7 tw-min-w-0">
            <GlassCard aria-labelledby={`${idPrefix}-editor-heading`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-5 tw-pb-3 tw-border-b tw-border-solid tw-border-outlineVariant">
                <div className="tw-flex tw-items-center tw-gap-2.5">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-sm"
                    aria-hidden="true"
                  >
                    <i className="bi bi-file-earmark-text" />
                  </span>
                  <div>
                    <h2
                      id={`${idPrefix}-editor-heading`}
                      className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink"
                    >
                      Deliverable editor
                    </h2>
                    <p className="tw-text-xs tw-text-muted">
                      Complete each section below to build your deliverable.
                    </p>
                  </div>
                </div>
                {totalCount > 0 && (
                  <Chip
                    tone={emptyCount === 0
                      ? 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#F0FDF4]'
                      : 'tw-text-muted tw-border-outlineVariant tw-bg-container'}
                  >
                    <span className="tw-tabular-nums">
                      {filledCount}/{totalCount}
                    </span>
                  </Chip>
                )}
              </div>

              {fieldEntries.length === 0 ? (
                <div className="tw-rounded-xl tw-border tw-border-dashed tw-border-outlineVariant tw-bg-containerLow tw-p-6 tw-text-center">
                  <i className="bi bi-layout-text-window tw-text-2xl tw-text-muted" aria-hidden="true" />
                  <p className="tw-text-sm tw-font-semibold tw-text-ink tw-mt-2">
                    No fields configured
                  </p>
                  <p className="tw-text-xs tw-text-muted tw-mt-1">
                    Provide field definitions in the workspace configuration to start editing.
                  </p>
                </div>
              ) : (
                <div className="tw-grid tw-gap-5">
                  {fieldEntries.map((entry, index) => {
                    const { field, filled } = entry;
                    const inputId = `${idPrefix}-field-${field.id || index}`;
                    return (
                      <div
                        key={field.id || index}
                        className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow/60 tw-p-4"
                      >
                        <div className="tw-flex tw-items-center tw-justify-between tw-gap-2 tw-mb-2">
                          <span className="tw-text-xs tw-font-semibold tw-text-muted tw-tabular-nums">
                            Section {index + 1}
                          </span>
                          <span
                            className={`tw-inline-flex tw-items-center tw-gap-1 tw-text-xs tw-font-semibold ${
                              filled ? 'tw-text-[#15803D]' : 'tw-text-muted'
                            }`}
                          >
                            <i
                              className={`bi ${filled ? 'bi-check-circle-fill' : 'bi-circle'}`}
                              aria-hidden="true"
                            />
                            {filled ? 'Filled' : 'Empty'}
                          </span>
                        </div>
                        <Field
                          label={field.label}
                          htmlFor={inputId}
                          hint={field.help}
                        >
                          {renderControl(entry, inputId)}
                        </Field>
                      </div>
                    );
                  })}
                </div>
              )}
            </GlassCard>
          </div>

          {/* Right column: Live Deliverable preview & completion audit */}
          <aside className="lg:tw-col-span-5 tw-min-w-0 lg:tw-sticky lg:tw-top-6">
            <GlassCard aria-labelledby={`${idPrefix}-preview-heading`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-4 tw-pb-3 tw-border-b tw-border-solid tw-border-outlineVariant">
                <div className="tw-flex tw-items-center tw-gap-2.5">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-lg tw-bg-[#F0FDF9] tw-text-tertiary tw-text-sm"
                    aria-hidden="true"
                  >
                    <i className="bi bi-clipboard2-check" />
                  </span>
                  <div>
                    <h2
                      id={`${idPrefix}-preview-heading`}
                      className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink"
                    >
                      Deliverable preview
                    </h2>
                    <p className="tw-text-xs tw-text-muted">
                      Live audit of entered fields and draft content.
                    </p>
                  </div>
                </div>
              </div>

              {fieldEntries.length === 0 ? (
                <div className="tw-rounded-xl tw-border tw-border-dashed tw-border-outlineVariant tw-bg-containerLow tw-p-5 tw-text-center">
                  <p className="tw-text-sm tw-text-muted">
                    Preview items will appear once fields are configured.
                  </p>
                </div>
              ) : (
                <>
                  <div className="tw-grid tw-grid-cols-2 tw-gap-3 tw-mb-4">
                    <div className="tw-rounded-xl tw-border tw-border-solid tw-border-[#BBF7D0] tw-bg-[#F0FDF4] tw-px-3 tw-py-2.5">
                      <p className="tw-text-xs tw-font-semibold tw-text-[#15803D]">
                        Filled fields
                      </p>
                      <p className="tw-font-display tw-text-xl tw-font-bold tw-text-[#15803D] tw-tabular-nums">
                        {filledCount}
                      </p>
                    </div>
                    <div className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-px-3 tw-py-2.5">
                      <p className="tw-text-xs tw-font-semibold tw-text-muted">
                        Empty fields
                      </p>
                      <p className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-tabular-nums">
                        {emptyCount}
                      </p>
                    </div>
                  </div>

                  <ul
                    className="tw-grid tw-gap-3"
                    aria-label="Deliverable field checklist and preview"
                  >
                    {fieldEntries.map((entry, index) => {
                      const { field, filled, previewValue, charCount } = entry;
                      const isTextarea = field.kind === 'textarea';
                      return (
                        <li
                          key={field.id || index}
                          className={`tw-rounded-xl tw-border tw-border-solid tw-p-3.5 tw-grid tw-gap-1.5 ${
                            filled
                              ? 'tw-border-[#BBF7D0] tw-bg-[#F0FDF4]/50'
                              : 'tw-border-outlineVariant tw-bg-containerLow'
                          }`}
                        >
                          <div className="tw-flex tw-items-start tw-justify-between tw-gap-2">
                            <div className="tw-flex tw-items-start tw-gap-2 tw-min-w-0">
                              <i
                                className={`bi ${
                                  filled
                                    ? 'bi-check-circle-fill tw-text-success'
                                    : 'bi-circle tw-text-outline'
                                } tw-mt-0.5 tw-shrink-0`}
                                aria-hidden="true"
                              />
                              <span className="tw-text-sm tw-font-semibold tw-text-ink tw-break-words">
                                {field.label}
                              </span>
                            </div>
                            <span
                              className={`tw-shrink-0 tw-text-xs tw-font-semibold ${
                                filled ? 'tw-text-[#15803D]' : 'tw-text-muted'
                              }`}
                            >
                              {filled ? 'Filled' : 'Empty'}
                            </span>
                          </div>

                          <div className="tw-pl-6 tw-grid tw-gap-1">
                            {filled ? (
                              <p className="tw-text-xs tw-text-ink tw-whitespace-pre-wrap tw-break-words tw-rounded-lg tw-bg-surface tw-border tw-border-solid tw-border-outlineVariant tw-px-2.5 tw-py-2">
                                {previewValue}
                              </p>
                            ) : (
                              <p className="tw-text-xs tw-text-muted tw-italic">
                                Not entered yet
                              </p>
                            )}
                            {isTextarea && (
                              <p className="tw-text-xs tw-text-muted tw-tabular-nums">
                                {formatCharCount(charCount)}
                              </p>
                            )}
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                </>
              )}
            </GlassCard>
          </aside>
        </div>
      </main>
    </div>
  );
}
