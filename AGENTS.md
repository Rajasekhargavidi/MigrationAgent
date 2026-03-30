# Tosca → Playwright Migration Agent

This repository is set up so Cursor acts as a **migration agent** when you work with Tosca exports.

## Agent activation (Cursor)

- Rules live in `.cursor/rules/tosca-playwright-migration.mdc`. They apply when you open or reference **`*.tsu`** files or anything under **`migration-input/`**.
- **Upload** your `.tsu` or PDF into `migration-input/`, then ask Cursor to migrate (or open the file so the rule attaches).

## How to use

1. **Drop files** into `migration-input/` (or attach the file in chat with your request):
   - **`.tsu`** — Tosca subset / test case export (preferred).
   - **`.pdf`** — Tosca Test Case Report (fallback; less precise).

2. **Optional — inspect unknown `.tsu` layout** (before or after migration):

   ```bash
   python scripts/tsu_inspect.py migration-input/your-file.tsu
   python scripts/tsu_inspect.py migration-input/your-file.tsu --json out/inspect.json
   ```

   Use the printed **tag frequencies** and **testcase_like_nodes** / **step_like_nodes** counts to tune `parse_tosca_tsu.py` if everything lands in “Ungrouped steps”.

3. **Prompt the agent** explicitly, e.g.  
   *“Migrate the `.tsu` I put in `migration-input/` to Playwright.”*

4. The agent should **run** (or ask you to approve running):

   ```bash
   python scripts/migrate_tosca_input.py --input migration-input/your-file.tsu --out-dir out/migrations/your-file
   ```

5. Review **`out/migrations/.../canonical.json`**, **`tosca-env.template.txt`** (in the generated bundle), and **`locator-overrides.ts`**, then refine overrides and env vars.

## Outputs

| Artifact | Purpose |
|----------|---------|
| `canonical.json` | Full step list, `test_cases[]`, buffer refs |
| `tsu_xml_index.json` | Per-XML file stats when source is `.tsu` |
| `playwright_bundle.txt` | List of emitted Playwright paths for this run |
| `playwright/tests/generated/<slug>/buffers.fixture.ts` | PL/B/CP → `TOSCA_*` env |
| `playwright/tests/generated/<slug>/resolve-buffers.ts` | `{PL[...]}` token resolution |
| `playwright/tests/generated/<slug>/locator-overrides.ts` | Map Tosca labels → CSS / XPath |
| `playwright/tests/generated/<slug>/tosca-env.template.txt` | Empty env lines for every buffer key |
| `playwright/tests/generated/<slug>/NNN-<suite>.spec.ts` | Chunked tests + `test.step` + **resilient** actions |
| `playwright/helpers/tosca-resilient-actions.ts` | **Self-healing** **toscaClick / toscaFill / toscaExpectVisible** (multi-strategy locators, retries, optional force click) |

### Full `.tsu` migration flags

- `--max-steps` (default `100000`) — cap extracted steps from very large subsets.
- `--slug` — folder name under `tests/generated/` (default: input file stem).

## Challenges addressed (mitigations)

| Challenge | Mitigation in repo |
|-----------|-------------------|
| No public `.tsu` schema | **`tsu_inspect.py`** + broader tag / attribute heuristics in **`parse_tosca_tsu.py`** (`Type`/`ObjectType`, `BusinessFieldName`, `ModuleAttributeName`, more testcase tag hints). |
| Fragile locators | **`tosca-resilient-actions.ts`** self-healing: normalized labels, many role/text/title strategies, **scroll into view**, **multi-round retries**; **force click** is **off by default** (`TOSCA_SELF_HEAL_NO_FORCE=1` is set in **`playwright.config.ts`**). Opt in with **`TOSCA_SELF_HEAL_FORCE=1`** or **`TOSCA_SELF_HEAL_NO_FORCE=0`**. Also **`TOSCA_SELF_HEAL_ROUNDS`**, **`TOSCA_SELF_HEAL_TIMEOUT_MS`**. Use **`setToscaSelfHealLogger`** to attach heal traces. |
| Generated tests break default CI | **`playwright.config.ts`**: default **`chromium`** project **ignores** `tests/generated/**`. Migrated specs run only under project **`tosca-migrated`** when **`TOSCA_RUN_MIGRATED=1`**. |
| Timeouts on slow author apps | **`tosca-migrated`** project: **180s** test timeout, **20s** expect timeout; each generated `describe` uses **serial** mode + **180s** via `test.describe.configure`. |
| Buffer / env discoverability | **`tosca-env.template.txt`** lists every `TOSCA_PL_*` / `TOSCA_B_*` / `TOSCA_CP_*` key needed. |
| Single-file skeleton CLI | **`emit_playwright_skeleton.py`** still emits **without** resilient helpers (expects `resolve-buffers.ts` beside the spec if you use buffers). Prefer **`migrate_tosca_input.py`** for the full bundle. |

### What still needs humans

- Correct **auth** (`storageState`, login fixture).
- **Frames**, **shadow DOM**, and **non-HTML** engines (pure desktop) are not solved by this stack.
- **Assertions** that depend on exact Tosca constraint logic may need custom `expect` code.

## Rules

- **Secrets**: Do not commit real URLs with embedded tokens, `.env` with credentials, or Tosca secrets. Use CI/env and `storageState` for auth.
- **Cursor rule**: `.cursor/rules/tosca-playwright-migration.mdc` applies when `*.tsu` or `migration-input/**` is in context.

## Dependencies

```bash
pip install -r requirements.txt
cd playwright && npm install && npx playwright install chromium
```

## Run tests

- **Hand-written / smoke tests only** (default):

  ```bash
  cd playwright && npm test
  ```

  `package.json` runs **`playwright test --project=chromium`**, which excludes generated Tosca specs.

- **Tosca-generated bundle**:

  ```powershell
  $env:TOSCA_RUN_MIGRATED='1'
  cd playwright
  npx playwright test --project=tosca-migrated
  ```

  Or a single slug:  
  `npx playwright test --project=tosca-migrated tests/generated/minimal`
