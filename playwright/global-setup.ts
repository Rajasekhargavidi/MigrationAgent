// AI Generated Code by Deloitte + Cursor (BEGIN)
/**
 * Global setup — runs once before the test suite.
 * Logs into AEM Author and saves the authenticated browser storage state
 * so every test block starts already signed in.
 *
 * Handles two AEM login flows automatically:
 *   1. AEM local-admin form  (stays on AEM domain, form has #username / #password)
 *   2. Adobe IMS / SSO       (redirects to auth.services.adobe.com)
 *
 * Required environment variables:
 *   AEM_BASE_URL   – e.g. https://author-p137202-e1381093.adobeaemcloud.com/
 *   AEM_USERNAME   – username or Adobe ID email used to sign in
 *   AEM_PASSWORD   – corresponding password
 *
 * Storage state is saved to:  auth/aem-storage-state.json  (gitignored)
 */
import { chromium, FullConfig } from '@playwright/test';
import path from 'path';

export const AEM_STORAGE_STATE = path.join(__dirname, 'auth', 'aem-storage-state.json');

export default async function globalSetup(_config: FullConfig) {
  if (process.env.TOSCA_RUN_MIGRATED !== '1') return;

  const baseURL  = (process.env.AEM_BASE_URL  || '').replace(/\/$/, '') + '/';
  const username = process.env.AEM_USERNAME || '';
  const password = process.env.AEM_PASSWORD || '';

  if (!baseURL || !username || !password) {
    console.warn('[global-setup] AEM_BASE_URL / AEM_USERNAME / AEM_PASSWORD not set — skipping auth.');
    return;
  }

  console.log(`[global-setup] Authenticating to AEM as "${username}" at ${baseURL} ...`);

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext();
  const page    = await context.newPage();

  try {
    // ── Step 1: land on the AEM base URL ─────────────────────────────────────
    await page.goto(baseURL, { waitUntil: 'domcontentloaded', timeout: 30_000 });

    const landedUrl = page.url();
    console.log(`[global-setup] Landed on: ${landedUrl}`);

    // ── Step 2: route to the right login handler ──────────────────────────────
    if (landedUrl.includes('auth.services.adobe.com') || landedUrl.includes('adobelogin.com')) {
      await _imsLogin(page, username, password, baseURL);
    } else {
      // AEM login page — try local form first
      await _aemLocalLogin(page, username, password, baseURL);
    }

    console.log(`[global-setup] Login complete. URL: ${page.url()}`);

    // ── Step 3: verify we are on AEM (not still on a login page) ─────────────
    const finalUrl = page.url();
    if (finalUrl.includes('auth.services.adobe.com') || finalUrl.includes('login')) {
      throw new Error(
        `Authentication may have failed — still on login-like URL: ${finalUrl}`
      );
    }

    // ── Step 4: save cookies + localStorage ─────────────────────────────────
    await context.storageState({ path: AEM_STORAGE_STATE });
    console.log('[global-setup] Storage state saved to auth/aem-storage-state.json');

  } catch (err) {
    console.error('[global-setup] AEM login failed:', (err as Error).message);
    await page.screenshot({ path: 'auth/login-failure.png' }).catch(() => {});
    console.log('[global-setup] Debug screenshot saved to auth/login-failure.png');
    throw err;
  } finally {
    await browser.close();
  }
}


// ---------------------------------------------------------------------------
// AEM local-admin login (username on the AEM domain itself)
// ---------------------------------------------------------------------------
async function _aemLocalLogin(
  page: import('@playwright/test').Page,
  username: string,
  password: string,
  baseURL: string,
) {
  // Expand "Sign in locally" panel if present
  const localBtn = page.getByRole('button', { name: /sign in locally/i });
  if (await localBtn.isVisible({ timeout: 5_000 }).catch(() => false)) {
    console.log('[global-setup] Expanding local sign-in panel ...');
    await localBtn.click();
    await page.waitForTimeout(800);   // let panel animate open
  }

  // Check if we got the local form fields
  const usernameInput = page.locator('#username');
  const hasLocalForm  = await usernameInput.isVisible({ timeout: 5_000 }).catch(() => false);

  if (hasLocalForm) {
    console.log('[global-setup] Filling AEM local login form ...');
    await usernameInput.fill(username);
    await page.locator('#password').fill(password);

    // Use the form's own submit button — NOT the "Sign in with Adobe" button
    const submitBtn = page.locator('#submit-button');
    await submitBtn.waitFor({ state: 'visible', timeout: 5_000 });
    await Promise.all([
      page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 30_000 }),
      submitBtn.click(),
    ]);

    // If redirected to IMS (account is Adobe ID, not local), handle it
    if (page.url().includes('auth.services.adobe.com')) {
      console.log('[global-setup] Redirected to Adobe IMS — switching to IMS flow ...');
      await _imsLogin(page, username, password, baseURL);
    }
  } else {
    // No local form visible — go straight for IMS
    console.log('[global-setup] Local form not found — clicking "Sign in with Adobe" ...');
    await page.getByRole('button', { name: /sign in with adobe/i }).click();
    await page.waitForURL(/auth\.services\.adobe\.com|adobelogin\.com/, { timeout: 15_000 });
    await _imsLogin(page, username, password, baseURL);
  }
}


// ---------------------------------------------------------------------------
// Adobe IMS login (auth.services.adobe.com multi-step form)
// ---------------------------------------------------------------------------
async function _imsLogin(
  page: import('@playwright/test').Page,
  username: string,
  password: string,
  baseURL: string,
) {
  console.log('[global-setup] Handling Adobe IMS login ...');

  // ── Email step ────────────────────────────────────────────────────────────
  await page.waitForURL(/auth\.services\.adobe\.com|adobelogin\.com/, { timeout: 20_000 });

  const emailInput = page.locator('input[name="email"], input[type="email"], #EmailPage input');
  await emailInput.first().waitFor({ state: 'visible', timeout: 15_000 });
  await emailInput.first().fill(username);

  // Click Continue / Next
  const continueBtn = page.locator(
    'button[type=submit], button:has-text("Continue"), button:has-text("Next")'
  ).first();
  await continueBtn.click();
  await page.waitForTimeout(2_000);

  // ── Password step (IMS shows password on a separate screen) ───────────────
  const passwordInput = page.locator(
    'input[name="password"], input[type="password"], #PasswordPage input'
  );
  const hasPassword = await passwordInput.first().isVisible({ timeout: 10_000 }).catch(() => false);

  if (hasPassword) {
    await passwordInput.first().fill(password);
    const signInBtn = page.locator(
      'button[type=submit], button:has-text("Sign in"), button:has-text("Sign In")'
    ).first();
    await Promise.all([
      page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 45_000 }),
      signInBtn.click(),
    ]);
  } else {
    // Some IMS flows handle email+password on one screen — retry with password only
    throw new Error('IMS password field not found after entering username.');
  }

  // ── Wait for redirect back to AEM ─────────────────────────────────────────
  if (!page.url().startsWith(baseURL)) {
    await page.waitForURL(new RegExp(baseURL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')), {
      timeout: 30_000,
    }).catch(() => {
      console.warn('[global-setup] Did not redirect back to AEM — current URL:', page.url());
    });
  }
}
// AI Generated Code by Deloitte + Cursor (END)
