import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsAdmin } from './helpers.js';

// Increment 24: Simulator Explore — all simulators in one place,
// click a card -> dedicated practice page. v3 Phase 3: real students are
// redirected to Assignments; staff/admin keep Explore (list/search/filter
// below, as admin) and the demo student keeps it for testing, so practice
// scoring (student-only APIs) runs as the demo student when demo accounts
// are enabled, else skips.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('simulator explore: list, search, filter (admin)', async ({ page }) => {
  await loginAsAdmin(page);
  await page.goto('/simulators');
  await expect(page).toHaveURL(/\/simulators$/);
  await expect(page.getByRole('heading', { name: 'Simulator Explore' }))
    .toBeVisible();
  await expect(page.getByText('65 topic labs')).toBeVisible();
  await expect(page.getByText('31 tools')).toBeVisible();
  await expect(page.getByText('5 team practices')).toBeVisible();
  await expect(page.getByRole('heading', { name: /Module Simulations/ }))
    .toBeVisible();
  await expect(page.getByRole('heading', { name: /Topic Practice Labs/ }))
    .toBeVisible();
  if (process.env.DEMO_CAPTURE) {
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${DEMO_DIR}/33-simulator-explore.png` });
  }

  // Search narrows to the budget practice.
  await page.getByLabel('Search simulators').fill('budget scenario');
  await expect(page.getByText(/Showing 2 of/)).toBeVisible();
  await expect(page.getByRole('link', {
    name: 'Practise Budget Scenario Calculator',
  })).toBeVisible();

  // Type filter shows only team practices.
  await page.goto('/simulators');
  await page.getByRole('button', { name: 'Team Simulator Practices' }).click();
  await expect(page.getByText(/Showing 5 of/)).toBeVisible();
  await expect(page.getByRole('link', {
    name: 'Practise Module 01 Business Strategy Lab (10 stages)',
  })).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('simulator practice: budget calculator (demo student)', async ({ page, request }) => {
  const config = await (await request.get(
    'http://127.0.0.1:5000/api/lasak/demo-config')).json();
  test.skip(!config.demoEnabled,
    'LASAK_DEMO_ACCOUNTS not enabled; practice scoring is student-only');
  await page.goto('/login');
  await page.getByRole('button', { name: 'Student', exact: true }).click();
  await expect(page).toHaveURL(/\/assignments/);

  await page.goto('/simulators');
  await page.getByLabel('Search simulators').fill('budget scenario');
  await expect(page.getByText(/Showing 2 of/)).toBeVisible();
  await page.getByRole('link', { name: 'Practise Budget Scenario Calculator' })
    .click();
  await expect(page).toHaveURL(/\/simulators\/practice\/budget-calculator$/);
  await expect(page.getByRole('heading', { name: 'Budget Scenario Calculator' }).first())
    .toBeVisible();
  await page.getByRole('button', { name: 'Calculate scenarios' }).click();
  await expect(page.getByText(/Break-even CPA/)).toBeVisible();
  await expectNoHorizontalOverflow(page);
  if (process.env.DEMO_CAPTURE) {
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${DEMO_DIR}/34-simulator-practice.png` });
  }
});
