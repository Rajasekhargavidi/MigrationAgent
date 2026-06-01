// AI Generated Code by Deloitte + Cursor (BEGIN)
/// <reference types="node" />
import { defineConfig, devices } from '@playwright/test';
import { AEM_STORAGE_STATE } from './global-setup';
import fs from 'fs';

/** Disable self-heal force-click unless you set TOSCA_SELF_HEAL_NO_FORCE=0 or TOSCA_SELF_HEAL_FORCE=1. */
process.env.TOSCA_SELF_HEAL_NO_FORCE ??= '1';

/** Reuse saved AEM auth state if it exists, otherwise fall back to no auth. */
const aemStorageState = fs.existsSync(AEM_STORAGE_STATE) ? AEM_STORAGE_STATE : undefined;

/**
 * Default `npm test` runs only **chromium** (excludes Tosca-generated specs).
 * To run migrated tests:
 *   AEM_BASE_URL=https://... AEM_USERNAME=user AEM_PASSWORD=pass \
 *   TOSCA_RUN_MIGRATED=1 npx playwright test --project=tosca-migrated
 */
export default defineConfig({
  testDir: './tests',
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: 1,
  globalSetup: require.resolve('./global-setup'),
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: process.env.AEM_BASE_URL || undefined,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      testIgnore: ['**/tests/generated/**'],
      use: { ...devices['Desktop Chrome'] },
    },
    ...(process.env.TOSCA_RUN_MIGRATED === '1'
      ? [
          {
            name: 'tosca-migrated',
            testMatch: '**/tests/generated/**/*.spec.ts',
            timeout: 180_000,
            expect: { timeout: 20_000 },
            use: {
              ...devices['Desktop Chrome'],
              // Inject the saved AEM session so tests start already authenticated
              ...(aemStorageState ? { storageState: aemStorageState } : {}),
            },
          },
        ]
      : []),
  ],
});
// AI Generated Code by Deloitte + Cursor (END)
