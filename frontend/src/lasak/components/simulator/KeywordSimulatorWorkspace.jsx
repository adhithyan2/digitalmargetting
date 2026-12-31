import React, { useId, useRef, useState } from 'react';
import {
  Button,
  Chip,
  Field,
  GlassCard,
  Notice,
  ScrollRegion,
  Select,
  TextArea,
  TextInput,
} from '../primitives';

const MAX_SECONDARY = 3;

const DEFAULT_DATA_LABEL = 'Simulated keyword data — volumes and difficulty scores are synthetic estimates for practice only.';

function formatIntent(intent) {
  const value = String(intent || '');
  return value ? value.charAt(0).toUpperCase() + value.slice(1) : '';
}

function formatVolume(volume) {
  if (typeof volume === 'number' && Number.isFinite(volume)) {
    return `${volume.toLocaleString()}/mo`;
  }
  if (volume !== undefined && volume !== null && volume !== '') {
    return String(volume);
  }
  return '—';
}

function difficultyTone(difficulty) {
  if (typeof difficulty === 'number' && Number.isFinite(difficulty)) {
    if (difficulty <= 35) return 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]';
    if (difficulty <= 65) return 'tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FEF3C7]';
    return 'tw-text-[#B91C1C] tw-border-[#FECACA] tw-bg-[#FEE2E2]';
  }
  const normalized = String(difficulty || '').toLowerCase();
  if (normalized === 'low' || normalized === 'easy') {
    return 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]';
  }
  if (normalized === 'medium' || normalized === 'moderate') {
    return 'tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FEF3C7]';
  }
  if (normalized === 'high' || normalized === 'hard') {
    return 'tw-text-[#B91C1C] tw-border-[#FECACA] tw-bg-[#FEE2E2]';
  }
  return 'tw-text-muted tw-border-outlineVariant tw-bg-container';
}

export default function KeywordSimulatorWorkspace({
  config = {},
  draft = {},
  onChange,
  mode = 'simulate',
}) {
  const idPrefix = useId();
  const [results, setResults] = useState([]);
  const [resultsDataLabel, setResultsDataLabel] = useState('');
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState('');
  const [searchNotice, setSearchNotice] = useState('');

  const safeDraft = draft && typeof draft === 'object' ? draft : {};
  const draftRef = useRef(safeDraft);
  draftRef.current = safeDraft;

  const intents = Array.isArray(config?.intents) ? config.intents : [];
  const pages = Array.isArray(config?.pages) ? config.pages : [];
  const scenario = config?.scenario && typeof config.scenario === 'object'
    ? config.scenario
    : {};
  const onSearch = typeof config?.onSearch === 'function' ? config.onSearch : null;

  const secondaryKeywords = Array.isArray(safeDraft.secondaryKeywords)
    ? safeDraft.secondaryKeywords
    : [];
  const primaryKeyword = safeDraft.primaryKeyword || '';
  const query = safeDraft.query || '';
  const searched = Boolean(safeDraft.searched);
  const activeDataLabel = resultsDataLabel || scenario.dataLabel || DEFAULT_DATA_LABEL;
  const secondaryLimitReached = secondaryKeywords.length >= MAX_SECONDARY;

  const emitChange = (patch) => {
    if (typeof onChange !== 'function') return;
    const next = { ...draftRef.current, ...patch };
    draftRef.current = next;
    onChange(next);
  };

  const handleSearch = async (event) => {
    if (event && typeof event.preventDefault === 'function') {
      event.preventDefault();
    }
    const currentQuery = (draftRef.current.query || '').trim();
    if (!currentQuery) {
      setSearchError('Enter a seed keyword or phrase before searching.');
      setSearchNotice('');
      return;
    }
    if (!onSearch) {
      setSearchError('Keyword search is not configured for this workspace.');
      setSearchNotice('');
      return;
    }

    setSearching(true);
    setSearchError('');
    setSearchNotice('');

    try {
      const response = await onSearch(currentQuery);
      const nextResults = Array.isArray(response?.results) ? response.results : [];
      setResults(nextResults);
      if (response?.dataLabel) {
        setResultsDataLabel(response.dataLabel);
      }
      emitChange({ searched: true });
      setSearchNotice(
        nextResults.length > 0
          ? `Showing ${nextResults.length} simulated keyword result${nextResults.length === 1 ? '' : 's'} for "${currentQuery}".`
          : `No simulated keywords matched "${currentQuery}". Try a broader term.`,
      );
    } catch (err) {
      setSearchError(err?.message || 'Unable to run simulated keyword search.');
    } finally {
      setSearching(false);
    }
  };

  const handleSetPrimary = (keyword) => {
    const existingSecondary = Array.isArray(draftRef.current.secondaryKeywords)
      ? draftRef.current.secondaryKeywords
      : [];
    const filteredSecondary = existingSecondary.filter((item) => item?.keyword !== keyword);
    const patch = { primaryKeyword: keyword };
    if (filteredSecondary.length !== existingSecondary.length) {
      patch.secondaryKeywords = filteredSecondary;
    }
    emitChange(patch);
  };

  const handleAddSecondary = (keyword) => {
    const existingSecondary = Array.isArray(draftRef.current.secondaryKeywords)
      ? draftRef.current.secondaryKeywords
      : [];
    if (
      existingSecondary.length >= MAX_SECONDARY
      || keyword === draftRef.current.primaryKeyword
      || existingSecondary.some((item) => item?.keyword === keyword)
    ) {
      return;
    }
    emitChange({
      secondaryKeywords: [
        ...existingSecondary,
        { keyword, intent: '', mappedPage: '' },
      ],
    });
  };

  const handleUpdateSecondary = (index, field, value) => {
    const existingSecondary = Array.isArray(draftRef.current.secondaryKeywords)
      ? draftRef.current.secondaryKeywords
      : [];
    const nextSecondary = existingSecondary.map((item, idx) => (
      idx === index ? { ...item, [field]: value } : item
    ));
    emitChange({ secondaryKeywords: nextSecondary });
  };

  const handleRemoveSecondary = (index) => {
    const existingSecondary = Array.isArray(draftRef.current.secondaryKeywords)
      ? draftRef.current.secondaryKeywords
      : [];
    emitChange({
      secondaryKeywords: existingSecondary.filter((_, idx) => idx !== index),
    });
  };

  const businessId = `${idPrefix}-business`;
  const audienceId = `${idPrefix}-audience`;
  const queryId = `${idPrefix}-query`;
  const primaryKeywordId = `${idPrefix}-primary-keyword`;
  const primaryIntentId = `${idPrefix}-primary-intent`;
  const mappedPageId = `${idPrefix}-mapped-page`;
  const strategyId = `${idPrefix}-strategy`;
  const modeLabel = mode === 'simulate'
    ? 'Simulate mode'
    : `${formatIntent(mode)} mode`;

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
                Keyword Research Simulator
              </h1>
              <Chip icon="bi-joystick">{modeLabel}</Chip>
              <Chip
                icon="bi-flask"
                tone="tw-text-tertiary tw-border-tertiaryContainer tw-bg-[#F0FDF9]"
              >
                Simulated data
              </Chip>
            </div>
            <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-text-xs tw-text-muted">
              <span className="tw-font-semibold tw-text-ink">
                Primary:
              </span>
              <span>{primaryKeyword || 'Not selected'}</span>
              <span aria-hidden="true">·</span>
              <span className="tw-font-semibold tw-text-ink">
                Secondary:
              </span>
              <span className="tw-tabular-nums">
                {secondaryKeywords.length}/{MAX_SECONDARY}
              </span>
            </div>
          </div>

          {(scenario.business || scenario.brief || activeDataLabel) && (
            <div className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-px-4 tw-py-3 tw-grid tw-gap-1">
              {scenario.business && (
                <p className="tw-text-sm tw-font-semibold tw-text-ink">
                  Scenario: {scenario.business}
                </p>
              )}
              {scenario.brief && (
                <p className="tw-text-sm tw-text-muted">{scenario.brief}</p>
              )}
              <p className="tw-text-xs tw-text-muted">
                <i className="bi bi-info-circle tw-mr-1.5" aria-hidden="true" />
                {activeDataLabel}
              </p>
            </div>
          )}
        </div>
      </header>

      <main className="tw-max-w-shell tw-mx-auto tw-px-4 sm:tw-px-6 tw-py-6">
        <div className="tw-grid lg:tw-grid-cols-12 tw-gap-6 tw-items-start">
          {/* Left column: business context + keyword research */}
          <div className="lg:tw-col-span-7 tw-grid tw-gap-6">
            <GlassCard aria-labelledby={`${idPrefix}-sec-context`}>
              <div className="tw-flex tw-items-center tw-gap-2 tw-mb-4">
                <span
                  className="tw-inline-flex tw-items-center tw-justify-center tw-w-7 tw-h-7 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-xs tw-font-bold"
                  aria-hidden="true"
                >
                  1
                </span>
                <h2 id={`${idPrefix}-sec-context`} className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink">
                  Business &amp; audience
                </h2>
              </div>

              <div className="tw-grid sm:tw-grid-cols-2 tw-gap-4">
                <Field
                  label="Business description"
                  htmlFor={businessId}
                  hint="Summarize what the business offers, its location, and what makes it unique."
                >
                  <TextArea
                    id={businessId}
                    rows={4}
                    placeholder="e.g. Boutique bakery offering custom celebration cakes and same-day local delivery…"
                    value={safeDraft.businessDescription || ''}
                    onChange={(e) => emitChange({ businessDescription: e.target.value })}
                  />
                </Field>

                <Field
                  label="Target audience"
                  htmlFor={audienceId}
                  hint="Describe who is searching, their needs, and how they phrase queries."
                >
                  <TextArea
                    id={audienceId}
                    rows={4}
                    placeholder="e.g. Parents planning birthdays, engaged couples, and corporate event planners…"
                    value={safeDraft.audience || ''}
                    onChange={(e) => emitChange({ audience: e.target.value })}
                  />
                </Field>
              </div>
            </GlassCard>

            <GlassCard aria-labelledby={`${idPrefix}-sec-research`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-4">
                <div className="tw-flex tw-items-center tw-gap-2">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-7 tw-h-7 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-xs tw-font-bold"
                    aria-hidden="true"
                  >
                    2
                  </span>
                  <h2 id={`${idPrefix}-sec-research`} className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink">
                    Keyword research
                  </h2>
                </div>
                <Chip
                  icon="bi-database"
                  tone="tw-text-tertiary tw-border-tertiaryContainer tw-bg-[#F0FDF9]"
                >
                  Simulated metrics
                </Chip>
              </div>

              <form onSubmit={handleSearch} noValidate className="tw-grid tw-gap-2">
                <label htmlFor={queryId} className="tw-text-sm tw-font-semibold tw-text-ink">
                  Search seed keyword
                </label>
                <div className="tw-flex tw-flex-col sm:tw-flex-row tw-gap-2">
                  <TextInput
                    id={queryId}
                    type="search"
                    placeholder="e.g. custom birthday cake"
                    value={query}
                    onChange={(e) => emitChange({ query: e.target.value })}
                    className="tw-flex-1"
                    aria-describedby={`${idPrefix}-data-note`}
                  />
                  <Button type="submit" disabled={searching}>
                    <i
                      className={`bi ${searching ? 'bi-hourglass-split' : 'bi-search'}`}
                      aria-hidden="true"
                    />
                    {searching ? 'Searching…' : 'Search keywords'}
                  </Button>
                </div>
                <p id={`${idPrefix}-data-note`} className="tw-text-xs tw-text-muted">
                  {activeDataLabel}
                </p>
              </form>

              {searchError && (
                <div className="tw-mt-4">
                  <Notice tone="error">{searchError}</Notice>
                </div>
              )}

              {searchNotice && !searchError && (
                <div className="tw-mt-4">
                  <Notice tone="info">{searchNotice}</Notice>
                </div>
              )}

              <div className="tw-mt-5">
                {results.length > 0 ? (
                  <ScrollRegion
                    label="Simulated keyword research results"
                    className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant"
                  >
                    <table className="tw-w-full tw-min-w-[600px] tw-border-collapse tw-text-sm">
                      <caption className="tw-sr-only">
                        Simulated keyword ideas with monthly search volume, difficulty score, keyword tail type, and selection actions.
                      </caption>
                      <thead className="tw-bg-containerLow tw-border-b tw-border-solid tw-border-outlineVariant">
                        <tr>
                          <th scope="col" className="tw-text-left tw-font-semibold tw-text-ink tw-px-4 tw-py-3">
                            Keyword
                          </th>
                          <th scope="col" className="tw-text-right tw-font-semibold tw-text-ink tw-px-3 tw-py-3">
                            Volume (sim.)
                          </th>
                          <th scope="col" className="tw-text-center tw-font-semibold tw-text-ink tw-px-3 tw-py-3">
                            Difficulty (sim.)
                          </th>
                          <th scope="col" className="tw-text-left tw-font-semibold tw-text-ink tw-px-3 tw-py-3">
                            Tail
                          </th>
                          <th scope="col" className="tw-text-right tw-font-semibold tw-text-ink tw-px-4 tw-py-3">
                            Actions
                          </th>
                        </tr>
                      </thead>
                      <tbody className="tw-bg-surface">
                        {results.map((row) => {
                          const kw = row?.keyword || '';
                          const isPrimary = primaryKeyword === kw;
                          const isSecondary = secondaryKeywords.some((item) => item?.keyword === kw);
                          const cannotAddSecondary = isPrimary || isSecondary || secondaryLimitReached;

                          return (
                            <tr
                              key={kw}
                              className="tw-border-b tw-border-solid tw-border-outlineVariant last:tw-border-b-0 hover:tw-bg-containerLow"
                            >
                              <td className="tw-px-4 tw-py-3 tw-font-semibold tw-text-ink">
                                <span className="tw-inline-flex tw-flex-wrap tw-items-center tw-gap-2">
                                  <span>{kw}</span>
                                  {isPrimary && (
                                    <Chip icon="bi-star-fill">Primary</Chip>
                                  )}
                                  {isSecondary && (
                                    <Chip
                                      icon="bi-bookmark-check"
                                      tone="tw-text-secondary tw-border-[#DDD6FE] tw-bg-[#F5F3FF]"
                                    >
                                      Secondary
                                    </Chip>
                                  )}
                                </span>
                              </td>
                              <td className="tw-px-3 tw-py-3 tw-text-right tw-font-mono tw-tabular-nums tw-text-ink">
                                {formatVolume(row.volume)}
                              </td>
                              <td className="tw-px-3 tw-py-3 tw-text-center">
                                <span
                                  className={`tw-inline-flex tw-items-center tw-px-2.5 tw-py-0.5 tw-rounded-full tw-border tw-border-solid tw-text-xs tw-font-semibold tw-tabular-nums ${difficultyTone(row.difficulty)}`}
                                >
                                  {row.difficulty ?? '—'}
                                </span>
                              </td>
                              <td className="tw-px-3 tw-py-3 tw-text-muted">
                                {row.tail || '—'}
                              </td>
                              <td className="tw-px-4 tw-py-3">
                                <div className="tw-flex tw-flex-wrap tw-justify-end tw-gap-2">
                                  <Button
                                    variant={isPrimary ? 'ghost' : 'primary'}
                                    disabled={isPrimary}
                                    onClick={() => handleSetPrimary(kw)}
                                    aria-label={isPrimary ? `${kw} is already the primary keyword` : `Set ${kw} as primary keyword`}
                                    className="tw-min-h-[36px] tw-px-3 tw-py-1 tw-text-xs"
                                  >
                                    {isPrimary ? 'Primary' : 'Set primary'}
                                  </Button>
                                  <Button
                                    variant="ghost"
                                    disabled={cannotAddSecondary}
                                    onClick={() => handleAddSecondary(kw)}
                                    aria-label={
                                      isSecondary
                                        ? `${kw} is already a secondary keyword`
                                        : isPrimary
                                          ? `${kw} is already set as primary keyword`
                                          : secondaryLimitReached
                                            ? `Cannot add ${kw}; maximum of ${MAX_SECONDARY} secondary keywords reached`
                                            : `Add ${kw} as secondary keyword`
                                    }
                                    className="tw-min-h-[36px] tw-px-3 tw-py-1 tw-text-xs"
                                  >
                                    {isSecondary ? 'Added' : 'Add secondary'}
                                  </Button>
                                </div>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </ScrollRegion>
                ) : (
                  <div className="tw-rounded-xl tw-border tw-border-dashed tw-border-outlineVariant tw-bg-containerLow tw-p-6 tw-text-center">
                    <i className="bi bi-search tw-text-2xl tw-text-muted" aria-hidden="true" />
                    <p className="tw-text-sm tw-font-semibold tw-text-ink tw-mt-2">
                      {searched ? 'No results to display yet' : 'Run a keyword search to see simulated ideas'}
                    </p>
                    <p className="tw-text-xs tw-text-muted tw-mt-1">
                      Search above to compare simulated monthly volume, difficulty, and tail length, then pick 1 primary and up to {MAX_SECONDARY} secondary keywords.
                    </p>
                  </div>
                )}
              </div>
            </GlassCard>
          </div>

          {/* Right column: primary mapping + secondary list + strategy */}
          <div className="lg:tw-col-span-5 tw-grid tw-gap-6">
            <GlassCard aria-labelledby={`${idPrefix}-sec-primary`}>
              <div className="tw-flex tw-items-center tw-gap-2 tw-mb-4">
                <span
                  className="tw-inline-flex tw-items-center tw-justify-center tw-w-7 tw-h-7 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-xs tw-font-bold"
                  aria-hidden="true"
                >
                  3
                </span>
                <h2 id={`${idPrefix}-sec-primary`} className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink">
                  Primary keyword &amp; mapping
                </h2>
              </div>

              <div className="tw-grid tw-gap-4">
                <Field
                  label="Primary keyword"
                  htmlFor={primaryKeywordId}
                  hint="Choose from search results or type a refined primary keyword."
                >
                  <div className="tw-flex tw-gap-2">
                    <TextInput
                      id={primaryKeywordId}
                      placeholder="Select from results table…"
                      value={primaryKeyword}
                      onChange={(e) => emitChange({ primaryKeyword: e.target.value })}
                      className="tw-flex-1"
                    />
                    {primaryKeyword && (
                      <Button
                        variant="ghost"
                        onClick={() => emitChange({ primaryKeyword: '' })}
                        aria-label="Clear primary keyword"
                        className="tw-px-3"
                      >
                        <i className="bi bi-x-lg" aria-hidden="true" />
                      </Button>
                    )}
                  </div>
                </Field>

                <div className="tw-grid sm:tw-grid-cols-2 tw-gap-4">
                  <Field label="Primary search intent" htmlFor={primaryIntentId}>
                    <Select
                      id={primaryIntentId}
                      value={safeDraft.primaryIntent || ''}
                      onChange={(e) => emitChange({ primaryIntent: e.target.value })}
                    >
                      <option value="">Select intent…</option>
                      {intents.map((intent) => (
                        <option key={intent} value={intent}>
                          {formatIntent(intent)}
                        </option>
                      ))}
                    </Select>
                  </Field>

                  <Field label="Mapped page" htmlFor={mappedPageId}>
                    <Select
                      id={mappedPageId}
                      value={safeDraft.mappedPage || ''}
                      onChange={(e) => emitChange({ mappedPage: e.target.value })}
                    >
                      <option value="">Select page…</option>
                      {pages.map((page) => (
                        <option key={page.id} value={page.id}>
                          {page.label}
                        </option>
                      ))}
                    </Select>
                  </Field>
                </div>
              </div>
            </GlassCard>

            <GlassCard aria-labelledby={`${idPrefix}-sec-secondary`}>
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-mb-4">
                <div className="tw-flex tw-items-center tw-gap-2">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-7 tw-h-7 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-xs tw-font-bold"
                    aria-hidden="true"
                  >
                    4
                  </span>
                  <h2 id={`${idPrefix}-sec-secondary`} className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink">
                    Secondary keywords
                  </h2>
                </div>
                <Chip
                  tone={secondaryLimitReached
                    ? 'tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FFFBEB]'
                    : 'tw-text-muted tw-border-outlineVariant tw-bg-container'}
                >
                  {secondaryKeywords.length} / {MAX_SECONDARY} max
                </Chip>
              </div>

              {secondaryKeywords.length === 0 ? (
                <div className="tw-rounded-xl tw-border tw-border-dashed tw-border-outlineVariant tw-bg-containerLow tw-p-5 tw-text-center">
                  <p className="tw-text-sm tw-text-muted">
                    No secondary keywords added yet. Use <strong>Add secondary</strong> in the results table (up to {MAX_SECONDARY}).
                  </p>
                </div>
              ) : (
                <ul className="tw-grid tw-gap-3" aria-label="Selected secondary keywords">
                  {secondaryKeywords.map((item, index) => {
                    const intentSelectId = `${idPrefix}-secondary-intent-${index}`;
                    const pageSelectId = `${idPrefix}-secondary-page-${index}`;
                    const labelText = item?.keyword || `Secondary keyword ${index + 1}`;
                    return (
                      <li
                        key={`${labelText}-${index}`}
                        className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-grid tw-gap-3"
                      >
                        <div className="tw-flex tw-items-center tw-justify-between tw-gap-2">
                          <span className="tw-font-semibold tw-text-sm tw-text-ink tw-break-words">
                            {labelText}
                          </span>
                          <Button
                            variant="ghost"
                            onClick={() => handleRemoveSecondary(index)}
                            aria-label={`Remove secondary keyword ${labelText}`}
                            className="tw-min-h-[34px] tw-px-2.5 tw-py-1 tw-text-xs tw-text-[#B91C1C] hover:tw-bg-[#FEF2F2] hover:tw-border-[#FECACA] hover:tw-text-[#B91C1C]"
                          >
                            <i className="bi bi-trash3" aria-hidden="true" />
                            Remove
                          </Button>
                        </div>
                        <div className="tw-grid sm:tw-grid-cols-2 tw-gap-3">
                          <Field label="Intent" htmlFor={intentSelectId}>
                            <Select
                              id={intentSelectId}
                              aria-label={`Search intent for ${labelText}`}
                              value={item?.intent || ''}
                              onChange={(e) => handleUpdateSecondary(index, 'intent', e.target.value)}
                            >
                              <option value="">Select intent…</option>
                              {intents.map((intent) => (
                                <option key={intent} value={intent}>
                                  {formatIntent(intent)}
                                </option>
                              ))}
                            </Select>
                          </Field>
                          <Field label="Mapped page" htmlFor={pageSelectId}>
                            <Select
                              id={pageSelectId}
                              aria-label={`Mapped page for ${labelText}`}
                              value={item?.mappedPage || ''}
                              onChange={(e) => handleUpdateSecondary(index, 'mappedPage', e.target.value)}
                            >
                              <option value="">Select page…</option>
                              {pages.map((page) => (
                                <option key={page.id} value={page.id}>
                                  {page.label}
                                </option>
                              ))}
                            </Select>
                          </Field>
                        </div>
                      </li>
                    );
                  })}
                </ul>
              )}
            </GlassCard>

            <GlassCard aria-labelledby={`${idPrefix}-sec-strategy`}>
              <div className="tw-flex tw-items-center tw-gap-2 tw-mb-4">
                <span
                  className="tw-inline-flex tw-items-center tw-justify-center tw-w-7 tw-h-7 tw-rounded-lg tw-bg-[#EEF2FF] tw-text-primary tw-text-xs tw-font-bold"
                  aria-hidden="true"
                >
                  5
                </span>
                <h2 id={`${idPrefix}-sec-strategy`} className="tw-font-display tw-text-lg tw-font-semibold tw-text-ink">
                  Keyword strategy
                </h2>
              </div>

              <Field
                label="Strategy rationale"
                htmlFor={strategyId}
                hint="Explain why you selected the primary and secondary keywords, how they match search intent, and how your target pages will capture demand."
              >
                <TextArea
                  id={strategyId}
                  rows={5}
                  placeholder="Outline your targeting rationale, content angle, and page mapping plan…"
                  value={safeDraft.strategy || ''}
                  onChange={(e) => emitChange({ strategy: e.target.value })}
                />
              </Field>
              <p className="tw-text-xs tw-text-muted tw-mt-2 tw-tabular-nums">
                {(safeDraft.strategy || '').length} characters
              </p>
            </GlassCard>
          </div>
        </div>
      </main>
    </div>
  );
}
