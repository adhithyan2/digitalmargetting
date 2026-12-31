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
  const value = String(mode || 'simulate').trim().toLowerCase();
  if (value === 'readonly') return 'Read-only mode';
  if (value === 'simulate') return 'Simulate mode';
  return `${value.charAt(0).toUpperCase()}${value.slice(1)} mode`;
}

function isFieldFilled(value) {
  if (value === null || value === undefined) return false;
  if (typeof value === 'number') return Number.isFinite(value);
  return String(value).trim().length > 0;
}

function normalizeOptions(options) {
  if (!Array.isArray(options)) return [];
  return options.map((opt) => {
    if (opt && typeof opt === 'object') {
      const value = opt.value ?? '';
      return { value, label: opt.label ?? String(value) };
    }
    return { value: opt ?? '', label: String(opt ?? '') };
  });
}

function formatDisplayValue(field, rawValue) {
  if (field?.kind === 'select') {
    const options = normalizeOptions(field.options);
    const match = options.find((opt) => String(opt.value) === String(rawValue));
    if (match) return match.label;
  }
  return String(rawValue);
}

const DISABLED_CLASS = 'disabled:tw-bg-container disabled:tw-text-muted disabled:tw-cursor-not-allowed disabled:tw-opacity-75';

export default function AgentSimulatorWorkspace({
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

  const fields = Array.isArray(safeConfig.fields) ? safeConfig.fields : [];
  const scenario = safeConfig.scenario && typeof safeConfig.scenario === 'object'
    ? safeConfig.scenario
    : {};
  const title = safeConfig.title || 'Agent & Workflow Builder';

  const filledSteps = fields.reduce((acc, field, index) => {
    if (!field || typeof field !== 'object') return acc;
    const fieldId = field.id ?? `field-${index}`;
    const value = safeDraft[fieldId] ?? '';
    if (isFieldFilled(value)) {
      acc.push({
        id: fieldId,
        label: field.label || fieldId,
        kind: field.kind || 'text',
        displayValue: formatDisplayValue(field, value),
      });
    }
    return acc;
  }, []);

  const remainingCount = Math.max(0, fields.length - filledSteps.length);

  const handleFieldChange = (id, value) => {
    if (isReadOnly || typeof onChange !== 'function') return;
    const next = { ...draftRef.current, [id]: value };
    draftRef.current = next;
    onChange(next);
  };

  const renderControl = (field, inputId, describedBy, value, labelText) => {
    const kind = field.kind || 'text';
    const placeholder = field.placeholder || '';

    if (kind === 'textarea') {
      return (
        <TextArea
          id={inputId}
          rows={4}
          placeholder={placeholder}
          value={value}
          disabled={isReadOnly}
          aria-label={labelText}
          aria-describedby={describedBy}
          onChange={(e) => handleFieldChange(field.id, e.target.value)}
          className={DISABLED_CLASS}
        />
      );
    }

    if (kind === 'select') {
      const options = normalizeOptions(field.options);
      return (
        <Select
          id={inputId}
          value={value}
          disabled={isReadOnly}
          aria-label={labelText}
          aria-describedby={describedBy}
          onChange={(e) => handleFieldChange(field.id, e.target.value)}
          className={DISABLED_CLASS}
        >
          <option value="">{placeholder || 'Select an option…'}</option>
          {options.map((opt, optIndex) => (
            <option key={`${String(opt.value)}-${optIndex}`} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </Select>
      );
    }

    if (kind === 'number') {
      return (
        <TextInput
          id={inputId}
          type="number"
          placeholder={placeholder}
          value={value}
          disabled={isReadOnly}
          aria-label={labelText}
          aria-describedby={describedBy}
          onChange={(e) => handleFieldChange(field.id, e.target.value)}
          className={`tw-font-mono tw-tabular-nums ${DISABLED_CLASS}`}
        />
      );
    }

    return (
      <TextInput
        id={inputId}
        type="text"
        placeholder={placeholder}
        value={value}
        disabled={isReadOnly}
        aria-label={labelText}
        aria-describedby={describedBy}
        onChange={(e) => handleFieldChange(field.id, e.target.value)}
        className={DISABLED_CLASS}
      />
    );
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
                icon={isReadOnly ? 'bi-lock' : 'bi-sliders'}
                tone={isReadOnly
                  ? 'tw-text-muted tw-border-outlineVariant tw-bg-container'
                  : 'tw-text-primary tw-border-[#BFDBFE] tw-bg-[#EEF2FF]'}
              >
                {formatModeLabel(mode)}
              </Chip>
              {scenario.dataLabel && (
                <Chip
                  icon="bi-flask"
                  tone="tw-text-tertiary tw-border-tertiaryContainer tw-bg-[#F0FDF9]"
                >
                  Simulated data
                </Chip>
              )}
            </div>

            <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-text-xs tw-text-muted">
              <span className="tw-font-semibold tw-text-ink">Steps configured:</span>
              <span className="tw-font-mono tw-tabular-nums">
                {filledSteps.length}/{fields.length}
              </span>
            </div>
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
        </div>
      </header>

      <main className="tw-max-w-shell tw-mx-auto tw-px-4 sm:tw-px-6 tw-py-6">
        <div className="tw-grid lg:tw-grid-cols-12 tw-gap-6 tw-items-start">
          {/* Left column: builder fields */}
          <div className="lg:tw-col-span-7 tw-grid tw-gap-6">
            <GlassCard aria-labelledby={`${idPrefix}-builder-heading`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-4">
                <div className="tw-flex tw-items-center tw-gap-2.5">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-sm"
                    aria-hidden="true"
                  >
                    <i className="bi bi-diagram-3" />
                  </span>
                  <div>
                    <h2
                      id={`${idPrefix}-builder-heading`}
                      className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink tw-leading-tight"
                    >
                      Workflow builder
                    </h2>
                    <p className="tw-text-xs tw-text-muted">
                      Configure each step below to assemble your live plan.
                    </p>
                  </div>
                </div>
                <Chip
                  tone={filledSteps.length === fields.length && fields.length > 0
                    ? 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]'
                    : 'tw-text-muted tw-border-outlineVariant tw-bg-container'}
                >
                  {filledSteps.length} / {fields.length} filled
                </Chip>
              </div>

              {isReadOnly && (
                <div className="tw-mb-4">
                  <Notice tone="info">
                    Read-only view — builder inputs are locked and cannot be edited.
                  </Notice>
                </div>
              )}

              {fields.length === 0 ? (
                <div className="tw-rounded-xl tw-border tw-border-dashed tw-border-outlineVariant tw-bg-containerLow tw-p-6 tw-text-center">
                  <i className="bi bi-sliders tw-text-2xl tw-text-muted" aria-hidden="true" />
                  <p className="tw-text-sm tw-font-semibold tw-text-ink tw-mt-2">
                    No builder fields configured
                  </p>
                  <p className="tw-text-xs tw-text-muted tw-mt-1">
                    Add field definitions to the simulator configuration to start building a plan.
                  </p>
                </div>
              ) : (
                <div className="tw-grid tw-gap-4">
                  {fields.map((field, index) => {
                    const fieldId = field.id ?? `field-${index}`;
                    const labelText = field.label || fieldId;
                    const inputId = `${idPrefix}-field-${fieldId}`;
                    const helpId = field.help ? `${idPrefix}-help-${fieldId}` : undefined;
                    const value = safeDraft[fieldId] ?? '';
                    const filled = isFieldFilled(value);

                    return (
                      <div
                        key={fieldId}
                        className={`tw-rounded-xl tw-border tw-border-solid tw-p-4 tw-transition-colors tw-duration-state ${
                          filled
                            ? 'tw-border-[#BFDBFE] tw-bg-[#F8FAFF]'
                            : 'tw-border-outlineVariant tw-bg-containerLow'
                        }`}
                      >
                        <div className="tw-flex tw-items-center tw-justify-between tw-gap-2 tw-mb-2.5">
                          <span className="tw-inline-flex tw-items-center tw-gap-2 tw-text-xs tw-font-semibold tw-text-muted">
                            <span
                              className={`tw-inline-flex tw-items-center tw-justify-center tw-w-6 tw-h-6 tw-rounded-md tw-text-xs tw-font-bold tw-tabular-nums ${
                                filled
                                  ? 'tw-bg-primary tw-text-white'
                                  : 'tw-bg-containerHigh tw-text-muted'
                              }`}
                              aria-hidden="true"
                            >
                              {index + 1}
                            </span>
                            <span>Step {index + 1}</span>
                          </span>
                          <Chip
                            icon={filled ? 'bi-check-circle-fill' : 'bi-circle'}
                            tone={filled
                              ? 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]'
                              : 'tw-text-muted tw-border-outlineVariant tw-bg-surface'}
                          >
                            {filled ? 'Configured' : 'Empty'}
                          </Chip>
                        </div>

                        <Field label={labelText} htmlFor={inputId}>
                          {renderControl(
                            { ...field, id: fieldId },
                            inputId,
                            helpId,
                            value,
                            labelText,
                          )}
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
              )}
            </GlassCard>
          </div>

          {/* Right column: live Plan summary + human-approval reminder */}
          <div className="lg:tw-col-span-5 lg:tw-sticky lg:tw-top-6 tw-grid tw-gap-6">
            <GlassCard aria-labelledby={`${idPrefix}-summary-heading`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-3">
                <div className="tw-flex tw-items-center tw-gap-2.5">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-sm"
                    aria-hidden="true"
                  >
                    <i className="bi bi-list-ol" />
                  </span>
                  <div>
                    <h2
                      id={`${idPrefix}-summary-heading`}
                      className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink tw-leading-tight"
                    >
                      Plan summary
                    </h2>
                    <p className="tw-text-xs tw-text-muted">
                      Live numbered steps generated from filled fields.
                    </p>
                  </div>
                </div>
                <Chip icon="bi-layers">
                  {filledSteps.length} {filledSteps.length === 1 ? 'step' : 'steps'}
                </Chip>
              </div>

              {filledSteps.length === 0 ? (
                <div className="tw-rounded-xl tw-border tw-border-dashed tw-border-outlineVariant tw-bg-containerLow tw-p-5 tw-text-center">
                  <i className="bi bi-card-checklist tw-text-2xl tw-text-muted" aria-hidden="true" />
                  <p className="tw-text-sm tw-font-semibold tw-text-ink tw-mt-2">
                    No steps in your plan yet
                  </p>
                  <p className="tw-text-xs tw-text-muted tw-mt-1">
                    Fill in any field in the builder to preview numbered execution steps here.
                  </p>
                </div>
              ) : (
                <ol
                  className="tw-list-none tw-m-0 tw-p-0 tw-grid tw-gap-3"
                  aria-label="Plan summary steps"
                  aria-live="polite"
                >
                  {filledSteps.map((step, idx) => (
                    <li
                      key={step.id}
                      className="tw-flex tw-items-start tw-gap-3 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5"
                    >
                      <span
                        className="tw-inline-flex tw-shrink-0 tw-items-center tw-justify-center tw-w-7 tw-h-7 tw-rounded-full tw-bg-primary tw-text-white tw-text-xs tw-font-bold tw-tabular-nums"
                        aria-hidden="true"
                      >
                        {idx + 1}
                      </span>
                      <div className="tw-min-w-0 tw-flex-1 tw-grid tw-gap-1">
                        <p className="tw-text-xs tw-font-semibold tw-text-muted tw-uppercase tw-tracking-wide">
                          {step.label}
                        </p>
                        <p className="tw-text-sm tw-text-ink tw-whitespace-pre-wrap tw-break-words">
                          {step.displayValue}
                        </p>
                      </div>
                    </li>
                  ))}
                </ol>
              )}

              {remainingCount > 0 && fields.length > 0 && (
                <p className="tw-text-xs tw-text-muted tw-mt-3 tw-tabular-nums">
                  {remainingCount} {remainingCount === 1 ? 'field' : 'fields'} left unconfigured.
                </p>
              )}

              <div className="tw-mt-4">
                <Notice tone="info">
                  <strong>Human approval required:</strong> Always review every step, data source, permission, and output with a human approver before running this agent, workflow, or report on live systems or external audiences.
                </Notice>
              </div>
            </GlassCard>
          </div>
        </div>
      </main>
    </div>
  );
}
