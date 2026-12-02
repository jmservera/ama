"""Per-agent-call diagnostics (issue 2708): what was asked, what was read and how the call ended.

Everything recorded is a count, a hash, a closed code or an identifier name. The question and the
case text never leave this module; `diagnostic_logging` still redacts the console line.
"""

from __future__ import annotations

import hashlib
import logging
import re
from collections.abc import Iterable

from . import telemetry

LOGGER = "zava_forward.core.agent_call"
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,47}")
_CODE = re.compile(r"[a-z0-9][a-z0-9-]{0,47}")
MAX_NAMES = 12


def question_hash(question: str) -> str:
    """First 16 hex digits of the SHA-256 of the whitespace-normalised, already masked question."""
    return hashlib.sha256(" ".join(question.split()).lower().encode()).hexdigest()[:16]


def _names(values: Iterable[object], *, groups: bool = False) -> list[str]:
    found: set[str] = set()
    for value in values:
        if not isinstance(value, str):
            continue
        # A case source key is CASE-ID/path; only the first path segment names the data group.
        name = value.split("/")[1] if groups and "/" in value else value
        name = name.split(".")[0]
        if _NAME.fullmatch(name):
            found.add(name.lower())
    return sorted(found)[:MAX_NAMES]


def _joined(names: list[str]) -> str:
    """Names joined with `_`; one token the redactor keeps, cut to its 128 character limit."""
    return "_".join(names)[:120] or "none"


def _code(value: object, default: str) -> str:
    return value if isinstance(value, str) and _CODE.fullmatch(value) else default


def record(
    *,
    skill: object,
    question: str,
    sources: Iterable[object] = (),
    outcome: object,
    reason: object = None,
    model_calls: int = 0,
    spans: Iterable[telemetry.Observation | None] = (),
) -> dict[str, object]:
    """Write the call's diagnostics to the given spans and one console line; return the fields.

    Tables and rows come from the spans: `mssqlstore` records every table touched and every row
    returned on the innermost active operation.
    """
    sources = list(sources)
    live = [s for s in spans if s is not None]
    tables = sorted({t for s in live for t in s.table_names()})[:MAX_NAMES]
    rows = max((s.row_total() for s in live), default=0)
    groups = _names(sources, groups=True)
    fields: dict[str, object] = dict(
        skill=_code(skill, "general"),
        question=question_hash(question),
        chars=len(question),
        groups=groups,
        tables=tables,
        rows=rows,
        sources=len(sources),
        calls=model_calls if type(model_calls) is int and model_calls >= 0 else 0,
        outcome=_code(outcome, "unknown"),
        reason=_code(reason, "none"),
    )
    for span in live:
        span.annotate(
            skill=fields["skill"],
            question_hash=fields["question"],
            question_chars=fields["chars"],
            rows_read=rows,
            outcome=fields["outcome"],
            failure_reason=fields["reason"],
        )
        span.tables(tables)
    logging.getLogger(LOGGER).info(
        "agent-call skill=%s qhash=%s chars=%d sources=%d groups=%s tables=%s rows=%d calls=%d"
        " outcome=%s reason=%s",
        fields["skill"],
        fields["question"],
        fields["chars"],
        fields["sources"],
        _joined(groups),
        _joined(tables),
        rows,
        fields["calls"],
        fields["outcome"],
        fields["reason"],
    )
    return fields
