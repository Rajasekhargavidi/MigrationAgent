# AI Generated Code by Deloitte + Cursor (BEGIN)
"""
Full Tosca → Playwright migration emitter.

Produces a self-contained bundle under playwright/tests/generated/<slug>/:
  - buffers.fixture.ts   — PL/B/CP keys wired to process.env (TOSCA_PL_*, etc.)
  - resolve-buffers.ts   — replaces {PL[x]} / {B[x]} / {CP[x]} in strings
  - <nn>-<suite>.spec.ts — one or more files, grouped by Tosca test case when present

PDF-only canonicals get a single synthetic test case from flat steps.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def _slug(s: str, max_len: int = 48) -> str:
    x = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    x = x or "migrated-suite"
    return x[:max_len].rstrip("-")


def _ensure_test_cases(canonical: dict[str, Any]) -> list[dict[str, Any]]:
    tcs = canonical.get("test_cases")
    if tcs:
        return tcs
    steps = canonical.get("steps") or []
    return [
        {
            "name": "Migrated export",
            "internal_key": "__pdf_or_flat__",
            "step_count": len(steps),
            "steps": steps,
        }
    ]


def emit_buffers_fixture(refs: dict[str, list[str]]) -> str:
    blocks: list[str] = [
        "// AI Generated Code by Deloitte + Cursor (BEGIN)",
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
        "  PL: {",
    ]
    for k in refs.get("PL", []):
        safe = json.dumps(k)
        blocks.append(f"    {safe}: env('PL', {safe}),")
    blocks.extend(
        [
            "  },",
            "  B: {",
        ]
    )
    for k in refs.get("B", []):
        safe = json.dumps(k)
        blocks.append(f"    {safe}: env('B', {safe}),")
    blocks.extend(["  },", "  CP: {"])
    for k in refs.get("CP", []):
        safe = json.dumps(k)
        blocks.append(f"    {safe}: env('CP', {safe}),")
    blocks.extend(
        [
            "  },",
            "};",
            "",
            "export function hydrateBuffersFromEnv(): void {",
            "  // Optional: copy env into records for debugging",
            "}",
            "// AI Generated Code by Deloitte + Cursor (END)",
            "",
        ]
    )
    return "\n".join(blocks)


def emit_locator_overrides_ts() -> str:
    return "\n".join(
        [
            "// AI Generated Code by Deloitte + Cursor (BEGIN)",
            "import type { ToscaLocatorOverrides } from '../../../helpers/tosca-resilient-actions';",
            "",
            "/** Map Tosca field / caption → CSS or XPath (checked before self-heal fallbacks). */",
            "export const locatorOverrides: ToscaLocatorOverrides = {",
            "  // Example: Submit: '[data-testid=\"submit\"]',",
            "};",
            "// AI Generated Code by Deloitte + Cursor (END)",
            "",
        ]
    )


def emit_env_template(refs: dict[str, list[str]]) -> str:
    lines = [
        "# AI Generated Code by Deloitte + Cursor (BEGIN)",
        "# Tosca buffers → environment variables (copy to local shell or CI secrets — never commit values)",
        "",
    ]
    for kind in ("PL", "B", "CP"):
        for k in refs.get(kind, []):
            suf = re.sub(r"[^a-zA-Z0-9]+", "_", k).upper().strip("_") or "KEY"
            lines.append(f"# {kind}[{k}]")
            lines.append(f"TOSCA_{kind}_{suf}=")
            lines.append("")
    lines.extend(
        [
            "# Self-healing (optional)",
            "# TOSCA_SELF_HEAL_ROUNDS=2",
            "# TOSCA_SELF_HEAL_TIMEOUT_MS=4000",
            "# TOSCA_SELF_HEAL_NO_FORCE=1   # default in playwright.config — no force click",
            "# TOSCA_SELF_HEAL_FORCE=1      # opt-in to force click last resort",
            "# AI Generated Code by Deloitte + Cursor (END)",
        ]
    )
    return "\n".join(lines) + "\n"


def emit_resolve_buffers() -> str:
    return "\n".join(
        [
            "// AI Generated Code by Deloitte + Cursor (BEGIN)",
            "import { toscaBuffers } from './buffers.fixture';",
            "",
            "/** Replace Tosca buffer tokens in strings (URLs, field values). */",
            "export function resolveToscaString(input: string): string {",
            "  let s = input;",
            "  s = s.replace(/\\{PL\\[([^\\]]+)\\]\\}/g, (_, k) => String(toscaBuffers.PL[k] ?? ''));",
            "  s = s.replace(/\\{B\\[([^\\]]+)\\]\\}/g, (_, k) => String(toscaBuffers.B[k] ?? ''));",
            "  s = s.replace(/\\{CP\\[([^\\]]+)\\]\\}/g, (_, k) => String(toscaBuffers.CP[k] ?? ''));",
            "  return s;",
            "}",
            "// AI Generated Code by Deloitte + Cursor (END)",
            "",
        ]
    )


def _step_to_ts_lines(step: dict[str, Any], idx: int, *, use_resilient: bool) -> list[str]:
    field = str(step.get("field", "")).strip()
    value = str(step.get("value", "")).strip()
    mode = str(step.get("mode", "")).strip().lower()
    src = str(step.get("source_file") or step.get("source_path") or "")[:80]
    label = f"{idx + 1}: {field}"[:120]
    lines: list[str] = [f"    await test.step({json.dumps(label)}, async () => {{"]

    use_resolve = "{" in value and ("PL[" in value or "B[" in value or "CP[" in value)

    if mode == "verify":
        if field:
            lit = json.dumps(field[:200])
            if use_resilient:
                lines.append(f"      await toscaExpectVisible(page, {lit}, locatorOverrides, healOpts);")
            else:
                lines.append(f"      await expect(page.getByText({lit}).first()).toBeVisible();")
        else:
            lines.append("      // Verify step missing field label — refine locator")
    elif (
        field.lower() in ("url", "openurl")
        or "openurl" in field.lower()
        or ("url" in field.lower() and value.startswith("http"))
    ):
        if use_resolve:
            lines.append(f"      await page.goto(resolveToscaString({json.dumps(value)}));")
        else:
            lines.append(f"      await page.goto({json.dumps(value)});")
    elif value in ("{Click}", "{click}", "{CLICK}"):
        name = field[:120] or "button"
        if use_resilient:
            lines.append(f"      await toscaClick(page, {json.dumps(name)}, locatorOverrides, healOpts);")
        else:
            lines.append(
                f"      await page.getByRole('button', {{ name: {json.dumps(name)} }}).click();"
            )
    elif "{click}" in value.lower():
        lines.append(f"      // Click (Tosca): {field}")
        if use_resilient:
            lines.append(
                f"      await toscaClick(page, {json.dumps(field[:80] or 'TODO')}, locatorOverrides, healOpts);"
            )
        else:
            lines.append(
                f"      await page.getByRole('button', {{ name: {json.dumps(field[:80] or 'TODO')} }}).click().catch(() => {{}});"
            )
    elif "wait" in field.lower() or field.lower() == "duration":
        lines.append("      // Tosca wait — replace with expect / networkidle / locator state")
        lines.append(f"      await page.waitForTimeout(Number({json.dumps(value)}) || 1000);")
    elif mode == "buffer" or "buffer" in field.lower():
        lines.append(f"      // Buffer operation: {field} => {value}")
    else:
        if value and value not in ("{NULL}", "Select", "Input"):
            if use_resilient:
                if use_resolve:
                    lines.append(
                        f"      await toscaFill(page, {json.dumps(field[:80])}, resolveToscaString({json.dumps(value)}), locatorOverrides, healOpts);"
                    )
                else:
                    lines.append(
                        f"      await toscaFill(page, {json.dumps(field[:80])}, {json.dumps(value[:500])}, locatorOverrides, healOpts);"
                    )
            else:
                if use_resolve:
                    lines.append(
                        f"      await page.getByLabel({json.dumps(field[:80])}).fill(resolveToscaString({json.dumps(value)})).catch(() => {{}});"
                    )
                else:
                    lines.append(
                        f"      await page.getByLabel({json.dumps(field[:80])}).fill({json.dumps(value[:500])}).catch(() => {{}});"
                    )
        else:
            lines.append(f"      // {mode}: {field} [{src}]")

    lines.append("    });")
    return lines


CHUNK_STEPS = 100
MAX_STEPS_PER_FILE = 400


def emit_playwright_bundle(
    slug: str,
    canonical: dict[str, Any],
    repo_root: Path,
) -> dict[str, str]:
    """
    Return map of relative path (from repo_root) -> file content.
    """
    refs = canonical.get("buffer_like_references") or {"PL": [], "B": [], "CP": []}
    base = Path("playwright") / "tests" / "generated" / slug
    out: dict[str, str] = {}

    out[str(base / "buffers.fixture.ts")] = emit_buffers_fixture(refs)
    out[str(base / "resolve-buffers.ts")] = emit_resolve_buffers()
    out[str(base / "locator-overrides.ts")] = emit_locator_overrides_ts()
    out[str(base / "tosca-env.template.txt")] = emit_env_template(refs)

    test_cases = _ensure_test_cases(canonical)
    source = canonical.get("source_path") or canonical.get("source_pdf") or "unknown"
    file_idx = 0

    for tc_idx, tc in enumerate(test_cases):
        steps = tc.get("steps") or []
        if not steps:
            continue
        tc_title = str(tc.get("name") or f"TestCase {tc_idx}")
        tc_slug = _slug(tc_title, 40)

        # Split into file-sized chunks
        for start in range(0, len(steps), MAX_STEPS_PER_FILE):
            chunk = steps[start : start + MAX_STEPS_PER_FILE]
            merged = _merge_spec_chunks(tc_title, chunk, start, source, use_resilient_helpers=True)
            rel = str(base / f"{file_idx:03d}-{tc_slug}.spec.ts")
            out[rel] = merged
            file_idx += 1

    if not any(k.endswith(".spec.ts") for k in out):
        out[str(base / "000-empty.spec.ts")] = (
            "// AI Generated Code by Deloitte + Cursor (BEGIN)\n"
            "import { test } from '@playwright/test';\n"
            "test.describe('No steps extracted', () => {\n"
            "  test.skip(true, 'No migratable steps found in .tsu — check XML structure');\n"
            "});\n"
            "// AI Generated Code by Deloitte + Cursor (END)\n"
        )

    return out


def _merge_spec_chunks(
    tc_title: str,
    chunk: list[dict[str, Any]],
    offset: int,
    source: str,
    *,
    use_resilient_helpers: bool = True,
) -> str:
    """One describe, multiple tests for sub-chunks."""
    parts: list[str] = [
        "// AI Generated Code by Deloitte + Cursor (BEGIN)",
        "import { test, expect } from '@playwright/test';",
    ]
    if use_resilient_helpers:
        parts.extend(
            [
                "import { resolveToscaString } from './resolve-buffers';",
                "import {",
                "  toscaClick,",
                "  toscaFill,",
                "  toscaExpectVisible,",
                "  selfHealOptionsFromEnv,",
                "} from '../../../helpers/tosca-resilient-actions';",
                "import { locatorOverrides } from './locator-overrides';",
                "",
                "const healOpts = selfHealOptionsFromEnv();",
                "",
            ]
        )
    else:
        parts.extend(["import { resolveToscaString } from './resolve-buffers';", ""])

    parts.extend(
        [
            "/**",
            f" * Migrated from Tosca — {source}",
            f" * Test case: {tc_title}",
        ]
    )
    if use_resilient_helpers:
        parts.append(" * Self-healing locators (retries, fallbacks, optional force click) + locator-overrides.ts.")
    parts.extend(
        [
            " */",
            "",
            f"test.describe({json.dumps(tc_title)}, () => {{",
        ]
    )
    if use_resilient_helpers:
        parts.append("  test.describe.configure({ mode: 'serial', timeout: 180_000 });")

    for sub_start in range(0, len(chunk), CHUNK_STEPS):
        sub = chunk[sub_start : sub_start + CHUNK_STEPS]
        lo = offset + sub_start + 1
        hi = offset + sub_start + len(sub)
        label = f"steps {lo}-{hi}"
        parts.append(f"  test({json.dumps(label)}, async ({{ page }}) => {{")
        parts.append("    // TODO: auth — storageState / login fixture")
        for i, st in enumerate(sub):
            parts.extend(
                _step_to_ts_lines(st, offset + sub_start + i, use_resilient=use_resilient_helpers)
            )
        parts.append("  });")
    parts.extend(["});", "// AI Generated Code by Deloitte + Cursor (END)", ""])
    return "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canonical", type=Path, required=True)
    ap.add_argument("--slug", type=str, required=True)
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = ap.parse_args()
    data = json.loads(args.canonical.read_text(encoding="utf-8"))
    bundle = emit_playwright_bundle(args.slug, data, args.repo_root)
    for rel, content in sorted(bundle.items()):
        path = args.repo_root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(path)


if __name__ == "__main__":
    main()
# AI Generated Code by Deloitte + Cursor (END)
