// AI Generated Code by Deloitte + Cursor (BEGIN)
import { expect, type Page, type Locator } from '@playwright/test';

/**
 * Self-healing actions for Tosca → Playwright migration.
 * When a control is missing or properties don't match, tries ordered fallback
 * strategies (roles, text, title, generic action targets, force click) with retries.
 */
export type ToscaLocatorOverrides = Record<string, string>;

export interface SelfHealOptions {
  /** Timeout for each individual strategy attempt (ms). */
  perStrategyTimeoutMs?: number;
  /** Pause between full pipeline retries (ms). */
  betweenRetriesMs?: number;
  /** How many times to run the full strategy list (e.g. after DOM refresh). */
  maxRounds?: number;
  /** Last resort: click at center of first visible hit (use only for bring-up). */
  forceClickLastResort?: boolean;
  /** Optional logger (e.g. testInfo.attach or console). */
  log?: (message: string) => void;
}

const defaultSelfHeal: Required<SelfHealOptions> = {
  perStrategyTimeoutMs: 4_000,
  betweenRetriesMs: 500,
  maxRounds: 2,
  forceClickLastResort: false,
  log: () => {},
};

function resolveOpts(o?: SelfHealOptions): Required<SelfHealOptions> {
  return { ...defaultSelfHeal, ...o };
}

/** Strip Tosca-style wildcards and normalize whitespace. */
export function normalizeToscaLabel(raw: string): string {
  let s = raw.trim().replace(/^\*+|\*+$/g, '');
  s = s.replace(/\s+/g, ' ');
  return s.trim();
}

function escapeRe(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function cssEscape(s: string): string {
  return s.replace(/\\/g, '\\\\').replace(/"/g, '\\"');
}

function overrideSelector(overrides: ToscaLocatorOverrides | undefined, label: string): string | undefined {
  if (!overrides) return undefined;
  const n = normalizeToscaLabel(label);
  return overrides[label] ?? overrides[label.trim()] ?? overrides[n];
}

async function scrollAndAct(loc: Locator, timeout: number, act: 'click' | 'fill', value?: string): Promise<void> {
  const first = loc.first();
  await first.scrollIntoViewIfNeeded({ timeout }).catch(() => {});
  if (act === 'click') {
    await first.click({ timeout });
  } else {
    await first.fill(value ?? '', { timeout });
  }
}

type Strategy = { id: string; run: () => Promise<void> };

async function runStrategies(strategies: Strategy[], opts: Required<SelfHealOptions>): Promise<void> {
  let lastErr: unknown;
  for (const { id, run } of strategies) {
    try {
      opts.log(`[self-heal] try: ${id}`);
      await run();
      opts.log(`[self-heal] ok: ${id}`);
      return;
    } catch (e) {
      lastErr = e;
      opts.log(`[self-heal] miss: ${id}`);
    }
  }
  throw lastErr instanceof Error ? lastErr : new Error(String(lastErr));
}

async function runWithRounds(
  buildStrategies: () => Strategy[],
  opts: Required<SelfHealOptions>,
): Promise<void> {
  let lastErr: unknown;
  for (let round = 0; round < opts.maxRounds; round++) {
    if (round > 0) {
      opts.log(`[self-heal] round ${round + 1}/${opts.maxRounds}`);
      await new Promise((r) => setTimeout(r, opts.betweenRetriesMs));
    }
    try {
      await runStrategies(buildStrategies(), opts);
      return;
    } catch (e) {
      lastErr = e;
    }
  }
  throw lastErr instanceof Error ? lastErr : new Error(String(lastErr));
}

function buildClickStrategies(
  page: Page,
  label: string,
  overrides: ToscaLocatorOverrides | undefined,
  t: number,
): Strategy[] {
  const raw = label.trim();
  const norm = normalizeToscaLabel(label) || 'control';
  const contains = new RegExp(escapeRe(norm), 'i');
  const exact = new RegExp(`^${escapeRe(norm)}$`, 'i');
  const strategies: Strategy[] = [];

  const sel = overrideSelector(overrides, raw);
  if (sel) {
    strategies.push({
      id: 'override-css',
      run: () => scrollAndAct(page.locator(sel), t, 'click'),
    });
  }

  const roles: Array<'button' | 'link' | 'menuitem' | 'tab' | 'checkbox' | 'option' | 'treeitem'> = [
    'button',
    'link',
    'menuitem',
    'tab',
    'checkbox',
    'option',
    'treeitem',
  ];
  for (const role of roles) {
    strategies.push({
      id: `role:${role}:exact`,
      run: () => scrollAndAct(page.getByRole(role, { name: exact }), t, 'click'),
    });
    strategies.push({
      id: `role:${role}:contains`,
      run: () => scrollAndAct(page.getByRole(role, { name: contains }), t, 'click'),
    });
  }

  strategies.push(
    {
      id: 'label:exact',
      run: () => scrollAndAct(page.getByLabel(exact), t, 'click'),
    },
    {
      id: 'label:contains',
      run: () => scrollAndAct(page.getByLabel(contains), t, 'click'),
    },
    {
      id: 'title:hasText',
      run: () => scrollAndAct(page.locator('[title]').filter({ hasText: contains }).first(), t, 'click'),
    },
    {
      id: 'text:exact',
      run: () => scrollAndAct(page.getByText(norm, { exact: true }), t, 'click'),
    },
    {
      id: 'text:substring',
      run: () => scrollAndAct(page.getByText(contains), t, 'click'),
    },
    {
      id: 'placeholder:contains',
      run: () => scrollAndAct(page.getByPlaceholder(contains), t, 'click'),
    },
  );

  strategies.push({
    id: 'action-cluster:filter',
    run: () =>
      scrollAndAct(
        page
          .locator(
            'button, a, [role="button"], [role="link"], [role="menuitem"], [role="tab"], [role="checkbox"], input[type="button"], input[type="submit"]',
          )
          .filter({ hasText: contains }),
        t,
        'click',
      ),
  });

  return strategies;
}

async function forceClickCluster(page: Page, norm: string, t: number, log: (m: string) => void): Promise<void> {
  const contains = new RegExp(escapeRe(norm), 'i');
  log('[self-heal] last resort: force click first visible action match');
  const cluster = page
    .locator(
      'button, a, [role="button"], [role="link"], [role="menuitem"], input[type="submit"], input[type="button"]',
    )
    .filter({ hasText: contains })
    .first();
  await cluster.scrollIntoViewIfNeeded({ timeout: t }).catch(() => {});
  await cluster.click({ timeout: t, force: true });
}

/**
 * Click with self-healing: retries full strategy list, Tosca label normalization, optional force click.
 */
export async function toscaClick(
  page: Page,
  label: string,
  overrides?: ToscaLocatorOverrides,
  healOpts?: SelfHealOptions,
): Promise<void> {
  const opts = resolveOpts(healOpts);
  const t = opts.perStrategyTimeoutMs;
  const norm = normalizeToscaLabel(label) || label.trim();

  try {
    await runWithRounds(() => buildClickStrategies(page, label, overrides, t), opts);
    return;
  } catch (firstErr) {
    if (!opts.forceClickLastResort) {
      throw firstErr;
    }
    try {
      await forceClickCluster(page, norm, t, opts.log);
    } catch {
      throw firstErr;
    }
  }
}

function buildFillStrategies(page: Page, label: string, value: string, overrides: ToscaLocatorOverrides | undefined, t: number): Strategy[] {
  const raw = label.trim();
  const norm = normalizeToscaLabel(label);
  const contains = new RegExp(escapeRe(norm), 'i');
  const exact = new RegExp(`^${escapeRe(norm)}$`, 'i');
  const strategies: Strategy[] = [];

  const sel = overrideSelector(overrides, raw);
  if (sel) {
    strategies.push({
      id: 'override-css',
      run: () => scrollAndAct(page.locator(sel), t, 'fill', value),
    });
  }

  strategies.push(
    {
      id: 'label:exact',
      run: () => scrollAndAct(page.getByLabel(exact), t, 'fill', value),
    },
    {
      id: 'label:contains',
      run: () => scrollAndAct(page.getByLabel(contains), t, 'fill', value),
    },
    {
      id: 'placeholder',
      run: () => scrollAndAct(page.getByPlaceholder(contains), t, 'fill', value),
    },
    {
      id: 'aria-label',
      run: () => scrollAndAct(page.locator(`[aria-label*="${cssEscape(norm)}"]`), t, 'fill', value),
    },
    {
      id: 'role:textbox',
      run: () => scrollAndAct(page.getByRole('textbox', { name: contains }), t, 'fill', value),
    },
    {
      id: 'label-contains-input-descendant',
      run: async () => {
        const lab = page.locator('label').filter({ hasText: contains }).first();
        await lab.scrollIntoViewIfNeeded({ timeout: t }).catch(() => {});
        await lab.locator('input, textarea').first().fill(value, { timeout: t });
      },
    },
  );

  return strategies;
}

/**
 * Fill with self-healing (label / placeholder / textbox role / below-label heuristics).
 * Removes weak "generic-text-input" if it causes false positives — tune overrides first.
 */
export async function toscaFill(
  page: Page,
  label: string,
  value: string,
  overrides?: ToscaLocatorOverrides,
  healOpts?: SelfHealOptions,
): Promise<void> {
  const opts = resolveOpts(healOpts);
  const t = opts.perStrategyTimeoutMs;
  await runWithRounds(() => buildFillStrategies(page, label, value, overrides, t), opts);
}

function buildVisibleStrategies(page: Page, text: string, overrides: ToscaLocatorOverrides | undefined, t: number): Strategy[] {
  const norm = normalizeToscaLabel(text) || text.trim();
  const contains = new RegExp(escapeRe(norm), 'i');
  const strategies: Strategy[] = [];

  const sel = overrideSelector(overrides, text);
  if (sel) {
    strategies.push({
      id: 'override-visible',
      run: async () => {
        await expect(page.locator(sel).first()).toBeVisible({ timeout: t });
      },
    });
  }

  strategies.push(
    {
      id: 'text:exact',
      run: async () => {
        await expect(page.getByText(norm, { exact: true }).first()).toBeVisible({ timeout: t });
      },
    },
    {
      id: 'text:contains',
      run: async () => {
        await expect(page.getByText(contains).first()).toBeVisible({ timeout: t });
      },
    },
    {
      id: 'label',
      run: async () => {
        await expect(page.getByLabel(contains).first()).toBeVisible({ timeout: t });
      },
    },
    {
      id: 'role:heading',
      run: async () => {
        await expect(page.getByRole('heading', { name: contains }).first()).toBeVisible({ timeout: t });
      },
    },
    {
      id: 'locator-or',
      run: async () => {
        await expect(
          page.getByText(contains).or(page.getByLabel(contains)).or(page.locator(`[title*="${cssEscape(norm)}"]`)).first(),
        ).toBeVisible({ timeout: t });
      },
    },
  );

  return strategies;
}

/**
 * Assert visibility with self-healing across text, label, heading, title.
 */
export async function toscaExpectVisible(
  page: Page,
  text: string,
  overrides?: ToscaLocatorOverrides,
  healOpts?: SelfHealOptions,
): Promise<void> {
  const opts = resolveOpts(healOpts);
  const t = opts.perStrategyTimeoutMs;
  await runWithRounds(() => buildVisibleStrategies(page, text, overrides, t), opts);
}

/** Optional global hook so tests can wire testInfo.attach or console. */
let globalHealLog: ((msg: string) => void) | undefined;

export function setToscaSelfHealLogger(fn: ((msg: string) => void) | undefined): void {
  globalHealLog = fn;
}

export function selfHealOptionsFromEnv(): SelfHealOptions {
  const log = globalHealLog ?? ((m: string) => console.warn(m));
  return {
    maxRounds: Number(process.env.TOSCA_SELF_HEAL_ROUNDS ?? 2) || 2,
    perStrategyTimeoutMs: Number(process.env.TOSCA_SELF_HEAL_TIMEOUT_MS ?? 4000) || 4000,
    /**
     * Default: off when TOSCA_SELF_HEAL_NO_FORCE=1 (set in playwright.config).
     * Enable force click with TOSCA_SELF_HEAL_FORCE=1 or TOSCA_SELF_HEAL_NO_FORCE=0.
     */
    forceClickLastResort:
      process.env.TOSCA_SELF_HEAL_FORCE === '1' || process.env.TOSCA_SELF_HEAL_NO_FORCE === '0',
    log: (m) => log(m),
  };
}
// AI Generated Code by Deloitte + Cursor (END)
