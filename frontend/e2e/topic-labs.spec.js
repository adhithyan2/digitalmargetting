import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow, loginAsStudent } from './helpers.js';

test('student sets practice brand, opens M01 lab, submits, sees score/XP/retry', async ({ page }) => {
  await loginAsStudent(page);
  // v3 Phase 3: /simulations redirects students to Assignments; the lab
  // (with its practice-brand card) is reached directly / inside topics.
  await page.goto('/labs/m01-ecosystem-channel-builder');
  await expect(page.getByRole('heading', { name: 'Digital Ecosystem & Media Builder' })).toBeVisible();
  await expectNoHorizontalOverflow(page);

  // Open practice brand form if not already open.
  const brandCard = page.getByLabel('Your practice brand');
  await expect(brandCard).toBeVisible();
  const editBtn = brandCard.getByRole('button', { name: /Edit brand|Set practice brand/i });
  if (await editBtn.isVisible()) {
    await editBtn.click();
  }

  await brandCard.locator('#pb-name').fill('Kovai Brew Lab');
  await brandCard.locator('#pb-type').fill('Specialty cafe');
  await brandCard.locator('#pb-city').fill('Coimbatore');
  await brandCard.locator('#pb-audience').fill('college students and founders');
  await brandCard.getByRole('button', { name: /Save practice brand/i }).click();
  await expect(brandCard.getByText(/Saved/)).toBeVisible();
  await expect(brandCard.getByText(/Kovai Brew Lab/)).toBeVisible();

  await page.reload();
  await expect(page).toHaveURL(/\/labs\/m01-ecosystem-channel-builder/);
  await expect(page.getByRole('heading', { name: 'Digital Ecosystem & Media Builder' })).toBeVisible();

  // Confirm scenario brief is personalized to the saved practice brand.
  const brief = page.getByLabel('Scenario brief');
  await expect(brief).toContainText('Kovai Brew Lab');
  await expect(brief).toContainText('Coimbatore');

  // Fill out the lab tasks.
  await page.locator('#lab-map-media_map-website').selectOption('owned');
  await page.locator('#lab-map-media_map-search_ad').selectOption('paid');
  await page.locator('#lab-map-media_map-customer_review').selectOption('earned');
  await page.locator('#lab-map-media_map-email_list').selectOption('owned');
  await page.getByRole('radio', { name: /B2C — selling directly/i }).check();
  await page.locator('#lab-in-ctr_pct').fill('3');
  await page.locator('#lab-in-cpa_inr').fill('300');
  await page.getByRole('radio', { name: /Precise local targeting/i }).check();

  // Submit and verify score, XP indicator, and retry button.
  await page.getByRole('button', { name: /Submit & score lab|Resubmit to improve score/i }).click();
  const rubric = page.getByLabel('Rubric breakdown');
  await expect(rubric).toBeVisible();
  await expect(rubric).toContainText(/100% — Passed/);
  await expect(rubric).toContainText(/XP/i);
  await expect(rubric.getByRole('button', { name: /Retry to improve/i })).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('workspace panels and assignments journey entry', async ({ page }) => {
  await loginAsStudent(page);
  await page.goto('/labs/m01-ecosystem-channel-builder');
  await expect(page.getByLabel('Client brief')).toContainText('Objective:');
  await expect(page.getByLabel('Reference material')).toContainText('Key takeaways');
  await expect(page.getByLabel('Ordered tasks')).toContainText(/Done|Pending/);
  // v3 Phase 3: dashboard retired for students; Assignments is the entry.
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/assignments$/);
  await expect(page.getByRole('heading', { name: 'Assignments', exact: true }))
    .toBeVisible();
  await expect(page.getByText(/Current topic:/).first()).toBeVisible();
  await expectNoHorizontalOverflow(page);
});
