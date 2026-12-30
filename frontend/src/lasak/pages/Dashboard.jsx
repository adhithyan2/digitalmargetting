import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import AppShell from '../components/AppShell';
import { Button, Chip, EmptyState, ErrorState, GlassCard, LoadingSkeleton, ProgressBar, DataSourceBadge, SkillFormulaNote, SkillScore, StatCard, StatusChip } from '../components/primitives';
import { useLasakData } from '../hooks/useLasakData';
import { dismissOnboarding, getDashboard, getMap } from '../services/lasakApi';
import {
  AchievementHistory, BookmarksCard, StreakCalendar, WeakSkillRecommendations,
} from '../components/StudentPolish';

// Dashboard + map together so the Learning Roadmap shows real phase/module
// states. Both fetchers fall back to labelled demo data on their own; if only
// the map fell back, the roadmap carries its own simulated badge.
async function getDashboardWithRoadmap() {
  const [dashboard, map] = await Promise.all([getDashboard(), getMap()]);
  return { ...dashboard, phases: map.phases || [], mapSimulated: Boolean(map.simulated) };
}

function ProgressRing({ percent, completed, total }) {
  const clamped = Math.max(0, Math.min(100, percent));
  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  return (
    <div className="tw-relative tw-w-[140px] tw-h-[140px] tw-mx-auto" role="img"
      aria-label={`Course progress ${clamped} percent, ${completed} of ${total} modules complete`}>
      <svg viewBox="0 0 140 140" className="tw-w-full tw-h-full -tw-rotate-90" aria-hidden="true">
        <circle cx="70" cy="70" r={radius} fill="none" stroke="#E2E8F0" strokeWidth="12" />
        <circle cx="70" cy="70" r={radius} fill="none" stroke="#2563EB" strokeWidth="12"
          strokeLinecap="round" strokeDasharray={circumference}
          strokeDashoffset={circumference * (1 - clamped / 100)} className="lasak-bar" />
      </svg>
      <span className="tw-absolute tw-inset-0 tw-flex tw-flex-col tw-items-center tw-justify-center">
        <span className="tw-font-display tw-text-3xl tw-font-bold tw-text-ink tw-tabular-nums">{clamped}%</span>
        <span className="tw-text-xs tw-text-muted tw-tabular-nums">{completed}/{total} modules</span>
      </span>
    </div>
  );
}

const MODULE_PILL = {
  completed: 'completed',
  current: 'in_progress',
  boss: 'in_progress',
  locked: 'locked',
};

function RoadmapModuleCard({ module: m }) {
  const locked = m.state === 'locked';
  return (
    <article className={`lasak-glass tw-rounded-2xl tw-shadow-glass tw-p-5 tw-flex tw-flex-col tw-gap-2 tw-min-w-0 ${locked ? 'tw-opacity-75' : ''}`}
      aria-label={`Module ${m.code}: ${m.title}`}>
      <p className="tw-flex tw-items-center tw-justify-between tw-gap-2">
        <span className="tw-text-xs tw-font-bold tw-tracking-wide tw-text-primary">Module {m.code}</span>
        <StatusChip status={MODULE_PILL[m.state] || 'locked'} />
      </p>
      <h4 className="tw-font-display tw-font-bold tw-text-ink tw-leading-snug">{m.title}</h4>
      {m.subtitle && <p className="tw-text-sm tw-text-muted">{m.subtitle}</p>}
      <p className="tw-flex tw-items-center tw-gap-3 tw-text-xs tw-text-muted">
        <span className="tw-text-gold" aria-label={`${m.stars} of 3 stars`}>
          {[1, 2, 3].map((s) => <i key={s} className={`bi ${s <= m.stars ? 'bi-star-fill' : 'bi-star'}`} aria-hidden="true" />)}
        </span>
        <span className="tw-tabular-nums">{m.xpReward} XP</span>
        {m.isBoss && <span className="tw-font-semibold tw-text-gold"><i className="bi bi-trophy-fill tw-mr-1" aria-hidden="true" />Boss challenge</span>}
      </p>
      <p className="tw-mt-auto tw-pt-3">
        {locked ? (
          <button type="button" disabled aria-disabled="true"
            title="Complete the previous module to unlock this one."
            className="tw-w-full tw-inline-flex tw-items-center tw-justify-center tw-gap-2 tw-min-h-[44px] tw-px-5 tw-py-2 tw-rounded-xl tw-font-semibold tw-text-sm tw-bg-container tw-text-muted">
            <i className="bi bi-lock-fill" aria-hidden="true" /> Locked
          </button>
        ) : m.state === 'completed' ? (
          <Button to={`/learn/${m.id}`} variant="ghost" className="tw-w-full">
            <i className="bi bi-arrow-repeat" aria-hidden="true" /> Open for Revision
          </Button>
        ) : (
          <Button to={`/learn/${m.id}`} className="tw-w-full">
            <i className="bi bi-play-fill" aria-hidden="true" /> Continue
          </Button>
        )}
      </p>
    </article>
  );
}

function OnboardingCard({ onboarding }) {
  const [hidden, setHidden] = useState(false);
  if (!onboarding || onboarding.dismissed || onboarding.allDone || hidden) return null;
  const dismiss = async () => {
    setHidden(true);
    try { await dismissOnboarding(); } catch { /* stays hidden this visit */ }
  };
  return (
    <GlassCard aria-label="Getting started checklist" className="tw-mb-4">
      <div className="tw-flex tw-items-start tw-gap-3">
        <div className="tw-flex-1">
          <p className="tw-text-xs tw-font-bold tw-tracking-widest tw-text-primary">GETTING STARTED</p>
          <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mt-1">
            Your first steps ({onboarding.completed}/{onboarding.total})
          </h2>
        </div>
        <button type="button" onClick={dismiss} aria-label="Dismiss getting started checklist"
          className="tw-text-muted hover:tw-text-ink tw-p-2">
          <i className="bi bi-x-lg" aria-hidden="true" />
        </button>
      </div>
      <ProgressBar percent={Math.round(100 * onboarding.completed / onboarding.total)}
        label="Onboarding progress" />
      <ol className="tw-grid tw-gap-2 tw-mt-4 sm:tw-grid-cols-2">
        {onboarding.steps.map((step) => (
          <li key={step.key}>
            <Link to={step.path}
              className="tw-flex tw-items-start tw-gap-3 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant tw-p-3 hover:tw-border-primary">
              <i className={`bi ${step.done ? 'bi-check-circle-fill tw-text-[#16A34A]' : 'bi-circle tw-text-muted'} tw-text-lg`}
                aria-hidden="true" />
              <span>
                <span className={`tw-block tw-font-semibold tw-text-sm ${step.done ? 'tw-text-muted tw-line-through' : 'tw-text-ink'}`}>
                  {step.label}
                </span>
                <span className="tw-block tw-text-xs tw-text-muted tw-mt-0.5">{step.hint}</span>
              </span>
            </Link>
          </li>
        ))}
      </ol>
    </GlassCard>
  );
}

export default function Dashboard() {
  const { status, data, error, retry } = useLasakData(getDashboardWithRoadmap);
  if (status === 'loading') return <AppShell><LoadingSkeleton rows={4} label="Loading dashboard" /></AppShell>;
  if (status === 'error') return <AppShell><ErrorState message={error?.message} onRetry={retry} /></AppShell>;

  const { student, courseProgress, skills, continueLearning, recentActivity, deadlines } = data;
  const weakSkills = data.weakSkills?.length ? data.weakSkills : skills.filter((s) => s.weak);
  const xpDenominator = student.xp + student.xpToNextLevel;
  const xpPercent = xpDenominator > 0 ? Math.round((student.xp / xpDenominator) * 100) : 0;
  const skillsAvg = skills.length
    ? Math.round(skills.reduce((sum, s) => sum + s.score, 0) / skills.length)
    : null;
  const currentModuleId = continueLearning?.moduleId ?? courseProgress.currentModuleId;
  const currentPhase = (data.phases || []).find((phase) =>
    phase.modules.some((m) => String(m.id) === String(currentModuleId)));
  return (
    <AppShell student={student}>
      <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-mb-6">
        <div className="tw-flex-1 tw-min-w-[220px]">
          <h1 className="tw-font-display tw-text-3xl sm:tw-text-4xl tw-font-bold tw-text-ink">Welcome back, {student.name}</h1>
          <p className="tw-text-muted tw-mt-1">Digital Marketing with AI Agents — keep your streak alive.</p>
        </div>
        <DataSourceBadge simulated={data.simulated} fallbackReason={data.fallbackReason} />
      </div>

      <OnboardingCard onboarding={data.onboarding} />

      {data.nextAction && (
        <GlassCard aria-label="Your next action" className="tw-mb-4">
          <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3">
            <div className="tw-flex-1 tw-min-w-[220px]">
              <p className="tw-text-xs tw-font-bold tw-tracking-widest tw-text-primary">YOUR NEXT ACTION</p>
              <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mt-1">{data.nextAction.label}</h2>
              {data.nextAction.reason && <p className="tw-text-sm tw-text-muted tw-mt-1">{data.nextAction.reason}</p>}
            </div>
            <Button to={data.nextAction.path || '/map'}>
              <i className="bi bi-arrow-right-circle" aria-hidden="true" /> Start now
            </Button>
          </div>
        </GlassCard>
      )}

      {/* Continue learning + course progress ring */}
      <div className="tw-grid tw-gap-4 lg:tw-grid-cols-3 tw-mb-4">
        <GlassCard aria-label="Continue learning" className="lg:tw-col-span-2">
          <p className="tw-flex tw-flex-wrap tw-items-center tw-gap-2">
            <span className="tw-text-xs tw-font-bold tw-tracking-widest tw-text-primary">CONTINUE LEARNING</span>
            {currentPhase && (
              <Chip icon="bi-flag">Phase {currentPhase.order} · {currentPhase.title}</Chip>
            )}
            {continueLearning?.moduleCode && (
              <Chip icon="bi-book">Module {continueLearning.moduleCode}</Chip>
            )}
          </p>
          {continueLearning ? (
            <>
              <h2 className="tw-font-display tw-text-2xl tw-font-bold tw-text-ink tw-mt-2">{continueLearning.title}</h2>
              {continueLearning.subtitle && <p className="tw-text-muted tw-text-sm tw-mt-1">{continueLearning.subtitle}</p>}
              {continueLearning.step && (
                <p className="tw-mt-3">
                  <Chip icon="bi-signpost-split" tone="tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FFFBEB]">
                    Next step: {continueLearning.step[0].toUpperCase() + continueLearning.step.slice(1)}
                  </Chip>
                </p>
              )}
            </>
          ) : (
            <EmptyState icon="bi-flag" title="Nothing in progress" message="You have no current module right now. Open the World Map to see what is next." />
          )}
          <div className="tw-mt-5 tw-grid tw-gap-3">
            <ProgressBar percent={courseProgress.percent} label={`Course progress · ${courseProgress.completedModules} of ${courseProgress.totalModules} modules`} />
            <ProgressBar percent={xpPercent} label={`Level ${student.level} progress`} tone="tw-bg-secondary" />
          </div>
          <div className="tw-flex tw-flex-wrap tw-gap-3 tw-mt-5">
            {continueLearning?.path && (
              <Button to={continueLearning.path}><i className="bi bi-play-fill" aria-hidden="true" /> Continue Learning</Button>
            )}
            <Button to="/map" variant="ghost"><i className="bi bi-map" aria-hidden="true" /> Open World Map</Button>
          </div>
        </GlassCard>

        <GlassCard aria-label="Course progress" className="tw-text-center">
          <h2 className="tw-font-display tw-text-lg tw-font-bold tw-text-ink tw-mb-3">Course Progress</h2>
          <ProgressRing percent={courseProgress.percent}
            completed={courseProgress.completedModules} total={courseProgress.totalModules} />
          <p className="tw-text-sm tw-text-muted tw-mt-3">
            <span className="tw-font-semibold tw-text-ink tw-tabular-nums">{courseProgress.completedModules}</span> of{' '}
            <span className="tw-font-semibold tw-text-ink tw-tabular-nums">{courseProgress.totalModules}</span> modules completed
          </p>
        </GlassCard>
      </div>

      {/* Learning statistics (real dashboard data only) */}
      <section aria-label="Learning statistics" className="tw-mb-8">
        <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mb-3">Learning Statistics</h2>
        <div className="tw-grid tw-gap-4 tw-grid-cols-2 md:tw-grid-cols-3 xl:tw-grid-cols-5">
          <StatCard icon="bi-check2-circle" label="Modules completed"
            value={`${courseProgress.completedModules}/${courseProgress.totalModules}`}
            hint={`${courseProgress.percent}% of course`} />
          <StatCard icon="bi-stars" label="Total XP" value={student.xp.toLocaleString()} hint={`${student.xpToNextLevel} to next level`} />
          <StatCard icon="bi-trophy" label="Level" value={student.level} />
          <StatCard icon="bi-fire" label="Day streak" value={student.streakDays} />
          {skillsAvg != null && (
            <StatCard icon="bi-graph-up" label="Skills average" value={`${skillsAvg}%`} hint={`${skills.length} skills tracked`} />
          )}
        </div>
      </section>

      {/* Learning roadmap, grouped by phase */}
      {(data.phases || []).length > 0 && (
        <section aria-label="Learning roadmap" className="tw-mb-8">
          <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-mb-4">
            <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-flex-1">Learning Roadmap</h2>
            {data.mapSimulated && !data.simulated && <DataSourceBadge simulated />}
            <Link to="/map" className="tw-text-sm tw-font-semibold tw-text-primary hover:tw-underline">
              Open World Map <i className="bi bi-arrow-right" aria-hidden="true" />
            </Link>
          </div>
          <div className="tw-grid tw-gap-8">
            {data.phases.map((phase) => {
              const done = phase.modules.filter((m) => m.state === 'completed').length;
              return (
                <div key={phase.id}>
                  <div className="tw-flex tw-flex-wrap tw-items-baseline tw-justify-between tw-gap-2 tw-mb-3">
                    <h3 className="tw-font-display tw-text-lg tw-font-bold tw-text-ink">
                      <span className="tw-text-primary tw-text-sm tw-font-bold tw-tracking-wide tw-mr-2">PHASE {phase.order}</span>
                      {phase.title}
                    </h3>
                    <span className="tw-text-xs tw-text-muted tw-tabular-nums">{done}/{phase.modules.length} modules complete</span>
                  </div>
                  <div className="tw-grid tw-gap-4 sm:tw-grid-cols-2 xl:tw-grid-cols-3">
                    {phase.modules.map((m) => <RoadmapModuleCard key={m.id} module={m} />)}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      <div className="tw-grid tw-gap-4 lg:tw-grid-cols-3">
        <div className="tw-grid tw-gap-4 lg:tw-col-span-2 tw-content-start">
          <GlassCard aria-label="Skill scores">
            <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mb-4">Skill Scores</h2>
            {skills.length === 0
              ? <EmptyState icon="bi-graph-up" title="No skill scores yet" message="Skill scores appear as you complete topics and challenges." />
              : (
                <div className="tw-grid tw-gap-4 sm:tw-grid-cols-2">
                  {skills.map((s) => <SkillScore key={s.key} skill={s} />)}
                </div>
              )}
            <SkillFormulaNote formula={data.skillFormula} />
          </GlassCard>

          <WeakSkillRecommendations recommendations={data.weakSkillRecommendations || []} />

          <GlassCard aria-label="Recent simulation results">
            <div className="tw-flex tw-items-center tw-gap-2 tw-mb-3">
              <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-flex-1">Recent Simulation Results</h2>
              <Link to="/simulations" className="tw-text-sm tw-font-semibold tw-text-primary hover:tw-underline">All labs</Link>
            </div>
            {(data.recentSimulationResults || []).length === 0
              ? <EmptyState icon="bi-flask" title="No lab attempts yet" message="Open a topic lab and perform your first real-world task simulation." />
              : (
                <ul className="tw-grid tw-gap-2">
                  {data.recentSimulationResults.map((r) => (
                    <li key={r.attemptId} className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-py-2 tw-border-b tw-border-solid tw-border-outlineVariant last:tw-border-b-0">
                      <span className="tw-font-mono tw-font-bold tw-tabular-nums">{r.score}%</span>
                      <StatusChip status={r.passed ? 'passed' : 'failed'} />
                      <Link to={r.path} className="tw-text-sm tw-font-semibold tw-text-primary hover:tw-underline tw-flex-1 tw-min-w-[160px]">{r.labTitle}</Link>
                      {r.durationSeconds != null && <span className="tw-text-xs tw-text-muted">{Math.max(1, Math.round(r.durationSeconds / 60))} min</span>}
                      {r.xpAwarded > 0 && <Chip icon="bi-stars">+{r.xpAwarded} XP</Chip>}
                    </li>
                  ))}
                </ul>
              )}
          </GlassCard>

          {(data.remedialPractice || []).length > 0 && (
            <GlassCard aria-label="Recommended remedial practice">
              <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mb-3">Recommended Practice</h2>
              <ul className="tw-grid tw-gap-3">
                {data.remedialPractice.map((r) => (
                  <li key={r.labSlug} className="tw-flex tw-flex-wrap tw-items-center tw-gap-3">
                    <div className="tw-flex-1 tw-min-w-[200px]">
                      <Link to={r.path} className="tw-font-semibold tw-text-primary hover:tw-underline">{r.title}</Link>
                      <p className="tw-text-xs tw-text-muted tw-mt-0.5">{r.reason}</p>
                      {(r.weakCriteria || []).length > 0 && (
                        <p className="tw-flex tw-flex-wrap tw-gap-1.5 tw-mt-1.5">
                          {r.weakCriteria.map((w) => <Chip key={w.key || w.label} icon="bi-bullseye">{w.label} {w.percent}%</Chip>)}
                        </p>
                      )}
                    </div>
                    <Button to={r.path} variant="ghost">Practise</Button>
                  </li>
                ))}
              </ul>
            </GlassCard>
          )}

          <GlassCard aria-label="Recent activity">
            <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mb-3">Recent Activity</h2>
            {recentActivity.length === 0
              ? <EmptyState icon="bi-activity" title="No activity yet" message="Complete a topic and it will show up here." />
              : (
                <ul className="tw-grid tw-gap-2">
                  {recentActivity.map((a) => (
                    <li key={a.id} className="tw-flex tw-items-center tw-gap-3 tw-py-2 tw-border-b tw-border-solid tw-border-outlineVariant last:tw-border-b-0">
                      <i className="bi bi-check-circle-fill tw-text-success" aria-hidden="true" />
                      <span className="tw-flex-1 tw-text-sm">{a.label}<span className="tw-block tw-text-xs tw-text-muted">{a.when}</span></span>
                      <Chip icon="bi-stars">+<span className="tw-tabular-nums">{a.xp}</span> XP</Chip>
                    </li>
                  ))}
                </ul>
              )}
          </GlassCard>
        </div>

        <div className="tw-grid tw-gap-4 tw-content-start">
          <GlassCard aria-label="Upcoming deadlines">
            <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mb-3">Deadlines</h2>
            {deadlines.length === 0
              ? <EmptyState icon="bi-calendar-check" title="No deadlines" message="Nothing due right now. Nice work." />
              : (
                <ul className="tw-grid tw-gap-3">
                  {deadlines.map((d) => (
                    <li key={d.id} className="tw-flex tw-gap-3 tw-items-start">
                      <i className="bi bi-calendar-event tw-text-gold tw-mt-0.5" aria-hidden="true" />
                      <span className="tw-text-sm">{d.label}<span className="tw-block tw-text-xs tw-text-muted">{d.dueLabel}</span></span>
                    </li>
                  ))}
                </ul>
              )}
          </GlassCard>

          <StreakCalendar calendar={data.streakCalendar || []} streakDays={student.streakDays} />

          <BookmarksCard limit={5} />

          <AchievementHistory history={data.achievementHistory || []} limit={5} />

          <GlassCard aria-label="Focus areas">
            <h2 className="tw-font-display tw-text-xl tw-font-bold tw-text-ink tw-mb-3">Focus Areas</h2>
            {weakSkills.length === 0
              ? <EmptyState icon="bi-bullseye" title="No weak skills" message="All skills are on track." />
              : (
                <ul className="tw-grid tw-gap-4">
                  {weakSkills.map((s) => (
                    <li key={s.key}>
                      <SkillScore skill={s} />
                      <p className="tw-text-xs tw-text-muted tw-mt-1">{s.tip}</p>
                    </li>
                  ))}
                </ul>
              )}
          </GlassCard>
        </div>
      </div>
    </AppShell>
  );
}
