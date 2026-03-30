// AI Generated Code by Deloitte + Cursor (BEGIN)
import { test, expect } from '@playwright/test';

/**
 * Smoke translation of the opening "DEP Profile" sequence from the Tosca Test Case Report PDF
 * (pages 1–4: token URL, AEM navigation, DEP console profile, properties verify, Quick Publish).
 *
 * Tosca constructs replaced as follows:
 * - TBox Start Program / cache clears → use isolated browser context in CI or manual storageState
 * - {PL[TokenURL]} → use authenticated storage or a dedicated login fixture (not hardcoded)
 * - CORAL-* technical names → prefer getByRole/getByLabel; fall back to data attributes after codegen
 *
 * Marked skipped until env is configured — this documents the migration mapping.
 */

const configured =
  !!process.env.DEP_PROFILE_URL &&
  !!process.env.AEM_CONTENT_URL;

test.describe('DEP Profile (from Tosca PDF export)', () => {
  test.skip(!configured, 'Set DEP_PROFILE_URL and AEM_CONTENT_URL to run this smoke flow');

  test('open AEM content path, open DEP profile, properties checks, quick publish', async ({
    page,
    context,
  }) => {
    // Optional: clear storage if not using fresh context (Tosca cleared Chrome cache)
    await context.clearCookies();

    const contentUrl = process.env.AEM_CONTENT_URL!;
    const profileUrl = process.env.DEP_PROFILE_URL!;

    await page.goto(contentUrl, { waitUntil: 'domcontentloaded' });

    // Tosca: OpenUrl ProfileUrl — second navigation
    await page.goto(profileUrl, { waitUntil: 'domcontentloaded' });

    // Tosca: WaitOn CORAL-COLUMNVIEW-ITEM_1 → Click column item + Select
    const columnItem = page.locator('[class*="coral3-ColumnView-item"], .coral-ColumnView-item').first();
    await expect(columnItem).toBeVisible({ timeout: 60_000 });
    await columnItem.click();

    // Tosca: Select (generic) — may need adjustment after recording against your build
    await page.getByRole('button', { name: /^select$/i }).click().catch(() => {
      /* placeholder if label differs */
    });

    // Tosca: GoToProps — Properties
    await page.getByRole('button', { name: /properties/i }).click();

    // Tosca Verify steps: field presence — map labels to accessible names your AEM dialog exposes
    await expect(page.getByText(/profile record title/i).first()).toBeVisible();
    await expect(page.getByText(/site language/i).first()).toBeVisible();

    // Tosca: Save & Close (caption "X" in PDF — often close icon on dialog)
    await page.getByRole('button', { name: /save|close|done/i }).first().click().catch(async () => {
      await page.keyboard.press('Escape');
    });

    // Re-select item for publish flow
    await columnItem.click();

    // Tosca: Quick Publish → WaitOn Cancel → Click Publish
    await page.getByRole('button', { name: /quick publish/i }).click();
    await expect(page.getByRole('button', { name: /^cancel$/i })).toBeVisible();
    await page.getByRole('button', { name: /^publish$/i }).click();
  });
});
// AI Generated Code by Deloitte + Cursor (END)
