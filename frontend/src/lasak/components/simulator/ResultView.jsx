import React from 'react';

const OUTCOME_META = {
  completed: {
    label: 'Passed',
    icon: 'bi-check-circle-fill',
    tone: 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]',
    scoreTone: 'tw-text-success',
  },
  failed: {
    label: 'Not passed',
    icon: 'bi-x-circle-fill',
    tone: 'tw-text-[#B91C1C] tw-border-[#FECACA] tw-bg-[#FEE2E2]',
    scoreTone: 'tw-text-error',
  },
  pending_review: {
    label: 'Pending review',
    icon: 'bi-hourglass-split',
    tone: 'tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FEF3C7]',
    scoreTone: 'tw-text-gold',
  },
};

function cleanList(items) {
  if (!Array.isArray(items)) return [];
  return items.filter((item) => typeof item === 'string' && item.trim().length > 0);
}

function getOutcomeMeta(outcome) {
  const key = String(outcome || '').toLowerCase();
  if (OUTCOME_META[key]) return OUTCOME_META[key];
  const fallbackLabel = key ? key.replace(/_/g, ' ') : 'Result';
  return {
    label: fallbackLabel.charAt(0).toUpperCase() + fallbackLabel.slice(1),
    icon: 'bi-info-circle',
    tone: 'tw-text-muted tw-border-outlineVariant tw-bg-container',
    scoreTone: 'tw-text-ink',
  };
}

function formatNumber(value) {
  return typeof value === 'number' && Number.isFinite(value) ? value : null;
}

function FeedbackList({
  title,
  items,
  icon,
  containerClass,
  headingClass,
  iconClass,
  itemClass,
}) {
  if (items.length === 0) return null;
  return (
    <section
      aria-label={title}
      className={`tw-rounded-xl tw-border tw-border-solid tw-p-4 ${containerClass}`}
    >
      <h3 className={`tw-flex tw-items-center tw-gap-2 tw-text-sm tw-font-semibold ${headingClass}`}>
        <i className={`bi ${icon} ${iconClass}`} aria-hidden="true" />
        <span>{title}</span>
      </h3>
      <ul className={`tw-mt-2 tw-space-y-1.5 tw-text-sm ${itemClass}`}>
        {items.map((item, idx) => (
          <li key={`${idx}-${item}`} className="tw-flex tw-items-start tw-gap-2">
            <i className={`bi ${icon} tw-mt-0.5 tw-shrink-0 tw-text-xs ${iconClass}`} aria-hidden="true" />
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function ResultView({ result, onRetry, onBackToMap }) {
  if (!result || typeof result !== 'object') {
    return (
      <section
        aria-label="Simulation result"
        className="lasak-glass tw-rounded-2xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-p-6 tw-shadow-glass"
      >
        <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink">
          Simulation result
        </h2>
        <p className="tw-mt-2 tw-text-sm tw-text-muted">
          No evaluation result is available yet.
        </p>
        {typeof onBackToMap === 'function' && (
          <div className="tw-mt-5">
            <button
              type="button"
              onClick={onBackToMap}
              className="tw-inline-flex tw-min-h-[44px] tw-items-center tw-justify-center tw-gap-2 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-px-5 tw-py-2 tw-text-sm tw-font-semibold tw-text-ink tw-transition-colors hover:tw-border-primary hover:tw-bg-primarySoft hover:tw-text-primary"
            >
              <i className="bi bi-map" aria-hidden="true" />
              Back to map
            </button>
          </div>
        )}
      </section>
    );
  }

  const outcome = String(result.outcome || '').toLowerCase();
  const meta = getOutcomeMeta(outcome);
  const total = formatNumber(result.total);
  const passingScore = formatNumber(result.passingScore);
  const xpAwarded = formatNumber(result.xpAwarded);
  const evaluationMode = typeof result.evaluationMode === 'string'
    ? result.evaluationMode.trim()
    : '';
  const criteria = Array.isArray(result.criteria) ? result.criteria : [];
  const criticalFailures = cleanList(result.criticalFailures);
  const correctActions = cleanList(result.correctActions);
  const mistakes = cleanList(result.mistakes);
  const improvements = cleanList(result.improvements);
  const remedial = result.remedial && typeof result.remedial === 'object'
    && typeof result.remedial.href === 'string' && result.remedial.href.trim()
    ? result.remedial
    : null;
  const attemptLimit = result.attemptLimit && typeof result.attemptLimit === 'object'
    ? result.attemptLimit
    : null;
  const canRetry = attemptLimit?.canRetry !== false;
  const showRetry = outcome === 'failed' && canRetry;
  const attempts = formatNumber(attemptLimit?.attempts);
  const maxAttempts = formatNumber(attemptLimit?.maxAttempts);

  return (
    <article
      aria-label="Simulation evaluation result"
      className="lasak-glass tw-space-y-6 tw-rounded-2xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-p-5 tw-shadow-glass sm:tw-p-6"
    >
      {/* Header: outcome chip, total score, XP */}
      <header className="tw-flex tw-flex-wrap tw-items-start tw-justify-between tw-gap-4 tw-border-b tw-border-solid tw-border-outlineVariant tw-pb-5">
        <div className="tw-space-y-2">
          <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
            <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink">
              Simulation Result
            </h2>
            <span
              className={`tw-inline-flex tw-items-center tw-gap-1.5 tw-rounded-full tw-border tw-border-solid tw-px-3 tw-py-1 tw-text-xs tw-font-semibold ${meta.tone}`}
              aria-label={`Outcome: ${meta.label}`}
            >
              <i className={`bi ${meta.icon}`} aria-hidden="true" />
              <span>{meta.label}</span>
            </span>
          </div>

          <div className="tw-flex tw-flex-wrap tw-items-baseline tw-gap-3">
            <span
              className={`tw-font-display tw-text-5xl tw-font-bold tw-leading-none tw-tabular-nums ${meta.scoreTone}`}
              aria-label={total !== null
                ? `Total score ${total}${passingScore !== null ? `, passing score ${passingScore}` : ''}`
                : 'Total score pending'}
            >
              {total !== null ? total : '—'}
            </span>
            {passingScore !== null && (
              <span className="tw-text-sm tw-font-medium tw-text-muted tw-tabular-nums">
                Passing score: {passingScore}
              </span>
            )}
          </div>

          {(attempts !== null && maxAttempts !== null) && (
            <p className="tw-text-xs tw-text-muted tw-tabular-nums">
              Attempts: {attempts} / {maxAttempts}
              {outcome === 'failed' && !canRetry && ' — No retries remaining'}
            </p>
          )}
          {evaluationMode && (
            <p className="tw-text-xs tw-text-muted">
              <i className="bi bi-info-circle tw-mr-1" aria-hidden="true" />
              Evaluation mode: {evaluationMode}
            </p>
          )}
        </div>

        {xpAwarded !== null && xpAwarded > 0 && (
          <div
            className="tw-inline-flex tw-items-center tw-gap-2 tw-rounded-xl tw-border tw-border-solid tw-border-[#FDE68A] tw-bg-[#FEF3C7] tw-px-4 tw-py-2.5 tw-text-[#B45309]"
            aria-label={`${xpAwarded} XP awarded`}
          >
            <i className="bi bi-star-fill tw-text-base tw-text-reward" aria-hidden="true" />
            <span className="tw-font-display tw-text-lg tw-font-bold tw-tabular-nums">
              +{xpAwarded} XP
            </span>
          </div>
        )}
      </header>

      {/* Critical failures */}
      {criticalFailures.length > 0 && (
        <section
          role="alert"
          aria-label="Critical failures"
          className="tw-rounded-xl tw-border-2 tw-border-solid tw-border-[#FCA5A5] tw-bg-[#FEF2F2] tw-p-4 tw-text-[#991B1B]"
        >
          <h3 className="tw-flex tw-items-center tw-gap-2 tw-text-sm tw-font-bold">
            <i className="bi bi-exclamation-octagon-fill tw-text-error" aria-hidden="true" />
            <span>Critical failures</span>
          </h3>
          <ul className="tw-mt-2 tw-list-disc tw-space-y-1 tw-pl-5 tw-text-sm">
            {criticalFailures.map((failure, idx) => (
              <li key={`${idx}-${failure}`}>{failure}</li>
            ))}
          </ul>
        </section>
      )}

      {/* Criteria breakdown */}
      {criteria.length > 0 && (
        <section aria-label="Criteria breakdown" className="tw-space-y-3">
          <h3 className="tw-font-display tw-text-base tw-font-semibold tw-text-ink">
            Criteria breakdown
          </h3>
          <div className="tw-grid tw-gap-3">
            {criteria.map((criterion, idx) => {
              const key = criterion?.key || `criterion-${idx}`;
              const label = criterion?.label || key;
              const score = formatNumber(criterion?.score) ?? 0;
              const max = formatNumber(criterion?.max) ?? 0;
              const pct = max > 0 ? Math.max(0, Math.min(100, (score / max) * 100)) : 0;
              const barTone = pct >= 70
                ? 'tw-bg-success'
                : pct >= 40
                  ? 'tw-bg-primary'
                  : 'tw-bg-error';
              const cCorrect = cleanList(criterion?.correct);
              const cMistakes = cleanList(criterion?.mistakes);
              const cImprovements = cleanList(criterion?.improvements);
              const hasDetails = cCorrect.length > 0 || cMistakes.length > 0 || cImprovements.length > 0;

              return (
                <div
                  key={key}
                  className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-4"
                >
                  <div className="tw-mb-2 tw-flex tw-items-baseline tw-justify-between tw-gap-2">
                    <h4 className="tw-text-sm tw-font-semibold tw-text-ink">{label}</h4>
                    <span className="tw-text-sm tw-font-semibold tw-text-ink tw-tabular-nums">
                      {score} / {max}
                    </span>
                  </div>
                  <div
                    className="tw-h-2.5 tw-w-full tw-overflow-hidden tw-rounded-full tw-bg-containerHigh"
                    role="progressbar"
                    aria-valuenow={score}
                    aria-valuemin={0}
                    aria-valuemax={max > 0 ? max : 100}
                    aria-label={`${label}: ${score} out of ${max}`}
                  >
                    <div
                      className={`lasak-bar tw-h-full tw-rounded-full ${barTone}`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  {hasDetails && (
                    <div className="tw-mt-3 tw-grid tw-gap-2 tw-text-xs">
                      {cCorrect.length > 0 && (
                        <div>
                          <span className="tw-font-semibold tw-text-[#15803D]">Correct:</span>
                          <ul className="tw-mt-1 tw-list-disc tw-space-y-0.5 tw-pl-5 tw-text-muted">
                            {cCorrect.map((item, i) => (
                              <li key={`${i}-${item}`}>{item}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {cMistakes.length > 0 && (
                        <div>
                          <span className="tw-font-semibold tw-text-[#B91C1C]">Mistakes:</span>
                          <ul className="tw-mt-1 tw-list-disc tw-space-y-0.5 tw-pl-5 tw-text-muted">
                            {cMistakes.map((item, i) => (
                              <li key={`${i}-${item}`}>{item}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {cImprovements.length > 0 && (
                        <div>
                          <span className="tw-font-semibold tw-text-[#B45309]">Improvements:</span>
                          <ul className="tw-mt-1 tw-list-disc tw-space-y-0.5 tw-pl-5 tw-text-muted">
                            {cImprovements.map((item, i) => (
                              <li key={`${i}-${item}`}>{item}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Overall feedback: correct actions, mistakes, improvements */}
      {(correctActions.length > 0 || mistakes.length > 0 || improvements.length > 0) && (
        <div className="tw-grid tw-gap-4 md:tw-grid-cols-2 lg:tw-grid-cols-3">
          <FeedbackList
            title="Correct actions"
            items={correctActions}
            icon="bi-check-circle-fill"
            containerClass="tw-border-[#BBF7D0] tw-bg-[#F0FDF4]"
            headingClass="tw-text-[#15803D]"
            iconClass="tw-text-success"
            itemClass="tw-text-[#166534]"
          />
          <FeedbackList
            title="Mistakes"
            items={mistakes}
            icon="bi-x-circle-fill"
            containerClass="tw-border-[#FECACA] tw-bg-[#FEF2F2]"
            headingClass="tw-text-[#B91C1C]"
            iconClass="tw-text-error"
            itemClass="tw-text-[#991B1B]"
          />
          <FeedbackList
            title="Improvements"
            items={improvements}
            icon="bi-lightbulb-fill"
            containerClass="tw-border-[#FDE68A] tw-bg-[#FFFBEB]"
            headingClass="tw-text-[#B45309]"
            iconClass="tw-text-gold"
            itemClass="tw-text-[#92400E]"
          />
        </div>
      )}

      {/* Remedial link */}
      {remedial && (
        <section
          aria-label="Recommended review"
          className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-3 tw-rounded-xl tw-border tw-border-solid tw-border-[#BFDBFE] tw-bg-primarySoft tw-p-4"
        >
          <div className="tw-min-w-0 tw-flex-1">
            <h3 className="tw-text-sm tw-font-semibold tw-text-primary">
              <i className="bi bi-book tw-mr-1.5" aria-hidden="true" />
              Recommended review
            </h3>
            {remedial.message && (
              <p className="tw-mt-1 tw-text-sm tw-text-ink">{remedial.message}</p>
            )}
          </div>
          <a
            href={remedial.href}
            className="tw-inline-flex tw-min-h-[44px] tw-items-center tw-justify-center tw-gap-2 tw-rounded-xl tw-bg-primary tw-px-4 tw-py-2 tw-text-sm tw-font-semibold tw-text-white tw-transition-colors hover:tw-bg-[#4338CA]"
          >
            <span>{remedial.label || 'Review topic'}</span>
            <i className="bi bi-arrow-right" aria-hidden="true" />
          </a>
        </section>
      )}

      {/* Actions */}
      <footer className="tw-flex tw-flex-wrap tw-items-center tw-justify-end tw-gap-3 tw-border-t tw-border-solid tw-border-outlineVariant tw-pt-4">
        <button
          type="button"
          onClick={onBackToMap}
          className="tw-inline-flex tw-min-h-[44px] tw-items-center tw-justify-center tw-gap-2 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-px-5 tw-py-2 tw-text-sm tw-font-semibold tw-text-ink tw-transition-colors hover:tw-border-primary hover:tw-bg-primarySoft hover:tw-text-primary"
        >
          <i className="bi bi-map" aria-hidden="true" />
          Back to map
        </button>
        {showRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="tw-inline-flex tw-min-h-[44px] tw-items-center tw-justify-center tw-gap-2 tw-rounded-xl tw-bg-primary tw-px-5 tw-py-2 tw-text-sm tw-font-semibold tw-text-white tw-shadow-glass tw-transition-colors hover:tw-bg-[#4338CA]"
          >
            <i className="bi bi-arrow-clockwise" aria-hidden="true" />
            Retry
          </button>
        )}
      </footer>
    </article>
  );
}
