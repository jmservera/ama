"""Offline deployment CLI regressions with a real subprocess and a fake az."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "deploy.py"
PLACEHOLDER = "mcr.microsoft.com/k8se/quickstart:latest"
CURRENT = "example.azurecr.io/zava-forward-orchestrator@sha256:abc123"
REGISTRY = [{"name": "example", "loginServer": "example.azurecr.io"}]
REPOSITORIES = ["zava-forward-orchestrator"]
PROJECT = "https://fixture.services.ai.azure.com/api/projects/project"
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

FAKE_AZ = """
import json
import os
import sys
from pathlib import Path

root = Path(os.environ["FAKE_AZ_ROOT"])
calls_path = root / "calls.json"
calls = json.loads(calls_path.read_text())
responses = json.loads((root / "responses.json").read_text())
index = len(calls)
calls.append(sys.argv[1:])
calls_path.write_text(json.dumps(calls))
if index >= len(responses):
    sys.exit("Unexpected az call")
response = responses[index]
if sys.argv[1:1 + len(response["command"])] != response["command"]:
    sys.exit("Unexpected command: " + repr(sys.argv[1:]))
print(response.get("raw", json.dumps(response.get("value"))))
print(response.get("error", ""), file=sys.stderr)
sys.exit(response.get("code", 0))
"""


def reply(command: str, value=None, *, error: str = "", code: int = 0) -> dict:
    return {"command": command.split(), "value": value, "error": error, "code": code}


def job(suffix: str, image: str, prefix: str = "forward-test") -> dict:
    return {
        "name": f"job-{prefix}-{suffix}",
        "properties": {"template": {"containers": [{"name": suffix, "image": image}]}},
    }


class DeployTests(unittest.TestCase):
    def test_apply_reuses_matching_external_registrations_without_writes(self):
        responses = [reply("deployment group create"), reply("deployment group show", PROJECT)]
        responses += [
            reply("rest", {"name": name, "kind": "external", "otel_agent_id": name})
            for name in AGENTS
        ]
        result, calls = self.run_deploy(responses, "--apply", "--orchestrator-image", CURRENT)
        self.assertEqual(result.returncode, 0, result.stderr)
        rest = [call for call in calls if call[0] == "rest"]
        self.assertEqual(len(rest), len(AGENTS))
        self.assertTrue(all(call[call.index("--method") + 1] == "get" for call in rest))
        self.assertTrue(all("--body" not in call for call in rest))

    def test_apply_creates_only_external_metadata_and_reads_it_back(self):
        responses = [reply("deployment group create"), reply("deployment group show", PROJECT)]
        for name in AGENTS:
            record = {"name": name, "kind": "external", "otel_agent_id": name}
            responses.extend(
                [
                    reply("rest", error="ERROR: Not Found", code=1),
                    reply("rest", record),
                    reply("rest", record),
                ]
            )
        result, calls = self.run_deploy(responses, "--apply", "--orchestrator-image", CURRENT)
        self.assertEqual(result.returncode, 0, result.stderr)
        posts = [
            call
            for call in calls
            if call[0] == "rest" and call[call.index("--method") + 1] == "post"
        ]
        self.assertEqual(len(posts), len(AGENTS))
        for call, name in zip(posts, AGENTS, strict=True):
            body = json.loads(call[call.index("--body") + 1])
            self.assertEqual(body["definition"], {"kind": "external", "otel_agent_id": name})
            self.assertEqual(set(body), {"description", "definition"})
            self.assertIn("Foundry-Features=ExternalAgents=V1Preview", call)
            self.assertIn("/versions?api-version=v1", call[call.index("--url") + 1])

    def test_registration_failure_or_collision_never_overwrites_an_agent(self):
        failures = [
            reply("rest", error="ERROR: Forbidden", code=1),
            reply("rest", {"name": AGENTS[0], "kind": "prompt", "otel_agent_id": None}),
            reply("rest", {"name": AGENTS[0], "kind": "external", "otel_agent_id": "other"}),
            reply("rest", [None]),
        ]
        for failure in failures:
            with self.subTest(failure=failure):
                result, calls = self.run_deploy(
                    [
                        reply("deployment group create"),
                        reply("deployment group show", PROJECT),
                        failure,
                    ],
                    "--apply",
                    "--orchestrator-image",
                    CURRENT,
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn("Infrastructure remains deployed", result.stderr)
                self.assertFalse(any("--body" in call for call in calls if call[0] == "rest"))

    def test_disabled_registration_output_does_not_call_foundry(self):
        result, calls = self.run_deploy(
            [reply("deployment group create"), reply("deployment group show", "")],
            "--apply",
            "--orchestrator-image",
            CURRENT,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(any(call[0] == "rest" for call in calls))

    def test_invalid_project_endpoint_never_receives_credentials(self):
        for endpoint in ("https://example.invalid/api/projects/project", PROJECT + "?token=x"):
            with self.subTest(endpoint=endpoint):
                result, calls = self.run_deploy(
                    [reply("deployment group create"), reply("deployment group show", endpoint)],
                    "--apply",
                    "--orchestrator-image",
                    CURRENT,
                )
                self.assertEqual(result.returncode, 1)
                self.assertFalse(any(call[0] == "rest" for call in calls))

    def run_deploy(
        self,
        responses: list[dict],
        *options: str,
        script: Path = SCRIPT,
        apps: list[dict] | None = None,
    ):
        with TemporaryDirectory(prefix="ama-fake-az-") as directory:
            root = Path(directory)
            az = root / "az"
            az.write_text(f"#!{sys.executable}\n{FAKE_AZ}", encoding="utf-8")
            az.chmod(0o755)
            (root / "calls.json").write_text("[]", encoding="utf-8")
            (root / "responses.json").write_text(
                json.dumps([reply("containerapp list", apps or []), *responses]),
                encoding="utf-8",
            )
            env = {**os.environ, "PATH": str(root), "FAKE_AZ_ROOT": str(root)}
            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--resource-group",
                    "ama",
                    "--registry",
                    "example",
                    "--parameters",
                    "private.bicepparam",
                    "--environment",
                    "test",
                    *options,
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            calls = json.loads((root / "calls.json").read_text(encoding="utf-8"))
            if apps is None and calls and calls[0][:2] == ["containerapp", "list"]:
                calls = calls[1:]
        return result, calls

    def test_dry_run_is_deterministic_and_makes_no_az_calls(self):
        options = ("--dry-run", "--parameter", "a=b", "--orchestrator-image", CURRENT)
        first, calls = self.run_deploy([], *options, apps=[])
        second, _ = self.run_deploy([], *options, apps=[])
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(calls, [])
        self.assertEqual(first.stdout, second.stdout)
        self.assertIn("DRY RUN", first.stdout)
        self.assertIn(f"orchestratorImage={CURRENT}", first.stdout)
        self.assertIn("what-if", first.stdout)

    def test_dry_run_without_image_defers_resolution_and_rejects_apply(self):
        result, calls = self.run_deploy([], "--dry-run", apps=[])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls, [])
        self.assertIn("<resolved-at-run-time>", result.stdout)
        result, calls = self.run_deploy([], "--dry-run", "--apply", apps=[])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(calls, [])

    def test_app_local_credential_and_authentication_lock_block_full_deployment(self):
        for tags in (
            {"zava-forward-auth-lock": "another-session"},
            {
                "zava-forward-credential-store": "app",
                "zava-forward-credential-name": "private-name",
            },
        ):
            with self.subTest(tags=tags):
                result, calls = self.run_deploy([], "--apply", apps=[{"tags": tags}])
                self.assertEqual(result.returncode, 1)
                self.assertEqual(len(calls), 1)
                self.assertIn("authentication", result.stderr.lower())

    def test_dependency_only_deployment_can_explicitly_preserve_app_local_store(self):
        result, calls = self.run_deploy(
            [reply("deployment group what-if")],
            "--orchestrator-image",
            CURRENT,
            "--parameter",
            "entraCredentialStore=app",
            "--parameter",
            "deployApplications=false",
            apps=[{"tags": {"zava-forward-credential-store": "app"}}],
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(calls), 2)

    def assert_selection(self, responses: list[dict], image: str, *options: str, **kwargs):
        result, calls = self.run_deploy(
            [*responses, reply("deployment group what-if")], *options, **kwargs
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"orchestratorImage={image} (source:", result.stdout)
        self.assertEqual(calls[-1][-2:], ["--parameters", f"orchestratorImage={image}"])
        self.assertIn("workload=forward", calls[-1])
        self.assertIn("environmentName=test", calls[-1])
        self.assertEqual(calls[-1][3:5], ["--resource-group", "ama"])
        self.assertIn("private.bicepparam", calls[-1])
        self.assertIn("--template-file", calls[-1])
        for call in calls[:-1]:
            if call[:3] == ["acr", "repository", "list"]:
                self.assertEqual(call[3:], ["--name", "example", "--output", "json"])
            elif call[:3] == ["acr", "repository", "show-tags"]:
                self.assertEqual(
                    call[3:],
                    [
                        "--name",
                        "example",
                        "--repository",
                        "zava-forward-orchestrator",
                        "--orderby",
                        "time_desc",
                        "--top",
                        "1",
                        "--output",
                        "json",
                    ],
                )
            else:
                self.assertIn("--resource-group", call)
                self.assertIn("ama", call)
        if image == PLACEHOLDER:
            self.assertIn("WARNING: placeholder image selected", result.stderr)
        else:
            self.assertNotIn("WARNING:", result.stderr)
        return result, calls

    def test_each_existing_job_preserves_its_image_without_querying_registry(self):
        for suffix in ("orchestrator", "auth-renewal", "ledger-verify"):
            with self.subTest(suffix=suffix):
                result, calls = self.assert_selection(
                    [reply("containerapp job list", [job(suffix, CURRENT)])], CURRENT
                )
                self.assertIn("source: existing job", result.stdout)
                self.assertEqual(len(calls), 2)

    def test_real_job_wins_over_placeholder_and_unrelated_jobs(self):
        jobs = [
            job("orchestrator", PLACEHOLDER),
            job("auth-renewal", CURRENT),
            job("ledger-verify", CURRENT),
            job("orchestrator", "other:image", prefix="other-test"),
            job("import", "import:image"),
        ]
        self.assert_selection([reply("containerapp job list", jobs)], CURRENT)

    def test_newest_registry_tag_not_lexicographic_or_latest(self):
        responses = [
            reply("containerapp job list", []),
            reply("acr list", REGISTRY),
            reply("acr repository list", REPOSITORIES),
            reply("acr repository show-tags", ["build-2"]),
        ]
        result, _ = self.assert_selection(
            responses, "example.azurecr.io/zava-forward-orchestrator:build-2"
        )
        self.assertIn("source: newest registry tag (time_desc)", result.stdout)

    def test_placeholder_job_does_not_hide_registry_image(self):
        self.assert_selection(
            [
                reply("containerapp job list", [job("orchestrator", PLACEHOLDER)]),
                reply("acr list", REGISTRY),
                reply("acr repository list", REPOSITORIES),
                reply("acr repository show-tags", ["release"]),
            ],
            "example.azurecr.io/zava-forward-orchestrator:release",
        )

    def test_no_registry_in_group_uses_warned_placeholder(self):
        self.assert_selection(
            [
                reply("containerapp job list", []),
                reply(
                    "acr list",
                    [{"name": "unrelated", "loginServer": "other.azurecr.io"}],
                ),
            ],
            PLACEHOLDER,
        )

    def test_empty_or_missing_repository_uses_warned_placeholder(self):
        for responses in (
            [reply("acr repository list", [])],
            [reply("acr repository list", ["unrelated"])],
            [
                reply("acr repository list", REPOSITORIES),
                reply("acr repository show-tags", []),
            ],
        ):
            with self.subTest(responses=responses):
                self.assert_selection(
                    [
                        reply("containerapp job list", []),
                        reply("acr list", REGISTRY),
                        *responses,
                    ],
                    PLACEHOLDER,
                )

    def test_explicit_tag_digest_and_placeholder_skip_discovery(self):
        for image in ("registry/image:release", CURRENT, PLACEHOLDER):
            for explicit in (image, f" \t{image}\n "):
                with self.subTest(image=image, explicit=explicit):
                    result, calls = self.assert_selection(
                        [], image, "--orchestrator-image", explicit
                    )
                    self.assertEqual(len(calls), 1)
                    self.assertIn("source: explicit --orchestrator-image", result.stdout)

    def test_blank_explicit_image_resolves_normally_for_both_actions(self):
        for explicit in ("", "  ", "\t\n "):
            for action in ("what-if", "create"):
                for image in (CURRENT, PLACEHOLDER):
                    with self.subTest(explicit=explicit, action=action, image=image):
                        jobs = [job("orchestrator", image)] if image == CURRENT else []
                        responses = [reply("containerapp job list", jobs)]
                        if image == PLACEHOLDER:
                            responses.append(reply("acr list", []))
                        options = ("--apply",) if action == "create" else ()
                        requested = [*responses, reply(f"deployment group {action}")]
                        if action == "create":
                            requested.append(reply("deployment group show", ""))
                        result, calls = self.run_deploy(
                            requested,
                            "--orchestrator-image",
                            explicit,
                            *options,
                        )
                        self.assertEqual(result.returncode, 0, result.stderr)
                        deployment_calls = calls[:-1] if action == "create" else calls
                        if action == "create":
                            self.assertEqual(calls[-1][:3], ["deployment", "group", "show"])
                        self.assertEqual(
                            [
                                call[: len(response["command"])]
                                for call, response in zip(
                                    deployment_calls[:-1], responses, strict=True
                                )
                            ],
                            [response["command"] for response in responses],
                        )
                        self.assertEqual(len(calls), len(requested))
                        self.assertEqual(deployment_calls[-1][:3], ["deployment", "group", action])
                        self.assertEqual(
                            deployment_calls[-1][-2:],
                            ["--parameters", f"orchestratorImage={image}"],
                        )
                        source = (
                            "existing job"
                            if image == CURRENT
                            else "no existing job image or registry"
                        )
                        self.assertIn(
                            f"orchestratorImage={image} (source: {source})",
                            result.stdout,
                        )
                        if image == PLACEHOLDER:
                            self.assertIn("WARNING: placeholder image selected", result.stderr)
                        else:
                            self.assertNotIn("WARNING:", result.stderr)

    def test_conflicting_job_images_stop_deployment(self):
        result, calls = self.run_deploy(
            [
                reply(
                    "containerapp job list",
                    [
                        job("orchestrator", CURRENT),
                        job("ledger-verify", "registry/image:other"),
                    ],
                )
            ]
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("conflicting real images", result.stderr)
        self.assertEqual(len(calls), 1)

    def test_discovery_errors_stop_instead_of_falling_back(self):
        stages = [
            [],
            [reply("containerapp job list", [])],
            [reply("containerapp job list", []), reply("acr list", REGISTRY)],
            [
                reply("containerapp job list", []),
                reply("acr list", REGISTRY),
                reply("acr repository list", REPOSITORIES),
            ],
        ]
        commands = [
            "containerapp job list",
            "acr list",
            "acr repository list",
            "acr repository show-tags",
        ]
        for prefix, command in zip(stages, commands, strict=True):
            for error in (
                "AuthorizationFailed",
                "network unavailable",
                "(ResourceNotFound)",
            ):
                with self.subTest(command=command, error=error):
                    result, calls = self.run_deploy([*prefix, reply(command, error=error, code=1)])
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                    self.assertNotIn("orchestratorImage=", result.stdout)
                    self.assertEqual(len(calls), len(prefix) + 1)

    def test_invalid_discovery_data_stops_deployment(self):
        scenarios = [
            [reply("containerapp job list", {})],
            [reply("containerapp job list", [{"name": "job-forward-test-orchestrator"}])],
            [reply("containerapp job list", [job("orchestrator", "")])],
            [reply("containerapp job list", []), reply("acr list", {})],
            [
                reply("containerapp job list", []),
                reply("acr list", [{"name": "example"}]),
            ],
            [
                reply("containerapp job list", []),
                reply("acr list", REGISTRY),
                reply("acr repository list", REPOSITORIES),
                reply("acr repository show-tags", [""]),
            ],
            [{"command": ["containerapp", "job", "list"], "raw": "not json"}],
        ]
        for responses in scenarios:
            with self.subTest(responses=responses):
                result, calls = self.run_deploy(responses)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Deployment stopped:", result.stderr)
                self.assertEqual(len(calls), len(responses))

    def test_apply_and_extra_parameters_and_exit_status(self):
        result, calls = self.run_deploy(
            [reply("deployment group create", error="deployment failed", code=7)],
            "--apply",
            "--orchestrator-image",
            CURRENT,
            "--parameter",
            "apiImage=registry/api:release",
        )
        self.assertEqual(result.returncode, 7)
        self.assertIn("apiImage=registry/api:release", calls[-1])
        self.assertIn(CURRENT, result.stdout)

    def test_apply_rejects_placeholder_and_latest_explicit_image_overrides(self):
        for flags in (
            ("--apply", "--orchestrator-image", PLACEHOLDER),
            (
                "--apply",
                "--orchestrator-image",
                "example.azurecr.io/zava-forward-orchestrator:latest",
            ),
            ("--orchestrator-image", "example.azurecr.io/bad image:tag"),
            (
                "--apply",
                "--orchestrator-image",
                CURRENT,
                "--parameter",
                f"importImage={PLACEHOLDER}",
            ),
            (
                "--apply",
                "--orchestrator-image",
                CURRENT,
                "--parameter",
                "apiImage=example.azurecr.io/zava-forward-api:latest",
            ),
        ):
            with self.subTest(flags=flags):
                result, calls = self.run_deploy([], *flags)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Deployment stopped:", result.stderr)
                self.assertEqual(calls, [])

    def test_lookup_identity_and_deployed_identity_match(self):
        result, calls = self.run_deploy(
            [
                reply(
                    "containerapp job list",
                    [job("orchestrator", CURRENT, prefix="custom-pilot")],
                ),
                reply("deployment group what-if"),
            ],
            "--workload",
            "custom",
            "--environment",
            "pilot",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("workload=custom", calls[-1])
        self.assertIn("environmentName=pilot", calls[-1])
        self.assertIn(f"orchestratorImage={CURRENT}", calls[-1])

    def test_inline_overrides_cannot_bypass_resolver_identity(self):
        for value in (
            "orchestratorImage=",
            "workload=other",
            "environmentName=pilot",
            "invalid",
            "=value",
        ):
            with self.subTest(value=value):
                result, calls = self.run_deploy([], "--parameter", value)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(calls, [])

    def test_scope_and_workload_errors_stop_before_any_azure_call(self):
        for options in (
            ("--resource-group", "other-group"),
            ("--workload", "UPPER"),
            ("--workload", "ab"),
            ("--workload", "abcdefghijk"),
            ("--workload", "bad-name"),
            ("--workload", "1forward"),
        ):
            with self.subTest(options=options):
                result, calls = self.run_deploy([], *options)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(calls, [])

    def test_recorded_check_references_are_forwarded_unchanged(self):
        result, calls = self.run_deploy(
            [reply("deployment group what-if")],
            "--orchestrator-image",
            CURRENT,
            "--parameter",
            "regionCheckReference=reviewed-region-record",
            "--parameter",
            "quotaCheckReference=reviewed-quota-record",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("regionCheckReference=reviewed-region-record", calls[-1])
        self.assertIn("quotaCheckReference=reviewed-quota-record", calls[-1])

    def test_mutations_break_precedence_forwarding_and_warning_assertions(self):
        source = SCRIPT.read_text(encoding="utf-8")
        mutations = [
            (
                'return next(iter(images)), "existing job"',
                'return PLACEHOLDER, "existing job"',
                [reply("containerapp job list", [job("orchestrator", CURRENT)])],
                CURRENT,
            ),
            (
                'f"orchestratorImage={image}",',
                'f"orchestratorImage={PLACEHOLDER}",',
                [],
                CURRENT,
            ),
            (
                "if image == PLACEHOLDER:",
                "if False:",
                [reply("containerapp job list", []), reply("acr list", [])],
                PLACEHOLDER,
            ),
            (
                '"time_desc",',
                '"time_asc",',
                [
                    reply("containerapp job list", []),
                    reply("acr list", REGISTRY),
                    reply("acr repository list", REPOSITORIES),
                    reply("acr repository show-tags", ["release"]),
                ],
                "example.azurecr.io/zava-forward-orchestrator:release",
            ),
        ]
        with TemporaryDirectory(prefix="ama-resolver-mutations-") as directory:
            mutant = Path(directory) / "deploy.py"
            for old, new, responses, image in mutations:
                with self.subTest(mutation=old):
                    self.assertEqual(source.count(old), 1)
                    mutant.write_text(source.replace(old, new), encoding="utf-8")
                    options = ("--orchestrator-image", CURRENT) if not responses else ()
                    with self.assertRaises(AssertionError):
                        self.assert_selection(responses, image, *options, script=mutant)


if __name__ == "__main__":
    unittest.main()
