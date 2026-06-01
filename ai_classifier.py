"""
Claude-powered step classifier.

For each ToscaStep, returns a StepAction that tells the TypeScript emitter
exactly which Playwright call to emit and how to resolve the value.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from enum import Enum
from typing import Any

from tsu_reader import ToscaStep, BUFFER_RE

try:
    import anthropic
    _ANTHROPIC_AVAILABLE = True
except ImportError:
    _ANTHROPIC_AVAILABLE = False

# ---------------------------------------------------------------------------
# Action types
# ---------------------------------------------------------------------------

class ActionKind(str, Enum):
    NAVIGATE = "navigate"       # page.goto(url)
    CLICK    = "click"          # toscaClick(page, label, ...)
    FILL     = "fill"           # toscaFill(page, label, value, ...)
    VERIFY   = "verify"         # toscaExpectVisible(page, label, ...)
    WAIT     = "wait"           # page.waitForTimeout(ms)
    SKIP     = "skip"           # comment only (no-op or unsupported)


@dataclass
class StepAction:
    kind: ActionKind
    label: str          # first arg to toscaClick / toscaFill / toscaExpectVisible
    value_expr: str     # resolved TypeScript expression for the value (empty if N/A)
    comment: str = ""   # optional inline comment added to the generated line


# ---------------------------------------------------------------------------
# Deterministic classifier (no AI needed for most steps)
# ---------------------------------------------------------------------------

_URL_RE = re.compile(r"^https?://", re.IGNORECASE)
_PURE_PL = re.compile(r"^\{PL\[([^\]]+)\]\}$")
_PURE_B  = re.compile(r"^\{B\[([^\]]+)\]\}$")
_PURE_CP = re.compile(r"^\{CP\[([^\]]+)\]\}$")

# Detects Windows file-system / env-var path values such as:
#   %userprofile%\AppData\Local   %LOCALAPPDATA%   """${LOCALAPPDATA}"""   C:\Foo
_WIN_PATH_RE = re.compile(r'%\w+%|"""|^\w:\\\\', re.IGNORECASE)

# Tosca expression tokens that are always buffer operations, never web-UI values
_MATH_RE  = re.compile(r'^\{MATH\[',  re.IGNORECASE)   # {MATH[{B[x]}+1]}
_DATE_RE  = re.compile(r'^\{DATE\[',  re.IGNORECASE)   # {DATE[][][dHHmm]}
_REGEX_RE = re.compile(r'^\{REGEX\[', re.IGNORECASE)   # {REGEX[AEM|ACME]}

# {Ref} — Tosca reference token: interact with a referred UI element (click)
_REF_RE = re.compile(r'^\{Ref\}$', re.IGNORECASE)

# Short placeholder values used as defaults before PL-override in buffer-init pairs
# Short placeholder values used as defaults before PL-override in buffer-init pairs.
# Includes single-word all-caps shortcuts Tosca data modules use as fallback literals.
_PLACEHOLDER_RE = re.compile(r'^(ABC|XYZ|X|A|AEM|[0-9]{1,5})$', re.IGNORECASE)

# Wildcard / glob patterns Tosca uses for buffer assertions: *text* or *{PL[x]}*
_WILDCARD_RE = re.compile(r'^\*.*\*$')

# Long comma-separated lists are Tosca filter/template lists stored in buffers.
# ≥ 3 commas in the value reliably signals a Tosca template/filter list.
def _is_long_comma_list(s: str) -> bool:
    return s.count(',') >= 3

# Field names that are clearly Tosca internal variables (loop counters, buffer vars,
# and single-word data-module slots that are never actual HTML label text).
_TOSCA_VAR_FIELD_RE = re.compile(
    r'^(Counter|RowCounter|Index|CTAIndex|CTACount|LabelIndex|LabelCount|'
    r'FallbackIndex|Column|Tag|Count|ImagePathCount|ListImageCount|'
    r'ListImageIndex|PullQuoteIndex|ModalLabelCounter|ElementIndex|'
    r'PromoContainerCount|CheckURL|SessionId|TimeStamp|DISpecific|'
    r'PageTitle|ContainerText|BgType|StyleBgType|Columns|'
    r'InfoTitle|InfoSubtitle|Date|Sub Menu|PullQuoteDesc|PullQuoteTitle|'
    r'GrowthStageLink|GrowthQALink|AUTHOR_STAGE|AUTHOR_PROD|'
    r'Plinko_PUBLISH_STAGE|AUTHOR_RQA|'
    r'First|Second|Name|Title|Page|Size|'
    r'ElementName|ElementIndex|AttrName|'
    r'folder2|folder3|DwnItem[0-9]+|'
    r'Templates|Template Names|Hours)$',
    re.IGNORECASE,
)


def _ts_key(key: str) -> str:
    """Convert a Tosca PL key to a TypeScript identifier."""
    sanitised = re.sub(r"[^a-zA-Z0-9]+", "_", key).strip("_")
    return f"pl_{sanitised}"


def resolve_value_expr(value: str) -> str:
    """
    Convert a Tosca value string to a TypeScript expression string.

    Pure buffer refs → typed variable / resolveToscaString.
    Mixed strings    → resolveToscaString("...").
    Plain strings    → JSON-quoted string.
    """
    if not value or value == "*":
        return '""'

    # Pure {PL[key]} → pl.pl_Key
    m = _PURE_PL.match(value)
    if m:
        return f"pl.{_ts_key(m.group(1))}"

    # Pure {B[key]} or {CP[key]} → resolveToscaString(...)
    if _PURE_B.match(value) or _PURE_CP.match(value):
        return f'resolveToscaString({json.dumps(value)})'

    # Mixed tokens → resolveToscaString(...)
    if BUFFER_RE.search(value):
        return f'resolveToscaString({json.dumps(value)})'

    # Plain literal
    return json.dumps(value)


def classify_deterministic(step: ToscaStep) -> StepAction | None:
    """
    Apply rule-based classification.  Returns None if the step is ambiguous
    (caller should fall back to the AI classifier).
    """
    f = step.field.strip()
    v = step.value.strip()
    mode = (step.mode or "Input").strip()

    # ── Navigation ──────────────────────────────────────────────────────────
    if f == "OpenUrl" or (f == "" and _URL_RE.match(v)):
        return StepAction(
            kind=ActionKind.NAVIGATE,
            label="",
            value_expr=resolve_value_expr(v) if v else '""',
        )

    # ── Explicit click ───────────────────────────────────────────────────────
    if v.upper() in ("{CLICK}", "{LCLICK}", "{RCLICK}", "{DBLCLICK}"):
        if not f:
            # Can't click without a label — skip
            return StepAction(kind=ActionKind.SKIP, label="", value_expr="",
                              comment="Tosca click with no label -- skipped (no locator)")
        return StepAction(kind=ActionKind.CLICK, label=f, value_expr="")

    # ── Tosca {Ref} — reference-based interaction → click ────────────────────
    if _REF_RE.match(v):
        if not f:
            return StepAction(kind=ActionKind.SKIP, label="", value_expr="",
                              comment="Tosca {Ref} with no label -- skipped (no locator)")
        return StepAction(kind=ActionKind.CLICK, label=f, value_expr="",
                          comment="Tosca {Ref} interaction -- mapped to click")

    # ── Null / empty value (skip the step) ───────────────────────────────────
    if v.upper() in ("{NULL}", "{NONE}", "{EMPTY}"):
        return StepAction(kind=ActionKind.SKIP, label=f, value_expr="",
                          comment="Tosca {NULL} -- no action")

    # ── Verify / assertion ───────────────────────────────────────────────────
    if mode.lower() in ("verify", "expected", "output", "assert") or (v == "*" and f):
        return StepAction(
            kind=ActionKind.VERIFY,
            label=f,
            value_expr="",
            comment="Tosca Verify → toscaExpectVisible" if v not in ("*", "") else "",
        )

    # ── Wait / skip (empty field) ────────────────────────────────────────────
    #  Heuristic: empty field + numeric-looking value, or value = "True" for a wait flag.
    #  Any other empty-field step has no locatable web element and is likely a CLI /
    #  system command (e.g. taskkill, cmd, AppDataPath) — skip it rather than emitting
    #  a toscaFill(page, "", ...) that will always time out.
    if not f:
        try:
            ms = int(float(v))
            return StepAction(
                kind=ActionKind.WAIT,
                label="",
                value_expr=str(ms),
                comment="Tosca wait -- replace with expect / networkidle / locator state",
            )
        except (ValueError, TypeError):
            if v.lower() in ("true", "false"):
                return StepAction(
                    kind=ActionKind.WAIT,
                    label="",
                    value_expr=f'Number({json.dumps(v)}) || 1000',
                    comment="Tosca wait -- replace with expect / networkidle / locator state",
                )
        # Empty field + bare URL → navigate
        if _URL_RE.match(v):
            return StepAction(
                kind=ActionKind.NAVIGATE,
                label="",
                value_expr=resolve_value_expr(v),
            )
        # Empty field + anything else: no locatable element on a web page → skip
        return StepAction(
            kind=ActionKind.SKIP,
            label="",
            value_expr="",
            comment="No UI label -- likely a CLI/system command; review manually",
        )

    # ── Buffer-init: Windows path / env-var value ────────────────────────────
    # Values like %LOCALAPPDATA%, %userprofile%\..., or """${VAR}""" are Tosca
    # buffer initialisation steps — they have no matching web-UI element.
    if _WIN_PATH_RE.search(v):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment="Tosca buffer init (Windows path/env var) -- not a web UI step",
        )

    # ── Buffer-init: URL stored in a named (non-navigation) field ────────────
    # e.g. field="AUTHOR_STAGE", value="https://authorstage.deloitte.com/"
    # These are Tosca "set buffer = URL" steps, not page navigations.
    _NAV_FIELDS = {"openurl", "openbrowser", "url", "navigate"}
    if f and f.lower() not in _NAV_FIELDS and _URL_RE.match(v):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment=f"Tosca buffer init ({f} stores URL) -- not a navigation step",
        )

    # ── Buffer-init: Tosca expression tokens (MATH / DATE / REGEX) ───────────
    # These set computed values into Tosca buffers; no web-UI equivalent.
    if _MATH_RE.match(v):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment="Tosca MATH expression (buffer counter) -- not a web UI step",
        )
    if _DATE_RE.match(v) and re.match(r'^[A-Za-z][A-Za-z0-9]+$', f):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment="Tosca DATE expression (buffer timestamp) -- not a web UI step",
        )
    if _REGEX_RE.match(v):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment="Tosca REGEX expression (buffer check) -- not a web UI step",
        )

    # ── Buffer-init: Tosca internal variable fields (counters, check vars, etc.)
    if _TOSCA_VAR_FIELD_RE.match(f):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment=f"Tosca internal variable ({f}) -- not a web UI field",
        )

    # ── Buffer-init: wildcard / glob value (*text* or *{PL[x]}*) ─────────────
    # Tosca uses these as buffer assertion patterns, not web form values.
    if _WILDCARD_RE.match(v):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment="Tosca wildcard assertion pattern -- not a web UI fill",
        )

    # ── Buffer-init: long comma-separated list (Tosca template/filter list) ──
    if _is_long_comma_list(v):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment="Tosca filter list (buffer data) -- not a web UI fill",
        )

    # ── Buffer-init: PL variable name matches field name exactly ─────────────
    # Pattern: field="folder2", value="{PL[folder2]}" → Tosca buffer assignment
    m = _PURE_PL.match(v)
    if m and m.group(1).lower() == f.lower():
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment=f"Tosca buffer init ({f}={{PL[{m.group(1)}]}}) -- not a web UI step",
        )

    # ── Buffer-init: short placeholder literal used before a PL override ──────
    # Pattern: value is "XYZ", "ABC", "X", "AEM", or a small number — these are
    # default fallback values in Tosca data modules, not real web form values.
    if f and _PLACEHOLDER_RE.match(v):
        return StepAction(
            kind=ActionKind.SKIP, label=f, value_expr="",
            comment=f"Tosca buffer init placeholder ({f}={v!r}) -- not a web UI step",
        )

    # ── Plain fill ───────────────────────────────────────────────────────────
    if mode.lower() == "input":
        return StepAction(
            kind=ActionKind.FILL,
            label=f,
            value_expr=resolve_value_expr(v),
        )

    # Ambiguous – let AI decide
    return None


# ---------------------------------------------------------------------------
# AI Classifier
# ---------------------------------------------------------------------------

_SYSTEM_PROMPT = """\
You are an expert Tosca → Playwright migration assistant.

You receive a JSON array of Tosca test steps, each with fields:
  field   – the UI element label (may be empty)
  value   – the value to set / the expected text (may contain {PL[xxx]}, {B[xxx]}, {CP[xxx]} tokens)
  mode    – Input | Verify | Output

You must classify each step into exactly one of these Playwright actions:
  navigate – page.goto(url)
  click    – toscaClick(page, label, ...)
  fill     – toscaFill(page, label, value, ...)
  verify   – toscaExpectVisible(page, label, ...)
  wait     – page.waitForTimeout(ms)
  skip     – emit a TODO comment, no call

Return a JSON array (same length, same order as input) where each element is:
  {
    "kind":       "navigate" | "click" | "fill" | "verify" | "wait" | "skip",
    "label":      string,   // label passed to toscaClick / toscaFill / toscaExpectVisible
    "value_expr": string,   // TypeScript expression (already resolved), or "" if N/A
    "comment":    string    // optional inline comment (empty string = no comment)
  }

Rules for value resolution:
  {PL[Key]}   → pl.pl_Key  (TypeScript variable from tosca-pl-variables.ts)
  {B[Key]}    → resolveToscaString("{B[Key]}")
  {CP[Key]}   → resolveToscaString("{CP[Key]}")
  mixed tokens → resolveToscaString("the whole string")
  plain text  → JSON-quoted string, e.g. "hello"

Output ONLY the JSON array. No explanation, no markdown fences.
"""


class AIClassifier:
    """
    Uses Claude to classify steps that the deterministic rules cannot handle.
    Falls back gracefully if no API key is present.
    """

    def __init__(self, model: str = "claude-sonnet-4-6"):
        if not _ANTHROPIC_AVAILABLE:
            raise ImportError("Install anthropic SDK: pip install anthropic")
        self.model = model
        self.client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

    def classify_batch(self, steps: list[ToscaStep]) -> list[StepAction]:
        """
        Classify a list of steps.  Deterministic rules are applied first;
        only genuinely ambiguous steps are sent to Claude in a single batch.
        """
        results: list[StepAction | None] = [classify_deterministic(s) for s in steps]
        ambiguous_indices = [i for i, r in enumerate(results) if r is None]

        if ambiguous_indices:
            ai_inputs = [
                {"field": steps[i].field, "value": steps[i].value, "mode": steps[i].mode}
                for i in ambiguous_indices
            ]
            ai_results = self._call_claude(ai_inputs)
            for idx, action in zip(ambiguous_indices, ai_results):
                results[idx] = action

        # Final fallback: anything still None → fill
        return [
            r if r is not None else StepAction(
                kind=ActionKind.FILL,
                label=steps[i].field,
                value_expr=resolve_value_expr(steps[i].value),
                comment="TODO: verify action type",
            )
            for i, r in enumerate(results)
        ]

    def _call_claude(self, steps_json: list[dict]) -> list[StepAction]:
        resp = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": json.dumps(steps_json)}],
        )
        raw = resp.content[0].text.strip()
        # Strip any accidental markdown fences
        raw = re.sub(r"^```[a-z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw)
        parsed: list[dict] = json.loads(raw)
        return [
            StepAction(
                kind=ActionKind(p.get("kind", "fill")),
                label=p.get("label", ""),
                value_expr=p.get("value_expr", ""),
                comment=p.get("comment", ""),
            )
            for p in parsed
        ]

    def classify_test_case_steps(
        self,
        steps: list[ToscaStep],
        batch_size: int = 80,
    ) -> list[StepAction]:
        """Process steps in batches to stay within context limits."""
        actions: list[StepAction] = []
        for i in range(0, len(steps), batch_size):
            chunk = steps[i : i + batch_size]
            actions.extend(self.classify_batch(chunk))
        return actions


def classify_steps_no_ai(steps: list[ToscaStep]) -> list[StepAction]:
    """Pure deterministic classification; no Claude call."""
    results = []
    for step in steps:
        action = classify_deterministic(step)
        if action is None:
            # Default: fill
            action = StepAction(
                kind=ActionKind.FILL,
                label=step.field,
                value_expr=resolve_value_expr(step.value),
                comment="TODO: verify action type",
            )
        results.append(action)
    return results
