# MigrationAgent

Playwright tests and helpers live under `playwright/`. Generated Tosca-derived specs are under
`playwright/tests/generated/` (run with `TOSCA_RUN_MIGRATED=1` per `playwright/playwright.config.ts`).

---

## Python Migration Agent

The Python agent reads a Tosca `.tsu` export (or a pre-parsed `canonical.json`) and
emits ready-to-run Playwright TypeScript files into the generated test directory.

### Setup

```bash
pip install -r requirements.txt
# Set your Claude API key (optional -- needed only for AI-assisted classification)
set ANTHROPIC_API_KEY=sk-ant-...
```

### Usage

```bash
# Migrate a .tsu file (AI classification enabled)
python migrate.py path/to/Export.tsu --suite smoke

# Migrate with deterministic rules only (no API key needed)
python migrate.py path/to/Export.tsu --suite smoke --no-ai

# Load a previously parsed canonical.json
python migrate.py out/migrations/smoke/canonical.json --suite smoke --no-ai

# Preview output without writing files
python migrate.py Export.tsu --dry-run --no-ai

# Migrate only specific test cases
python migrate.py Export.tsu --test-cases "Login Test" "Checkout Flow"

# Save the intermediate canonical JSON for inspection or re-use
python migrate.py Export.tsu --save-canonical out/my-export/canonical.json

# Custom output directory
python migrate.py Export.tsu --out playwright/tests/generated/my-suite
```

### Output files (per suite)

| File | Purpose |
|---|---|
| `NNN-<test-case>.spec.ts` | One Playwright spec per Tosca test case |
| `buffers.fixture.ts` | Runtime buffer registry (env var backed) |
| `locator-overrides.ts` | CSS/XPath overrides for brittle controls |
| `resolve-buffers.ts` | `resolveToscaString()` helper |
| `tosca-pl-variables.ts` | Named TypeScript constants for PL buffers |
| `tosca-pl-variables-inventory.csv` | PL buffer inventory (key → TS var → env var) |
| `tosca-env.template.txt` | Shell template for CI secrets |

### After generation

1. Copy `tosca-env.template.txt` to `.env` and fill in the values
2. Edit `locator-overrides.ts` to fix any brittle selectors
3. Run the migrated tests:
   ```bash
   cd playwright
   TOSCA_RUN_MIGRATED=1 npx playwright test --project=tosca-migrated
   ```
4. Address failures — most will be locator mismatches fixable via `locator-overrides.ts`

---

## Python agent architecture

```
migrate.py          CLI entry point (argparse)
tsu_reader.py       .tsu parser: ZIP extraction, XML + gzip-JSON formats
ai_classifier.py    Step classification: deterministic rules + Claude fallback
ts_emitter.py       TypeScript code generation matching project conventions
```

### How step classification works

Most Tosca steps classify deterministically:

| Tosca pattern | Playwright output |
|---|---|
| `field=OpenUrl` | `await page.goto(url)` |
| `value={Click}` | `await toscaClick(page, label, ...)` |
| `mode=Verify` or `value=*` | `await toscaExpectVisible(page, label, ...)` |
| Empty field + numeric value | `await page.waitForTimeout(N)` |
| All other Input steps | `await toscaFill(page, label, value, ...)` |

Ambiguous steps are sent to Claude in a single batch call. To skip AI entirely use `--no-ai`.

### Buffer / variable resolution

| Tosca token | TypeScript expression |
|---|---|
| `{PL[TokenURL]}` (entire value) | `pl.pl_TokenURL` |
| `{B[Counter]}` | `resolveToscaString("{B[Counter]}")` |
| `{CP[Author_Url]}` | `resolveToscaString("{CP[Author_Url]}")` |
| Mixed: `prefix{PL[X]}suffix` | `resolveToscaString("prefix{PL[X]}suffix")` |
| Plain string | `"value"` (JSON-quoted) |

### Supported .tsu formats

| Format | Detection | Source |
|---|---|---|
| `xml` | ZIP containing XML entries | Older Tosca / desktop exports |
| `gzip_json` | ZIP containing gzip-compressed `Entities.json` | Tricentis Cloud exports |
| `json` | ZIP containing plain JSON | Some Tricentis Cloud versions |

---

## Self-healing locators

`playwright/helpers/tosca-resilient-actions.ts` provides `toscaClick`, `toscaFill`, and
`toscaExpectVisible`. Each tries multiple fallback strategies (ARIA role, label, text, title,
placeholder) before failing. Tune `locator-overrides.ts` to short-circuit brittle controls.

Environment variables controlling self-healing:

| Variable | Default | Effect |
|---|---|---|
| `TOSCA_SELF_HEAL_ROUNDS` | `2` | Full retry rounds |
| `TOSCA_SELF_HEAL_TIMEOUT_MS` | `4000` | Per-strategy timeout |
| `TOSCA_SELF_HEAL_NO_FORCE` | `1` | Disable force-click last resort |
| `TOSCA_SELF_HEAL_FORCE` | unset | Enable force-click last resort |
