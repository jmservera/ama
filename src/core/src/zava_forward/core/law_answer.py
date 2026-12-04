"""Answer an Awaab's Law requirements question from stored reference provisions only (issue 2828).

Used when the model is held or unavailable, or its draft failed the source check. The text is the
sentences of the stored passages that state a timescale, copied unchanged; nothing is paraphrased
and no wording comes from outside the stored copies.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from .reference_grounding import LAW_REQUIRED, TIMESCALE, timescale_markers

LAW_SOURCE_PREFIX = "awaabs-law"
MAX_LINES = 6
PER_SOURCE = 4
HELD_LAW_ANSWER = (
    "The AI model is not available for this answer, and the stored Awaab's Law provisions "
    "could not be read here. Use Read saved document on the Awaab's Law regulations and "
    "Phase 1 guidance, and ask the named legal or compliance owner."
)
LEAD = "The stored Awaab's Law provisions state these timescales (quoted from the saved copies):"
CLOSE = (
    "Which timescale applies to a case depends on the hazard category a person confirms. "
    "A named legal or compliance owner checks the current rules."
)


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[*`]+", "", text)).strip(" -")


def _sentences(text: str) -> list[str]:
    """Bullets whole; other paragraphs joined and split into sentences; only timescale ones kept."""
    out: list[str] = []
    for block in re.split(r"\n\s*\n|\n(?=\s*[*-]\s)", text):
        flat = _clean(block)
        if not TIMESCALE.search(flat):
            continue
        if re.match(r"\s*[*-]\s", block) and len(flat) <= 400:
            out.append(flat)
            continue
        out += [
            _clean(part)
            for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", flat)
            if TIMESCALE.search(part)
        ]
    return [s for s in out if 25 <= len(s) <= 400]


def law_rules_answer(bundle: Mapping[str, Any]) -> tuple[str, list[str]] | None:
    """Answer text and its reference citation ids, or None when no timescale is stored.

    Each required timescale the stored provisions state is covered first, then the remaining
    lines fill the budget in source order.
    """
    candidates: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    for source in bundle.get("sources", []):
        if not str(source["source_id"]).startswith(LAW_SOURCE_PREFIX):
            continue
        cite = f"reference/{source['id']}"
        for sentence in _sentences(str(source["text"])):
            key = sentence.casefold()
            if key in seen:
                continue
            seen.add(key)
            where = f"{source['title']}, {source['provision']}"
            candidates.append((f"* {sentence} ({where})", cite, sentence))
    chosen: list[int] = []
    covered: set[str] = set()
    for need in LAW_REQUIRED:
        if need in covered:
            continue
        for idx, (_, _, sentence) in enumerate(candidates):
            if idx not in chosen and need in timescale_markers(sentence):
                chosen.append(idx)
                covered |= timescale_markers(sentence)
                break
    per_cite = {c: sum(candidates[i][1] == c for i in chosen) for _, c, _ in candidates}
    for idx, (_, cite, _) in enumerate(candidates):
        if len(chosen) >= MAX_LINES:
            break
        if idx not in chosen and per_cite[cite] < PER_SOURCE:
            chosen.append(idx)
            per_cite[cite] += 1
    chosen = sorted(chosen[:MAX_LINES])
    if not chosen:
        return None
    lines = [candidates[i][0] for i in chosen]
    cites: list[str] = []
    for i in chosen:
        if candidates[i][1] not in cites:
            cites.append(candidates[i][1])
    return "\n".join([LEAD, *lines, "", CLOSE]), cites
