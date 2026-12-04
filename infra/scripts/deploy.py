#!/usr/bin/env python3
"""Resolve the orchestrator image before an infrastructure what-if or deployment."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

PLACEHOLDER = "mcr.microsoft.com/k8se/quickstart:latest"
INFRA = Path(__file__).resolve().parents[1]
REPOSITORY = "zava-forward-orchestrator"
FORBIDDEN_CHECK_PATTERN = re.compile(
    r"(?:placeholder|example\.invalid|n/a"
    r"|(?<![a-z0-9])(?:todo|tbd|assumed|assumption|unverified|pending|unknown|none|na|skip)(?![a-z0-9]))",
    re.IGNORECASE,
)
EMBEDDED_UUID_PATTERN = re.compile(
    r"(?<![0-9a-f])[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}(?![0-9a-f])",
    re.IGNORECASE,
)
FORBIDDEN_REGION_SLUGS = frozenset(
    {
        "placeholder",
        "todo",
        "tbd",
        "assumed",
        "assumption",
        "unverified",
        "pending",
        "unknown",
        "none",
        "na",
        "skip",
    }
)


class DeploymentError(RuntimeError):
    """Discovery failed; deployment must not continue with a guessed image."""


def az_json(*args: str) -> Any:
    result = subprocess.run(
        ["az", *args, "--output", "json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise DeploymentError(f"az {' '.join(args[:3])} failed: {result.stderr.strip()}")
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise DeploymentError(f"az {' '.join(args[:3])} returned invalid JSON") from exc


def resolve_image(group: str, prefix: str, registry: str) -> tuple[str, str]:
    jobs = az_json("containerapp", "job", "list", "--resource-group", group)
    if not isinstance(jobs, list):
        raise DeploymentError("Job discovery did not return a list")
    targets = {
        f"job-{prefix}-{suffix}"
        for suffix in ("orchestrator", "auth-renewal", "ledger-verify", "rank-publish")
    }
    images: set[str] = set()
    for job in jobs:
        if not isinstance(job, dict) or not isinstance(job.get("name"), str):
            raise DeploymentError("Job discovery returned an invalid job")
        if job["name"] not in targets:
            continue
        try:
            containers = job["properties"]["template"]["containers"]
            if not isinstance(containers, list) or len(containers) != 1:
                raise DeploymentError(f"Expected one container in {job['name']}")
            image = containers[0]["image"]
        except (KeyError, TypeError, IndexError) as exc:
            raise DeploymentError(f"Missing container image in {job['name']}") from exc
        if not isinstance(image, str) or not image.strip():
            raise DeploymentError(f"Empty or invalid container image in {job['name']}")
        if image != PLACEHOLDER:
            images.add(image)
    if len(images) > 1:
        raise DeploymentError(
            "Existing jobs have conflicting real images; choose --orchestrator-image explicitly"
        )
    if images:
        return next(iter(images)), "existing job"

    registries = az_json("acr", "list", "--resource-group", group)
    if not isinstance(registries, list) or any(
        not isinstance(r, dict) or not isinstance(r.get("name"), str) for r in registries
    ):
        raise DeploymentError("Registry discovery did not return a list of registries")
    matches = [r for r in registries if r.get("name") == registry]
    if not matches:
        return PLACEHOLDER, "no existing job image or registry"
    if len(matches) != 1 or not isinstance(matches[0].get("loginServer"), str):
        raise DeploymentError("Registry discovery returned an invalid login server")
    server = matches[0]["loginServer"]
    if not server:
        raise DeploymentError("Registry login server is empty")
    repositories = az_json("acr", "repository", "list", "--name", registry)
    if not isinstance(repositories, list) or any(not isinstance(r, str) for r in repositories):
        raise DeploymentError("Repository discovery did not return a list of names")
    if REPOSITORY not in repositories:
        return PLACEHOLDER, "no existing job image or repository"
    tags = az_json(
        "acr",
        "repository",
        "show-tags",
        "--name",
        registry,
        "--repository",
        REPOSITORY,
        "--orderby",
        "time_desc",
        "--top",
        "1",
    )
    if not isinstance(tags, list) or any(not isinstance(t, str) or not t.strip() for t in tags):
        raise DeploymentError("Registry tag discovery did not return a list of tags")
    if not tags:
        return PLACEHOLDER, "no existing job image or repository tags"
    return f"{server}/{REPOSITORY}:{tags[0]}", "newest registry tag (time_desc)"


def authentication_guard(apps: list[dict[str, Any]], parameters: list[str]) -> None:
    """Never replace a private app-local credential with a default vault reference."""
    values = dict(value.split("=", 1) for value in parameters)
    if not isinstance(apps, list) or any(not isinstance(app, dict) for app in apps):
        raise DeploymentError("Cannot read deployed authentication state; deployment stopped.")
    for app in apps:
        tags = app.get("tags") or {}
        if tags.get("zava-forward-auth-lock"):
            raise DeploymentError(
                "Authentication setup holds an advisory lock; wait before deploying."
            )
        if tags.get("zava-forward-credential-store") == "app" and not (
            values.get("entraCredentialStore") == "app"
            and values.get("deployApplications", "").lower() == "false"
        ):
            raise DeploymentError(
                "App-local browser credential detected. Preserve the deployed store and secret "
                "with entraCredentialStore=app and deployApplications=false for "
                "dependency-only updates; "
                "this deployment was stopped before it could overwrite authentication."
            )


def _is_disallowed_apply_image(image: str) -> bool:
    lowered = image.lower()
    return image == PLACEHOLDER or "quickstart" in lowered or lowered.endswith(":latest")


def validate_parameter_overrides(parameters: list[str], *, apply: bool = False) -> None:
    """Reject placeholder, assumed, UUID-bearing, or invalid region/check/image CLI overrides."""
    for entry in parameters:
        name, _, raw_value = entry.partition("=")
        if name in {"regionCheckReference", "quotaCheckReference"}:
            normalized = raw_value.strip()
            if (
                not normalized
                or FORBIDDEN_CHECK_PATTERN.search(normalized)
                or EMBEDDED_UUID_PATTERN.search(normalized)
            ):
                raise DeploymentError(
                    f"Invalid {name} override: supply a dated recorded check reference "
                    "without placeholders, assumptions, or UUIDs."
                )
        elif name == "location":
            if raw_value != "uksouth":
                raise DeploymentError(
                    "Invalid location override: primary location must be uksouth."
                )
        elif name == "sqlLocation":
            if (
                not re.fullmatch(r"[a-z][a-z0-9]+", raw_value)
                or raw_value in FORBIDDEN_REGION_SLUGS
                or "placeholder" in raw_value
            ):
                raise DeploymentError(
                    "Invalid sqlLocation override: supply a lowercase Azure region slug, "
                    "not a placeholder or assumption."
                )
        elif name in {"apiImage", "agentImage", "agentsImage", "importImage"}:
            candidate = raw_value.strip()
            if not candidate or re.search(r"\s", candidate):
                raise DeploymentError(
                    f"Invalid {name} override: image reference must be non-empty."
                )
            if apply and _is_disallowed_apply_image(candidate):
                raise DeploymentError(
                    f"Refusing --apply with placeholder or :latest {name} ({candidate})."
                )


def deployment_command(args: argparse.Namespace, image: str, verb: str) -> list[str]:
    command = [
        "az",
        "deployment",
        "group",
        verb,
        "--resource-group",
        args.resource_group,
        "--template-file",
        str(INFRA / "main.bicep"),
        "--name",
        "main",
        "--parameters",
        args.parameters,
    ]
    for parameter in [
        *args.parameter,
        f"workload={args.workload}",
        f"environmentName={args.environment}",
        f"orchestratorImage={image}",
    ]:
        command.extend(["--parameters", parameter])
    return command


def dry_run_plan(args: argparse.Namespace) -> list[str]:
    """Describe the run without any az, network or file access."""
    if args.orchestrator_image:
        image_step = f"use explicit image {args.orchestrator_image}"
        image = args.orchestrator_image
    else:
        image_step = (
            f"resolve image from jobs {args.workload}-{args.environment} "
            f"and registry {args.registry} at run time"
        )
        image = "<resolved-at-run-time>"
    return [
        "DRY RUN: no az command was executed and nothing was changed.",
        "1. az containerapp list (authentication guard)",
        f"2. {image_step}",
        "3. " + " ".join(deployment_command(args, image, "what-if")),
        "(--apply would run the same command with 'create' instead of 'what-if')",
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resource-group", required=True, choices=("ama",))
    parser.add_argument("--parameters", required=True, help="Bicep parameter file")
    parser.add_argument("--registry", required=True, help="Registry name in the resource group")
    parser.add_argument("--workload", default="forward")
    parser.add_argument("--environment", choices=("dev", "test", "pilot"), default="dev")
    parser.add_argument("--orchestrator-image", default="")
    parser.add_argument("--parameter", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument(
        "--apply", action="store_true", help="Deploy instead of the default what-if"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the deterministic plan and command without calling az; excludes --apply",
    )
    args = parser.parse_args()
    if args.dry_run and args.apply:
        parser.error("--dry-run cannot be combined with --apply")
    args.orchestrator_image = args.orchestrator_image.strip()
    if not re.fullmatch(r"[a-z][a-z0-9]{2,9}", args.workload):
        parser.error("--workload must be 3-10 lowercase letters/digits, starting with a letter")
    for value in args.parameter:
        name, separator, _ = value.partition("=")
        if (
            not separator
            or not name
            or name in {"orchestratorImage", "workload", "environmentName"}
        ):
            parser.error("Use named options for image/workload/environment; others need NAME=VALUE")
    if args.dry_run:
        print("\n".join(dry_run_plan(args)), flush=True)
        return 0
    try:
        if args.orchestrator_image and re.search(r"\s", args.orchestrator_image):
            raise DeploymentError(
                "Invalid --orchestrator-image: image reference must not contain whitespace."
            )
        if (
            args.apply
            and args.orchestrator_image
            and _is_disallowed_apply_image(args.orchestrator_image)
        ):
            raise DeploymentError(
                "Refusing --apply with placeholder or :latest --orchestrator-image "
                f"({args.orchestrator_image})."
            )
        validate_parameter_overrides(args.parameter, apply=args.apply)
        authentication_guard(
            az_json("containerapp", "list", "--resource-group", args.resource_group),
            args.parameter,
        )
        image, source = (
            (args.orchestrator_image, "explicit --orchestrator-image")
            if args.orchestrator_image
            else resolve_image(
                args.resource_group,
                f"{args.workload}-{args.environment}",
                args.registry,
            )
        )
        print(f"orchestratorImage={image} (source: {source})", flush=True)
        if image == PLACEHOLDER:
            print(
                "WARNING: placeholder image selected; Python maintenance jobs cannot run on it.",
                file=sys.stderr,
                flush=True,
            )
        command = deployment_command(args, image, "create" if args.apply else "what-if")
        result = subprocess.run(command, check=False)
        if result.returncode or not args.apply:
            return result.returncode
        endpoint = az_json(
            "deployment",
            "group",
            "show",
            "--resource-group",
            args.resource_group,
            "--name",
            "main",
            "--query",
            "properties.outputs.foundryExternalAgentProjectEndpoint.value",
        )
        if not isinstance(endpoint, str):
            raise DeploymentError("Missing Foundry registration output after deployment.")
        if endpoint:
            from foundry_agents import RegistrationError, register

            try:
                register(endpoint)
            except RegistrationError as exc:
                raise DeploymentError(
                    f"Post-deployment Foundry metadata initialization failed: {exc}. "
                    "Infrastructure remains deployed; retry the idempotent registration CLI."
                ) from exc
        return 0
    except (DeploymentError, OSError) as exc:
        print(f"Deployment stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
