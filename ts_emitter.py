"""
Generate TypeScript Playwright files that match the format already used in
playwright/tests/generated/<suite>/.

Produces:
  NNN-<slug>.spec.ts            – one per test case
  buffers.fixture.ts
  locator-overrides.ts
  resolve-buffers.ts
  tosca-pl-variables.ts
  tosca-pl-variables-inventory.csv
  tosca-env.template.txt
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from ai_classifier import (
    ActionKind,
    StepAction,
    AIClassifier,
    classify_steps_no_ai,
    _ts_key,
)
from tsu_reader import CanonicalExport, ToscaStep, ToscaTestCase

if TYPE_CHECKING:
    pass

_BEGIN = "// AI Generated Code by Deloitte + Cursor (BEGIN)"
_END   = "// AI Generated Code by Deloitte + Cursor (END)"

STEPS_PER_TEST_BLOCK = 100


# ---------------------------------------------------------------------------
# Slug helpers
# ---------------------------------------------------------------------------

def _slugify(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", name).strip("-").lower()
    return s or "test"


def _env_key(kind: str, key: str) -> str:
    suffix = re.sub(r"[^a-zA-Z0-9]+", "_", key).upper()
    return f"TOSCA_{kind}_{suffix}"


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def emit_all(
    canonical: CanonicalExport,
    suite_name: str,
    source_path: str,
    classifier: AIClassifier | None = None,
) -> dict[str, str]:
    """
    Generate all output files.  Returns a dict of {filename: content}.
    """
    pl_keys = canonical.buffer_like_references.get("PL", [])
    b_keys  = canonical.buffer_like_references.get("B", [])
    cp_keys = canonical.buffer_like_references.get("CP", [])

    files: dict[str, str] = {}

    # Per-test-case spec files
    for idx, tc in enumerate(canonical.test_cases):
        actions = _classify_tc(tc, classifier)
        filename = f"{idx:03d}-{_slugify(tc.name)}.spec.ts"
        files[filename] = emit_spec(tc, actions, source_path)

    # Shared support files
    files["buffers.fixture.ts"]              = emit_buffers_fixture(pl_keys, b_keys, cp_keys)
    files["locator-overrides.ts"]            = emit_locator_overrides()
    files["resolve-buffers.ts"]              = emit_resolve_buffers()
    files["tosca-pl-variables.ts"]           = emit_pl_variables(pl_keys)
    files["tosca-pl-variables-inventory.csv"] = emit_csv_inventory(pl_keys)
    files["tosca-env.template.txt"]          = emit_env_template(pl_keys, b_keys, cp_keys)

    return files


def _classify_tc(
    tc: ToscaTestCase, classifier: AIClassifier | None
) -> list[StepAction]:
    if classifier is not None:
        return classifier.classify_test_case_steps(tc.steps)
    return classify_steps_no_ai(tc.steps)


# ---------------------------------------------------------------------------
# .spec.ts emitter
# ---------------------------------------------------------------------------

def emit_spec(
    tc: ToscaTestCase,
    actions: list[StepAction],
    source_path: str,
) -> str:
    lines: list[str] = [
        _BEGIN,
        "import { test, expect } from '@playwright/test';",
        "import { resolveToscaString } from './resolve-buffers';",
        "import {",
        "  toscaClick,",
        "  toscaFill,",
        "  toscaExpectVisible,",
        "  selfHealOptionsFromEnv,",
        "} from '../../../helpers/tosca-resilient-actions';",
        "import { locatorOverrides } from './locator-overrides';",
        "import * as pl from './tosca-pl-variables';",
        "",
        "const healOpts = selfHealOptionsFromEnv();",
        "",
        "/**",
        f" * Migrated from Tosca — {source_path}",
        f" * Test case: {tc.name}",
        " * Self-healing locators (retries, fallbacks, optional force click) + locator-overrides.ts.",
        " */",
        "",
        f'test.describe("{tc.name}", () => {{',
        "  test.describe.configure({ mode: 'serial', timeout: 180_000 });",
    ]

    # Chunk steps into blocks of STEPS_PER_TEST_BLOCK
    n = len(tc.steps)
    chunk_ranges = list(range(0, n, STEPS_PER_TEST_BLOCK))
    if not chunk_ranges:
        chunk_ranges = [0]

    for chunk_start in chunk_ranges:
        chunk_end = min(chunk_start + STEPS_PER_TEST_BLOCK, n)
        chunk_steps = tc.steps[chunk_start:chunk_end]
        chunk_actions = actions[chunk_start:chunk_end]

        first_num = chunk_start + 1
        last_num  = chunk_end
        block_label = f"steps {first_num}-{last_num}" if n > STEPS_PER_TEST_BLOCK else f"steps {first_num}-{last_num}"

        lines.append(f'  test("{block_label}", async ({{ page }}) => {{')
        lines.append("    // TODO: auth — storageState / login fixture")
        lines.append("    // Navigate to base URL if no explicit OpenUrl step in this block")
        lines.append("    if (process.env.AEM_BASE_URL) { await page.goto(process.env.AEM_BASE_URL); }")

        for step_idx, (step, action) in enumerate(zip(chunk_steps, chunk_actions)):
            step_num = chunk_start + step_idx + 1
            label_display = step.field or ""
            step_header = f"{step_num}: {label_display}"

            comment_line = f"      // {action.comment}" if action.comment else ""
            call_line = _render_call(action)

            lines.append(f'    await test.step("{step_header}", async () => {{')
            if comment_line:
                lines.append(comment_line)
            lines.append(f"      {call_line}")
            lines.append("    });")

        lines.append("  });")

    lines += ["});", _END, ""]
    return "\n".join(lines)


def _render_call(action: StepAction) -> str:
    label_js = _js_str(action.label)
    match action.kind:
        case ActionKind.NAVIGATE:
            url = action.value_expr if action.value_expr else '""'
            return f"await page.goto({url});"
        case ActionKind.CLICK:
            return f"await toscaClick(page, {label_js}, locatorOverrides, healOpts);"
        case ActionKind.FILL:
            val = action.value_expr if action.value_expr else '""'
            return f"await toscaFill(page, {label_js}, {val}, locatorOverrides, healOpts);"
        case ActionKind.VERIFY:
            return f"await toscaExpectVisible(page, {label_js}, locatorOverrides, healOpts);"
        case ActionKind.WAIT:
            ms = action.value_expr or "1000"
            return f"await page.waitForTimeout({ms});"
        case ActionKind.SKIP:
            return f"// TODO: skipped step — {action.label or 'no label'}"
        case _:
            return f"// TODO: unknown action for field {action.label!r}"


def _js_str(s: str) -> str:
    import json
    return json.dumps(s)


# ---------------------------------------------------------------------------
# buffers.fixture.ts
# ---------------------------------------------------------------------------

def emit_buffers_fixture(
    pl_keys: list[str], b_keys: list[str], cp_keys: list[str]
) -> str:
    lines = [
        _BEGIN,
        "/**",
        " * Tosca buffer mapping — set environment variables or assign at runtime.",
        " * Naming: TOSCA_PL_<KEY>, TOSCA_B_<KEY>, TOSCA_CP_<KEY> (KEY sanitized).",
        " */",
        "",
        "function env(kind: 'PL' | 'B' | 'CP', key: string): string {",
        "  const suffix = key.replace(/[^a-zA-Z0-9]+/g, '_').toUpperCase();",
        "  const name = `TOSCA_${kind}_${suffix}`;",
        "  return process.env[name] ?? '';",
        "}",
        "",
        "export const toscaBuffers: { PL: Record<string, string>; B: Record<string, string>; CP: Record<string, string> } = {",
    ]

    def _section(kind: str, keys: list[str]) -> list[str]:
        sec = [f"  {kind}: {{"]
        for k in sorted(keys):
            escaped = k.replace("\\", "\\\\").replace('"', '\\"')
            sec.append(f'    "{escaped}": env(\'{kind}\', "{escaped}"),')
        sec.append("  },")
        return sec

    lines += _section("PL", pl_keys)
    lines += _section("B",  b_keys)
    lines += _section("CP", cp_keys)
    lines += [
        "};",
        "",
        "export function hydrateBuffersFromEnv(): void {",
        "  // Optional: copy env into records for debugging",
        "}",
        _END,
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# locator-overrides.ts
# ---------------------------------------------------------------------------

def emit_locator_overrides() -> str:
    return "\n".join([
        _BEGIN,
        "import type { ToscaLocatorOverrides } from '../../../helpers/tosca-resilient-actions';",
        "",
        "/** Map Tosca field / caption to CSS or XPath selector (checked before self-heal fallbacks). */",
        "export const locatorOverrides: ToscaLocatorOverrides = {",
        "  // Example: Submit: '[data-testid=\"submit\"]',",
        "};",
        _END,
        "",
    ])


# ---------------------------------------------------------------------------
# resolve-buffers.ts
# ---------------------------------------------------------------------------

def emit_resolve_buffers() -> str:
    return "\n".join([
        _BEGIN,
        "import { toscaBuffers } from './buffers.fixture';",
        "",
        "/** Replace Tosca buffer tokens in strings (URLs, field values). */",
        "export function resolveToscaString(input: string): string {",
        "  let s = input;",
        r"  s = s.replace(/\{PL\[([^\]]+)\]\}/g, (_, k) => String(toscaBuffers.PL[k] ?? ''));",
        r"  s = s.replace(/\{B\[([^\]]+)\]\}/g, (_, k) => String(toscaBuffers.B[k] ?? ''));",
        r"  s = s.replace(/\{CP\[([^\]]+)\]\}/g, (_, k) => String(toscaBuffers.CP[k] ?? ''));",
        "  return s;",
        "}",
        _END,
        "",
    ])


# ---------------------------------------------------------------------------
# tosca-pl-variables.ts
# ---------------------------------------------------------------------------

def emit_pl_variables(pl_keys: list[str]) -> str:
    lines = [
        _BEGIN,
        "/**",
        " * Tosca PL buffer values as named variables (replaces {PL[...]} string syntax).",
        " * Values come from buffers.fixture / TOSCA_PL_* environment variables.",
        " */",
        "import { toscaBuffers } from './buffers.fixture';",
        "",
    ]
    for key in sorted(pl_keys):
        var_name = _ts_key(key)
        escaped  = key.replace("\\", "\\\\").replace('"', '\\"')
        lines.append(f'export const {var_name} = toscaBuffers.PL["{escaped}"];')
    lines += [_END, ""]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# tosca-pl-variables-inventory.csv
# ---------------------------------------------------------------------------

def emit_csv_inventory(pl_keys: list[str]) -> str:
    rows = ["TypeScriptVariable,ToscaPLKey,EnvironmentVariable"]
    for key in sorted(pl_keys):
        var_name = _ts_key(key)
        env_name = _env_key("PL", key)
        rows.append(f"{var_name},{key},{env_name}")
    return "\n".join(rows) + "\n"


# ---------------------------------------------------------------------------
# tosca-env.template.txt
# ---------------------------------------------------------------------------

def emit_env_template(
    pl_keys: list[str], b_keys: list[str], cp_keys: list[str]
) -> str:
    lines = [
        "# AI Generated Code by Deloitte + Cursor (BEGIN)",
        "# Tosca buffers -> environment variables (copy to local shell or CI secrets -- never commit values)",
        "",
    ]
    for key in sorted(pl_keys):
        lines.append(f"# PL[{key}]")
        lines.append(f"{_env_key('PL', key)}=")
        lines.append("")
    for key in sorted(b_keys):
        lines.append(f"# B[{key}]")
        lines.append(f"{_env_key('B', key)}=")
        lines.append("")
    for key in sorted(cp_keys):
        lines.append(f"# CP[{key}]")
        lines.append(f"{_env_key('CP', key)}=")
        lines.append("")
    lines += [
        "# Self-healing (optional)",
        "# TOSCA_SELF_HEAL_ROUNDS=2",
        "# TOSCA_SELF_HEAL_TIMEOUT_MS=4000",
        "# TOSCA_SELF_HEAL_NO_FORCE=1   # default in playwright.config -- no force click",
        "# TOSCA_SELF_HEAL_FORCE=1      # opt-in to force click last resort",
        "# AI Generated Code by Deloitte + Cursor (END)",
        "",
    ]
    return "\n".join(lines)
