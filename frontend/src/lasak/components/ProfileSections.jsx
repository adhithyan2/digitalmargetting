import React, { useEffect, useId, useState } from 'react';
import {
  Button,
  Chip,
  EmptyState,
  Field,
  GlassCard,
  ProgressBar,
  StatusChip,
  TextInput,
} from '../components/primitives';

const ALLOWED_PHOTO_TYPES = new Set(['image/png', 'image/jpeg', 'image/webp']);

function formatDate(value) {
  if (!value) return null;
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? String(value)
    : date.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
}

function formatDateTime(value) {
  if (!value) return null;
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? String(value)
    : date.toLocaleString(undefined, {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
}

function getInitials(name) {
  if (!name || typeof name !== 'string') return '';
  return name
    .trim()
    .split(/\s+/)
    .map((part) => part[0])
    .filter(Boolean)
    .join('')
    .slice(0, 2)
    .toUpperCase();
}

function getActivityIcon(type) {
  const key = String(type || '').toLowerCase();
  if (key.includes('sim')) return 'bi-cpu';
  if (key.includes('cert')) return 'bi-patch-check';
  if (key.includes('assign')) return 'bi-journal-check';
  if (key.includes('topic') || key.includes('module') || key.includes('lesson')) return 'bi-check-circle';
  if (key.includes('badge') || key.includes('xp')) return 'bi-stars';
  if (key.includes('profile') || key.includes('photo')) return 'bi-person-check';
  return 'bi-activity';
}

function clampPercent(value) {
  const num = Number(value);
  if (!Number.isFinite(num)) return 0;
  return Math.max(0, Math.min(100, Math.round(num)));
}

export default function ProfileSections({
  profile,
  onSaveProfile,
  onUploadPhoto,
  saving = false,
}) {
  const student = profile?.student || {};
  const progress = profile?.progress || null;
  const criterionPerformance = Array.isArray(profile?.criterionPerformance) ? profile.criterionPerformance : [];
  const certificates = Array.isArray(profile?.certificates) ? profile.certificates : [];
  const assignmentHistory = Array.isArray(profile?.assignmentHistory) ? profile.assignmentHistory : [];
  const activity = Array.isArray(profile?.activity) ? profile.activity : [];
  const preferences = profile?.preferences || {};

  const [name, setName] = useState(student.name ?? '');
  const [phone, setPhone] = useState(student.phone ?? '');
  const [leaderboardOptIn, setLeaderboardOptIn] = useState(Boolean(preferences.leaderboardOptIn));
  const [selectedPhoto, setSelectedPhoto] = useState(null);
  const [photoError, setPhotoError] = useState(null);

  useEffect(() => {
    setName(student.name ?? '');
    setPhone(student.phone ?? '');
    setLeaderboardOptIn(Boolean(preferences.leaderboardOptIn));
  }, [student.name, student.phone, preferences.leaderboardOptIn]);

  const idPrefix = useId();
  const editHeadingId = `${idPrefix}-edit-heading`;
  const perfHeadingId = `${idPrefix}-perf-heading`;
  const certHeadingId = `${idPrefix}-cert-heading`;
  const assignHeadingId = `${idPrefix}-assign-heading`;
  const activityHeadingId = `${idPrefix}-activity-heading`;
  const nameId = `${idPrefix}-name`;
  const phoneId = `${idPrefix}-phone`;
  const leaderboardId = `${idPrefix}-leaderboard`;
  const leaderboardHintId = `${idPrefix}-leaderboard-hint`;
  const photoId = `${idPrefix}-photo`;
  const photoHintId = `${idPrefix}-photo-hint`;
  const photoErrorId = `${idPrefix}-photo-error`;
  const lockNoteId = `${idPrefix}-lock-note`;

  const initials = getInitials(student.name);
  const hasProgress = progress && (progress.totalTopics != null || progress.totalModules != null || progress.percent != null);
  const xpDisplay = student.xp != null && Number.isFinite(Number(student.xp))
    ? Number(student.xp).toLocaleString()
    : '—';

  const handleSubmit = (event) => {
    event.preventDefault();
    if (saving) return;
    onSaveProfile?.({
      name: name.trim(),
      phone: phone.trim(),
      leaderboardOptIn: Boolean(leaderboardOptIn),
    });
  };

  const handlePhotoChange = (event) => {
    const file = event.target.files?.[0] || null;
    if (!file) {
      setSelectedPhoto(null);
      setPhotoError(null);
      return;
    }
    if (file.type && !ALLOWED_PHOTO_TYPES.has(file.type)) {
      setSelectedPhoto(null);
      setPhotoError('Please choose a PNG, JPEG, or WebP image.');
      return;
    }
    setPhotoError(null);
    setSelectedPhoto(file);
  };

  const handlePhotoUpload = () => {
    if (!selectedPhoto || saving) return;
    onUploadPhoto?.(selectedPhoto);
  };

  return (
    <div className="tw-grid tw-gap-4 lg:tw-grid-cols-2 tw-items-start">
      <GlassCard aria-labelledby={editHeadingId} className="lg:tw-col-span-2">
        <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-3 tw-mb-4">
          <h2 id={editHeadingId} className="tw-font-display tw-text-xl tw-font-bold tw-m-0">
            Edit Profile
          </h2>
          {student.role && <Chip icon="bi-person-badge">{student.role}</Chip>}
        </div>

        <div className="tw-grid tw-gap-6 lg:tw-grid-cols-2 tw-items-start">
          <form onSubmit={handleSubmit} className="tw-grid tw-gap-4" aria-label="Edit profile form">
            <Field label="Display name" htmlFor={nameId}>
              <TextInput
                id={nameId}
                name="name"
                type="text"
                autoComplete="name"
                value={name}
                onChange={(event) => setName(event.target.value)}
                disabled={saving}
                placeholder="Enter your display name"
              />
            </Field>

            <Field label="Phone" htmlFor={phoneId}>
              <TextInput
                id={phoneId}
                name="phone"
                type="tel"
                autoComplete="tel"
                value={phone}
                onChange={(event) => setPhone(event.target.value)}
                disabled={saving}
                placeholder="Enter your phone number"
              />
            </Field>

            <div className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3">
              <div className="tw-flex tw-items-start tw-gap-3">
                <input
                  id={leaderboardId}
                  name="leaderboardOptIn"
                  type="checkbox"
                  checked={leaderboardOptIn}
                  onChange={(event) => setLeaderboardOptIn(event.target.checked)}
                  disabled={saving}
                  aria-describedby={leaderboardHintId}
                  className="tw-mt-0.5 tw-w-4 tw-h-4 tw-shrink-0 tw-accent-primary"
                />
                <div className="tw-grid tw-gap-0.5">
                  <label htmlFor={leaderboardId} className="tw-text-sm tw-font-semibold tw-text-ink tw-cursor-pointer">
                    Show me on the leaderboard
                  </label>
                  <p id={leaderboardHintId} className="tw-text-xs tw-text-muted tw-m-0">
                    When enabled, your display name and XP can appear in cohort rankings.
                  </p>
                </div>
              </div>
            </div>

            <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3">
              <Button
                type="submit"
                disabled={saving}
                aria-busy={saving || undefined}
                aria-label={saving ? 'Saving profile changes' : 'Save profile changes'}
              >
                <i className={`bi ${saving ? 'bi-arrow-repeat' : 'bi-check2'}`} aria-hidden="true" />
                {saving ? 'Saving…' : 'Save'}
              </Button>
            </div>
          </form>

          <div className="tw-grid tw-gap-4">
            <div className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-4 tw-grid tw-gap-3">
              <div className="tw-flex tw-items-center tw-gap-3">
                {student.photoUrl ? (
                  <img
                    src={student.photoUrl}
                    alt={student.name ? `${student.name} profile photo` : 'Profile photo'}
                    className="tw-w-14 tw-h-14 tw-rounded-full tw-object-cover tw-border tw-border-solid tw-border-outlineVariant tw-shrink-0"
                  />
                ) : (
                  <span
                    className="tw-flex tw-items-center tw-justify-center tw-w-14 tw-h-14 tw-rounded-full tw-bg-primaryContainer tw-text-white tw-font-display tw-text-lg tw-font-bold tw-shrink-0"
                    aria-hidden="true"
                  >
                    {initials || <i className="bi bi-person" />}
                  </span>
                )}
                <div className="tw-min-w-0">
                  <label htmlFor={photoId} className="tw-block tw-text-sm tw-font-semibold tw-text-ink">
                    Profile photo
                  </label>
                  <p id={photoHintId} className="tw-text-xs tw-text-muted tw-m-0">
                    Accepted formats: PNG, JPEG, or WebP.
                  </p>
                </div>
              </div>

              <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
                <input
                  id={photoId}
                  name="photo"
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  onChange={handlePhotoChange}
                  disabled={saving}
                  aria-label="Choose profile photo (PNG, JPEG, or WebP)"
                  aria-describedby={photoError ? `${photoHintId} ${photoErrorId}` : photoHintId}
                  className="tw-flex-1 tw-min-w-[180px] tw-text-xs tw-text-muted file:tw-mr-3 file:tw-py-2 file:tw-px-3 file:tw-rounded-lg file:tw-border file:tw-border-solid file:tw-border-outlineVariant file:tw-bg-surface file:tw-text-ink file:tw-text-xs file:tw-font-semibold"
                />
                <Button
                  type="button"
                  variant="ghost"
                  onClick={handlePhotoUpload}
                  disabled={!selectedPhoto || saving}
                  aria-label={selectedPhoto ? `Upload ${selectedPhoto.name}` : 'Upload profile photo'}
                >
                  <i className="bi bi-upload" aria-hidden="true" />
                  Upload
                </Button>
              </div>
              {selectedPhoto && !photoError && (
                <p className="tw-text-xs tw-text-muted tw-m-0">
                  Selected file: <span className="tw-font-semibold tw-text-ink">{selectedPhoto.name}</span>
                </p>
              )}
              {photoError && (
                <p id={photoErrorId} role="alert" className="tw-text-xs tw-font-semibold tw-text-error tw-m-0">
                  {photoError}
                </p>
              )}
            </div>

            <div
              className="tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-4 tw-grid tw-gap-3"
              aria-describedby={lockNoteId}
            >
              <div className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2">
                <h3 className="tw-font-display tw-text-sm tw-font-bold tw-text-ink tw-m-0">
                  Account &amp; Academic Details
                </h3>
                <Chip icon="bi-lock-fill" tone="tw-text-muted tw-border-outlineVariant tw-bg-container">
                  Read-only
                </Chip>
              </div>

              <dl className="tw-grid tw-grid-cols-2 sm:tw-grid-cols-3 tw-gap-3 tw-m-0">
                <div>
                  <dt className="tw-text-xs tw-font-semibold tw-text-muted">Role</dt>
                  <dd className="tw-text-sm tw-font-semibold tw-text-ink tw-m-0">{student.role || '—'}</dd>
                </div>
                <div>
                  <dt className="tw-text-xs tw-font-semibold tw-text-muted">Course</dt>
                  <dd className="tw-text-sm tw-font-semibold tw-text-ink tw-m-0">{student.courseTitle || '—'}</dd>
                </div>
                <div>
                  <dt className="tw-text-xs tw-font-semibold tw-text-muted">XP</dt>
                  <dd className="tw-text-sm tw-font-semibold tw-font-mono tw-tabular-nums tw-text-ink tw-m-0">{xpDisplay}</dd>
                </div>
                {student.level != null && (
                  <div>
                    <dt className="tw-text-xs tw-font-semibold tw-text-muted">Level</dt>
                    <dd className="tw-text-sm tw-font-semibold tw-font-mono tw-tabular-nums tw-text-ink tw-m-0">{student.level}</dd>
                  </div>
                )}
                {student.streakDays != null && (
                  <div>
                    <dt className="tw-text-xs tw-font-semibold tw-text-muted">Streak</dt>
                    <dd className="tw-text-sm tw-font-semibold tw-tabular-nums tw-text-ink tw-m-0">
                      {student.streakDays} {student.streakDays === 1 ? 'day' : 'days'}
                    </dd>
                  </div>
                )}
                {student.email && (
                  <div className="tw-col-span-2 sm:tw-col-span-1 tw-min-w-0">
                    <dt className="tw-text-xs tw-font-semibold tw-text-muted">Email</dt>
                    <dd className="tw-text-sm tw-text-ink tw-m-0 tw-break-all">{student.email}</dd>
                  </div>
                )}
                {student.collegeName && (
                  <div className="tw-col-span-2 sm:tw-col-span-2">
                    <dt className="tw-text-xs tw-font-semibold tw-text-muted">College</dt>
                    <dd className="tw-text-sm tw-text-ink tw-m-0">{student.collegeName}</dd>
                  </div>
                )}
                {student.department && (
                  <div>
                    <dt className="tw-text-xs tw-font-semibold tw-text-muted">Department</dt>
                    <dd className="tw-text-sm tw-text-ink tw-m-0">{student.department}</dd>
                  </div>
                )}
              </dl>

              {hasProgress && (
                <div className="tw-grid tw-gap-1.5 tw-pt-2 tw-border-t tw-border-solid tw-border-outlineVariant">
                  <ProgressBar
                    percent={clampPercent(progress.percent)}
                    label="Overall course progress"
                    ariaLabel="Overall course progress"
                  />
                  <div className="tw-flex tw-flex-wrap tw-gap-2 tw-text-xs tw-text-muted">
                    {progress.completedTopics != null && progress.totalTopics != null && (
                      <span className="tw-tabular-nums">
                        {progress.completedTopics} / {progress.totalTopics} topics
                      </span>
                    )}
                    {progress.completedModules != null && progress.totalModules != null && (
                      <span className="tw-tabular-nums">
                        {progress.completedModules} / {progress.totalModules} modules
                      </span>
                    )}
                  </div>
                </div>
              )}

              <p id={lockNoteId} className="tw-text-xs tw-text-muted tw-m-0">
                <i className="bi bi-lock tw-mr-1.5" aria-hidden="true" />
                Role, course enrollment, and XP are locked and managed by the platform.
              </p>
            </div>
          </div>
        </div>
      </GlassCard>

      <GlassCard aria-labelledby={perfHeadingId}>
        <h2 id={perfHeadingId} className="tw-font-display tw-text-xl tw-font-bold tw-mb-4 tw-mt-0">
          Simulation Performance by Criterion
        </h2>
        {criterionPerformance.length === 0 ? (
          <EmptyState
            icon="bi-bar-chart-line"
            title="No simulation performance yet"
            message="Complete simulation attempts to see your average score per criterion."
          />
        ) : (
          <ul className="tw-list-none tw-p-0 tw-m-0 tw-grid tw-gap-4">
            {criterionPerformance.map((criterion, index) => {
              const avg = clampPercent(criterion.averagePercent);
              const tone = avg >= 65 ? 'tw-bg-success' : avg >= 40 ? 'tw-bg-primary' : 'tw-bg-gold';
              const attempts = criterion.attempts != null ? Number(criterion.attempts) : null;
              const label = criterion.label || criterion.key || `Criterion ${index + 1}`;
              return (
                <li key={criterion.key || `${label}-${index}`} className="tw-grid tw-gap-1.5">
                  <ProgressBar
                    percent={avg}
                    label={label}
                    ariaLabel={`${label}: ${avg}% average`}
                    tone={tone}
                  />
                  {attempts != null && Number.isFinite(attempts) && (
                    <div>
                      <Chip icon="bi-arrow-repeat" tone="tw-text-muted tw-border-outlineVariant tw-bg-containerLow">
                        <span className="tw-font-mono tw-tabular-nums">{attempts}</span>{' '}
                        attempt{attempts === 1 ? '' : 's'}
                      </Chip>
                    </div>
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </GlassCard>

      <GlassCard aria-labelledby={certHeadingId}>
        <h2 id={certHeadingId} className="tw-font-display tw-text-xl tw-font-bold tw-mb-4 tw-mt-0">
          Certificates
        </h2>
        {certificates.length === 0 ? (
          <EmptyState
            icon="bi-patch-check"
            title="No certificates yet"
            message="Certificates you earn will appear here with code, status, and issue date."
          />
        ) : (
          <ul className="tw-list-none tw-p-0 tw-m-0 tw-grid tw-gap-2">
            {certificates.map((cert, index) => {
              const issuedDate = formatDate(cert.issuedAt);
              return (
                <li
                  key={cert.id ?? cert.code ?? index}
                  className="tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-3 tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3"
                >
                  <div className="tw-min-w-0 tw-flex-1">
                    <p className="tw-text-sm tw-font-semibold tw-text-ink tw-m-0">
                      {cert.courseTitle || 'Certificate'}
                    </p>
                    <p className="tw-text-xs tw-text-muted tw-m-0 tw-mt-0.5 tw-flex tw-flex-wrap tw-gap-x-3 tw-gap-y-0.5">
                      <span className="tw-font-mono tw-tabular-nums">
                        Code: {cert.code || '—'}
                      </span>
                      <span>
                        {issuedDate ? `Issued ${issuedDate}` : 'Issue date unavailable'}
                      </span>
                    </p>
                  </div>
                  <StatusChip status={cert.status} />
                </li>
              );
            })}
          </ul>
        )}
      </GlassCard>

      <GlassCard aria-labelledby={assignHeadingId}>
        <h2 id={assignHeadingId} className="tw-font-display tw-text-xl tw-font-bold tw-mb-4 tw-mt-0">
          Assignment History
        </h2>
        {assignmentHistory.length === 0 ? (
          <EmptyState
            icon="bi-journal-check"
            title="No assignment history yet"
            message="Your assigned tracks and completion status will appear here."
          />
        ) : (
          <ul className="tw-list-none tw-p-0 tw-m-0 tw-grid tw-gap-2">
            {assignmentHistory.map((item, index) => {
              const due = formatDate(item.dueDate);
              const completed = item.completedTopics != null ? Number(item.completedTopics) : null;
              const total = item.totalTopics != null ? Number(item.totalTopics) : null;
              const showRatio = completed != null && total != null && Number.isFinite(completed) && Number.isFinite(total);
              const pct = showRatio && total > 0 ? clampPercent((completed / total) * 100) : null;
              return (
                <li
                  key={item.id ?? `${item.title || 'assignment'}-${index}`}
                  className="tw-grid tw-gap-2 tw-rounded-lasak tw-border tw-border-solid tw-border-outlineVariant tw-bg-containerLow tw-p-3"
                >
                  <div className="tw-flex tw-flex-wrap tw-items-start tw-justify-between tw-gap-2">
                    <div className="tw-min-w-0 tw-flex-1">
                      <p className="tw-text-sm tw-font-semibold tw-text-ink tw-m-0">
                        {item.title || 'Untitled assignment'}
                      </p>
                      <p className="tw-text-xs tw-text-muted tw-m-0 tw-mt-0.5 tw-flex tw-flex-wrap tw-gap-x-3 tw-gap-y-0.5">
                        {due && <span>Due {due}</span>}
                        {showRatio && (
                          <span className="tw-tabular-nums">
                            {completed} / {total} topics
                          </span>
                        )}
                      </p>
                    </div>
                    <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-1.5">
                      {item.isEffective && <Chip icon="bi-check2-circle">Effective</Chip>}
                      <StatusChip status={item.status} />
                    </div>
                  </div>
                  {pct != null && (
                    <ProgressBar
                      percent={pct}
                      ariaLabel={`${item.title || 'Assignment'} progress: ${pct}%`}
                    />
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </GlassCard>

      <GlassCard aria-labelledby={activityHeadingId}>
        <h2 id={activityHeadingId} className="tw-font-display tw-text-xl tw-font-bold tw-mb-4 tw-mt-0">
          Recent Learning Activity
        </h2>
        {activity.length === 0 ? (
          <EmptyState
            icon="bi-clock-history"
            title="No recent activity yet"
            message="Recent topic completions, simulation attempts, and milestones will appear here."
          />
        ) : (
          <ul className="tw-list-none tw-p-0 tw-m-0 tw-grid tw-gap-2">
            {activity.map((entry, index) => {
              const timestamp = formatDateTime(entry.at);
              const validDate = entry.at && !Number.isNaN(new Date(entry.at).getTime());
              return (
                <li
                  key={entry.id ?? `${entry.type || 'activity'}-${entry.at || index}`}
                  className="tw-flex tw-items-start tw-gap-3 tw-py-2 tw-border-b tw-border-solid tw-border-outlineVariant last:tw-border-b-0"
                >
                  <span
                    className="tw-flex tw-shrink-0 tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-lg tw-bg-primarySoft tw-text-primary"
                    aria-hidden="true"
                  >
                    <i className={`bi ${getActivityIcon(entry.type)}`} />
                  </span>
                  <div className="tw-flex-1 tw-min-w-0">
                    <p className="tw-text-sm tw-font-semibold tw-text-ink tw-m-0">
                      {entry.label || entry.type || 'Activity'}
                    </p>
                    {entry.detail && (
                      <p className="tw-text-xs tw-text-muted tw-m-0 tw-mt-0.5">{entry.detail}</p>
                    )}
                  </div>
                  {timestamp && (
                    <time
                      dateTime={validDate ? new Date(entry.at).toISOString() : undefined}
                      className="tw-text-xs tw-text-muted tw-whitespace-nowrap tw-shrink-0"
                    >
                      {timestamp}
                    </time>
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </GlassCard>
    </div>
  );
}
