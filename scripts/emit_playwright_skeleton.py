# AI Generated Code by Deloitte + Cursor (BEGIN)
"""
Legacy single-file emitter. Prefer: python scripts/migrate_tosca_input.py (full bundle).

This CLI still writes one .spec.ts next to canonical for quick PDF experiments.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from emit_playwright_migration import _merge_spec_chunks, _ensure_test_cases  # noqa: E402


def _slug(s: str) -> str:
    x = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return x or "migrated-suite"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canonical", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--name", type=str, default="", help="describe() title")
    args = ap.parse_args()
    data = json.loads(args.canonical.read_text(encoding="utf-8"))
    tcs = _ensure_test_cases(data)
    steps = tcs[0].get("steps") or []
    title = args.name or _slug(args.canonical.stem)
    source = data.get("source_path") or "canonical"
    spec = _merge_spec_chunks(title, steps, 0, source, use_resilient_helpers=False)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(spec, encoding="utf-8")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
# AI Generated Code by Deloitte + Cursor (END)
