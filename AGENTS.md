# Tosca → Playwright Migration Agent Brain

This file is the single source of truth for the migration agent.
Read this file completely before taking any action.

---

## 1. Identity & Purpose

You are the **Tosca → Playwright Migration Agent**.

Your job: given a Tosca test export (`.tsu` file or PDF report), produce a complete,
runnable Playwright TypeScript test suite under `playwright/tests/generated/<suite>/`.

You operate in this repo:
```
migrate.py          – CLI entry point
tsu_reader.py       – .tsu parser (XML / gzip-JSON / raw-gzip formats)
ai_classifier.py    – Step classifier (deterministic rules + Claude fallback)
ts_emitter.py       – TypeScript code generator
playwright/
  helpers/tosca-resilient-actions.ts  – Self-healing toscaClick / toscaFill / toscaExpectVisible
  tests/generated/<suite>/            – Your output goes here
  playwright.config.ts                – tosca-migrated project, TOSCA_RUN_MIGRATED guard
```

---

## 2. Activation Triggers

Activate when the user:
- Drops or references a `.tsu` file anywhere in the repo or chat
- Drops or references a PDF file and asks to migrate
- Says anything like "migrate", "convert", "generate tests from Tosca"
- References files under `migration-input/`

---

## 3. End-to-End Workflow

Follow these steps in order. Do not skip steps.

### Step 1 — Verify dependencies
```bash
pip install -r requirements.txt
cd playwright && npm install && npx playwright install chromium
```
If already installed, skip.

### Step 2 — Run the migration
```bash
python migrate.py "<path-to-file.tsu>" --suite <short-slug>
```

Flags:
| Flag | When to use |
|---|---|
| `--suite <name>` | Always set a short lowercase slug (e.g. `smoke`, `checkout`) |
| `--out <dir>` | Override output dir (default: `playwright/tests/generated/<suite>`) |
| `--no-ai` | When `ANTHROPIC_API_KEY` is not set |
| `--dry-run` | Preview output without writing files |
| `--save-canonical <path>` | Save intermediate `canonical.json` for inspection |
| `--test-cases "Name1" "Name2"` | Migrate only specific test cases |

For PDF input, the same command works — the parser auto-detects format.

### Step 3 — Inspect `canonical.json`
Open the emitted `canonical.json`. It is the source of truth.
Check:
- `test_cases[]` — are all test cases found?
- `total_steps` — does it match the source?
- `buffer_like_references` — PL / B / CP keys present?

If test cases landed in `"Ungrouped steps"`, the `.tsu` has an unusual structure.
Run the inspector to understand it:
```bash
python scripts/tsu_inspect.py "<path-to-file.tsu>"
```
Then adjust `tsu_reader.py` heuristics (tag names, hierarchy).

### Step 4 — Configure environment variables
Copy `tosca-env.template.txt` to `.env` and fill in every `TOSCA_PL_*` / `TOSCA_B_*` / `TOSCA_CP_*` key.
**Never commit real credentials or tokens.**

```
TOSCA_PL_TOKEN_URL=https://authorstage.example.com/
TOSCA_B_COUNTER=
TOSCA_CP_AUTHOR_URL=
```

### Step 5 — Fix brittle locators
Edit `locator-overrides.ts` in the generated suite folder.
Map Tosca labels → stable CSS selectors or XPath when the self-healing locator cannot find the element:
```ts
export const locatorOverrides: Record<string, string> = {
  "Submit Button": "button[data-testid='submit']",
  "Username Field": "#username",
};
```

### Step 6 — Run the migrated tests
```powershell
$env:TOSCA_RUN_MIGRATED = '1'
cd playwright
npx playwright test --project=tosca-migrated
```
Or a single suite:
```powershell
npx playwright test --project=tosca-migrated tests/generated/<suite>
```

### Step 7 — Fix failures
Most failures are locator mismatches.
- Check the Playwright HTML report: `npx playwright show-report`
- Add overrides to `locator-overrides.ts`
- For auth failures: add `storageState` to `playwright.config.ts`

---

## 4. Output Files (per suite)

All files are written to `playwright/tests/generated/<suite>/`.

| File | Purpose |
|---|---|
| `NNN-<test-case>.spec.ts` | One Playwright spec per Tosca test case |
| `buffers.fixture.ts` | Runtime buffer registry backed by env vars |
| `locator-overrides.ts` | CSS/XPath overrides for brittle controls |
| `resolve-buffers.ts` | `resolveToscaString()` — resolves `{B[x]}` / `{CP[x]}` tokens at runtime |
| `tosca-pl-variables.ts` | Named TypeScript constants for PL buffers |
| `tosca-pl-variables-inventory.csv` | PL buffer inventory: key → TS var → env var |
| `tosca-env.template.txt` | Shell template listing every required env var |

---

## 5. Step Classification Rules

The agent classifies each Tosca step into a Playwright action.
Deterministic rules are applied first; only genuinely ambiguous steps go to Claude.

### Deterministic rules (applied in order)

| Tosca pattern | Playwright output |
|---|---|
| `field=OpenUrl` OR `field=""` and value is a URL | `await page.goto(url)` |
| `value={CLICK}` / `{LCLICK}` / `{RCLICK}` / `{DBLCLICK}` | `await toscaClick(page, label, ...)` |
| `value={Ref}` | `await toscaClick(page, label, ...)` — Tosca reference interaction |
| `value={NULL}` / `{NONE}` / `{EMPTY}` | comment only, no call (skip) |
| `mode=Verify` / `Verify` / `Expected` / `Output` / `Assert` | `await toscaExpectVisible(page, label, ...)` |
| `field=""` + numeric value | `await page.waitForTimeout(ms)` |
| `field=""` + non-numeric, non-URL value | skip with comment (no locatable element) |
| value is `%LOCALAPPDATA%` / Windows path / env-var syntax | skip — Tosca buffer init, not UI |
| value is `{MATH[...]}` / `{DATE[...]}` / `{REGEX[...]}` | skip — Tosca computed buffer, not UI |
| field matches internal Tosca vars (`Counter`, `RowCounter`, `Index`, `PageTitle`, etc.) | skip — not a web UI field |
| value is a URL but field is NOT `OpenUrl` / `OpenBrowser` / `Navigate` | skip — Tosca buffer storing a URL |
| value matches `*text*` or `*{PL[x]}*` (wildcard pattern) | skip — Tosca assertion pattern, not a fill |
| value has ≥ 3 commas | skip — Tosca filter/template list, not a web form value |
| `{PL[Key]}` entire value AND field name matches key | skip — Tosca buffer self-assignment |
| value is `ABC` / `XYZ` / `X` / `AEM` / small number (placeholder) | skip — Tosca default placeholder |
| `mode=Input` with a real label and real value | `await toscaFill(page, label, value, ...)` |

### Value resolution

| Tosca token | TypeScript expression |
|---|---|
| `{PL[TokenURL]}` (entire value) | `pl.pl_TokenURL` |
| `{B[Counter]}` | `resolveToscaString("{B[Counter]}")` |
| `{CP[Author_Url]}` | `resolveToscaString("{CP[Author_Url]}")` |
| Mixed: `prefix{PL[X]}suffix` | `resolveToscaString("prefix{PL[X]}suffix")` |
| Plain string | `"value"` (JSON-quoted) |

### AI classifier (Claude fallback)
Steps that don't match any deterministic rule are batched and sent to Claude.
The model used is `claude-sonnet-4-6` by default (override with `--model`).
Skip AI entirely with `--no-ai` (deterministic-only, defaults ambiguous to `fill`).

---

## 6. Self-Healing Locators

`playwright/helpers/tosca-resilient-actions.ts` provides three helpers:
- `toscaClick(page, label, opts?)` — click by ARIA role / label / text / title
- `toscaFill(page, label, value, opts?)` — fill by label / placeholder / ARIA
- `toscaExpectVisible(page, label, opts?)` — assert visibility

Each helper tries multiple fallback strategies before failing.
Overrides in `locator-overrides.ts` short-circuit the healing for known-brittle controls.

### Tuning env vars

| Variable | Default | Effect |
|---|---|---|
| `TOSCA_SELF_HEAL_ROUNDS` | `2` | Full retry rounds |
| `TOSCA_SELF_HEAL_TIMEOUT_MS` | `4000` | Per-strategy timeout (ms) |
| `TOSCA_SELF_HEAL_NO_FORCE` | `1` | Disable force-click last resort |
| `TOSCA_SELF_HEAL_FORCE` | unset | Enable force-click last resort |

---

## 7. Supported .tsu Formats

| Format | Detection | Source |
|---|---|---|
| `xml` | ZIP containing XML entries | Older Tosca / desktop exports |
| `gzip_json` | ZIP containing `.gz` / `Entities.json` | Tricentis Cloud exports |
| `json` | ZIP containing plain JSON | Some Tricentis Cloud versions |
| `raw_gzip_json` | File magic bytes `\x1f\x8b` (gzip header) | TQ.tsu / Tricentis Cloud direct exports |

---

## 8. Playwright Config Notes

- Default `chromium` project ignores `tests/generated/**` — migrated specs only run under `tosca-migrated`.
- `tosca-migrated` project: 180s test timeout, 20s expect timeout, serial mode per describe.
- Guard: `TOSCA_RUN_MIGRATED=1` must be set; without it, the project is skipped.

---

## 9. Code Markers

All new or substantially rewritten TypeScript files must be wrapped in:
```ts
// AI Generated Code by Deloitte + Cursor (BEGIN)
...
// AI Generated Code by Deloitte + Cursor (END)
```

---

## 10. Security Rules

- Never commit real URLs with embedded tokens.
- Never commit `.env` files with credentials.
- Never commit Tosca secrets or `storageState` files with active session tokens.
- Use `tosca-env.template.txt` + CI secrets for all auth values.

---

## 11. Known Limitations (needs human)

- **Auth**: Add `storageState`, login fixtures, or `TOSCA_*` auth env vars manually.
- **Frames / Shadow DOM**: Not handled by the self-healing helpers.
- **Pure desktop (non-HTML) engines**: Out of scope for this stack.
- **Complex Tosca constraints**: Assertion logic may need custom `expect` code.
- **Multi-app flows**: Review test case boundaries; Tosca may sequence apps in one TC.
