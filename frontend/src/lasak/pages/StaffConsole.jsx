import React, { useCallback, useEffect, useMemo, useState } from 'react';
import AppShell from '../components/AppShell';
import {
  Button, Chip, EmptyState, ErrorState, Field, GlassCard,
  LoadingSkeleton, Notice, ScrollRegion, Select, StatCard,
  StatusChip, TextArea, TextInput,
} from '../components/primitives';
import { getStoredRole, isStaffRole, isTrainerRole } from '../services/lasakApi';

const API_BASE = (import.meta.env?.VITE_API_URL || 'http://127.0.0.1:5000/api').replace(/\/+$/, '');
const REQUEST_TIMEOUT_MS = 10000;

const TRANSITION_BUTTONS = [
  { to: 'draft', label: 'Draft', icon: 'bi-pencil' },
  { to: 'review', label: 'Review', icon: 'bi-eye' },
  { to: 'published', label: 'Publish', icon: 'bi-globe' },
  { to: 'archived', label: 'Archive', icon: 'bi-archive' },
];

const REVIEW_OUTCOME_OPTIONS = [
  { value: 'completed', label: 'Completed' },
  { value: 'failed', label: 'Failed' },
  { value: 'pending_review', label: 'Pending review' },
];

const SECTION_LINKS = [
  { href: '#topic-publishing', label: 'Topic publishing', icon: 'bi-kanban' },
  { href: '#assign-journey', label: 'Assign journey', icon: 'bi-send-plus' },
  { href: '#journey-progress', label: 'Journey progress', icon: 'bi-graph-up' },
  { href: '#admin', label: 'Admin', icon: 'bi-shield-check' },
];

function getToken() {
  try {
    return localStorage.getItem('token') || sessionStorage.getItem('token');
  } catch {
    return null;
  }
}

async function consoleFetch(path, { method = 'GET', body } = {}) {
  const token = getToken();
  if (!token) {
    const err = new Error('Sign in required — no auth token found.');
    err.status = 401;
    throw err;
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  let response;
  try {
    response = await fetch(`${API_BASE}/lasak${path}`, {
      method,
      signal: controller.signal,
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: 'application/json',
        ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    });
  } catch (error) {
    if (error?.name === 'AbortError') {
      throw new Error('Request timed out. Please try again.');
    }
    throw new Error('Could not reach the LASAK API.');
  } finally {
    clearTimeout(timer);
  }

  const text = await response.text().catch(() => '');
  let payload = null;
  if (text) {
    try {
      payload = JSON.parse(text);
    } catch {
      payload = null;
    }
  }

  if (!response.ok) {
    const message = payload?.error || payload?.message || `Request failed (${response.status}).`;
    const err = new Error(message);
    err.status = response.status;
    err.missing = Array.isArray(payload?.missing) ? payload.missing : [];
    err.payload = payload;
    throw err;
  }

  return payload && typeof payload === 'object' ? payload : {};
}

function asArray(value) {
  return Array.isArray(value) ? value : [];
}

function formatDateTime(value) {
  if (!value) return '—';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value);
  return date.toLocaleString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function formatJson(value, fallback) {
  try {
    return JSON.stringify(value ?? fallback, null, 2);
  } catch {
    return JSON.stringify(fallback, null, 2);
  }
}

function parseJsonField(label, raw, expectArray = false) {
  const trimmed = String(raw ?? '').trim();
  if (!trimmed) return expectArray ? [] : {};
  let parsed;
  try {
    parsed = JSON.parse(trimmed);
  } catch {
    throw new Error(`${label} must be valid JSON.`);
  }
  if (expectArray && !Array.isArray(parsed)) {
    throw new Error(`${label} must be a JSON array.`);
  }
  if (!expectArray && (!parsed || typeof parsed !== 'object' || Array.isArray(parsed))) {
    throw new Error(`${label} must be a JSON object.`);
  }
  return parsed;
}

function buildConfigDraft(topic) {
  const cfg = topic?.config && typeof topic.config === 'object' ? topic.config : {};
  const targets = asArray(cfg.tutorialTargets);
  return {
    passingScore: String(cfg.passingScore ?? topic?.passingScore ?? ''),
    simType: cfg.simType ?? '',
    tutorialTargets: targets.join(', '),
    rubric: formatJson(cfg.rubric, {}),
    completion: formatJson(cfg.completion, {}),
    learn: formatJson(cfg.learn, {}),
    practice: formatJson(cfg.practice, {}),
    simulate: formatJson(cfg.simulate, {}),
    criticalFailures: formatJson(cfg.criticalFailures, []),
  };
}

function buildRewardDraft(rewardRules) {
  const src = rewardRules?.rules && typeof rewardRules.rules === 'object'
    ? rewardRules.rules
    : (rewardRules && typeof rewardRules === 'object' ? rewardRules : {});
  return {
    topicPassPoints: src.topicPassPoints ?? '',
    starPoints: src.starPoints ?? '',
    streakPoints: src.streakPoints ?? '',
    enabled: Boolean(src.enabled),
  };
}

function AccessDenied() {
  return (
    <AppShell>
      <GlassCard className="tw-text-center tw-py-10" role="alert">
        <i className="bi bi-shield-lock tw-text-3xl tw-text-error" aria-hidden="true" />
        <h1 className="tw-font-display tw-text-2xl tw-font-bold tw-mt-2">Staff access only</h1>
        <p className="tw-text-sm tw-text-muted tw-mt-2 tw-mb-5">
          Your account does not have staff privileges to open the Staff Console.
        </p>
        <Button to="/dashboard">
          <i className="bi bi-speedometer2" aria-hidden="true" /> Go to my dashboard
        </Button>
      </GlassCard>
    </AppShell>
  );
}

function PendingReviewRow({ item, onReviewed }) {
  const rowKey = `${item.studentId}-${item.topicId}`;
  const [outcome, setOutcome] = useState('completed');
  const [score, setScore] = useState(
    item.bestScore != null && item.bestScore !== '' ? String(item.bestScore) : '',
  );
  const [attestation, setAttestation] = useState('');
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState(null);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (busy) return;
    setFeedback(null);

    let parsedScore = null;
    if (score.trim() !== '') {
      const n = Number(score);
      if (Number.isNaN(n) || n < 0 || n > 100) {
        setFeedback({ tone: 'error', message: 'Score must be between 0 and 100.' });
        return;
      }
      parsedScore = n;
    }

    setBusy(true);
    try {
      const studentIdNum = Number(item.studentId);
      const studentVal = Number.isFinite(studentIdNum) ? studentIdNum : item.studentId;
      await consoleFetch(`/staff/journey/topics/${encodeURIComponent(item.topicId)}/review`, {
        method: 'POST',
        body: {
          studentId: studentVal,
          student_id: studentVal,
          outcome,
          score: parsedScore,
          attestation: attestation.trim(),
        },
      });
      setFeedback({ tone: 'success', message: `Saved review (${outcome}) for ${item.studentName}.` });
      onReviewed();
    } catch (err) {
      setFeedback({ tone: 'error', message: err.message || 'Could not submit review.' });
    } finally {
      setBusy(false);
    }
  };

  return (
    <li className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-4">
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-mb-3">
        <div className="tw-flex-1 tw-min-w-[180px]">
          <p className="tw-font-semibold tw-text-sm tw-text-ink">{item.topicTitle || `Topic #${item.topicId}`}</p>
          <p className="tw-text-xs tw-text-muted">
            Student: {item.studentName || `#${item.studentId}`}
            {item.bestScore != null && (
              <>
                {' · '}Best score:{' '}
                <span className="tw-font-mono tw-tabular-nums">{item.bestScore}%</span>
              </>
            )}
          </p>
        </div>
        <StatusChip status={item.state} />
      </div>

      <form onSubmit={handleSubmit} className="tw-grid tw-gap-3 md:tw-grid-cols-4 md:tw-items-end"
        aria-label={`Review ${item.topicTitle || `topic ${item.topicId}`} for ${item.studentName || `student ${item.studentId}`}`}>
        <Field label="Outcome" htmlFor={`review-outcome-${rowKey}`}>
          <Select id={`review-outcome-${rowKey}`} value={outcome}
            onChange={(e) => setOutcome(e.target.value)} disabled={busy}>
            {REVIEW_OUTCOME_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </Select>
        </Field>
        <Field label="Score (0–100)" htmlFor={`review-score-${rowKey}`}>
          <TextInput id={`review-score-${rowKey}`} type="number" min="0" max="100" step="any"
            value={score} onChange={(e) => setScore(e.target.value)} placeholder="e.g. 82" disabled={busy} />
        </Field>
        <Field label="Attestation" htmlFor={`review-attestation-${rowKey}`}>
          <TextInput id={`review-attestation-${rowKey}`} type="text"
            value={attestation} onChange={(e) => setAttestation(e.target.value)}
            placeholder="Reason / verification note" disabled={busy} />
        </Field>
        <div>
          <Button type="submit" disabled={busy} className="tw-w-full">
            <i className={`bi ${busy ? 'bi-arrow-repeat tw-animate-spin' : 'bi-check2-circle'}`} aria-hidden="true" />
            {busy ? 'Saving…' : 'Review'}
          </Button>
        </div>
      </form>

      {feedback && (
        <div className="tw-mt-3">
          <Notice tone={feedback.tone}>{feedback.message}</Notice>
        </div>
      )}
    </li>
  );
}

function PreviewSummary({ value, emptyLabel }) {
  if (value == null || (typeof value === 'object' && Object.keys(value).length === 0)) {
    return <p className="tw-text-sm tw-text-muted">{emptyLabel}</p>;
  }
  if (typeof value === 'string') {
    return <p className="tw-text-sm tw-text-ink tw-whitespace-pre-wrap">{value}</p>;
  }
  return (
    <pre className="tw-text-xs tw-font-mono tw-bg-surface tw-border tw-border-solid tw-border-outlineVariant tw-rounded-xl tw-p-3 tw-overflow-x-auto tw-text-ink">
      {JSON.stringify(value, null, 2)}
    </pre>
  );
}

export function StaffConsole() {
  const role = getStoredRole();
  const denied = Boolean(role) && !isStaffRole(role) && !isTrainerRole(role);

  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(!denied);
  const [loadError, setLoadError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);

  const [selectedTopicId, setSelectedTopicId] = useState(null);
  const [configDraft, setConfigDraft] = useState(() => buildConfigDraft(null));
  const [showAdvancedConfig, setShowAdvancedConfig] = useState(false);
  const [topicNotice, setTopicNotice] = useState(null);
  const [topicMissing, setTopicMissing] = useState([]);
  const [topicBusy, setTopicBusy] = useState(false);
  const [movingTopicId, setMovingTopicId] = useState(null);

  const [preview, setPreview] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [previewError, setPreviewError] = useState(null);

  const [assignMode, setAssignMode] = useState('student');
  const [assignTargetId, setAssignTargetId] = useState('');
  const [assignDueDate, setAssignDueDate] = useState('');
  const [assignBusy, setAssignBusy] = useState(false);
  const [assignNotice, setAssignNotice] = useState(null);

  const [rewardDraft, setRewardDraft] = useState(() => buildRewardDraft({}));
  const [rewardBusy, setRewardBusy] = useState(false);
  const [rewardNotice, setRewardNotice] = useState(null);

  const [scopeStaffId, setScopeStaffId] = useState('');
  const [scopeBatchId, setScopeBatchId] = useState('');
  const [scopeBusy, setScopeBusy] = useState(false);
  const [scopeNotice, setScopeNotice] = useState(null);

  const loadOverview = useCallback(async ({ silent = false } = {}) => {
    if (denied) return;
    if (silent) {
      setRefreshing(true);
    } else {
      setLoading(true);
    }
    setLoadError(null);
    try {
      const data = await consoleFetch('/staff/console/overview');
      setOverview(data);
      setRewardDraft(buildRewardDraft(data.rewardRules));
      const nextTopics = asArray(data.topics);
      setSelectedTopicId((prev) => {
        if (prev != null && nextTopics.some((t) => String(t.id) === String(prev))) {
          return prev;
        }
        return nextTopics[0]?.id ?? null;
      });
    } catch (err) {
      setLoadError(err.message || 'Could not load Staff Console data.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, [denied]);

  useEffect(() => {
    loadOverview();
  }, [loadOverview]);

  const topics = useMemo(() => asArray(overview?.topics), [overview]);
  const batches = useMemo(() => asArray(overview?.batches), [overview]);
  const students = useMemo(() => asArray(overview?.students), [overview]);
  const users = useMemo(() => asArray(overview?.users), [overview]);
  const integrations = useMemo(() => asArray(overview?.integrations), [overview]);
  const audit = useMemo(() => asArray(overview?.audit), [overview]);
  const staffBatchScopes = useMemo(() => asArray(overview?.staffBatchScopes), [overview]);
  const progressByState = useMemo(
    () => (overview?.progress?.byState && typeof overview.progress.byState === 'object'
      ? Object.entries(overview.progress.byState)
      : []),
    [overview],
  );
  const pendingReviews = useMemo(() => asArray(overview?.progress?.pendingReviews), [overview]);

  const selectedTopic = useMemo(
    () => topics.find((t) => String(t.id) === String(selectedTopicId)) || topics[0] || null,
    [topics, selectedTopicId],
  );

  useEffect(() => {
    setConfigDraft(buildConfigDraft(selectedTopic));
    setTopicMissing([]);
    setPreview(null);
    setPreviewError(null);
  }, [selectedTopic?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  const staffUsers = useMemo(() => {
    const filtered = users.filter((u) => {
      const r = String(u.role || u.kind || '').toLowerCase();
      return r !== 'student';
    });
    return filtered.length > 0 ? filtered : users;
  }, [users]);

  const userNameById = useMemo(() => {
    const map = new Map();
    users.forEach((u) => map.set(String(u.id), u.name || u.email || `User #${u.id}`));
    return map;
  }, [users]);

  const batchNameById = useMemo(() => {
    const map = new Map();
    batches.forEach((b) => map.set(String(b.id), b.name || `Batch #${b.id}`));
    return map;
  }, [batches]);

  const publishedCount = useMemo(
    () => topics.filter((t) => String(t.publishState || '').toLowerCase() === 'published').length,
    [topics],
  );
  const readyCount = useMemo(
    () => topics.filter((t) => Boolean(t.gate?.ready)).length,
    [topics],
  );

  const handleSaveConfig = async (event) => {
    event.preventDefault();
    if (!selectedTopic || topicBusy) return;
    setTopicNotice(null);
    setTopicMissing([]);

    const passingNum = Number(configDraft.passingScore);
    if (configDraft.passingScore.trim() === '' || Number.isNaN(passingNum) || passingNum < 0 || passingNum > 100) {
      setTopicNotice({ tone: 'error', message: 'Passing score must be a number between 0 and 100.' });
      return;
    }

    let payload;
    try {
      const tutorialTargets = configDraft.tutorialTargets
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
      payload = {
        passingScore: passingNum,
        simType: configDraft.simType.trim(),
        tutorialTargets,
        rubric: parseJsonField('Rubric', configDraft.rubric, false),
        completion: parseJsonField('Completion', configDraft.completion, false),
        learn: parseJsonField('Learn', configDraft.learn, false),
        practice: parseJsonField('Practice', configDraft.practice, false),
        simulate: parseJsonField('Simulate', configDraft.simulate, false),
        criticalFailures: parseJsonField('Critical failures', configDraft.criticalFailures, true),
      };
    } catch (parseErr) {
      setTopicNotice({ tone: 'error', message: parseErr.message });
      return;
    }

    setTopicBusy(true);
    try {
      await consoleFetch(`/staff/console/topics/${encodeURIComponent(selectedTopic.id)}/config`, {
        method: 'PUT',
        body: payload,
      });
      setTopicNotice({ tone: 'success', message: `Saved config for "${selectedTopic.title}".` });
      await loadOverview({ silent: true });
    } catch (err) {
      setTopicNotice({ tone: 'error', message: err.message || 'Could not save topic config.' });
      if (err.missing?.length) setTopicMissing(err.missing);
    } finally {
      setTopicBusy(false);
    }
  };

  const handleTransition = async (to) => {
    if (!selectedTopic || topicBusy) return;
    setTopicBusy(true);
    setTopicNotice(null);
    setTopicMissing([]);
    try {
      await consoleFetch(`/staff/console/topics/${encodeURIComponent(selectedTopic.id)}/transition`, {
        method: 'POST',
        body: { to },
      });
      setTopicNotice({ tone: 'success', message: `Transitioned "${selectedTopic.title}" to ${to}.` });
      await loadOverview({ silent: true });
    } catch (err) {
      setTopicNotice({ tone: 'error', message: err.message || `Could not transition topic to ${to}.` });
      setTopicMissing(asArray(err.missing));
    } finally {
      setTopicBusy(false);
    }
  };

  const handleMoveTopic = async (topic, direction) => {
    if (movingTopicId != null) return;
    setMovingTopicId(topic.id);
    setTopicNotice(null);
    setTopicMissing([]);
    try {
      await consoleFetch(`/staff/console/topics/${encodeURIComponent(topic.id)}/move`, {
        method: 'POST',
        body: { direction },
      });
      setTopicNotice({ tone: 'success', message: `Moved "${topic.title}" ${direction}.` });
      await loadOverview({ silent: true });
    } catch (err) {
      setTopicNotice({ tone: 'error', message: err.message || `Could not move topic ${direction}.` });
    } finally {
      setMovingTopicId(null);
    }
  };

  const handlePreview = async () => {
    if (!selectedTopic || previewLoading) return;
    setPreviewLoading(true);
    setPreviewError(null);
    try {
      const data = await consoleFetch(`/staff/console/topics/${encodeURIComponent(selectedTopic.id)}/preview`);
      setPreview(data);
    } catch (err) {
      setPreviewError(err.message || 'Could not load student preview.');
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleAssignJourney = async (event) => {
    event.preventDefault();
    if (assignBusy) return;
    setAssignNotice(null);
    if (!assignTargetId) {
      setAssignNotice({
        tone: 'error',
        message: `Select a ${assignMode === 'student' ? 'student' : 'batch'} first.`,
      });
      return;
    }

    const numericId = Number(assignTargetId);
    const idVal = Number.isFinite(numericId) ? numericId : assignTargetId;
    const body = assignMode === 'student'
      ? { studentId: idVal, student_id: idVal }
      : { batchId: idVal, batch_id: idVal };
    if (assignDueDate) {
      body.dueDate = assignDueDate;
      body.due_date = assignDueDate;
    }

    setAssignBusy(true);
    try {
      await consoleFetch('/staff/journey/assignments', { method: 'POST', body });
      setAssignNotice({ tone: 'success', message: 'Journey assigned successfully.' });
      setAssignTargetId('');
      setAssignDueDate('');
      await loadOverview({ silent: true });
    } catch (err) {
      setAssignNotice({ tone: 'error', message: err.message || 'Could not assign journey.' });
    } finally {
      setAssignBusy(false);
    }
  };

  const handleSaveRewardRules = async (event) => {
    event.preventDefault();
    if (rewardBusy) return;
    setRewardNotice(null);

    const topicPassPoints = Number(rewardDraft.topicPassPoints);
    const starPoints = Number(rewardDraft.starPoints);
    const streakPoints = Number(rewardDraft.streakPoints);
    if ([topicPassPoints, starPoints, streakPoints].some((n) => Number.isNaN(n) || n < 0)) {
      setRewardNotice({ tone: 'error', message: 'All reward point values must be 0 or greater.' });
      return;
    }

    setRewardBusy(true);
    try {
      await consoleFetch('/staff/console/reward-rules', {
        method: 'PUT',
        body: {
          rules: {
            topicPassPoints,
            starPoints,
            streakPoints,
            enabled: Boolean(rewardDraft.enabled),
          },
        },
      });
      setRewardNotice({ tone: 'success', message: 'Reward rules updated.' });
      await loadOverview({ silent: true });
    } catch (err) {
      setRewardNotice({ tone: 'error', message: err.message || 'Could not save reward rules.' });
    } finally {
      setRewardBusy(false);
    }
  };

  const handleAddScope = async (event) => {
    event.preventDefault();
    if (scopeBusy) return;
    setScopeNotice(null);
    if (!scopeStaffId || !scopeBatchId) {
      setScopeNotice({ tone: 'error', message: 'Select both a staff member and a batch.' });
      return;
    }

    const staffNum = Number(scopeStaffId);
    const batchNum = Number(scopeBatchId);
    setScopeBusy(true);
    try {
      await consoleFetch('/staff/console/staff-batch-scopes', {
        method: 'POST',
        body: {
          staffId: Number.isFinite(staffNum) ? staffNum : scopeStaffId,
          batchId: Number.isFinite(batchNum) ? batchNum : scopeBatchId,
        },
      });
      setScopeNotice({ tone: 'success', message: 'Staff-batch scope saved.' });
      setScopeStaffId('');
      setScopeBatchId('');
      await loadOverview({ silent: true });
    } catch (err) {
      setScopeNotice({ tone: 'error', message: err.message || 'Could not save staff-batch scope.' });
    } finally {
      setScopeBusy(false);
    }
  };

  if (denied) return <AccessDenied />;
  if (loading) {
    return (
      <AppShell>
        <LoadingSkeleton rows={4} label="Loading Staff Console" />
      </AppShell>
    );
  }
  if (loadError) {
    return (
      <AppShell>
        <ErrorState title="Could not load Staff Console" message={loadError} onRetry={() => loadOverview()} />
      </AppShell>
    );
  }

  const gateMissing = asArray(selectedTopic?.gate?.missing);
  const displayedMissing = topicMissing.length > 0 ? topicMissing : gateMissing;

  return (
    <AppShell>
      <div className="tw-grid tw-gap-6">
        <header className="tw-flex tw-flex-wrap tw-items-start tw-gap-3">
          <div className="tw-flex-1 tw-min-w-[240px]">
            <h1 className="tw-font-display tw-text-3xl sm:tw-text-4xl tw-font-bold tw-text-ink">
              Staff Console
            </h1>
            <p className="tw-text-sm tw-text-muted tw-mt-1">
              Manage topic publishing gates, journey assignments, review progress, and platform settings.
            </p>
          </div>
          <Button variant="ghost" onClick={() => loadOverview({ silent: true })} disabled={refreshing}>
            <i className={`bi bi-arrow-clockwise ${refreshing ? 'tw-animate-spin' : ''}`} aria-hidden="true" />
            {refreshing ? 'Refreshing…' : 'Refresh'}
          </Button>
        </header>

        <nav aria-label="Staff console sections" className="tw-flex tw-flex-wrap tw-gap-2">
          {SECTION_LINKS.map((link) => (
            <a key={link.href} href={link.href}
              className="tw-inline-flex tw-items-center tw-gap-1.5 tw-min-h-[40px] tw-px-3.5 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-text-sm tw-font-semibold tw-text-ink hover:tw-border-primary hover:tw-text-primary">
              <i className={`bi ${link.icon}`} aria-hidden="true" />
              {link.label}
            </a>
          ))}
        </nav>

        <div className="tw-grid tw-gap-4 sm:tw-grid-cols-2 lg:tw-grid-cols-4">
          <StatCard icon="bi-collection" label="Topics" value={topics.length} hint={`${publishedCount} published`} />
          <StatCard icon="bi-check2-square" label="Gate ready" value={readyCount} hint="Ready to publish" />
          <StatCard icon="bi-inbox" label="Pending reviews" value={pendingReviews.length} hint="Awaiting staff decision" />
          <StatCard icon="bi-people" label="Batches / Users" value={`${batches.length} / ${users.length}`} />
        </div>

        {/* 1. Topic publishing */}
        <GlassCard id="topic-publishing" aria-labelledby="topic-publishing-heading" className="tw-grid tw-gap-5">
          <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
            <h2 id="topic-publishing-heading" className="tw-font-display tw-text-2xl tw-font-bold tw-text-ink tw-flex-1">
              Topic publishing
            </h2>
            {selectedTopic && <StatusChip status={selectedTopic.publishState} />}
          </div>

          {topics.length === 0 ? (
            <EmptyState icon="bi-journal-x" title="No topics found"
              message="Topics will appear here once returned by the console API." />
          ) : (
            <div className="tw-grid tw-gap-5 xl:tw-grid-cols-12 tw-items-start">
              <div className="xl:tw-col-span-6 tw-min-w-0">
                <ScrollRegion label="Topics table">
                  <table className="tw-w-full tw-text-sm tw-border-collapse">
                    <caption className="tw-sr-only">Topics available for ordering, configuration, and publishing</caption>
                    <thead>
                      <tr className="tw-border-b tw-border-solid tw-border-outlineVariant tw-text-left tw-text-xs tw-text-muted">
                        <th scope="col" className="tw-py-2 tw-pr-3">#</th>
                        <th scope="col" className="tw-py-2 tw-pr-3">Module</th>
                        <th scope="col" className="tw-py-2 tw-pr-3">Topic</th>
                        <th scope="col" className="tw-py-2 tw-pr-3">State</th>
                        <th scope="col" className="tw-py-2 tw-pr-3">Gate</th>
                        <th scope="col" className="tw-py-2">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {topics.map((topic, index) => {
                        const isSelected = selectedTopic && String(selectedTopic.id) === String(topic.id);
                        const missingList = asArray(topic.gate?.missing);
                        return (
                          <tr key={topic.id}
                            className={`tw-border-b tw-border-solid tw-border-outlineVariant/60 ${isSelected ? 'tw-bg-[#EEF2FF]/60' : ''}`}>
                            <td className="tw-py-2.5 tw-pr-3 tw-font-mono tw-tabular-nums tw-text-muted">
                              {topic.orderIndex ?? index + 1}
                            </td>
                            <td className="tw-py-2.5 tw-pr-3 tw-font-mono tw-text-xs tw-text-muted">
                              {topic.moduleCode || '—'}
                            </td>
                            <td className="tw-py-2.5 tw-pr-3">
                              <span className="tw-font-semibold tw-text-ink tw-block">{topic.title}</span>
                              {topic.passingScore != null && (
                                <span className="tw-text-xs tw-text-muted">Pass: {topic.passingScore}%</span>
                              )}
                            </td>
                            <td className="tw-py-2.5 tw-pr-3">
                              <StatusChip status={topic.publishState} />
                            </td>
                            <td className="tw-py-2.5 tw-pr-3">
                              {topic.gate?.ready ? (
                                <Chip icon="bi-check-circle" tone="tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#F0FDF4]">
                                  Ready
                                </Chip>
                              ) : (
                                <Chip icon="bi-exclamation-circle" tone="tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FFFBEB]">
                                  {missingList.length} missing
                                </Chip>
                              )}
                            </td>
                            <td className="tw-py-2.5">
                              <div className="tw-flex tw-items-center tw-gap-1">
                                <button type="button"
                                  onClick={() => setSelectedTopicId(topic.id)}
                                  aria-pressed={Boolean(isSelected)}
                                  aria-label={`Select topic ${topic.title}`}
                                  className={`tw-min-h-[36px] tw-px-2.5 tw-rounded-lg tw-border tw-border-solid tw-text-xs tw-font-semibold ${isSelected
                                    ? 'tw-bg-primary tw-text-white tw-border-primary'
                                    : 'tw-bg-surface tw-text-ink tw-border-outlineVariant hover:tw-border-primary'}`}>
                                  {isSelected ? 'Selected' : 'Select'}
                                </button>
                                <button type="button"
                                  onClick={() => handleMoveTopic(topic, 'up')}
                                  disabled={index === 0 || movingTopicId != null}
                                  aria-label={`Move ${topic.title} up`}
                                  className="tw-min-h-[36px] tw-min-w-[36px] tw-rounded-lg tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-text-ink hover:tw-border-primary disabled:tw-opacity-40">
                                  <i className="bi bi-arrow-up" aria-hidden="true" />
                                </button>
                                <button type="button"
                                  onClick={() => handleMoveTopic(topic, 'down')}
                                  disabled={index === topics.length - 1 || movingTopicId != null}
                                  aria-label={`Move ${topic.title} down`}
                                  className="tw-min-h-[36px] tw-min-w-[36px] tw-rounded-lg tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-text-ink hover:tw-border-primary disabled:tw-opacity-40">
                                  <i className="bi bi-arrow-down" aria-hidden="true" />
                                </button>
                              </div>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </ScrollRegion>
              </div>

              <div className="xl:tw-col-span-6 tw-min-w-0 tw-grid tw-gap-4">
                {selectedTopic && (
                  <div className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-4 tw-grid tw-gap-4">
                    <div className="tw-flex tw-flex-wrap tw-items-start tw-gap-2">
                      <div className="tw-flex-1 tw-min-w-[180px]">
                        <p className="tw-text-xs tw-font-semibold tw-text-muted">
                          {selectedTopic.moduleCode ? `Module ${selectedTopic.moduleCode}` : 'Selected topic'}
                        </p>
                        <h3 className="tw-font-display tw-text-lg tw-font-bold tw-text-ink">
                          {selectedTopic.title}
                        </h3>
                      </div>
                      <StatusChip status={selectedTopic.publishState} />
                    </div>

                    {topicNotice && <Notice tone={topicNotice.tone}>{topicNotice.message}</Notice>}

                    <div aria-label="Publish gate status">
                      <p className="tw-text-xs tw-font-semibold tw-text-muted tw-mb-1.5">Publish gate</p>
                      {displayedMissing.length === 0 && selectedTopic.gate?.ready ? (
                        <Chip icon="bi-check-circle-fill" tone="tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#DCFCE7]">
                          All publish gate checks passed
                        </Chip>
                      ) : displayedMissing.length > 0 ? (
                        <div className="tw-rounded-xl tw-border tw-border-solid tw-border-[#FDE68A] tw-bg-[#FFFBEB] tw-p-3">
                          <p className="tw-text-xs tw-font-semibold tw-text-[#B45309] tw-mb-1">
                            Missing requirements:
                          </p>
                          <ul className="tw-list-disc tw-pl-5 tw-text-xs tw-text-[#92400E] tw-grid tw-gap-0.5">
                            {displayedMissing.map((entry, idx) => (
                              <li key={`${entry}-${idx}`}>{String(entry)}</li>
                            ))}
                          </ul>
                        </div>
                      ) : (
                        <p className="tw-text-xs tw-text-muted">Gate status not reported for this topic.</p>
                      )}
                    </div>

                    <div>
                      <p className="tw-text-xs tw-font-semibold tw-text-muted tw-mb-2">Transition state</p>
                      <div className="tw-flex tw-flex-wrap tw-gap-2" role="group" aria-label="Topic state transitions">
                        {TRANSITION_BUTTONS.map(({ to, label, icon }) => {
                          const active = String(selectedTopic.publishState || '').toLowerCase() === to;
                          return (
                            <Button key={to}
                              variant={to === 'published' ? 'primary' : 'ghost'}
                              disabled={topicBusy || active}
                              onClick={() => handleTransition(to)}
                              aria-label={`Transition ${selectedTopic.title} to ${label}`}>
                              <i className={`bi ${icon}`} aria-hidden="true" />
                              {label}
                            </Button>
                          );
                        })}
                      </div>
                    </div>

                    <form onSubmit={handleSaveConfig} className="tw-grid tw-gap-3" aria-label="Topic configuration form">
                      <div className="tw-grid tw-gap-3 sm:tw-grid-cols-2">
                        <Field label="Passing score (%)" htmlFor="cfg-passing-score">
                          <TextInput id="cfg-passing-score" type="number" min="0" max="100" step="any"
                            value={configDraft.passingScore}
                            onChange={(e) => setConfigDraft((prev) => ({ ...prev, passingScore: e.target.value }))}
                            placeholder="e.g. 70" />
                        </Field>
                        <Field label="Sim type" htmlFor="cfg-sim-type">
                          <TextInput id="cfg-sim-type" type="text"
                            value={configDraft.simType}
                            onChange={(e) => setConfigDraft((prev) => ({ ...prev, simType: e.target.value }))}
                            placeholder="e.g. keyword_research" />
                        </Field>
                      </div>
                      <Field label="Tutorial targets (comma-separated)" htmlFor="cfg-tutorial-targets"
                        hint="Separate multiple target identifiers with commas.">
                        <TextInput id="cfg-tutorial-targets" type="text"
                          value={configDraft.tutorialTargets}
                          onChange={(e) => setConfigDraft((prev) => ({ ...prev, tutorialTargets: e.target.value }))}
                          placeholder="target-1, target-2" />
                      </Field>

                      <div>
                        <button type="button"
                          onClick={() => setShowAdvancedConfig((v) => !v)}
                          aria-expanded={showAdvancedConfig}
                          className="tw-text-xs tw-font-semibold tw-text-primary hover:tw-underline">
                          <i className={`bi ${showAdvancedConfig ? 'bi-chevron-down' : 'bi-chevron-right'} tw-mr-1`} aria-hidden="true" />
                          {showAdvancedConfig ? 'Hide' : 'Edit'} advanced JSON config (rubric, completion, sections, criticalFailures)
                        </button>
                      </div>

                      {showAdvancedConfig && (
                        <div className="tw-grid tw-gap-3 sm:tw-grid-cols-2">
                          <Field label="Rubric (JSON)" htmlFor="cfg-rubric">
                            <TextArea id="cfg-rubric" rows={3} className="tw-font-mono tw-text-xs"
                              value={configDraft.rubric}
                              onChange={(e) => setConfigDraft((prev) => ({ ...prev, rubric: e.target.value }))} />
                          </Field>
                          <Field label="Completion (JSON)" htmlFor="cfg-completion">
                            <TextArea id="cfg-completion" rows={3} className="tw-font-mono tw-text-xs"
                              value={configDraft.completion}
                              onChange={(e) => setConfigDraft((prev) => ({ ...prev, completion: e.target.value }))} />
                          </Field>
                          <Field label="Learn (JSON)" htmlFor="cfg-learn">
                            <TextArea id="cfg-learn" rows={3} className="tw-font-mono tw-text-xs"
                              value={configDraft.learn}
                              onChange={(e) => setConfigDraft((prev) => ({ ...prev, learn: e.target.value }))} />
                          </Field>
                          <Field label="Practice (JSON)" htmlFor="cfg-practice">
                            <TextArea id="cfg-practice" rows={3} className="tw-font-mono tw-text-xs"
                              value={configDraft.practice}
                              onChange={(e) => setConfigDraft((prev) => ({ ...prev, practice: e.target.value }))} />
                          </Field>
                          <Field label="Simulate (JSON)" htmlFor="cfg-simulate">
                            <TextArea id="cfg-simulate" rows={3} className="tw-font-mono tw-text-xs"
                              value={configDraft.simulate}
                              onChange={(e) => setConfigDraft((prev) => ({ ...prev, simulate: e.target.value }))} />
                          </Field>
                          <Field label="Critical failures (JSON array)" htmlFor="cfg-critical-failures">
                            <TextArea id="cfg-critical-failures" rows={3} className="tw-font-mono tw-text-xs"
                              value={configDraft.criticalFailures}
                              onChange={(e) => setConfigDraft((prev) => ({ ...prev, criticalFailures: e.target.value }))} />
                          </Field>
                        </div>
                      )}

                      <div className="tw-flex tw-flex-wrap tw-gap-2">
                        <Button type="submit" disabled={topicBusy}>
                          <i className={`bi ${topicBusy ? 'bi-arrow-repeat tw-animate-spin' : 'bi-save'}`} aria-hidden="true" />
                          {topicBusy ? 'Saving…' : 'Save config'}
                        </Button>
                        <Button variant="ghost" onClick={handlePreview} disabled={previewLoading}>
                          <i className={`bi ${previewLoading ? 'bi-arrow-repeat tw-animate-spin' : 'bi-eye'}`} aria-hidden="true" />
                          {previewLoading ? 'Loading preview…' : 'Preview as student'}
                        </Button>
                      </div>
                    </form>

                    {(previewError || preview) && (
                      <section aria-label="Preview as student"
                        className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-p-4 tw-grid tw-gap-3">
                        <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
                          <h4 className="tw-font-display tw-font-bold tw-text-sm tw-text-ink tw-flex-1">
                            Preview as student
                            {preview?.topic?.title ? `: ${preview.topic.title}` : ''}
                          </h4>
                          {preview?.passingScore != null && (
                            <Chip icon="bi-award">Pass: {preview.passingScore}%</Chip>
                          )}
                          <Button variant="ghost" onClick={() => { setPreview(null); setPreviewError(null); }}
                            aria-label="Close student preview">
                            Close
                          </Button>
                        </div>

                        {previewError && <Notice tone="error">{previewError}</Notice>}

                        {preview && (
                          <div className="tw-grid tw-gap-3">
                            <div>
                              <p className="tw-text-xs tw-font-semibold tw-text-muted tw-mb-1.5">Learn blocks</p>
                              {asArray(preview.learnBlocks).length === 0 ? (
                                <p className="tw-text-sm tw-text-muted">No learn blocks configured.</p>
                              ) : (
                                <ul className="tw-grid tw-gap-2">
                                  {asArray(preview.learnBlocks).map((block, idx) => (
                                    <li key={idx}
                                      className="tw-rounded-lg tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
                                      <p className="tw-font-semibold tw-text-sm tw-text-ink">
                                        {block.title || `Block ${idx + 1}`}
                                      </p>
                                      {block.body && (
                                        <p className="tw-text-xs tw-text-muted tw-mt-1 tw-whitespace-pre-wrap">
                                          {block.body}
                                        </p>
                                      )}
                                    </li>
                                  ))}
                                </ul>
                              )}
                            </div>
                            <div>
                              <p className="tw-text-xs tw-font-semibold tw-text-muted tw-mb-1.5">Practice</p>
                              <PreviewSummary value={preview.practice} emptyLabel="No practice configuration." />
                            </div>
                            <div>
                              <p className="tw-text-xs tw-font-semibold tw-text-muted tw-mb-1.5">Simulate</p>
                              <PreviewSummary value={preview.simulate} emptyLabel="No simulate configuration." />
                            </div>
                          </div>
                        )}
                      </section>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}
        </GlassCard>

        {/* 2. Assign journey */}
        <GlassCard id="assign-journey" aria-labelledby="assign-journey-heading" className="tw-grid tw-gap-4">
          <h2 id="assign-journey-heading" className="tw-font-display tw-text-2xl tw-font-bold tw-text-ink">
            Assign journey
          </h2>
          {assignNotice && <Notice tone={assignNotice.tone}>{assignNotice.message}</Notice>}
          <form onSubmit={handleAssignJourney} className="tw-grid tw-gap-4 md:tw-grid-cols-4 md:tw-items-end"
            aria-label="Assign journey form">
            <Field label="Assign to" htmlFor="assign-mode">
              <Select id="assign-mode" value={assignMode}
                onChange={(e) => {
                  setAssignMode(e.target.value);
                  setAssignTargetId('');
                }}>
                <option value="student">Student</option>
                <option value="batch">Batch</option>
              </Select>
            </Field>

            {assignMode === 'student' ? (
              <Field label="Student" htmlFor="assign-student">
                <Select id="assign-student" value={assignTargetId}
                  onChange={(e) => setAssignTargetId(e.target.value)}
                  disabled={students.length === 0}>
                  <option value="">{students.length === 0 ? 'No students available' : 'Select student…'}</option>
                  {students.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}{s.email ? ` (${s.email})` : ''}
                    </option>
                  ))}
                </Select>
              </Field>
            ) : (
              <Field label="Batch" htmlFor="assign-batch">
                <Select id="assign-batch" value={assignTargetId}
                  onChange={(e) => setAssignTargetId(e.target.value)}
                  disabled={batches.length === 0}>
                  <option value="">{batches.length === 0 ? 'No batches available' : 'Select batch…'}</option>
                  {batches.map((b) => (
                    <option key={b.id} value={b.id}>{b.name}</option>
                  ))}
                </Select>
              </Field>
            )}

            <Field label="Due date (optional)" htmlFor="assign-due-date">
              <TextInput id="assign-due-date" type="date" value={assignDueDate}
                onChange={(e) => setAssignDueDate(e.target.value)} />
            </Field>

            <div>
              <Button type="submit" disabled={assignBusy} className="tw-w-full">
                <i className={`bi ${assignBusy ? 'bi-arrow-repeat tw-animate-spin' : 'bi-send-plus'}`} aria-hidden="true" />
                {assignBusy ? 'Assigning…' : 'Assign'}
              </Button>
            </div>
          </form>
        </GlassCard>

        {/* 3. Journey progress */}
        <GlassCard id="journey-progress" aria-labelledby="journey-progress-heading" className="tw-grid tw-gap-5">
          <h2 id="journey-progress-heading" className="tw-font-display tw-text-2xl tw-font-bold tw-text-ink">
            Journey progress
          </h2>

          <div>
            <h3 className="tw-font-display tw-text-lg tw-font-bold tw-text-ink tw-mb-3">State counts</h3>
            {progressByState.length === 0 ? (
              <EmptyState icon="bi-bar-chart" title="No journey state counts yet"
                message="Topic state totals will appear once learners start their journey." />
            ) : (
              <div className="tw-grid tw-gap-3 sm:tw-grid-cols-2 lg:tw-grid-cols-4">
                {progressByState.map(([stateKey, count]) => (
                  <div key={stateKey}
                    className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-4 tw-flex tw-items-center tw-justify-between tw-gap-2">
                    <StatusChip status={stateKey} />
                    <span className="tw-font-display tw-text-2xl tw-font-bold tw-text-ink tw-tabular-nums">
                      {count}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div>
            <h3 className="tw-font-display tw-text-lg tw-font-bold tw-text-ink tw-mb-3">
              Pending reviews ({pendingReviews.length})
            </h3>
            {pendingReviews.length === 0 ? (
              <EmptyState icon="bi-check2-all" title="No pending reviews"
                message="Submissions awaiting staff review will appear here." />
            ) : (
              <ul className="tw-grid tw-gap-3" aria-label="Pending journey reviews">
                {pendingReviews.map((item) => (
                  <PendingReviewRow
                    key={`${item.studentId}-${item.topicId}`}
                    item={item}
                    onReviewed={() => loadOverview({ silent: true })}
                  />
                ))}
              </ul>
            )}
          </div>
        </GlassCard>

        {/* 4. Admin */}
        <section id="admin" aria-labelledby="admin-heading" className="tw-grid tw-gap-4">
          <h2 id="admin-heading" className="tw-font-display tw-text-2xl tw-font-bold tw-text-ink">
            Admin
          </h2>

          <div className="tw-grid tw-gap-4 lg:tw-grid-cols-2 tw-items-start">
            {/* Users list */}
            <GlassCard aria-labelledby="admin-users-heading" className="tw-grid tw-gap-3">
              <h3 id="admin-users-heading" className="tw-font-display tw-text-lg tw-font-bold tw-text-ink">
                Users ({users.length})
              </h3>
              {users.length === 0 ? (
                <EmptyState icon="bi-people" title="No users listed" />
              ) : (
                <ScrollRegion label="Users list">
                  <table className="tw-w-full tw-text-sm tw-border-collapse">
                    <caption className="tw-sr-only">Platform users and roles</caption>
                    <thead>
                      <tr className="tw-border-b tw-border-solid tw-border-outlineVariant tw-text-left tw-text-xs tw-text-muted">
                        <th scope="col" className="tw-py-2 tw-pr-3">Name</th>
                        <th scope="col" className="tw-py-2 tw-pr-3">Email</th>
                        <th scope="col" className="tw-py-2 tw-pr-3">Role</th>
                        <th scope="col" className="tw-py-2">Kind</th>
                      </tr>
                    </thead>
                    <tbody>
                      {users.map((u) => (
                        <tr key={`${u.kind || 'user'}-${u.id}`}
                          className="tw-border-b tw-border-solid tw-border-outlineVariant/60">
                          <td className="tw-py-2 tw-pr-3 tw-font-semibold tw-text-ink">{u.name || '—'}</td>
                          <td className="tw-py-2 tw-pr-3 tw-text-muted">{u.email || '—'}</td>
                          <td className="tw-py-2 tw-pr-3"><Chip>{u.role || '—'}</Chip></td>
                          <td className="tw-py-2 tw-text-xs tw-text-muted">{u.kind || '—'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </ScrollRegion>
              )}
            </GlassCard>

            {/* Reward rules */}
            <GlassCard aria-labelledby="admin-rewards-heading" className="tw-grid tw-gap-3">
              <h3 id="admin-rewards-heading" className="tw-font-display tw-text-lg tw-font-bold tw-text-ink">
                Reward rules
              </h3>
              {rewardNotice && <Notice tone={rewardNotice.tone}>{rewardNotice.message}</Notice>}
              <form onSubmit={handleSaveRewardRules} className="tw-grid tw-gap-3" aria-label="Reward rules form">
                <div className="tw-grid tw-gap-3 sm:tw-grid-cols-3">
                  <Field label="Topic pass points" htmlFor="reward-topic-pass">
                    <TextInput id="reward-topic-pass" type="number" min="0" step="1"
                      value={rewardDraft.topicPassPoints}
                      onChange={(e) => setRewardDraft((p) => ({ ...p, topicPassPoints: e.target.value }))} />
                  </Field>
                  <Field label="Star points" htmlFor="reward-star">
                    <TextInput id="reward-star" type="number" min="0" step="1"
                      value={rewardDraft.starPoints}
                      onChange={(e) => setRewardDraft((p) => ({ ...p, starPoints: e.target.value }))} />
                  </Field>
                  <Field label="Streak points" htmlFor="reward-streak">
                    <TextInput id="reward-streak" type="number" min="0" step="1"
                      value={rewardDraft.streakPoints}
                      onChange={(e) => setRewardDraft((p) => ({ ...p, streakPoints: e.target.value }))} />
                  </Field>
                </div>
                <label htmlFor="reward-enabled" className="tw-inline-flex tw-items-center tw-gap-2 tw-text-sm tw-font-semibold tw-text-ink">
                  <input id="reward-enabled" type="checkbox"
                    checked={rewardDraft.enabled}
                    onChange={(e) => setRewardDraft((p) => ({ ...p, enabled: e.target.checked }))}
                    className="tw-w-4 tw-h-4" />
                  Rewards enabled
                </label>
                <div>
                  <Button type="submit" disabled={rewardBusy}>
                    <i className={`bi ${rewardBusy ? 'bi-arrow-repeat tw-animate-spin' : 'bi-save'}`} aria-hidden="true" />
                    {rewardBusy ? 'Saving…' : 'Save reward rules'}
                  </Button>
                </div>
              </form>
            </GlassCard>

            {/* Integrations */}
            <GlassCard aria-labelledby="admin-integrations-heading" className="tw-grid tw-gap-3">
              <h3 id="admin-integrations-heading" className="tw-font-display tw-text-lg tw-font-bold tw-text-ink">
                Integrations ({integrations.length})
              </h3>
              {integrations.length === 0 ? (
                <EmptyState icon="bi-plug" title="No integrations reported" />
              ) : (
                <ul className="tw-grid tw-gap-2.5" aria-label="Integrations list">
                  {integrations.map((item, idx) => (
                    <li key={`${item.name}-${idx}`}
                      className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3.5 tw-flex tw-flex-wrap tw-items-start tw-gap-2">
                      <div className="tw-flex-1 tw-min-w-[160px]">
                        <p className="tw-font-semibold tw-text-sm tw-text-ink">{item.name}</p>
                        {item.detail && <p className="tw-text-xs tw-text-muted tw-mt-0.5">{item.detail}</p>}
                      </div>
                      <StatusChip status={item.status} />
                    </li>
                  ))}
                </ul>
              )}
            </GlassCard>

            {/* Staff-batch scopes */}
            <GlassCard aria-labelledby="admin-scopes-heading" className="tw-grid tw-gap-3">
              <h3 id="admin-scopes-heading" className="tw-font-display tw-text-lg tw-font-bold tw-text-ink">
                Staff-batch scopes ({staffBatchScopes.length})
              </h3>
              {scopeNotice && <Notice tone={scopeNotice.tone}>{scopeNotice.message}</Notice>}
              <form onSubmit={handleAddScope} className="tw-grid tw-gap-3 sm:tw-grid-cols-3 sm:tw-items-end"
                aria-label="Staff-batch scope form">
                <Field label="Staff member" htmlFor="scope-staff">
                  <Select id="scope-staff" value={scopeStaffId}
                    onChange={(e) => setScopeStaffId(e.target.value)}
                    disabled={staffUsers.length === 0}>
                    <option value="">{staffUsers.length === 0 ? 'No staff available' : 'Select staff…'}</option>
                    {staffUsers.map((u) => (
                      <option key={u.id} value={u.id}>
                        {u.name || u.email || `User #${u.id}`} ({u.role || u.kind || 'staff'})
                      </option>
                    ))}
                  </Select>
                </Field>
                <Field label="Batch" htmlFor="scope-batch">
                  <Select id="scope-batch" value={scopeBatchId}
                    onChange={(e) => setScopeBatchId(e.target.value)}
                    disabled={batches.length === 0}>
                    <option value="">{batches.length === 0 ? 'No batches available' : 'Select batch…'}</option>
                    {batches.map((b) => (
                      <option key={b.id} value={b.id}>{b.name}</option>
                    ))}
                  </Select>
                </Field>
                <div>
                  <Button type="submit" disabled={scopeBusy} className="tw-w-full">
                    <i className={`bi ${scopeBusy ? 'bi-arrow-repeat tw-animate-spin' : 'bi-plus-lg'}`} aria-hidden="true" />
                    {scopeBusy ? 'Saving…' : 'Assign scope'}
                  </Button>
                </div>
              </form>

              {staffBatchScopes.length === 0 ? (
                <p className="tw-text-sm tw-text-muted">No staff-batch scopes assigned yet.</p>
              ) : (
                <ul className="tw-grid tw-gap-2" aria-label="Assigned staff-batch scopes">
                  {staffBatchScopes.map((scope, idx) => (
                    <li key={`${scope.staffId}-${scope.batchId}-${idx}`}
                      className="tw-rounded-lg tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-px-3 tw-py-2 tw-text-sm tw-flex tw-flex-wrap tw-justify-between tw-gap-2">
                      <span className="tw-font-semibold tw-text-ink">
                        {userNameById.get(String(scope.staffId)) || `Staff #${scope.staffId}`}
                      </span>
                      <Chip icon="bi-people">
                        {batchNameById.get(String(scope.batchId)) || `Batch #${scope.batchId}`}
                      </Chip>
                    </li>
                  ))}
                </ul>
              )}
            </GlassCard>
          </div>

          {/* Audit log */}
          <GlassCard aria-labelledby="admin-audit-heading" className="tw-grid tw-gap-3">
            <h3 id="admin-audit-heading" className="tw-font-display tw-text-lg tw-font-bold tw-text-ink">
              Audit log ({audit.length})
            </h3>
            {audit.length === 0 ? (
              <EmptyState icon="bi-clock-history" title="No audit events recorded" />
            ) : (
              <ScrollRegion label="Audit log table">
                <table className="tw-w-full tw-text-sm tw-border-collapse">
                  <caption className="tw-sr-only">Recent staff and admin audit events</caption>
                  <thead>
                    <tr className="tw-border-b tw-border-solid tw-border-outlineVariant tw-text-left tw-text-xs tw-text-muted">
                      <th scope="col" className="tw-py-2 tw-pr-3">Time</th>
                      <th scope="col" className="tw-py-2 tw-pr-3">Actor role</th>
                      <th scope="col" className="tw-py-2 tw-pr-3">Action</th>
                      <th scope="col" className="tw-py-2 tw-pr-3">Entity</th>
                      <th scope="col" className="tw-py-2">Entity ID</th>
                    </tr>
                  </thead>
                  <tbody>
                    {audit.map((entry) => (
                      <tr key={entry.id}
                        className="tw-border-b tw-border-solid tw-border-outlineVariant/60">
                        <td className="tw-py-2 tw-pr-3 tw-text-xs tw-text-muted tw-whitespace-nowrap">
                          {formatDateTime(entry.createdAt)}
                        </td>
                        <td className="tw-py-2 tw-pr-3"><Chip>{entry.actorRole || '—'}</Chip></td>
                        <td className="tw-py-2 tw-pr-3 tw-font-mono tw-text-xs tw-text-ink">{entry.action}</td>
                        <td className="tw-py-2 tw-pr-3 tw-text-xs tw-text-muted">{entry.entityType || '—'}</td>
                        <td className="tw-py-2 tw-font-mono tw-text-xs tw-tabular-nums tw-text-muted">
                          {entry.entityId ?? '—'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </ScrollRegion>
            )}
          </GlassCard>
        </section>
      </div>
    </AppShell>
  );
}

export default StaffConsole;
