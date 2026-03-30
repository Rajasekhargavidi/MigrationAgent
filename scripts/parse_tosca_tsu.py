# AI Generated Code by Deloitte + Cursor (BEGIN)
"""
Parse Tosca subset / export files commonly named .tsu (ZIP of XML or single XML).

Full migration mode builds:
- Per-step records with test-case context (when detectable in XML)
- Flat steps list (backward compatible)
- test_cases[] grouped steps for multi-spec output
- buffer_like_references for PL/B/CP placeholders
"""
from __future__ import annotations

import io
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from typing import Any


BUFFER_PAT = re.compile(r"\{(PL|B|CP)\[([^\]]+)\]\}")

# Local element names that often denote a Tosca test case boundary (case-insensitive match on tag).
_TESTCASE_TAG_HINTS = (
    "testcase",
    "testsheet",
    "executiontestcase",
    "testcaseinstance",
    "testsuite",
    "testinstance",
    "scenariotest",
    "scenario",
    "steeringtestcase",
    "executionlist",
)

# Tags to skip descending into for step detection (large noise).
_SKIP_DESCEND_TAGS = frozenset({"buffer", "buffers", "testdata", "repository"})


def _strip_ns(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def load_tsu_bytes(raw: bytes) -> dict[str, Any]:
    """Return {container, files? , xml_text?}."""
    if len(raw) >= 2 and raw[:2] == b"PK":
        files: dict[str, bytes] = {}
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            for name in zf.namelist():
                if zf.getinfo(name).is_dir():
                    continue
                files[name] = zf.read(name)
        return {"container": "zip", "files": files}
    for enc in ("utf-8-sig", "utf-16", "utf-16-le", "utf-16-be", "latin-1"):
        try:
            text = raw.decode(enc)
        except UnicodeDecodeError:
            continue
        if text.lstrip().startswith("<"):
            return {"container": "xml", "xml_text": text, "encoding_guess": enc}
    return {"container": "unknown", "size": len(raw)}


def _parse_xml_bytes(data: bytes) -> ET.Element | None:
    for enc in ("utf-8-sig", "utf-16", "utf-16-le", "latin-1"):
        try:
            text = data.decode(enc)
            return ET.fromstring(text)
        except (UnicodeDecodeError, ET.ParseError):
            continue
    try:
        return ET.fromstring(data)
    except ET.ParseError:
        return None


def _is_testcase_element(tag: str, attrs: dict[str, str]) -> bool:
    t = _strip_ns(tag).lower()
    type_val = (attrs.get("Type") or attrs.get("ObjectType") or "").lower()
    if "testcasefolder" in type_val or ("folder" in type_val and "testcase" in type_val):
        return False
    if type_val == "testcase" or ("testcase" in type_val and "folder" not in type_val):
        return True
    if "testcasefolder" in t or ("folder" in t and "test" in t and "testcase" not in t):
        return False
    if "buffer" in t or "repository" in t:
        return False
    for hint in _TESTCASE_TAG_HINTS:
        if hint in t:
            return True
    return False


def _testcase_title(attrs: dict[str, str]) -> str:
    return (
        attrs.get("Name")
        or attrs.get("name")
        or attrs.get("ShortName")
        or attrs.get("TechnicalName")
        or attrs.get("UniqueId")
        or "UnnamedTestCase"
    )


def _looks_like_step(attrs: dict[str, str], tag: str) -> bool:
    if "ActionMode" in attrs or "Action" in attrs or "Operation" in attrs:
        return True
    tl = _strip_ns(tag).lower()
    if "teststep" in tl or tl == "step" or "module" in tl:
        if attrs.get("Name") or attrs.get("TechnicalName"):
            return True
    if attrs.get("BusinessFieldName") or attrs.get("ModuleAttributeName"):
        return True
    if attrs.get("Name") and ("Value" in attrs or "DefaultValue" in attrs):
        return True
    return False


def _infer_mode(attrs: dict[str, str]) -> str:
    return (
        attrs.get("ActionMode")
        or attrs.get("Action")
        or attrs.get("mode")
        or "Input"
    )


def _infer_field_value(attrs: dict[str, str], text: str, tag: str) -> tuple[str, str]:
    field = (
        attrs.get("Name")
        or attrs.get("TechnicalName")
        or attrs.get("BusinessFieldName")
        or attrs.get("ModuleAttributeName")
        or attrs.get("DisplayedName")
        or attrs.get("Caption")
        or _strip_ns(tag)
    )
    value = (
        attrs.get("Value")
        or attrs.get("DefaultValue")
        or attrs.get("ActionMode")
        or text.strip()
        or ""
    )
    if not value and attrs:
        # single-attribute nodes sometimes only carry one key
        for k, v in attrs.items():
            if k not in ("Name", "TechnicalName", "UniqueId", "Type") and v:
                value = str(v)
                break
    return str(field or "").strip()[:500], str(value or "").strip()[:4000]


def _refs_in(s: str) -> list[str]:
    return [f"{a}[{b}]" for a, b in BUFFER_PAT.findall(s)]


def walk_steps_from_root(
    root: ET.Element,
    source_file: str,
    max_steps: int,
) -> list[dict[str, Any]]:
    """DFS: emit structured step dicts with test_case context."""
    out: list[dict[str, Any]] = []
    tc_stack: list[tuple[str, str]] = []  # (id_or_name, display_name)

    def path_str(parts: list[str]) -> str:
        return "/".join(parts) if parts else ""

    def walk(node: ET.Element, xml_parts: list[str]) -> None:
        if len(out) >= max_steps:
            return
        tag = _strip_ns(node.tag)
        tag_l = tag.lower()
        attrs = dict(node.attrib)
        parts = xml_parts + [tag]
        xp = path_str(parts)

        if _is_testcase_element(node.tag, attrs):
            title = _testcase_title(attrs)
            tid = attrs.get("UniqueId") or attrs.get("Id") or title
            tc_stack.append((tid, title))

        skip_children = tag_l in _SKIP_DESCEND_TAGS

        text = (node.text or "").strip()
        if _looks_like_step(attrs, tag):
            field, value = _infer_field_value(attrs, text, tag)
            mode = _infer_mode(attrs)
            if field or value:
                tc_id, tc_name = tc_stack[-1] if tc_stack else (None, None)
                out.append(
                    {
                        "field": field,
                        "value": value,
                        "mode": mode,
                        "source_file": source_file,
                        "xml_path": xp,
                        "test_case_id": tc_id,
                        "test_case_name": tc_name,
                        "element_tag": tag,
                        "buffer_refs": _refs_in(field) + _refs_in(value),
                    }
                )

        if not skip_children:
            for ch in list(node):
                walk(ch, parts)

        if _is_testcase_element(node.tag, attrs) and tc_stack:
            tc_stack.pop()

    walk(root, [])
    return out


def collect_buffer_refs_from_steps(steps: list[dict[str, Any]]) -> dict[str, list[str]]:
    refs: dict[str, set[str]] = {"PL": set(), "B": set(), "CP": set()}
    for s in steps:
        for m in BUFFER_PAT.finditer(s.get("value", "")):
            refs[m.group(1)].add(m.group(2))
        for m in BUFFER_PAT.finditer(s.get("field", "")):
            refs[m.group(1)].add(m.group(2))
        for br in s.get("buffer_refs") or []:
            # "PL[key]"
            if "[" in br:
                kind, rest = br.split("[", 1)
                key = rest.rstrip("]")
                if kind in refs:
                    refs[kind].add(key)
    return {k: sorted(v) for k, v in refs.items()}


def group_steps_into_test_cases(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group steps by test_case_name; steps without TC go to '__ungrouped__'."""
    by: dict[str, list[dict[str, Any]]] = defaultdict(list)
    order: list[str] = []
    for s in steps:
        key = s.get("test_case_name") or "__ungrouped__"
        if key not in order:
            order.append(key)
        by[key].append(s)
    cases: list[dict[str, Any]] = []
    for key in order:
        label = "Ungrouped steps" if key == "__ungrouped__" else key
        cases.append(
            {
                "name": label,
                "internal_key": key,
                "step_count": len(by[key]),
                "steps": by[key],
            }
        )
    return cases


def build_tsu_payload(
    tsu_path: Path,
    *,
    max_xml_files: int = 500,
    max_steps_total: int = 100_000,
) -> dict[str, Any]:
    raw = tsu_path.read_bytes()
    loaded = load_tsu_bytes(raw)
    index: list[dict[str, Any]] = []
    all_steps: list[dict[str, Any]] = []

    if loaded["container"] == "zip":
        xml_files = [
            (n, d)
            for n, d in loaded["files"].items()
            if n.lower().endswith((".xml", ".tcs", ".xfr"))
        ][:max_xml_files]
        for fname, fdata in xml_files:
            root = _parse_xml_bytes(fdata)
            if root is None:
                index.append({"file": fname, "parsed": False})
                continue
            remaining = max_steps_total - len(all_steps)
            if remaining <= 0:
                index.append({"file": fname, "skipped": True, "reason": "max_steps_total"})
                break
            steps = walk_steps_from_root(root, fname, remaining)
            index.append({"file": fname, "parsed": True, "steps": len(steps)})
            all_steps.extend(steps)
    elif loaded["container"] == "xml":
        root = ET.fromstring(loaded["xml_text"])
        all_steps = walk_steps_from_root(root, str(tsu_path.name), max_steps_total)
        index.append({"file": str(tsu_path.name), "parsed": True, "steps": len(all_steps)})
    else:
        return {
            "source_kind": "tsu",
            "source_path": str(tsu_path.resolve()),
            "container": loaded["container"],
            "error": "Could not read .tsu as ZIP or XML.",
            "steps": [],
            "test_cases": [],
            "buffer_like_references": {"PL": [], "B": [], "CP": []},
            "tsu_xml_index": [],
        }

    refs = collect_buffer_refs_from_steps(all_steps)
    test_cases = group_steps_into_test_cases(all_steps)

    return {
        "source_kind": "tsu",
        "source_path": str(tsu_path.resolve()),
        "container": loaded["container"],
        "migration_version": 2,
        "total_steps": len(all_steps),
        "test_case_count": len(test_cases),
        "buffer_like_references": refs,
        "tsu_xml_index": index,
        "test_cases": test_cases,
        "steps": all_steps,
    }


def main() -> None:
    import argparse

    p = argparse.ArgumentParser(description="Inspect Tosca .tsu → JSON summary")
    p.add_argument("--tsu", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("out/tsu_parse.json"))
    p.add_argument("--max-steps", type=int, default=100_000)
    args = p.parse_args()
    payload = build_tsu_payload(args.tsu, max_steps_total=args.max_steps)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {args.out} ({payload.get('total_steps', 0)} steps, {payload.get('test_case_count', 0)} test cases)")


if __name__ == "__main__":
    main()
# AI Generated Code by Deloitte + Cursor (END)
