#!/usr/bin/env python3
"""Idempotently link the real ACA assistant capabilities in Foundry, without hosting them."""

import argparse
import json
import re
import subprocess
import sys

AGENTS = (
    "assessment-preparation",
    "funding-evidence",
    "quality-evidence",
    "stock-prioritisation",
    "works-resident-coordination",
    "employee-assistant",
    "briefing",
    "message",
    "summary",
    "priority",
    "funding-draft",
    "read-document",
    "gap-check",
    "general",
    "resident-assistant",
)
FEATURE = "Foundry-Features=ExternalAgents=V1Preview"
PROJECT = re.compile(
    r"https://[a-z0-9][a-z0-9-]*\.services\.ai\.azure\.com/api/projects/[A-Za-z0-9_-]+"
)
READ = (
    "{name:name,kind:versions.latest.definition.kind,"
    "otel_agent_id:versions.latest.definition.otel_agent_id}"
)
CREATED = "{name:name,kind:definition.kind,otel_agent_id:definition.otel_agent_id}"


class RegistrationError(RuntimeError):
    """Metadata initialization failed; never substitute or overwrite another agent kind."""


def request(method: str, url: str, projection: str, body: dict | None = None) -> dict | None:
    args = [
        "az",
        "rest",
        "--method",
        method,
        "--url",
        url,
        "--resource",
        "https://ai.azure.com",
        "--headers",
        FEATURE,
        "--query",
        projection,
        "--output",
        "json",
    ]
    if body is not None:
        args.extend(["--body", json.dumps(body)])
    try:
        result = subprocess.run(args, capture_output=True, text=True, check=False, timeout=60)
    except subprocess.TimeoutExpired as exc:
        raise RegistrationError("Foundry CLI request exceeded its 60-second deadline.") from exc
    if result.returncode:
        if method == "get" and re.search(r"^ERROR:\s*Not Found\b", result.stderr, re.MULTILINE):
            return None
        raise RegistrationError(
            f"Foundry metadata request failed (az exit {result.returncode}); "
            "check project permissions and network access."
        )
    try:
        value = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RegistrationError("Foundry metadata request returned invalid JSON.") from exc
    if not isinstance(value, dict):
        raise RegistrationError("Foundry metadata request returned an invalid record.")
    return value


def verify(record: dict | None, name: str) -> None:
    if record is None or record != {
        "name": name,
        "kind": "external",
        "otel_agent_id": name,
    }:
        raise RegistrationError(
            f"{name}: registration does not match the actual external capability; "
            "no existing registration was overwritten."
        )


def register(endpoint: str) -> None:
    endpoint = endpoint.rstrip("/")
    if not PROJECT.fullmatch(endpoint):
        raise RegistrationError("Expected an HTTPS Azure AI Services project endpoint.")
    for name in AGENTS:
        url = f"{endpoint}/agents/{name}?api-version=v1"
        current = request("get", url, READ)
        if current is not None:
            verify(current, name)
            print(f"{name}: existing external registration verified", flush=True)
            continue
        created = request(
            "post",
            f"{endpoint}/agents/{name}/versions?api-version=v1",
            CREATED,
            {
                "description": "External ACA Zava Forward assistant; "
                "workbench controls invocation and approvals.",
                "definition": {"kind": "external", "otel_agent_id": name},
            },
        )
        verify(created, name)
        verify(request("get", url, READ), name)
        print(f"{name}: external registration created and read back", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-endpoint", required=True)
    args = parser.parse_args()
    try:
        register(args.project_endpoint)
    except (RegistrationError, OSError) as exc:
        print(f"Foundry metadata initialization failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
