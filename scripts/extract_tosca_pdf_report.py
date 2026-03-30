# AI Generated Code by Deloitte + Cursor (BEGIN)
"""
Extract Tosca Test Case Report text from PDF and emit a canonical step list (JSON).

Usage:
  python scripts/extract_tosca_pdf_report.py --pdf "<path>\\export.pdf" --out out/steps.json
  python scripts/extract_tosca_pdf_report.py --pdf ... --max-pages 150 --out out/steps_partial.json

Requires: pip install -r requirements.txt
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    raise SystemExit("Install dependencies: pip install -r requirements.txt")


ACTION_MODES = frozenset(
    {"Input", "Verify", "WaitOn", "Select", "Buffer", "Pre-Requisite", "Data"}
)


def extract_text_pages(pdf_path: Path, max_pages: int | None) -> list[tuple[int, str]]:
    reader = PdfReader(str(pdf_path))
    n = len(reader.pages)
    limit = min(n, max_pages) if max_pages else n
    out: list[tuple[int, str]] = []
    for i in range(limit):
        page = reader.pages[i]
        text = page.extract_text() or ""
        out.append((i + 1, text))
    return out


def lines_from_pages(pages: list[tuple[int, str]]) -> list[str]:
    lines: list[str] = []
    for _pn, blob in pages:
        for raw in blob.splitlines():
            lines.append(raw.strip())
    return lines


def parse_steps(lines: list[str]) -> list[dict]:
    """
    Heuristic: Tosca report rows often appear as separate lines:
      FieldName
      value or {PL[...]}
      Input|Verify|WaitOn|...
    """
    steps: list[dict] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line or line.startswith("- Page ") or line.startswith("-- "):
            i += 1
            continue
        # lookahead for 3-line tuple
        if i + 2 < len(lines):
            mid = lines[i + 1]
            mode = lines[i + 2]
            if mode in ACTION_MODES:
                steps.append(
                    {
                        "field": line,
                        "value": mid,
                        "mode": mode,
                    }
                )
                i += 3
                continue
        i += 1
    return steps


def summarize_buffers(steps: list[dict]) -> dict[str, list[str]]:
    """Collect unique placeholder-style values {PL[...]} {B[...]} {CP[...]}."""
    refs: dict[str, set[str]] = {"PL": set(), "B": set(), "CP": set()}
    pat = re.compile(r"\{(PL|B|CP)\[([^\]]+)\]\}")
    for s in steps:
        for m in pat.finditer(s.get("value", "")):
            refs[m.group(1)].add(m.group(2))
        for m in pat.finditer(s.get("field", "")):
            refs[m.group(1)].add(m.group(2))
    return {k: sorted(v) for k, v in refs.items()}


def build_pdf_payload(pdf_path: Path, max_pages: int | None = None) -> dict:
    """Build canonical payload dict from a Tosca Test Case Report PDF (for reuse by migrate agent)."""
    pages = extract_text_pages(pdf_path, max_pages)
    lines = lines_from_pages(pages)
    steps = parse_steps(lines)
    return {
        "source_kind": "pdf",
        "migration_version": 2,
        "source_path": str(pdf_path.resolve()),
        "source_pdf": str(pdf_path.resolve()),
        "pages_extracted": len(pages),
        "step_count": len(steps),
        "total_steps": len(steps),
        "buffer_like_references": summarize_buffers(steps),
        "steps": steps,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Tosca PDF Test Report → JSON steps")
    parser.add_argument("--pdf", type=Path, required=True, help="Path to export.pdf")
    parser.add_argument("--out", type=Path, default=Path("out/tosca_steps.json"))
    parser.add_argument("--max-pages", type=int, default=None, help="Limit pages for quick runs")
    args = parser.parse_args()

    if not args.pdf.is_file():
        raise SystemExit(f"PDF not found: {args.pdf}")

    payload = build_pdf_payload(args.pdf, args.max_pages)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {args.out} ({payload['step_count']} steps from {payload['pages_extracted']} pages)")


if __name__ == "__main__":
    main()
# AI Generated Code by Deloitte + Cursor (END)
