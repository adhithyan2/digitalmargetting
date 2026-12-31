import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow } from './helpers.js';

// v3 Phase 12: generic full-screen simulators (Google Ads sample).
// Needs backend with LASAK_DEMO_ACCOUNTS=true; skips otherwise.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('google-ads sim: workspace, fill, submit, evaluated result',
  async ({ page, request }, testInfo) => {
    const config = await (await request.get(
      'http://127.0.0.1:5000/api/lasak/demo-config')).json();
    test.skip(!config.demoEnabled, 'LASAK_DEMO_ACCOUNTS not enabled');
    await page.goto('/login');
    await page.getByRole('button', { name: 'Student', exact: true })
      .click();
    await expect(page).toHaveURL(/\/assignments/);
    const ids = await page.evaluate(async () => {
      const token = localStorage.getItem('token')
        || sessionStorage.getItem('token');
      const headers = { Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json' };
      const api = 'http://127.0.0.1:5000/api/lasak';
      const getJson = async (url) => {
        for (let i = 0; i < 8; i += 1) {
          try {
            const res = await fetch(url, { headers });
            return JSON.parse(await res.text());
          } catch {
            await new Promise((r) => { setTimeout(r, 700); });
          }
        }
        throw new Error(`API not ready: ${url}`);
      };
      const assignments = await getJson(`${api}/journey/assignments`);
      const aid = assignments.assignments[0].id;
      const map = await getJson(
        `${api}/journey/assignments/${aid}/map`);
      let topicId = null;
      for (const phase of map.assignment.phases || []) {
        for (const mod of phase.modules || []) {
          if (String(mod.code) === '06' && mod.topics?.length) {
            topicId = mod.topics[0].id;
          }
        }
      }
      const player = await getJson(
        `${api}/journey/assignments/${aid}/topics/${topicId}`);
      const last = player.learn.blocks.length - 1;
      await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
        + '/learn-progress', { method: 'PUT', headers,
          body: JSON.stringify({ position: last }) });
      await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
        + '/complete-learn', { method: 'POST', headers });
      await fetch(`${api}/journey/topics/${topicId}/transition`,
        { method: 'POST', headers,
          body: JSON.stringify({ action: 'complete_practice' }) });
      const start = await fetch(
        `${api}/journey/topics/${topicId}/sim/start`,
        { method: 'POST', headers });
      const att = JSON.parse(await start.text());
      return { aid, topicId, attemptId: att.attemptId,
        status: att.status, workspaceType: att.workspaceType };
    });
    expect(ids.workspaceType).toBe('google-ads');
    await page.goto(`/sim/${ids.topicId}/${ids.attemptId}`);
    if (testInfo.project.name === 'mobile-390') {
      await page.getByRole('tab', { name: 'Brief' }).click();
    }
    await expect(page.getByText(/Client brief/)).toBeVisible();
    await expect(page.getByText(/Simulated data/).first())
      .toBeVisible();
    if (testInfo.project.name === 'mobile-390') {
      await page.getByRole('tab', { name: 'Workspace' }).click();
    }
    if (ids.status !== 'submitted') {
      await page.getByLabel(/Launch match type/)
        .selectOption('phrase');
      await page.getByLabel(/Bidding strategy/)
        .selectOption('maxconv');
      await page.getByLabel(/Three RSA headlines/)
        .fill('Fresh Filter Coffee, Coffee Subscription Coimbatore, '
          + 'Home Delivery Fresh Coffee');
      await page.getByLabel(/Keyword & negative/)
        .fill('Core keyword groups by intent and match type, '
          + 'negative keyword lists from search terms review, '
          + 'transactional intent first for subscription orders.');
      await page.getByLabel(/message match/)
        .fill('Landing headline mirrors the ad offer and price, '
          + 'clear CTA, trust reviews above the fold for buyers.');
      await page.getByLabel(/Daily budget/).fill('650');
      await expect(page.getByText(/Autosaved|Saving/).first())
        .toBeVisible({ timeout: 10000 });
      if (testInfo.project.name === 'desktop-1280') {
        await page.screenshot({
          path: `${DEMO_DIR}/49-phase12-google-ads-sim.png`,
          fullPage: true });
      }
      await page.getByRole('button', { name: /Submit/ }).last()
        .click();
      await page.getByRole('button', { name: /confirm|yes|submit/i })
        .last().click();
    }
    await expect(page.getByText(/Passed|completed|score/i).first())
      .toBeVisible({ timeout: 15000 });
    await expectNoHorizontalOverflow(page);
  });
