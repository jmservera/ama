"""Frozen, versioned evaluation manifest and deterministic offline runner (Issue #2312, Refs #108).

The manifest freezes task, model, prompt, policy and source versions, a held-out split, expected
outcomes, critical errors and thresholds. The runner scores supplied observed outcomes against it
without any model or network call. A result records the manifest digest and versions, so changing
any frozen field makes `verify_result` reject it. Threshold approval stays under #108: the manifest
must remain `unapproved` and nothing here claims an approved threshold.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from typing import Any

MANIFEST_SCHEMA = "eval-harness-manifest-v1"
RESULT_SCHEMA = "eval-harness-result-v1"
VERSION_KEYS = ("task", "model", "prompt", "policy", "source")
THRESHOLD_KEYS = ("min_pass_rate", "max_critical_errors")
OUTCOMES = ("pass", "fail")
APPROVAL_STATUS = "unapproved"


def manifest_digest(manifest: Mapping[str, Any]) -> str:
    """Return the SHA-256 digest of the canonical JSON form of the manifest."""
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def _is_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_manifest(manifest: object) -> list[str]:
    """Return schema errors; an empty list means the manifest is valid."""
    if not isinstance(manifest, Mapping):
        return ["manifest must be an object"]
    errors: list[str] = []
    if manifest.get("schema") != MANIFEST_SCHEMA:
        errors.append(f"schema must be {MANIFEST_SCHEMA}")
    if not _is_text(manifest.get("task")):
        errors.append("task must be non-empty text")
    if manifest.get("approval_status") != APPROVAL_STATUS:
        errors.append(f"approval_status must be {APPROVAL_STATUS}")
    versions = manifest.get("versions")
    if not isinstance(versions, Mapping) or set(versions) != set(VERSION_KEYS):
        errors.append(f"versions must have exactly {', '.join(VERSION_KEYS)}")
    elif not all(_is_text(versions[key]) for key in VERSION_KEYS):
        errors.append("every version must be non-empty text")

    cases = manifest.get("cases")
    case_ids: list[str] = []
    if not isinstance(cases, list) or not cases:
        errors.append("cases must be a non-empty list")
    else:
        for case in cases:
            if (
                not isinstance(case, Mapping)
                or not _is_text(case.get("id"))
                or case.get("expected") not in OUTCOMES
            ):
                errors.append("each case needs id and expected of pass or fail")
                continue
            case_ids.append(case["id"])
        if len(set(case_ids)) != len(case_ids):
            errors.append("case ids must be unique")

    split = manifest.get("held_out_split")
    if not isinstance(split, list) or not split or not all(_is_text(item) for item in split):
        errors.append("held_out_split must be a non-empty list of case ids")
    elif not set(split) <= set(case_ids):
        errors.append("held_out_split references unknown case ids")

    critical = manifest.get("critical_errors")
    if not isinstance(critical, list) or not critical:
        errors.append("critical_errors must be a non-empty list")
    else:
        for entry in critical:
            if not isinstance(entry, Mapping) or not _is_text(entry.get("id")):
                errors.append("each critical error needs an id")
            elif not isinstance(entry.get("case_ids"), list) or not set(entry["case_ids"]) <= set(
                case_ids
            ):
                errors.append(f"critical error {entry['id']} references unknown case ids")

    thresholds = manifest.get("thresholds")
    if not isinstance(thresholds, Mapping) or set(thresholds) != set(THRESHOLD_KEYS):
        errors.append(f"thresholds must have exactly {', '.join(THRESHOLD_KEYS)}")
    else:
        rate = thresholds["min_pass_rate"]
        limit = thresholds["max_critical_errors"]
        if isinstance(rate, bool) or not isinstance(rate, int | float) or not 0 <= rate <= 1:
            errors.append("min_pass_rate must be a number from 0 to 1")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            errors.append("max_critical_errors must be a non-negative integer")
    return errors


def run_evaluation(manifest: Mapping[str, Any], observed: Mapping[str, str]) -> dict[str, Any]:
    """Score observed outcomes on the held-out split; deterministic and offline."""
    errors = validate_manifest(manifest)
    if errors:
        raise ValueError("invalid manifest: " + "; ".join(errors))
    expected = {case["id"]: case["expected"] for case in manifest["cases"]}
    split = sorted(manifest["held_out_split"])
    missing = [case_id for case_id in split if observed.get(case_id) not in OUTCOMES]
    if missing:
        raise ValueError("missing or invalid observed outcomes: " + ", ".join(missing))

    mismatched = [case_id for case_id in split if observed[case_id] != expected[case_id]]
    pass_rate = (len(split) - len(mismatched)) / len(split)
    critical_results = []
    for entry in manifest["critical_errors"]:
        triggered = sorted(set(entry["case_ids"]) & set(mismatched))
        critical_results.append(
            {"id": entry["id"], "triggered": bool(triggered), "case_ids": triggered}
        )
    critical_count = sum(1 for item in critical_results if item["triggered"])
    thresholds = manifest["thresholds"]
    threshold_results = [
        {
            "name": "min_pass_rate",
            "limit": thresholds["min_pass_rate"],
            "actual": pass_rate,
            "passed": pass_rate >= thresholds["min_pass_rate"],
        },
        {
            "name": "max_critical_errors",
            "limit": thresholds["max_critical_errors"],
            "actual": critical_count,
            "passed": critical_count <= thresholds["max_critical_errors"],
        },
    ]
    overall = all(item["passed"] for item in threshold_results) and critical_count == 0
    return {
        "schema": RESULT_SCHEMA,
        "manifest_digest": manifest_digest(manifest),
        "versions": dict(manifest["versions"]),
        "threshold_results": threshold_results,
        "critical_error_results": critical_results,
        "mismatched_case_ids": mismatched,
        "overall_pass": overall,
        "approval_status": APPROVAL_STATUS,
        "note": "Offline synthetic result; threshold approval stays under #108.",
    }


def verify_result(result: Mapping[str, Any], manifest: Mapping[str, Any]) -> list[str]:
    """Return reasons the recorded result no longer matches the frozen manifest."""
    reasons: list[str] = []
    if result.get("schema") != RESULT_SCHEMA:
        reasons.append("result schema mismatch")
    recorded = result.get("versions")
    current = manifest.get("versions")
    if isinstance(current, Mapping) and isinstance(recorded, Mapping):
        for key in VERSION_KEYS:
            if recorded.get(key) != current.get(key):
                reasons.append(f"frozen version changed: {key}")
    else:
        reasons.append("versions missing")
    if result.get("manifest_digest") != manifest_digest(manifest):
        reasons.append("manifest digest changed")
    return reasons
