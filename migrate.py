#!/usr/bin/env python3
"""
Tosca to Playwright Migration Agent
====================================
Reads a Tosca .tsu export (or a pre-parsed canonical.json) and emits
ready-to-run Playwright TypeScript files into the project's generated
test directory.

Usage
-----
  python migrate.py path/to/Export.tsu
  python migrate.py path/to/Export.tsu --out playwright/tests/generated/smoke
  python migrate.py path/to/canonical.json --suite my-suite --no-ai
  python migrate.py path/to/Export.tsu --test-cases "Login Test" "Checkout"
  python migrate.py path/to/Export.tsu --dry-run

Environment variables
---------------------
  ANTHROPIC_API_KEY   Required for AI-assisted classification.
                      Omit (or use --no-ai) to fall back to deterministic rules.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

# Optional rich output
try:
    from rich.console import Console
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
    _RICH = True
except ImportError:
    _RICH = False

from tsu_reader import CanonicalExport, read_tsu
from ts_emitter import emit_all
from ai_classifier import AIClassifier


# ---------------------------------------------------------------------------
# Console helpers
# ---------------------------------------------------------------------------

def _print(msg: str, style: str = "") -> None:
    if _RICH:
        Console().print(msg)
    else:
        print(msg)


def _header() -> None:
    if _RICH:
        c = Console()
        c.rule("[bold cyan]Tosca → Playwright Migration Agent[/bold cyan]")
    else:
        print("=" * 60)
        print("  Tosca to Playwright Migration Agent")
        print("=" * 60)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="migrate",
        description="Migrate Tosca .tsu exports to Playwright TypeScript test files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument(
        "input",
        metavar="TSU_OR_JSON",
        type=Path,
        help="Path to a .tsu file or a previously generated canonical.json",
    )
    p.add_argument(
        "--out", "-o",
        metavar="DIR",
        type=Path,
        default=None,
        help="Output directory (default: playwright/tests/generated/<suite>)",
    )
    p.add_argument(
        "--suite",
        metavar="NAME",
        default=None,
        help="Suite name used in the output path (default: input file stem)",
    )
    p.add_argument(
        "--model",
        default="claude-sonnet-4-6",
        help="Claude model ID for AI classification (default: claude-sonnet-4-6)",
    )
    p.add_argument(
        "--no-ai",
        action="store_true",
        help="Skip AI classification; use deterministic rules only",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Print generated content to stdout without writing any files",
    )
    p.add_argument(
        "--save-canonical",
        metavar="PATH",
        type=Path,
        default=None,
        help="Also write the intermediate canonical.json to this path",
    )
    p.add_argument(
        "--test-cases",
        nargs="*",
        metavar="TC_NAME",
        help="Migrate only the named test cases (default: all)",
    )
    return p


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    _header()

    # ── Resolve suite name and output directory ──────────────────────────────
    suite = args.suite or args.input.stem.lower().replace(" ", "-")
    out_dir: Path = args.out or (
        Path("playwright") / "tests" / "generated" / suite
    )

    _print(f"  Input  : {args.input}")
    _print(f"  Suite  : {suite}")
    _print(f"  Output : {out_dir}")
    _print(f"  AI     : {'disabled (--no-ai)' if args.no_ai else args.model}")
    if args.dry_run:
        _print("  [yellow]Dry run — no files will be written[/yellow]")
    print()

    # ── Read input ───────────────────────────────────────────────────────────
    if not args.input.exists():
        _print(f"[red]Error: File not found: {args.input}[/red]")
        return 1

    if args.input.suffix.lower() == ".json":
        _print(f"Loading canonical JSON: {args.input.name} …")
        with open(args.input, encoding="utf-8") as fh:
            canonical = CanonicalExport.from_dict(json.load(fh))
    else:
        _print(f"Parsing {args.input.name} …")
        t0 = time.time()
        try:
            canonical = read_tsu(args.input)
        except Exception as exc:
            _print(f"[red]Parse error: {exc}[/red]")
            return 1
        elapsed = time.time() - t0
        _print(f"  Parsed in {elapsed:.2f}s")

    # ── Filter test cases ────────────────────────────────────────────────────
    if args.test_cases:
        wanted = set(args.test_cases)
        canonical.test_cases = [tc for tc in canonical.test_cases if tc.name in wanted]
        canonical.test_case_count = len(canonical.test_cases)
        canonical.steps = [s for tc in canonical.test_cases for s in tc.steps]
        canonical.total_steps = len(canonical.steps)

    _print(f"  Test cases : {canonical.test_case_count}")
    _print(f"  Total steps: {canonical.total_steps}")

    # Summarise buffer references
    blr = canonical.buffer_like_references
    _print(
        f"  Buffers    : {len(blr.get('PL', []))} PL, "
        f"{len(blr.get('B', []))} B, "
        f"{len(blr.get('CP', []))} CP"
    )
    print()

    # ── Optionally save canonical JSON ───────────────────────────────────────
    if args.save_canonical:
        args.save_canonical.parent.mkdir(parents=True, exist_ok=True)
        with open(args.save_canonical, "w", encoding="utf-8") as fh:
            json.dump(canonical.to_dict(), fh, indent=2, ensure_ascii=False)
        _print(f"  Canonical JSON saved: {args.save_canonical}")

    # ── Initialise AI classifier ─────────────────────────────────────────────
    classifier: AIClassifier | None = None
    if not args.no_ai:
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key:
            _print(
                "[yellow]Warning: ANTHROPIC_API_KEY not set. "
                "Falling back to deterministic classification.[/yellow]"
            )
        else:
            try:
                classifier = AIClassifier(model=args.model)
                _print(f"  AI classifier ready ({args.model})")
            except ImportError:
                _print(
                    "[yellow]Warning: anthropic package not installed. "
                    "Run: pip install anthropic[/yellow]"
                )

    # ── Generate files ───────────────────────────────────────────────────────
    _print("Generating Playwright TypeScript files …")
    t0 = time.time()
    try:
        files = emit_all(
            canonical,
            suite_name=suite,
            source_path=str(args.input.resolve()),
            classifier=classifier,
        )
    except Exception as exc:
        _print(f"[red]Generation error: {exc}[/red]")
        import traceback; traceback.print_exc()
        return 1
    elapsed = time.time() - t0
    _print(f"  Generated {len(files)} files in {elapsed:.2f}s")
    print()

    # ── Output ───────────────────────────────────────────────────────────────
    if args.dry_run:
        for filename, content in files.items():
            print(f"\n{'-' * 60}")
            print(f"FILE: {filename}  ({len(content)} chars)")
            print("-" * 60)
            preview = content[:3000]
            print(preview)
            if len(content) > 3000:
                print(f"… [{len(content) - 3000} more chars]")
    else:
        out_dir.mkdir(parents=True, exist_ok=True)
        for filename, content in files.items():
            filepath = out_dir / filename
            filepath.write_text(content, encoding="utf-8")
            _print(f"  [green]OK[/green] {filepath.relative_to(Path.cwd()) if filepath.is_relative_to(Path.cwd()) else filepath}")

        print()
        _print(f"[bold green]Done.[/bold green] {len(files)} files written to {out_dir}")
        _print(
            "\nNext steps:\n"
            "  1. Set environment variables from tosca-env.template.txt\n"
            "  2. Fill in locator-overrides.ts for brittle controls\n"
            f"  3. Run:  TOSCA_RUN_MIGRATED=1 npx playwright test --project=tosca-migrated\n"
            "  4. Fix any locator failures (toscaExpectVisible / toscaFill mismatches)"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
