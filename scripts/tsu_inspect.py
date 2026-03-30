# AI Generated Code by Deloitte + Cursor (BEGIN)
"""
Discover structure inside a .tsu file to tune the parser and migration pipeline.

Prints: container type, file listing, XML root tags, frequent element local names,
and how many nodes look like test cases / steps (same heuristics as parse_tosca_tsu).

Usage:
  python scripts/tsu_inspect.py path/to/subset.tsu
  python scripts/tsu_inspect.py path/to/subset.tsu --json out/inspect.json
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from parse_tosca_tsu import (
    _is_testcase_element,
    _looks_like_step,
    _parse_xml_bytes,
    _strip_ns,
    load_tsu_bytes,
)


def _count_xml_shapes(root: Any) -> tuple[Counter[str], int, int]:
    """Return (tag_counter, testcase_nodes, step_like_nodes)."""
    tags: Counter[str] = Counter()
    tc = 0
    st = 0

    def walk(el: Any) -> None:
        nonlocal tc, st
        tag = _strip_ns(el.tag)
        tags[tag] += 1
        attrs = dict(el.attrib)
        if _is_testcase_element(el.tag, attrs):
            tc += 1
        if _looks_like_step(attrs, tag):
            st += 1
        for ch in el:
            walk(ch)

    walk(root)
    return tags, tc, st


def inspect_tsu(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    loaded = load_tsu_bytes(raw)
    out: dict[str, Any] = {
        "path": str(path.resolve()),
        "container": loaded["container"],
    }
    if loaded["container"] == "unknown":
        out["size_bytes"] = loaded.get("size", len(raw))
        return out

    per_file: list[dict[str, Any]] = []
    global_tags: Counter[str] = Counter()
    total_tc = 0
    total_st = 0

    if loaded["container"] == "zip":
        files = loaded["files"]
        out["zip_entry_count"] = len(files)
        xml_names = sorted(n for n in files if n.lower().endswith((".xml", ".tcs", ".xfr")))
        out["xml_like_entries"] = xml_names[:200]
        if len(xml_names) > 200:
            out["xml_like_entries_truncated"] = True
        for fname in xml_names[:80]:
            root = _parse_xml_bytes(files[fname])
            if root is None:
                per_file.append({"file": fname, "parse_error": True})
                continue
            tags, tc, st = _count_xml_shapes(root)
            global_tags.update(tags)
            total_tc += tc
            total_st += st
            top = tags.most_common(15)
            per_file.append(
                {
                    "file": fname,
                    "root_local_name": _strip_ns(root.tag),
                    "top_tags": top,
                    "testcase_like_nodes": tc,
                    "step_like_nodes": st,
                }
            )
    else:
        import xml.etree.ElementTree as ET

        root = ET.fromstring(loaded["xml_text"])
        tags, tc, st = _count_xml_shapes(root)
        global_tags.update(tags)
        total_tc, total_st = tc, st
        per_file.append(
            {
                "file": path.name,
                "root_local_name": _strip_ns(root.tag),
                "top_tags": tags.most_common(30),
                "testcase_like_nodes": tc,
                "step_like_nodes": st,
            }
        )

    out["aggregate"] = {
        "distinct_local_tag_count": len(global_tags),
        "top_tags_globally": global_tags.most_common(40),
        "testcase_like_nodes_total": total_tc,
        "step_like_nodes_total": total_st,
    }
    out["per_xml_file_sample"] = per_file
    out["hints"] = [
        "If testcase_like_nodes_total is 0 but step_like_nodes_total > 0, extend _TESTCASE_TAG_HINTS / _is_testcase_element in parse_tosca_tsu.py.",
        "If step_like_nodes_total is 0, extend _looks_like_step or inspect raw XML for different attribute names.",
    ]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Inspect Tosca .tsu structure")
    ap.add_argument("tsu", type=Path)
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()
    data = inspect_tsu(args.tsu)
    text = json.dumps(data, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(text, encoding="utf-8")
        print(f"Wrote {args.json}")
    else:
        print(text)


if __name__ == "__main__":
    main()
# AI Generated Code by Deloitte + Cursor (END)
