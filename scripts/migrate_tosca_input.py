# AI Generated Code by Deloitte + Cursor (BEGIN)
"""
Tosca migration entrypoint: .tsu or .pdf → canonical.json + full Playwright bundle.

Outputs (under playwright/tests/generated/<slug>/):
  buffers.fixture.ts, resolve-buffers.ts, <nn>-<suite>.spec.ts

Run from repository root:
  python scripts/migrate_tosca_input.py --input migration-input/suite.tsu --out-dir out/migrations/suite
  python scripts/migrate_tosca_input.py --input report.pdf --out-dir out/migrations/report --max-pdf-pages 50
  python scripts/migrate_tosca_input.py --input suite.tsu --out-dir out/migrations/suite --max-steps 5000
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from emit_playwright_migration import emit_playwright_bundle  # noqa: E402
from extract_tosca_pdf_report import build_pdf_payload  # noqa: E402
from parse_tosca_tsu import build_tsu_payload  # noqa: E402


def _slug(s: str) -> str:
    x = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return x[:56].rstrip("-") or "migrated-suite"


def main() -> None:
    ap = argparse.ArgumentParser(description="Full Tosca .tsu / PDF → Playwright bundle")
    ap.add_argument("--input", type=Path, required=True, help="Path to .tsu or .pdf")
    ap.add_argument("--out-dir", type=Path, required=True, help="e.g. out/migrations/my-suite")
    ap.add_argument("--max-pdf-pages", type=int, default=None)
    ap.add_argument("--max-steps", type=int, default=100_000, help="Max steps extracted from .tsu")
    ap.add_argument("--slug", type=str, default="", help="Output folder name under tests/generated (default: from filename)")
    ap.add_argument("--suite-name", type=str, default="", help="Unused (reserved); titles come from Tosca test cases")
    args = ap.parse_args()

    src = args.input
    if not src.is_file():
        raise SystemExit(f"Input not found: {src}")

    suffix = src.suffix.lower()
    if suffix == ".pdf":
        canonical = build_pdf_payload(src, args.max_pdf_pages)
        canonical["migration_version"] = 2
    elif suffix == ".tsu":
        canonical = build_tsu_payload(src, max_steps_total=args.max_steps)
    else:
        raise SystemExit(f"Unsupported extension {suffix!r}. Use .tsu or .pdf")

    out_dir = args.out_dir
    if not out_dir.is_absolute():
        out_dir = (REPO_ROOT / out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    canonical_path = out_dir / "canonical.json"
    canonical_path.write_text(json.dumps(canonical, indent=2), encoding="utf-8")

    if suffix == ".tsu" and canonical.get("tsu_xml_index"):
        (out_dir / "tsu_xml_index.json").write_text(
            json.dumps(canonical["tsu_xml_index"], indent=2),
            encoding="utf-8",
        )

    slug = _slug(args.slug or src.stem)
    bundle = emit_playwright_bundle(slug, canonical, REPO_ROOT)
    for rel, content in sorted(bundle.items()):
        path = REPO_ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    (out_dir / "playwright_bundle.txt").write_text(
        "\n".join(sorted(bundle.keys())) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote {canonical_path}")
    print(f"Playwright bundle slug: {slug} ({len(bundle)} files)")
    for rel in sorted(bundle.keys()):
        print(f"  {rel}")


if __name__ == "__main__":
    main()
# AI Generated Code by Deloitte + Cursor (END)
