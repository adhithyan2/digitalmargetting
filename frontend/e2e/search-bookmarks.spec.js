import { test, expect } from './fixtures.js';
import {
  expectNoHorizontalOverflow, loginAsAdmin, loginAsStudent,
} from './helpers.js';

// Increment 7 frontend polish: shell search, bookmarks, profile widgets,
// and admin Content sub-tabs. v3 Phase 3: students have no shell search or
// dashboard — search coverage runs as admin (staff shell unchanged),
// bookmarks via the assignment journey map + Student Profile.
// Runs at both project viewports
// (1280 + 390). Bookmark toggling restores its starting state so the spec
// is re-runnable against the seeded backend; in demo fallback the toggle
// must explain instead of faking a save.

test('admin: shell search finds course content', async ({ page }) => {
  await loginAsAdmin(page);
  await page.goto('/dashboard');
  await expectNoHorizontalOverflow(page);

  const nav = page.getByRole('navigation', { name: 'Primary' });
  await expect(nav.getByRole('link', { name: /Dashboard/ })).toBeAttached();
  await expect(nav.getByRole('link', { name: /Search/ })).toBeAttached();

  await page.getByLabel('Search the course').fill('Google Ads');
  await page.getByLabel('Search the course').press('Enter');
  await expect(page).toHaveURL(/\/search\?q=Google(%20|\+)Ads/);
  await expect(page.getByRole('heading', { name: 'Search the Course' })).toBeVisible();
  await expect(page.getByRole('heading', { name: /results? for/ })).toBeVisible();
  await expectNoHorizontalOverflow(page);

  // A result links into the lesson shell.
  const resultLink = page.locator('a[href^="/learn/"]').first();
  await expect(resultLink).toBeVisible();
  await resultLink.click();
  await expect(page).toHaveURL(/\/learn\//);
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('admin: search with no matches shows an empty state', async ({ page }) => {
  await loginAsAdmin(page);
  await page.goto('/search?q=zzzz-no-such-topic');
  await expect(page.getByText('No matches found')).toBeVisible();
  await expect(page.getByRole('link', { name: /Open World Map/ })).toBeVisible();
});

test('student: assignment map nodes and profile widgets', async ({ page }) => {
  await loginAsStudent(page);

  // Profile polish widgets render (live or labelled demo).
  await page.goto('/profile');
  await expect(page.getByRole('heading', { name: /Recommended Practice/ })).toBeVisible();
  await expect(page.getByRole('heading', { name: /Streak Calendar/ })).toBeVisible();
  await expect(page.getByRole('heading', { name: /Bookmarks/ })).toBeVisible();
  await expect(page.getByRole('heading', { name: /Achievement History/ })).toBeVisible();
  await expectNoHorizontalOverflow(page);

  await page.goto('/assignments');
  await page.getByRole('link', { name: /^Continue / }).first().click();
  await expect(page).toHaveURL(/\/assignments\/\d+\/map$/);
  await expect(page.locator('[data-module-node]')).toHaveCount(18);
  await expectNoHorizontalOverflow(page);

  await page.goto('/profile');
  await expect(page.getByRole('heading', { name: /Bookmarks/ })).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('admin: content sub-tabs keep the tab short', async ({ page }) => {
  await loginAsAdmin(page);
  await page.goto('/lasak-admin');
  await expect(page.getByRole('heading', { name: 'LASAK Admin' })).toBeVisible();
  await page.getByRole('tab', { name: /Content/ }).click();

  // Overview sub-tab is the landing view (completeness + review queue).
  await expect(page.getByRole('heading', { name: 'Content completeness' })).toBeVisible();
  await expect(page.getByRole('heading', { name: /Review queue/ })).toBeVisible();
  await expect(page.getByLabel('Search queue')).toBeVisible();

  await page.getByRole('tab', { name: /Lessons/ }).click();
  await expect(page.getByRole('heading', { name: /Lessons \(\d+\)/ })).toBeVisible();
  await expect(page.getByLabel('Search lessons')).toBeVisible();
  await expectNoHorizontalOverflow(page);

  await page.getByRole('tab', { name: /Questions/ }).click();
  await expect(page.getByRole('heading', { name: /Questions \(\d+\)/ })).toBeVisible();
  await expect(page.getByLabel('Search questions')).toBeVisible();

  await page.getByRole('tab', { name: /Completeness & review/ }).click();
  await expect(page.getByRole('heading', { name: 'Content completeness' })).toBeVisible();
  await expectNoHorizontalOverflow(page);
});
