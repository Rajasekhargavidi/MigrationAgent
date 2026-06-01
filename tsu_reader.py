"""
Parse a Tosca .tsu file into a canonical Python model.

Handles two container formats found in the wild:
  xml       – ZIP archive containing flat XML (minimal/older exports)
  gzip_json – ZIP archive containing gzip-compressed Entities.json (Tricentis Cloud exports)
"""
from __future__ import annotations

import gzip
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

BUFFER_RE = re.compile(r"\{(PL|B|CP)\[([^\]]+)\]\}")


@dataclass
class ToscaStep:
    field: str
    value: str
    mode: str  # Input | Verify | Output
    source_file: str
    xml_path: str
    test_case_id: str | None = None
    test_case_name: str | None = None
    element_tag: str = "Step"
    buffer_refs: list[str] = field(default_factory=list)

    def extract_buffer_refs(self) -> list[str]:
        return [f"{{{m.group(1)}[{m.group(2)}]}}" for m in BUFFER_RE.finditer(self.value)]


@dataclass
class ToscaTestCase:
    name: str
    internal_key: str
    steps: list[ToscaStep] = field(default_factory=list)

    @property
    def step_count(self) -> int:
        return len(self.steps)


@dataclass
class CanonicalExport:
    source_kind: str
    source_path: str
    container: str
    migration_version: int
    total_steps: int
    test_case_count: int
    buffer_like_references: dict[str, list[str]]
    tsu_xml_index: list[dict]
    test_cases: list[ToscaTestCase]
    steps: list[ToscaStep]  # flat list (all steps, all test cases)

    @classmethod
    def from_dict(cls, d: dict) -> "CanonicalExport":
        """Re-hydrate from a previously saved canonical.json."""
        _STEP_FIELDS = {f.name for f in ToscaStep.__dataclass_fields__.values()}  # type: ignore[attr-defined]

        def _load_step(s: dict) -> ToscaStep:
            return ToscaStep(**{k: v for k, v in s.items() if k in _STEP_FIELDS})

        raw_tcs = d.get("test_cases", [])
        test_cases: list[ToscaTestCase] = []
        all_steps: list[ToscaStep] = []
        for tc in raw_tcs:
            steps = [_load_step(s) for s in tc.get("steps", [])]
            tc_obj = ToscaTestCase(
                name=tc["name"],
                internal_key=tc.get("internal_key", tc["name"]),
                steps=steps,
            )
            test_cases.append(tc_obj)
            all_steps.extend(steps)
        # Fall back to flat steps list if no test_cases
        if not test_cases and d.get("steps"):
            flat = [_load_step(s) for s in d["steps"]]
            tc_obj = ToscaTestCase(
                name="Ungrouped steps",
                internal_key="__ungrouped__",
                steps=flat,
            )
            test_cases = [tc_obj]
            all_steps = flat
        return cls(
            source_kind=d.get("source_kind", "tsu"),
            source_path=d.get("source_path", ""),
            container=d.get("container", "unknown"),
            migration_version=d.get("migration_version", 2),
            total_steps=d.get("total_steps", len(all_steps)),
            test_case_count=d.get("test_case_count", len(test_cases)),
            buffer_like_references=d.get("buffer_like_references", {"PL": [], "B": [], "CP": []}),
            tsu_xml_index=d.get("tsu_xml_index", []),
            test_cases=test_cases,
            steps=all_steps,
        )

    def to_dict(self) -> dict:
        def step_to_d(s: ToscaStep) -> dict:
            return {
                "field": s.field,
                "value": s.value,
                "mode": s.mode,
                "source_file": s.source_file,
                "xml_path": s.xml_path,
                "test_case_id": s.test_case_id,
                "test_case_name": s.test_case_name,
                "element_tag": s.element_tag,
                "buffer_refs": s.buffer_refs,
            }
        return {
            "source_kind": self.source_kind,
            "source_path": self.source_path,
            "container": self.container,
            "migration_version": self.migration_version,
            "total_steps": self.total_steps,
            "test_case_count": self.test_case_count,
            "buffer_like_references": self.buffer_like_references,
            "tsu_xml_index": self.tsu_xml_index,
            "test_cases": [
                {
                    "name": tc.name,
                    "internal_key": tc.internal_key,
                    "step_count": tc.step_count,
                    "steps": [step_to_d(s) for s in tc.steps],
                }
                for tc in self.test_cases
            ],
            "steps": [step_to_d(s) for s in self.steps],
        }


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

# Tosca ActionMode numeric codes → human-readable mode
_ACTION_MODE_MAP: dict[str, str] = {
    "37":  "Input",
    "1":   "Input",
    "2":   "Verify",
    "4":   "Verify",
    "8":   "Buffer",
    "16":  "Input",
    "32":  "Input",
    "64":  "Verify",
    "128": "Input",
    "256": "Input",
    "512": "Input",
    "516": "Select",
    "517": "Select",
}


def _resolve_action_mode(code: str | None) -> str:
    if not code:
        return "Input"
    return _ACTION_MODE_MAP.get(str(code).strip(), "Input")


def read_tsu(path: Path) -> CanonicalExport:
    """Read a .tsu file and return a CanonicalExport."""
    # Raw gzip (not inside a ZIP) – common for Tricentis Cloud direct exports
    with open(path, "rb") as fh:
        magic = fh.read(2)
    if magic == b"\x1f\x8b":
        return _read_raw_gzip_tsu(path)

    if not zipfile.is_zipfile(path):
        raise ValueError(f"Not a ZIP file: {path}")

    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        container, test_cases, all_steps, index_entries = _dispatch(zf, names, path)

    # Collect buffer references across all steps
    pl_keys: set[str] = set()
    b_keys: set[str] = set()
    cp_keys: set[str] = set()
    for step in all_steps:
        step.buffer_refs = step.extract_buffer_refs()
        for m in BUFFER_RE.finditer(step.value):
            kind, key = m.group(1), m.group(2)
            if kind == "PL":
                pl_keys.add(key)
            elif kind == "B":
                b_keys.add(key)
            elif kind == "CP":
                cp_keys.add(key)

    total = sum(tc.step_count for tc in test_cases)
    return CanonicalExport(
        source_kind="tsu",
        source_path=str(path),
        container=container,
        migration_version=2,
        total_steps=total,
        test_case_count=len(test_cases),
        buffer_like_references={
            "PL": sorted(pl_keys),
            "B": sorted(b_keys),
            "CP": sorted(cp_keys),
        },
        tsu_xml_index=index_entries,
        test_cases=test_cases,
        steps=all_steps,
    )


# ---------------------------------------------------------------------------
# Format dispatch
# ---------------------------------------------------------------------------

def _dispatch(
    zf: zipfile.ZipFile, names: list[str], path: Path
) -> tuple[str, list[ToscaTestCase], list[ToscaStep], list[dict]]:
    """Detect container format and delegate to the right parser."""
    # Gzip-compressed JSON (Tricentis Cloud export)
    gzip_candidates = [n for n in names if n.lower().endswith(".gz") or "entities" in n.lower()]
    json_candidates = [n for n in names if n.lower().endswith(".json")]

    if gzip_candidates:
        for name in gzip_candidates:
            data = zf.read(name)
            try:
                raw = gzip.decompress(data)
                payload = json.loads(raw)
                tcs, steps = _parse_entities_json(payload, path.name)
                index = [{"file": f"{name} (gzip)", "parsed": True, "steps": len(steps),
                          "entities_meta": {"format": "ToscaCloudEntitiesJson"}}]
                return "gzip_json", tcs, steps, index
            except Exception:
                continue

    if json_candidates:
        for name in json_candidates:
            try:
                payload = json.loads(zf.read(name))
                tcs, steps = _parse_entities_json(payload, path.name)
                index = [{"file": name, "parsed": True, "steps": len(steps)}]
                return "json", tcs, steps, index
            except Exception:
                continue

    # XML fallback
    xml_candidates = [n for n in names if n.lower().endswith(".xml") or n.lower().endswith(".tsu")]
    if not xml_candidates:
        xml_candidates = names  # try everything

    for name in xml_candidates:
        try:
            raw = zf.read(name).decode("utf-8", errors="replace")
            tcs, steps = _parse_xml(raw, path.name)
            index = [{"file": name, "parsed": True, "steps": len(steps)}]
            return "xml", tcs, steps, index
        except Exception:
            continue

    raise ValueError(f"Could not parse any entry in {path}: {names}")


# ---------------------------------------------------------------------------
# XML parser
# ---------------------------------------------------------------------------

def _parse_xml(xml_text: str, source_file: str) -> tuple[list[ToscaTestCase], list[ToscaStep]]:
    root = ET.fromstring(xml_text)
    test_cases: list[ToscaTestCase] = []
    ungrouped: list[ToscaStep] = []
    all_steps: list[ToscaStep] = []

    def extract_step(elem: ET.Element, path: str, tc_id: str | None, tc_name: str | None) -> ToscaStep:
        field_val = (
            elem.get("field") or elem.get("Name") or elem.get("name") or
            elem.findtext("field") or elem.findtext("Name") or ""
        )
        value_val = (
            elem.get("value") or elem.get("Value") or
            elem.findtext("value") or elem.findtext("Value") or ""
        )
        mode_val = (
            elem.get("mode") or elem.get("Mode") or elem.get("ActionMode") or
            elem.findtext("mode") or elem.findtext("ActionMode") or "Input"
        )
        return ToscaStep(
            field=field_val,
            value=value_val,
            mode=mode_val,
            source_file=source_file,
            xml_path=path,
            test_case_id=tc_id,
            test_case_name=tc_name,
            element_tag=elem.tag,
        )

    # Try to find test case containers
    tc_elems = (
        root.findall("TestCase") or
        root.findall(".//TestCase") or
        root.findall("testcase") or
        root.findall(".//testcase") or
        []
    )

    if tc_elems:
        for tc_elem in tc_elems:
            tc_name = tc_elem.get("name") or tc_elem.get("Name") or "Unnamed"
            tc_id = tc_elem.get("id") or tc_elem.get("UniqueId") or tc_name
            tc_steps: list[ToscaStep] = []
            for step_elem in tc_elem.iter():
                if step_elem.tag.lower() in ("step", "teststep"):
                    s = extract_step(step_elem, f"{tc_name}/{step_elem.tag}", tc_id, tc_name)
                    tc_steps.append(s)
                    all_steps.append(s)
            if tc_steps:
                test_cases.append(ToscaTestCase(name=tc_name, internal_key=tc_id, steps=tc_steps))
    else:
        # Flat steps at root level
        for elem in root.iter():
            if elem.tag.lower() in ("step", "teststep"):
                s = extract_step(elem, f"Root/{elem.tag}", None, None)
                ungrouped.append(s)
                all_steps.append(s)

    if ungrouped:
        test_cases.append(ToscaTestCase(
            name="Ungrouped steps",
            internal_key="__ungrouped__",
            steps=ungrouped,
        ))

    return test_cases, all_steps


# ---------------------------------------------------------------------------
# Entities JSON parser (Tricentis Cloud format)
# ---------------------------------------------------------------------------

def _parse_entities_json(
    payload: Any, source_file: str
) -> tuple[list[ToscaTestCase], list[ToscaStep]]:
    """
    Parse ToscaCloudEntitiesJson.  The format varies by Tosca version; we try
    several well-known shapes and fall back to a generic key search.
    """
    # Shape 1: {"Entities": [...]}  or  {"entities": [...]}
    entities: list[dict] = (
        payload.get("Entities") or
        payload.get("entities") or
        payload.get("EntityObjects") or
        payload.get("entityObjects") or
        []
    )

    if entities:
        return _extract_from_entities_list(entities, source_file)

    # Shape 2: {"TestCases": [...], "TestSteps": [...]}
    if "TestCases" in payload or "testCases" in payload:
        return _extract_flat_tc_step_lists(payload, source_file)

    # Shape 3: The root IS a list
    if isinstance(payload, list):
        return _extract_from_entities_list(payload, source_file)

    # Shape 4: Nested structure – do a deep search for test-case-like objects
    return _generic_deep_extract(payload, source_file)


def _extract_from_entities_list(
    entities: list[dict], source_file: str
) -> tuple[list[ToscaTestCase], list[ToscaStep]]:
    """Process a flat list of entity dicts."""
    # Identify entity type via common fields
    def etype(e: dict) -> str:
        return str(
            e.get("EntityType") or e.get("$type") or e.get("type") or
            e.get("Type") or e.get("ObjectType") or ""
        ).lower()

    def ename(e: dict) -> str:
        return str(e.get("Name") or e.get("name") or e.get("DisplayName") or "")

    def eid(e: dict) -> str:
        return str(
            e.get("UniqueId") or e.get("uniqueId") or e.get("Id") or
            e.get("id") or ename(e)
        )

    # Build id → entity lookup
    id_map: dict[str, dict] = {eid(e): e for e in entities}

    # Collect test cases
    tc_entities = [e for e in entities if "testcase" in etype(e) or "test_case" in etype(e)]
    step_entities = [
        e for e in entities
        if "teststep" in etype(e) or "test_step" in etype(e) or "step" in etype(e)
    ]

    test_cases: list[ToscaTestCase] = []
    all_steps: list[ToscaStep] = []

    if tc_entities:
        for tc_ent in tc_entities:
            tc_name = ename(tc_ent)
            tc_id = eid(tc_ent)
            tc_steps = _build_steps_for_tc(tc_ent, step_entities, id_map, source_file, tc_id, tc_name)
            if tc_steps:
                test_cases.append(ToscaTestCase(name=tc_name, internal_key=tc_id, steps=tc_steps))
                all_steps.extend(tc_steps)
    elif step_entities:
        # No test-case wrapping found; treat all steps as ungrouped
        steps = [_entity_to_step(e, source_file, None, None) for e in step_entities]
        test_cases.append(ToscaTestCase(
            name="Ungrouped steps", internal_key="__ungrouped__", steps=steps,
        ))
        all_steps = steps
    else:
        # Last resort: treat every entity as a step
        steps = [_entity_to_step(e, source_file, None, None) for e in entities]
        test_cases.append(ToscaTestCase(
            name="Ungrouped steps", internal_key="__ungrouped__", steps=steps,
        ))
        all_steps = steps

    return test_cases, all_steps


def _build_steps_for_tc(
    tc_ent: dict,
    all_step_entities: list[dict],
    id_map: dict[str, dict],
    source_file: str,
    tc_id: str,
    tc_name: str,
) -> list[ToscaStep]:
    """Find steps belonging to this test case (by reference or inline)."""
    steps: list[ToscaStep] = []

    # Inline sub-entities
    for key in ("TestSteps", "Steps", "Children", "Subentities", "subEntities"):
        inline = tc_ent.get(key)
        if isinstance(inline, list):
            for s in inline:
                if isinstance(s, dict):
                    steps.append(_entity_to_step(s, source_file, tc_id, tc_name))
            if steps:
                return steps

    # References by ID
    for ref_key in ("StepRefs", "TestStepIds", "ChildIds", "References"):
        refs = tc_ent.get(ref_key)
        if isinstance(refs, list):
            for ref in refs:
                ref_id = str(ref.get("UniqueId") or ref.get("id") or ref) if isinstance(ref, dict) else str(ref)
                if ref_id in id_map:
                    steps.append(_entity_to_step(id_map[ref_id], source_file, tc_id, tc_name))
            if steps:
                return steps

    # Match by parent ID in step entities
    tc_uid = tc_ent.get("UniqueId") or tc_ent.get("uniqueId") or tc_id
    for s_ent in all_step_entities:
        parent = s_ent.get("ParentId") or s_ent.get("parentId") or s_ent.get("TestCaseId")
        if str(parent) == str(tc_uid):
            steps.append(_entity_to_step(s_ent, source_file, tc_id, tc_name))

    return steps


def _entity_to_step(
    entity: dict, source_file: str, tc_id: str | None, tc_name: str | None
) -> ToscaStep:
    """Convert a single entity dict to a ToscaStep."""
    # Extract field / label
    field_val = str(
        entity.get("Name") or entity.get("name") or
        entity.get("AttributeName") or entity.get("FieldName") or
        entity.get("Caption") or entity.get("Label") or ""
    )
    # Extract value
    value_val = str(
        entity.get("Value") or entity.get("value") or
        entity.get("ExpectedValue") or entity.get("ActualValue") or
        entity.get("TestStepValue") or ""
    )
    # Extract mode / action
    mode_val = str(
        entity.get("ActionMode") or entity.get("Mode") or entity.get("mode") or
        entity.get("Action") or "Input"
    )
    # Normalise mode
    mode_val = _normalise_mode(mode_val)

    entity_type = str(entity.get("EntityType") or entity.get("$type") or entity.get("Type") or "Step")
    uid = str(entity.get("UniqueId") or entity.get("id") or "")
    path = f"{tc_name or 'Root'}/{entity_type}[{uid[:8]}]" if uid else f"{tc_name or 'Root'}/{entity_type}"

    return ToscaStep(
        field=field_val,
        value=value_val,
        mode=mode_val,
        source_file=source_file,
        xml_path=path,
        test_case_id=tc_id,
        test_case_name=tc_name,
        element_tag=entity_type,
    )


def _normalise_mode(raw: str) -> str:
    lower = raw.lower()
    if lower in ("verify", "expected", "assert", "check", "output"):
        return "Verify"
    if lower in ("input", "fill", "enter", "type", "set"):
        return "Input"
    return raw or "Input"


def _extract_flat_tc_step_lists(
    payload: dict, source_file: str
) -> tuple[list[ToscaTestCase], list[ToscaStep]]:
    tcs_raw = payload.get("TestCases") or payload.get("testCases") or []
    steps_raw = payload.get("TestSteps") or payload.get("testSteps") or []
    id_map = {str(s.get("UniqueId") or s.get("id") or ""): s for s in steps_raw}

    test_cases: list[ToscaTestCase] = []
    all_steps: list[ToscaStep] = []

    for tc_raw in tcs_raw:
        tc_name = str(tc_raw.get("Name") or tc_raw.get("name") or "Unnamed")
        tc_id = str(tc_raw.get("UniqueId") or tc_raw.get("id") or tc_name)
        tc_steps = _build_steps_for_tc(tc_raw, steps_raw, id_map, source_file, tc_id, tc_name)
        if tc_steps:
            test_cases.append(ToscaTestCase(name=tc_name, internal_key=tc_id, steps=tc_steps))
            all_steps.extend(tc_steps)

    return test_cases, all_steps


def _generic_deep_extract(
    payload: Any, source_file: str
) -> tuple[list[ToscaTestCase], list[ToscaStep]]:
    """Last-resort: walk any dict/list and collect step-like objects."""
    steps: list[ToscaStep] = []

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            if "field" in node or "Field" in node or "AttributeName" in node:
                steps.append(_entity_to_step(node, source_file, None, None))
            else:
                for v in node.values():
                    _walk(v)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    _walk(payload)
    if steps:
        return [ToscaTestCase(name="Ungrouped steps", internal_key="__ungrouped__", steps=steps)], steps
    return [], []


# ---------------------------------------------------------------------------
# Raw-gzip Entities JSON parser  (TQ.tsu format)
# ---------------------------------------------------------------------------

def _read_raw_gzip_tsu(path: Path) -> CanonicalExport:
    """Parse a raw gzip-compressed Tricentis Entities JSON (.tsu) file."""
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        payload = json.load(fh)

    entities: list[dict] = payload.get("Entities", payload if isinstance(payload, list) else [])
    by_id: dict[str, dict] = {e["Surrogate"]: e for e in entities if "Surrogate" in e}
    by_class: dict[str, list[dict]] = {}
    for e in entities:
        by_class.setdefault(e.get("ObjectClass", "?"), []).append(e)

    test_cases = _extract_tc_from_entities(by_id, by_class, path.name)
    all_steps: list[ToscaStep] = [s for tc in test_cases for s in tc.steps]

    # Collect buffer references
    pl_keys: set[str] = set()
    b_keys:  set[str] = set()
    cp_keys: set[str] = set()
    for step in all_steps:
        step.buffer_refs = step.extract_buffer_refs()
        for m in BUFFER_RE.finditer(step.value):
            kind, key = m.group(1), m.group(2)
            if kind == "PL":   pl_keys.add(key)
            elif kind == "B":  b_keys.add(key)
            elif kind == "CP": cp_keys.add(key)

    index = [{
        "file": path.name,
        "parsed": True,
        "steps": len(all_steps),
        "entities_meta": {
            "entity_count": len(entities),
            "test_case_entities": len(test_cases),
            "format": "ToscaEntitiesGzip",
        },
    }]

    return CanonicalExport(
        source_kind="tsu",
        source_path=str(path),
        container="raw_gzip_json",
        migration_version=2,
        total_steps=len(all_steps),
        test_case_count=len(test_cases),
        buffer_like_references={
            "PL": sorted(pl_keys),
            "B":  sorted(b_keys),
            "CP": sorted(cp_keys),
        },
        tsu_xml_index=index,
        test_cases=test_cases,
        steps=all_steps,
    )


def _attr(entity: dict, key: str) -> str:
    return str(entity.get("Attributes", {}).get(key, "") or "")


def _assoc(entity: dict, key: str) -> list[str]:
    return entity.get("Assocs", {}).get(key, []) or []


def _extract_tc_from_entities(
    by_id: dict[str, dict],
    by_class: dict[str, list[dict]],
    source_file: str,
) -> list[ToscaTestCase]:
    """
    Walk the entity graph and build ToscaTestCase objects.

    Hierarchy:  TestCase → Items (TestStepFolder / XTestStep / Ref)
                         → Items (XTestStep / Ref)
                                → TestStepValues (XTestStepValue)
    """
    test_cases: list[ToscaTestCase] = []

    raw_tcs = by_class.get("TestCase", [])
    if not raw_tcs:
        # Fall back: treat every XTestStepValue as a flat step
        steps = _all_teststepvalues_as_steps(by_id, by_class, source_file, None, None)
        if steps:
            test_cases.append(ToscaTestCase(
                name="Ungrouped steps",
                internal_key="__ungrouped__",
                steps=steps,
            ))
        return test_cases

    for tc_ent in raw_tcs:
        tc_name = _attr(tc_ent, "Name")
        tc_id   = tc_ent.get("Surrogate", tc_name)
        steps   = _walk_container(tc_ent, by_id, source_file, tc_id, tc_name, set())
        if steps:
            test_cases.append(ToscaTestCase(
                name=tc_name,
                internal_key=tc_id,
                steps=steps,
            ))

    return test_cases


def _walk_container(
    container: dict,
    by_id: dict[str, dict],
    source_file: str,
    tc_id: str,
    tc_name: str,
    visited: set[str],
) -> list[ToscaStep]:
    """Recursively walk Items of a container entity and collect ToscaSteps."""
    steps: list[ToscaStep] = []
    surrogate = container.get("Surrogate", "")
    if surrogate in visited:
        return steps
    visited.add(surrogate)

    for item_id in _assoc(container, "Items"):
        if item_id in visited:
            continue
        item = by_id.get(item_id)
        if not item:
            continue
        cls = item.get("ObjectClass", "")

        if cls == "XTestStep":
            steps.extend(_xteststep_to_steps(item, by_id, source_file, tc_id, tc_name, visited))

        elif cls in ("TestStepFolder", "TestCaseControlFlowFolder"):
            steps.extend(_walk_container(item, by_id, source_file, tc_id, tc_name, visited))

        elif cls == "TestStepFolderReference":
            # References a ReuseableTestStepBlock or another folder
            steps.extend(_resolve_reference(item, by_id, source_file, tc_id, tc_name, visited))

        elif cls == "TestCaseControlFlowItem":
            # If/else control flow — walk its branches
            for branch_id in _assoc(item, "ControlFlowFolders"):
                branch = by_id.get(branch_id)
                if branch:
                    steps.extend(_walk_container(branch, by_id, source_file, tc_id, tc_name, visited))

        elif cls == "ReuseableTestStepBlock":
            steps.extend(_walk_container(item, by_id, source_file, tc_id, tc_name, visited))

    return steps


def _xteststep_to_steps(
    xts: dict,
    by_id: dict[str, dict],
    source_file: str,
    tc_id: str,
    tc_name: str,
    visited: set[str],
) -> list[ToscaStep]:
    """Convert one XTestStep + its XTestStepValues into ToscaStep list."""
    step_name = _attr(xts, "Name")
    surrogate = xts.get("Surrogate", "")
    xml_path  = f"{tc_name}/XTestStep[{surrogate[:12]}]"

    steps: list[ToscaStep] = []
    for tsv_id in _assoc(xts, "TestStepValues"):
        tsv = by_id.get(tsv_id)
        if not tsv:
            continue
        field = _attr(tsv, "ExplicitName")
        value = _attr(tsv, "Value")
        mode  = _resolve_action_mode(_attr(tsv, "ActionMode"))
        steps.append(ToscaStep(
            field=field,
            value=value,
            mode=mode,
            source_file=source_file,
            xml_path=f"{xml_path}/{tsv_id[:12]}",
            test_case_id=tc_id,
            test_case_name=tc_name,
            element_tag="XTestStepValue",
        ))
    return steps


def _resolve_reference(
    ref_ent: dict,
    by_id: dict[str, dict],
    source_file: str,
    tc_id: str,
    tc_name: str,
    visited: set[str],
) -> list[ToscaStep]:
    """Resolve a TestStepFolderReference to its target's steps."""
    ref_name = _attr(ref_ent, "Name")
    # Priority order for the link key that holds the real target
    for key in ("ReusedItem", "ReferencedFolder", "TestStepFolder", "ReuseableTestStepBlock", "Items"):
        targets = _assoc(ref_ent, key)
        for target_id in targets:
            if target_id in visited:
                continue
            target = by_id.get(target_id)
            if target:
                steps = _walk_container(target, by_id, source_file, tc_id, tc_name, visited)
                if steps:
                    return steps

    # Nothing resolved — emit a named placeholder so the call-site is visible
    if ref_name:
        return [ToscaStep(
            field=ref_name,
            value="{Ref}",
            mode="Input",
            source_file=source_file,
            xml_path=f"{tc_name}/Ref",
            test_case_id=tc_id,
            test_case_name=tc_name,
            element_tag="TestStepFolderReference",
            buffer_refs=[],
        )]
    return []


def _all_teststepvalues_as_steps(
    by_id: dict[str, dict],
    by_class: dict[str, list[dict]],
    source_file: str,
    tc_id: str | None,
    tc_name: str | None,
) -> list[ToscaStep]:
    """Flat fallback: emit every XTestStepValue as a step."""
    steps: list[ToscaStep] = []
    for tsv in by_class.get("XTestStepValue", []):
        field = _attr(tsv, "ExplicitName")
        value = _attr(tsv, "Value")
        mode  = _resolve_action_mode(_attr(tsv, "ActionMode"))
        steps.append(ToscaStep(
            field=field,
            value=value,
            mode=mode,
            source_file=source_file,
            xml_path="XTestStepValue",
            test_case_id=tc_id,
            test_case_name=tc_name,
            element_tag="XTestStepValue",
        ))
    return steps
