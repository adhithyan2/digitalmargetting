import { test, expect } from './fixtures.js';
import {
  expectNoHorizontalOverflow, loginAsAdmin, loginAsStudent,
} from './helpers.js';

// v3 Phase 3: student nav is exactly Student Profile / Assignments /
// AI Tutor / Rewards Balance; Assignments is the journey entry and the
// default student landing; retired student URLs redirect into the journey;
// staff/admin navigation and pages are unaffected.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

const STUDENT_NAV = ['Student Profile', 'Assignments', 'AI Tutor', 'Rewards Balance'];
const RETIRED_TO_ASSIGNMENTS = [
  '/dashboard', '/map', '/search', '/simulations', '/tools',
  '/capstone', '/leaderboard', '/notifications', '/simulators',
  '/simulators/practice/budget-calculator',
];

test('student lands on Assignments with exactly the 4-item nav', async ({ page }) => {
  await loginAsStudent(page);
  await expect(page.getByRole('heading', { name: 'Assignments', exact: true }))
    .toBeVisible();
  await expectNoHorizontalOverflow(page);

  const nav = page.getByRole('navigation', { name: 'Primary' });
  const labels = await nav.getByRole('link').allInnerTexts();
  expect(labels.map((t) => t.trim())).toEqual(STUDENT_NAV);
  await expect(nav.getByRole('link', { name: 'Assignments' }))
    .toHaveAttribute('aria-current', 'page');

  // Minimal header: XP/level + profile menu; no search, no bell.
  await expect(page.getByText(/XP · Lv/)).toBeVisible();
  await expect(page.getByLabel('Search the course')).toHaveCount(0);
  await expect(page.getByRole('button', { name: /Notifications/ })).toHaveCount(0);

  // Profile menu holds profile link, theme toggle and logout.
  await page.getByRole('button', { name: /Profile menu/ }).click();
  const menu = page.getByRole('menu', { name: 'Profile' });
  await expect(menu.getByRole('menuitem', { name: 'Student Profile' })).toBeVisible();
  await expect(menu.getByRole('menuitem', { name: 'Log out' })).toBeVisible();
  const theme = menu.getByRole('menuitem', { name: 'Toggle dark theme' });
  const wasDark = (await theme.getAttribute('aria-pressed')) === 'true';
  await theme.click();
  await expect(theme).toHaveAttribute('aria-pressed', String(!wasDark));
  await theme.click();
  await expect(theme).toHaveAttribute('aria-pressed', String(wasDark));
  await page.keyboard.press('Escape');
  await expect(menu).toBeHidden();

  // Mobile: the nav is a bottom bar. Desktop: a left sidebar.
  const box = await nav.boundingBox();
  const viewport = page.viewportSize();
  if (viewport.width < 1024) {
    expect(box.y + box.height).toBeGreaterThan(viewport.height - 90);
    expect(box.width).toBeGreaterThan(viewport.width - 40);
  } else {
    expect(box.x).toBeLessThan(40);
    expect(box.width).toBeLessThan(300);
  }
});

test('student: journey card Continue opens the assignment map', async ({ page }) => {
  await loginAsStudent(page);
  await expect(page.getByText(/of \d+ topics completed/).first()).toBeVisible();
  await expect(page.getByText(/Current topic:/).first()).toBeVisible();
  await expect(page.getByText(/Due |No due date/).first()).toBeVisible();
  // Legacy coursework tasks remain below the journey cards.
  await expect(page.getByRole('heading', { name: 'Coursework tasks' })).toBeVisible();

  await page.getByRole('link', { name: /^Continue / }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/map$/);
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expect(page.getByText(/of \d+ topics completed/).first()).toBeVisible();
  await expect(page.getByRole('navigation', { name: 'Primary' })
    .getByRole('link', { name: 'Assignments' }))
    .toHaveAttribute('aria-current', 'page');

  // Phase 4 adventure map: topic level nodes link into the topic.
  await expect(page.locator('.journey-node')).toHaveCount(63);
  await expect(page.locator('a[data-journey-node]').first()).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('student: retired URLs redirect into the journey', async ({ page }) => {
  await loginAsStudent(page);
  for (const path of RETIRED_TO_ASSIGNMENTS) {
    await page.goto(path);
    await expect(page, `${path} should redirect to /assignments`)
      .toHaveURL(/\/assignments$/);
    await expect(page.getByRole('heading', { name: 'Assignments', exact: true }))
      .toBeVisible();
  }
  await page.goto('/certificates');
  await expect(page).toHaveURL(/\/profile$/);
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
});

test('student: Rewards Balance shows points, separate XP and history', async ({ page }) => {
  await loginAsStudent(page);
  await page.getByRole('navigation', { name: 'Primary' })
    .getByRole('link', { name: 'Rewards Balance' }).click();
  await expect(page).toHaveURL(/\/balance$/);
  await expect(page.getByRole('heading', { name: 'Rewards Balance' })).toBeVisible();
  await expect(page.getByText(/Rewards balance/)).toBeVisible();
  await expect(page.getByText(/\d+ points/).first()).toBeVisible();
  await expect(page.getByText(/XP \(separate\)/)).toBeVisible();
  await expect(page.getByRole('heading', { name: 'History' })).toBeVisible();
  await expect(page.getByText(/No rewards yet|Reward earned/).first()).toBeVisible();
  // Earn-only: no spending or payment controls.
  await expect(page.getByRole('button', { name: /spend|pay|buy|redeem/i }))
    .toHaveCount(0);
  await expectNoHorizontalOverflow(page);
});

test('admin: staff nav and retired-for-student pages are unaffected', async ({ page }) => {
  await loginAsAdmin(page);
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/dashboard$/);
  const nav = page.getByRole('navigation', { name: 'Primary' });
  for (const label of [
    'Dashboard', 'World Map', 'Search', 'Assignments', 'Simulators',
    'Tools Hub', 'Capstone', 'Certificates', 'Leaderboard',
    'Notifications', 'Tutor', 'Staff', 'Admin', 'Profile',
  ]) {
    await expect(nav.getByRole('link', { name: label, exact: true }),
      `staff nav should keep ${label}`).toBeAttached();
  }
  await expect(page.getByLabel('Search the course')).toBeAttached();
  await expect(page.getByRole('button', { name: /Notifications/ })).toBeVisible();

  await page.goto('/tools');
  await expect(page.getByRole('heading', { name: 'Tools Hub' })).toBeVisible();
  await page.goto('/simulators');
  await expect(page.getByRole('heading', { name: 'Simulator Explore' }))
    .toBeVisible();
  // Staff Assignments page keeps the legacy coursework list.
  await page.goto('/assignments');
  await expect(page.getByRole('heading', { name: 'Assignments', exact: true }))
    .toBeVisible();
  await expect(page.getByRole('heading', { name: 'All assignments' })).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

// Screenshot capture (Phase 3): DEMO_CAPTURE=1 npx playwright test
// e2e/v3-phase3-nav.spec.js (both projects -> 35 desktop, 36 mobile).
test('capture phase 3 assignments + mobile nav screenshots', async ({ page }) => {
  test.skip(!process.env.DEMO_CAPTURE, 'set DEMO_CAPTURE=1 to capture');
  test.setTimeout(120000);
  await loginAsStudent(page);
  await expect(page.getByRole('heading', { name: 'Assignments', exact: true }))
    .toBeVisible();
  await expect(page.getByText(/of \d+ topics completed/).first()).toBeVisible();
  await page.waitForTimeout(600);
  await expectNoHorizontalOverflow(page);
  const suffix = page.viewportSize().width < 1024
    ? '36-phase3-mobile-nav.png' : '35-phase3-assignments.png';
  await page.screenshot({ path: `${DEMO_DIR}/${suffix}` });
});
