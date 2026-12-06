"""Policy-as-code checks on the compiled Bicep: README security claims and parameter guards."""

import ast
import json
import os
import re
import shutil
import subprocess
import unittest
from copy import deepcopy
from functools import reduce
from ipaddress import IPv4Network
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Any, ClassVar

INFRA = Path(__file__).resolve().parents[1]
CONFIG = json.loads((INFRA / "bicepconfig.json").read_text(encoding="utf-8"))
PUBLIC = "[if(parameters('allowPublicNetworkAccess'), 'Enabled', 'Disabled')]"
PUBLIC_PROPERTIES = (
    "publicNetworkAccess",
    "publicNetworkAccessForIngestion",
    "publicNetworkAccessForQuery",
)
FORBIDDEN_KEY_FUNCTIONS = (
    "listKeys",
    "listAccountSas",
    "listCredentials",
    "listSecrets",
    "administratorLoginPassword",
)
SERVICES = {
    "storage": (
        "Microsoft.Storage/storageAccounts",
        {"blob": ["zoneIds.blob"], "queue": ["zoneIds.queue"]},
    ),
    "auth-token-store": ("Microsoft.Storage/storageAccounts", {"blob": ["blobZoneId"]}),
    "sql": ("Microsoft.Sql/servers", {"sqlServer": ["zoneId"]}),
    "keyvault": ("Microsoft.KeyVault/vaults", {"vault": ["zoneId"]}),
    "registry": ("Microsoft.ContainerRegistry/registries", {"registry": ["zoneId"]}),
    "foundry": (
        "Microsoft.CognitiveServices/accounts",
        {"account": ["zoneIds.cognitive", "zoneIds.openai", "zoneIds.aiServices"]},
    ),
    "iothub": (
        "Microsoft.Devices/IotHubs",
        {
            "iotHub": ["zoneIds.iotHub", "zoneIds.iotHubEndpoint"],
            "namespace": ["zoneIds.iotHubEndpoint"],
        },
    ),
    "monitoring": (
        "microsoft.insights/privateLinkScopes",
        {
            "azuremonitor": [
                "zoneIds.monitor",
                "zoneIds.oms",
                "zoneIds.ods",
                "zoneIds.agentsvc",
                "zoneIds.blob",
            ]
        },
    ),
}
NETWORK_RESOURCES: dict[str, dict[str, tuple[str, ...]]] = {
    **{
        name: {kind: ("publicNetworkAccess",)}
        for name, (kind, _) in SERVICES.items()
        if name not in ("monitoring", "sql")
    },
    "monitoring": {
        "Microsoft.OperationalInsights/workspaces": PUBLIC_PROPERTIES[1:],
        "Microsoft.Insights/components": PUBLIC_PROPERTIES[1:],
    },
    "containerapps": {"Microsoft.App/managedEnvironments": ("publicNetworkAccess",)},
}


def module(template: dict, name: str) -> dict:
    return next(r for r in template["resources"] if r["name"] == name)


def module_template(template: dict, name: str) -> dict:
    return module(template, name)["properties"]["template"]


def resource(template: dict, kind: str) -> dict:
    return next(r for r in resources(template) if r["type"] == kind)


def compile_bicep(name: str) -> dict:
    result = subprocess.run(
        ["az", "bicep", "build", "--file", str(INFRA / name), "--stdout"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def compiled_containers(template: dict, item: dict, *, all_branches: bool = False) -> list:
    """Assemble container arrays without evaluating their ARM field expressions."""
    defaults = {
        name: spec["defaultValue"]
        for name, spec in template["parameters"].items()
        if "defaultValue" in spec
    }

    def decode_expression(value):
        if not isinstance(value, str) or not value.startswith("["):
            return value
        source = re.sub(r"\b(if|or|and|not)\(", r"\1_(", value[1:-1])

        def decode(node, structural=False):
            if isinstance(node, ast.Constant):
                return node.value
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                name = node.func.id
                if name == "createObject":
                    pairs = iter(node.args)
                    return {decode(key): decode(next(pairs)) for key in pairs}
                if name == "createArray":
                    return [decode(arg, True) for arg in node.args]
                if structural and name == "variables":
                    return decode_expression(template["variables"][decode(node.args[0])])
                if structural and name == "concat":
                    return [child for arg in node.args for child in decode(arg, True)]
                if structural and name == "union":
                    return {key: val for arg in node.args for key, val in decode(arg, True).items()}
                if structural and name == "if_":
                    if all_branches:
                        return decode(node.args[1], True) + decode(node.args[2], True)
                    condition = node.args[0]
                    if not (
                        isinstance(condition, ast.Call)
                        and isinstance(condition.func, ast.Name)
                        and condition.func.id == "parameters"
                    ):
                        raise ValueError("Unsupported container-array condition")
                    enabled = defaults[decode(condition.args[0])]
                    return decode(node.args[1 if enabled else 2], True)
            segment = ast.get_source_segment(source, node)
            if segment is None:
                raise ValueError("Missing ARM field expression")
            return "[" + re.sub(r"\b(if|or|and|not)_\(", r"\1(", segment) + "]"

        return decode(ast.parse(source, mode="eval").body, True)

    containers = decode_expression(item["properties"]["template"]["containers"])
    if not isinstance(containers, list) or any(not isinstance(value, dict) for value in containers):
        raise ValueError("Compiled containers did not resolve to object entries")
    return containers


def resources(template: dict):
    """Yield every resource, descending into nested module templates."""
    items = template["resources"]
    for item in items.values() if isinstance(items, dict) else items:
        properties = item.get("properties", {})
        if item["type"] == "Microsoft.Resources/deployments" and "template" in properties:
            yield from resources(properties["template"])
        elif item["type"] == "Microsoft.App/containerApps" and isinstance(
            properties["template"]["containers"], str
        ):
            containers = compiled_containers(template, item)
            yield {
                **item,
                "properties": {
                    **properties,
                    "template": {**properties["template"], "containers": containers},
                },
            }
        else:
            yield item


def evaluate(expression, parameters: dict, variables: dict, context: dict | None = None):
    """Evaluate the small ARM expression subset used by the guard conditions."""
    if isinstance(expression, dict):
        return {
            key: evaluate(value, parameters, variables, context)
            for key, value in expression.items()
        }
    if isinstance(expression, list):
        return [evaluate(value, parameters, variables, context) for value in expression]
    if not (
        isinstance(expression, str) and expression.startswith("[") and expression.endswith("]")
    ):
        return expression
    source = re.sub(r"\b(if|or|and|not)\(", r"\1_(", expression[1:-1])
    source = source.replace(
        "lambda('remaining', 'digit', replace(lambdaVariables('remaining'), "
        "lambdaVariables('digit'), ''))",
        "(lambda remaining, digit: remaining.replace(digit, ''))",
    )
    scope = {
        "if_": lambda c, a, b: a if c else b,
        "or_": lambda *a: any(a),
        "and_": lambda *a: all(a),
        "not_": lambda a: not a,
        "equals": lambda a, b: a == b,
        "greaterOrEquals": lambda a, b: a >= b,
        "lessOrEquals": lambda a, b: a <= b,
        "empty": lambda a: not a,
        "trim": str.strip,
        "greater": lambda a, b: a > b,
        "coalesce": lambda *values: next(value for value in values if value is not None),
        "length": len,
        "split": lambda value, delimiter: value.split(delimiter),
        "toLower": str.lower,
        "take": lambda value, count: value[:count],
        "skip": lambda value, count: value[count:],
        "reduce": lambda values, initial, function: reduce(function, values, initial),
        "parameters": lambda n: parameters[n],
        "variables": lambda n: evaluate(variables[n], parameters, variables, context),
        "resourceGroup": lambda: SimpleNamespace(name="ama", location="uksouth"),
        "createObject": lambda *a: dict(zip(a[::2], a[1::2], strict=True)),
        "union": lambda *objects: {key: value for obj in objects for key, value in obj.items()},
        "true": lambda: True,
        "false": lambda: False,
        "null": lambda: None,
        "format": lambda pattern, *args: pattern.format(*args),
        "replace": lambda value, old, new: value.replace(old, new),
        "contains": lambda value, item: item in value,
        "createArray": lambda *values: list(values),
        "concat": lambda *values: reduce(lambda left, right: left + right, values),
        "mul": lambda left, right: left * right,
        "resourceId": lambda kind, *names: "/fixture/" + kind + "/" + "/".join(names),
    }
    scope.update(context or {})
    return eval(source, {"__builtins__": {}}, scope)  # noqa: S307 - compiled repository template only


def unguarded_resources(template: dict, guard_name: str) -> set[str]:
    """Resolve compiled dependency IDs, including child-resource name segments."""
    values = {
        key: spec["defaultValue"]
        for key, spec in template["parameters"].items()
        if "defaultValue" in spec
    } | {"name": "fixture", "location": "uksouth", "consumerPrincipalId": "synthetic-api"}
    variables = template.get("variables", {})
    context = {"guid": lambda *parts: "|".join(parts)}
    by_id = {
        f"/fixture/{item['type']}/{evaluate(item['name'], values, variables, context)}": item
        for item in template["resources"]
    }
    guard_id = f"/fixture/Microsoft.Resources/deployments/{guard_name}"

    def waits(identifier: str, seen: frozenset) -> bool:
        if identifier == guard_id:
            return True
        if identifier in seen or identifier not in by_id:
            return False
        return any(
            waits(evaluate(dep, values, variables, context), seen | {identifier})
            for dep in by_id[identifier].get("dependsOn", [])
        )

    return {
        item["name"]
        for identifier, item in by_id.items()
        if identifier != guard_id and not waits(identifier, frozenset())
    }


def render_api_container(main: dict, *, workload: str = "api", **overrides) -> dict:
    """Evaluate an API or worker template, including opt-in containers."""

    class Attr(dict):
        def __getattr__(self, name):
            return self.get(name, "fixture")

    apps = module_template(main, "containerapps")
    api = next(
        r
        for r in apps["resources"]
        if r["type"] == "Microsoft.App/containerApps" and f"-{workload}'" in r["name"]
    )
    fill = {"string": "fixture", "int": 1, "bool": False, "array": []}
    values = {
        name: spec.get("defaultValue", fill.get(spec["type"], Attr()))
        for name, spec in apps["parameters"].items()
    }
    values.update(apiImage="registry.example/api:fixture", **overrides)
    values = {k: Attr(v) if isinstance(v, dict) else v for k, v in values.items()}
    suffixes = Attr(storage="core.windows.net")
    context = {
        "tenant": lambda: Attr(tenantId="tenant"),
        "environment": lambda: Attr(suffixes=suffixes),
        "json": float,
        "string": lambda value: json.dumps(value) if isinstance(value, dict) else str(value),
        "reference": lambda *args: Attr(configuration=Attr(ingress=Attr(fqdn="api.example"))),
    }
    return evaluate(api["properties"]["template"], values, apps["variables"], context)


def render_ledger_verify_job(main: dict, **overrides) -> dict:
    """Evaluate the compiled ledger-verify Container Apps Job of containerapps."""

    class Attr(dict):
        def __getattr__(self, name):
            return self.get(name, "fixture")

    apps = module_template(main, "containerapps")
    job = next(
        r
        for r in resources(apps)
        if r["type"] == "Microsoft.App/jobs"
        and r["properties"]["template"]["containers"][0]["name"] == "ledger-verify"
    )
    fill = {"string": "fixture", "int": 1, "bool": False, "array": []}
    values = {
        name: spec.get("defaultValue", fill.get(spec["type"], Attr()))
        for name, spec in apps["parameters"].items()
    }
    values.update(
        storageAccountName="stfixture",
        orchestratorImage="registry.example/orchestrator:fixture",
        identityClientIds=Attr(api="api-client-id", internal="internal-client-id"),
        identityIds=Attr(api="/subscriptions/sub/resourceGroups/ama/providers/id/api"),
        **overrides,
    )
    values = {k: Attr(v) if isinstance(v, dict) else v for k, v in values.items()}
    suffixes = Attr(storage="core.windows.net")
    context = {
        "tenant": lambda: Attr(tenantId="tenant"),
        "environment": lambda: Attr(suffixes=suffixes),
        "json": float,
        "string": str,
    }
    return evaluate(job, values, apps["variables"], context)


@unittest.skipUnless(
    shutil.which("az") or os.environ.get("REQUIRE_AZ_BICEP") == "1",
    "Azure CLI with Bicep is needed to compile the templates",
)
class BicepPolicyTests(unittest.TestCase):
    main: ClassVar[dict[str, Any]]
    guard: ClassVar[dict[str, Any]]
    defaults: ClassVar[dict[str, Any]]
    guard_module: ClassVar[dict[str, Any]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.main = compile_bicep("main.bicep")
        cls.guard = compile_bicep("modules/guard.bicep")
        cls.defaults = {
            k: v.get("defaultValue")
            for k, v in cls.main["parameters"].items()
            if "defaultValue" in v
        }
        cls.guard_module = next(r for r in cls.main["resources"] if r["name"] == "parameter-guard")

    def test_missing_az_is_a_failure_when_required(self) -> None:
        if os.environ.get("REQUIRE_AZ_BICEP") == "1":
            self.assertIsNotNone(shutil.which("az"), "az is required (REQUIRE_AZ_BICEP=1)")

    def assert_staff_initializer_relay_selection(self, template: dict) -> None:
        self.assertEqual(template["parameters"]["includeResultBlob"]["defaultValue"], False)
        items = list(resources(template))
        self.assertEqual(len(items), 4)
        self.assertEqual(
            {item["type"] for item in items},
            {"Microsoft.Authorization/roleDefinitions", "Microsoft.Authorization/roleAssignments"},
        )
        matrix = json.loads((INFRA / "role-assignments.json").read_text())["customRoles"]
        for role in matrix:
            definition = next(
                item
                for item in items
                if item["type"] == "Microsoft.Authorization/roleDefinitions"
                and role["name"] in item["name"]
            )
            assignment = next(
                item
                for item in items
                if item["type"] == "Microsoft.Authorization/roleAssignments"
                and role["name"] in item["properties"]["roleDefinitionId"]
            )
            self.assertEqual(
                definition["properties"]["permissions"],
                [
                    {
                        "actions": role["actions"],
                        "notActions": [],
                        "dataActions": role.get("dataActions", []),
                        "notDataActions": [],
                    }
                ],
            )
            self.assertEqual(definition["properties"]["assignableScopes"], ["[resourceGroup().id]"])
            self.assertEqual(
                assignment["properties"]["principalId"],
                "[reference(resourceId('Microsoft.ManagedIdentity/userAssignedIdentities', "
                "parameters('initializerIdentityName')), '2023-01-31').principalId]",
            )
            self.assertEqual(assignment["properties"]["principalType"], "ServicePrincipal")
            if role["name"] == "staff-initializer-result-blob-write":
                self.assertEqual(definition.get("condition"), "[parameters('includeResultBlob')]")
                self.assertEqual(assignment.get("condition"), "[parameters('includeResultBlob')]")
                self.assertIn("staff-results", json.dumps(assignment["scope"]))
            else:
                self.assertNotIn("condition", definition)
                self.assertNotIn("condition", assignment)
                self.assertEqual(
                    assignment["scope"],
                    "[resourceId('Microsoft.App/containerApps', parameters('apiName'))]",
                )
        for enabled, count in ((True, 4), (False, 2)):
            active = [
                item
                for item in items
                if evaluate(item.get("condition", True), {"includeResultBlob": enabled}, {})
            ]
            self.assertEqual(len(active), count)
            if not enabled:
                self.assertTrue(
                    all("staff-initializer-api-restart" in item["name"] for item in active)
                )

    def test_staff_initializer_compiled_relay_selection(self) -> None:
        self.assert_staff_initializer_relay_selection(compile_bicep("staff-initializer-rbac.bicep"))

    def test_staff_initializer_relay_condition_mutations_are_rejected(self) -> None:
        template = compile_bicep("staff-initializer-rbac.bicep")
        for index, item in enumerate(template["resources"]):
            if "condition" not in item:
                continue
            with self.subTest(resource=item["type"]):
                mutated = deepcopy(template)
                del mutated["resources"][index]["condition"]
                self.assert_mutation_rejected(
                    self.assert_staff_initializer_relay_selection, mutated
                )
        mutated = deepcopy(template)
        mutated["parameters"]["includeResultBlob"]["defaultValue"] = True
        self.assert_mutation_rejected(self.assert_staff_initializer_relay_selection, mutated)

    def test_every_deployed_resource_waits_for_the_guard(self) -> None:
        self.assertEqual(unguarded_resources(self.main, "parameter-guard"), set())
        self.assertEqual(module(self.main, "parameter-guard").get("dependsOn", []), [])

    def test_lint_rules_are_errors(self) -> None:
        self.assertIs(CONFIG["analyzers"]["core"]["enabled"], True)
        levels = {rule["level"] for rule in CONFIG["analyzers"]["core"]["rules"].values()}
        self.assertEqual(levels, {"error"})
        for required in (
            "no-unused-params",
            "secure-secrets-in-params",
            "outputs-should-not-contain-secrets",
        ):
            self.assertIn(required, CONFIG["analyzers"]["core"]["rules"])

    def test_configured_lint_error_fails_build_and_lint(self) -> None:
        with TemporaryDirectory(prefix="ama-bicep-policy-") as directory:
            path = Path(directory)
            (path / "bicepconfig.json").write_text(json.dumps(CONFIG), encoding="utf-8")
            source = path / "unused.bicep"
            source.write_text("param unused string = 'mutation'\n", encoding="utf-8")
            for action in ("build", "lint"):
                with self.subTest(action=action):
                    result = subprocess.run(
                        ["az", "bicep", action, "--file", str(source)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertIn("Error no-unused-params", result.stderr)

    def test_governance_uses_tenant_scoped_builtin_policy_ids(self) -> None:
        template = compile_bicep("governance.bicep")
        assignments = [
            r
            for r in resources(template)
            if r["type"] == "Microsoft.Authorization/policyAssignments"
        ]
        self.assertEqual(len(assignments), 2)
        for assignment in assignments:
            self.assertTrue(
                assignment["properties"]["policyDefinitionId"].startswith(
                    "[tenantResourceId('Microsoft.Authorization/policyDefinitions', "
                ),
                assignment["name"],
            )

    def test_easy_auth_never_exempts_api_paths(self) -> None:
        """Issue #350: an /api exemption needs trusted-principal proof, so none may exist."""
        for name in ("modules/containerapps.bicep", "modules/edge-existing-auth.bicep"):
            source = (INFRA / name).read_text(encoding="utf-8")
            self.assertIn("unauthenticatedClientAction", source, name)
            for listing in re.findall(r"excludedPaths:\s*\[([^\]]*)\]", source):
                for path in re.findall(r"'([^']*)'", listing):
                    self.assertFalse(path.startswith("/api"), f"{name} exempts {path}")

    def test_web_container_apps_gate_traffic_on_startup_and_readiness_probes(self) -> None:
        """Issue #691: no request may reach Easy Auth before the app listens."""
        for name, port, container in (
            ("modules/containerapps.bicep", 8088, "api"),
            ("resident-demo.bicep", 8089, "resident-demo"),
        ):
            template = compile_bicep(name)
            apps = [
                item
                for item in resources(template)
                if item["type"] == "Microsoft.App/containerApps"
                and item["properties"].get("template", {}).get("containers")
            ]
            app = next(
                a for a in apps if a["properties"]["template"]["containers"][0]["name"] == container
            )
            body = app["properties"]["template"]["containers"][0]
            probes = {probe["type"]: probe for probe in body["probes"]}
            self.assertEqual(set(probes), {"Startup", "Readiness", "Liveness"}, name)
            for probe in probes.values():
                self.assertEqual(
                    probe["httpGet"]["path"],
                    "/livez" if probe["type"] == "Liveness" and port == 8088 else "/healthz",
                    name,
                )
                self.assertEqual(probe["httpGet"]["port"], port, name)
                self.assertGreaterEqual(probe["timeoutSeconds"], 3, name)
            startup = probes["Startup"]
            startup_window = startup["periodSeconds"] * startup["failureThreshold"]
            self.assertGreaterEqual(startup_window, 90, name)
            self.assertEqual(probes["Readiness"]["successThreshold"], 1, name)
            if container == "resident-demo":
                for probe in probes.values():
                    headers = probe["httpGet"]["httpHeaders"]
                    self.assertEqual([h["name"] for h in headers], ["Host"])
                    self.assertIn("defaultDomain", headers[0]["value"])

    def test_src_workload_images_and_job_commands(self) -> None:
        template = compile_bicep("modules/containerapps.bicep")
        containers = {
            container["name"]: container
            for resource in resources(template)
            for container in resource.get("properties", {})
            .get("template", {})
            .get("containers", [])
        }
        for name, parameter in (
            ("api", "apiImage"),
            ("agents", "agentImage"),
            ("orchestrator", "orchestratorImage"),
            ("import", "importImage"),
            ("auth-renewal", "orchestratorImage"),
            ("ledger-verify", "orchestratorImage"),
            ("ranking-publish", "orchestratorImage"),
        ):
            with self.subTest(container=name):
                self.assertEqual(containers[name]["image"], f"[parameters('{parameter}')]")
        self.assertEqual(len(containers), 7)
        for name, module, args in (
            ("auth-renewal", "token_store", []),
            ("ledger-verify", "digest_blob", ["--publish"]),
            ("ranking-publish", "ranking_publish", []),
        ):
            self.assertEqual(containers[name]["image"], "[parameters('orchestratorImage')]")
            self.assertEqual(
                containers[name]["command"],
                [
                    "python",
                    "-m",
                    f"zava_forward.orchestrator.{module}",
                    *args,
                ],
            )

    def test_api_minimum_replicas_parameter_contract(self) -> None:
        apps = module_template(self.main, "containerapps")
        standalone = compile_bicep("modules/containerapps.bicep")
        for name, template in (("main", self.main), ("nested", apps), ("module", standalone)):
            with self.subTest(template=name):
                parameter = template["parameters"]["apiMinReplicas"]
                self.assertEqual(parameter["type"], "int")
                self.assertEqual(parameter["defaultValue"], 0)
                self.assertEqual(parameter["minValue"], 0)
                self.assertEqual(parameter["maxValue"], 4)
                self.assertIn("cost-safe demos", parameter["metadata"]["description"])
                self.assertIn("set 2 explicitly", parameter["metadata"]["description"])
        forwarded = module(self.main, "containerapps")["properties"]["parameters"]["apiMinReplicas"]
        self.assertEqual(forwarded["value"], "[parameters('apiMinReplicas')]")
        for template in (apps, standalone):
            api = next(
                r
                for r in resources(template)
                if r["type"] == "Microsoft.App/containerApps"
                and r["properties"]["template"]["containers"][0]["name"] == "api"
            )
            scale = api["properties"]["template"]["scale"]
            for minimum in (self.defaults["apiMinReplicas"], 1, 2, 4):
                with self.subTest(minimum=minimum, template=template is standalone):
                    passed = evaluate(forwarded["value"], {"apiMinReplicas": minimum}, {})
                    self.assertEqual(
                        evaluate(scale["minReplicas"], {"apiMinReplicas": passed}, {}),
                        minimum,
                    )

    def test_employee_model_defaults_and_scalar_overrides(self) -> None:
        default = evaluate(
            self.main["parameters"]["modelDeployments"]["defaultValue"], self.defaults, {}
        )
        self.assertEqual(
            default,
            [
                {
                    "name": "standard",
                    "model": "gpt-6.1-terra",
                    "version": "2026-10-26",
                    "skuName": "GlobalStandard",
                    "capacity": 100,
                }
            ],
        )
        overrides = {
            "chatModelName": "gpt-4.1-mini",
            "chatModelVersion": "2025-04-14",
            "chatModelSku": "Standard",
            "chatModelCapacity": 2,
        }
        selected = evaluate(
            self.main["parameters"]["modelDeployments"]["defaultValue"],
            self.defaults | overrides,
            {},
        )
        self.assertEqual(
            selected,
            [
                {
                    "name": "standard",
                    "model": "gpt-4.1-mini",
                    "version": "2025-04-14",
                    "skuName": "Standard",
                    "capacity": 2,
                }
            ],
        )
        self.assert_employee_ai_binding(self.main, default)
        self.assert_employee_ai_binding(self.main, selected)

    def test_employee_model_parameter_constraints(self) -> None:
        self.assertEqual(self.main["parameters"]["chatModelCapacity"]["minValue"], 1)
        self.assertEqual(
            self.main["parameters"]["chatModelSku"]["allowedValues"],
            ["GlobalStandard", "Standard"],
        )
        self.assertEqual(self.main["parameters"]["modelDeployments"]["minLength"], 1)
        foundry = module_template(self.main, "foundry")
        self.assertEqual(foundry["parameters"]["deployments"]["minLength"], 1)
        self.assertIs(self.main["parameters"]["enableApiAi"]["defaultValue"], False)
        self.assertIs(
            module_template(self.main, "containerapps")["parameters"]["enableApiAi"][
                "defaultValue"
            ],
            False,
        )

    def assert_employee_ai_binding(self, template: dict, deployments: list[dict]) -> None:
        foundry = module_template(template, "foundry")
        forwarded = module(template, "foundry")["properties"]["parameters"]["deployments"]
        self.assertEqual(
            evaluate(forwarded["value"], {"modelDeployments": deployments}, {}), deployments
        )
        model = resource(foundry, "Microsoft.CognitiveServices/accounts/deployments")
        parameters = {
            "name": "synthetic-account",
            "deployments": [SimpleNamespace(**row) for row in deployments],
        }
        self.assertEqual(evaluate(model["copy"]["count"], parameters, {}), len(deployments))
        context: dict[str, Any]
        for index, row in enumerate(deployments):
            context = {"copyIndex": lambda index=index: index}
            self.assertEqual(
                evaluate(model["name"], parameters, {}, context),
                f"synthetic-account/{row['name']}",
            )
            self.assertEqual(
                evaluate(model["sku"], parameters, {}, context),
                {"name": row["skuName"], "capacity": row["capacity"]},
            )
            self.assertEqual(
                evaluate(model["properties"], parameters, {}, context),
                {
                    "model": {
                        "format": "OpenAI",
                        "name": row["model"],
                        "version": row["version"],
                    },
                    "versionUpgradeOption": "NoAutoUpgrade",
                    "raiPolicyName": "Microsoft.DefaultV2",
                },
            )
        endpoint = "https://synthetic-account.openai.azure.com/"
        account = SimpleNamespace(
            endpoint="https://synthetic-account.cognitiveservices.azure.com/",
            endpoints={"OpenAI Language Model Instance API": endpoint},
        )
        context = {
            "greater": lambda left, right: left > right,
            "reference": lambda identifier, version: account,
        }
        output_values = {
            key: evaluate(foundry["outputs"][key]["value"], parameters, {}, context)
            for key in ("openAiEndpoint", "modelDeploymentNames", "modelVersions")
        }
        outputs = SimpleNamespace(
            **{
                key: SimpleNamespace(
                    value=SimpleNamespace(**value) if isinstance(value, dict) else value
                )
                for key, value in output_values.items()
            }
        )
        context["reference"] = lambda identifier, version: SimpleNamespace(outputs=outputs)
        app_parameters = module(template, "containerapps")["properties"]["parameters"]
        bindings = {
            key: evaluate(app_parameters[key]["value"], {}, {}, context) for key in output_values
        }
        apps = module_template(template, "containerapps")
        api = resource(apps, "Microsoft.App/containerApps")
        env = api["properties"]["template"]["containers"][0]["env"]
        values = {
            name: spec.get("defaultValue", "") for name, spec in apps["parameters"].items()
        } | bindings
        values["identityClientIds"] = SimpleNamespace(api="synthetic-api-client")
        context = {
            "tenant": lambda: SimpleNamespace(tenantId="synthetic-tenant"),
            "environment": lambda: SimpleNamespace(
                suffixes=SimpleNamespace(storage="core.windows.net")
            ),
            "string": json.dumps,
        }
        first, capable = deployments[0], deployments[1] if len(deployments) > 1 else deployments[0]
        expected = {
            "AI_ENDPOINT": endpoint,
            "AI_DEPLOYMENT": first["name"],
            "AI_DEPLOYMENT_STRONG": capable["name"],
            "AI_MODEL_VERSION": f"{first['model']}-{first['version']}",
            "AI_MODEL_VERSION_STRONG": f"{capable['model']}-{capable['version']}",
        }
        for enabled in (False, True):
            actual = {
                row["name"]: row["value"]
                for row in evaluate(
                    env, values | {"enableApiAi": enabled}, apps["variables"], context
                )
            }
            self.assertEqual(
                {key: value for key, value in actual.items() if key.startswith("AI_")},
                expected if enabled else {},
            )
            self.assertEqual(actual["AZURE_CLIENT_ID"], "synthetic-api-client")

    def test_employee_single_and_two_model_override_bindings(self) -> None:
        rows = [
            {
                "name": "custom-small",
                "model": "gpt-4o-mini",
                "version": "2024-07-18",
                "skuName": "GlobalStandard",
                "capacity": 1,
            },
            {
                "name": "custom-strong",
                "model": "gpt-4.1",
                "version": "2025-04-14",
                "skuName": "Standard",
                "capacity": 3,
            },
        ]
        for deployments in (rows[:1], rows):
            self.assert_employee_ai_binding(self.main, deployments)

    def test_employee_binding_and_opt_in_mutations_are_rejected(self) -> None:
        deployments = evaluate(
            self.main["parameters"]["modelDeployments"]["defaultValue"], self.defaults, {}
        )
        for target in ("capable", "opt-in"):
            mutated = deepcopy(self.main)
            if target == "capable":
                module_template(mutated, "foundry")["outputs"]["modelDeploymentNames"]["value"][
                    "capable"
                ] = "nonexistent-capable"
            else:
                api = resource(
                    module_template(mutated, "containerapps"), "Microsoft.App/containerApps"
                )
                container = api["properties"]["template"]["containers"][0]
                container["env"] = container["env"].replace(
                    "if(parameters('enableApiAi'),", "if(true(),"
                )
            with self.subTest(mutation=target), self.assertRaises(AssertionError):
                self.assert_employee_ai_binding(mutated, deployments)

    def test_parameter_examples_keep_api_scaled_to_zero(self) -> None:
        for name in (
            "main.bicepparam",
            "main.test.bicepparam",
            "main.pilot.example.bicepparam",
        ):
            with self.subTest(parameters=name):
                result = subprocess.run(
                    ["az", "bicep", "build-params", "--file", str(INFRA / name), "--stdout"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                compiled = json.loads(json.loads(result.stdout)["parametersJson"])
                self.assertEqual(compiled["parameters"]["apiMinReplicas"]["value"], 0)

    def test_chat_privacy_env_wiring_is_conditional_and_api_only(self) -> None:
        apps = module_template(self.main, "containerapps")
        for template in (apps, self.main):
            for name in ("chatDpiaRef", "chatLawfulBasisRef", "chatNoticeRef", "chatRetentionRef"):
                self.assertEqual(template["parameters"][name]["defaultValue"], "")
            self.assertEqual(template["parameters"]["chatRetentionDays"]["defaultValue"], 0)
        containers = {
            r["properties"]["template"]["containers"][0]["name"]: r
            for r in resources(apps)
            if r["type"] == "Microsoft.App/containerApps"
        }
        api_env = json.dumps(containers["api"]["properties"]["template"]["containers"][0]["env"])
        self.assertIn("if(not(variables('chatEnabled')), createArray(), createArray(", api_env)
        for name in (
            "CHAT_DPIA_REF",
            "CHAT_LAWFUL_BASIS_REF",
            "CHAT_NOTICE_REF",
            "CHAT_RETENTION_REF",
            "CHAT_RETENTION_DAYS",
        ):
            self.assertEqual(api_env.count(f"createObject('name', '{name}'"), 1)
        self.assertNotIn("CHAT_", json.dumps(containers["agents"]["properties"]["template"]))
        self.assertEqual(
            containers["api"]["properties"]["template"]["scale"]["minReplicas"],
            "[parameters('apiMinReplicas')]",
        )

    def test_test_parameters_record_demo_chat_privacy_refs(self) -> None:
        result = subprocess.run(
            [
                "az",
                "bicep",
                "build-params",
                "--file",
                str(INFRA / "main.test.bicepparam"),
                "--stdout",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        compiled = json.loads(json.loads(result.stdout)["parametersJson"])
        chat = {k: v["value"] for k, v in compiled["parameters"].items() if k.startswith("chat")}
        self.assertEqual(chat["chatRetentionDays"], 30)
        record = INFRA.parent / "docs/reference/research/chat-demo-storage-approval-2026-11-01.md"
        text = record.read_text()
        for key, heading in (
            ("chatLawfulBasisRef", "Lawful basis"),
            ("chatNoticeRef", "Notice"),
            ("chatRetentionRef", "Retention"),
        ):
            path, _, anchor = chat[key].partition("#")
            self.assertEqual(path, "docs/reference/research/" + record.name)
            self.assertEqual(anchor, heading.lower().replace(" ", "-"))
            self.assertIn(f"\n## {heading}\n", text)
        self.assertTrue((INFRA.parent / chat["chatDpiaRef"]).is_file())
        self.assertEqual(compiled["parameters"]["apiMinReplicas"]["value"], 0)
        for name in ("main.bicepparam", "main.pilot.example.bicepparam"):
            self.assertNotIn("chat", (INFRA / name).read_text().lower())

    def test_api_replicas_probes_and_private_edge_contract(self) -> None:
        apps = module_template(self.main, "containerapps")
        api = next(r for r in resources(apps) if r["type"] == "Microsoft.App/containerApps")
        template = api["properties"]["template"]
        self.assertEqual(template["scale"]["minReplicas"], "[parameters('apiMinReplicas')]")
        self.assertEqual(
            template["scale"]["maxReplicas"], "[if(parameters('enablePublicSimulationLane'), 1, 4)]"
        )
        self.assertEqual(self.render_api_container()["scale"]["maxReplicas"], 4)
        self.assertEqual(
            template["scale"]["rules"],
            [{"name": "http", "http": {"metadata": {"concurrentRequests": "50"}}}],
        )
        agents = next(
            r
            for r in resources(apps)
            if r["type"] == "Microsoft.App/containerApps"
            and r["properties"]["template"]["containers"][0]["name"] == "agents"
        )
        self.assertEqual(agents["properties"]["template"]["scale"]["minReplicas"], 0)
        self.assertEqual(agents["properties"]["template"]["scale"]["maxReplicas"], 5)
        self.assertEqual(
            template["containers"][0]["probes"],
            [
                {
                    "type": "Startup",
                    "httpGet": {"path": "/healthz", "port": 8088},
                    "initialDelaySeconds": 1,
                    "periodSeconds": 3,
                    "timeoutSeconds": 3,
                    "failureThreshold": 80,
                },
                {
                    "type": "Readiness",
                    "httpGet": {"path": "/healthz", "port": 8088},
                    "periodSeconds": 5,
                    "timeoutSeconds": 3,
                    "successThreshold": 1,
                    "failureThreshold": 3,
                },
                {
                    "type": "Liveness",
                    "httpGet": {"path": "/livez", "port": 8088},
                    "periodSeconds": 10,
                    "timeoutSeconds": 5,
                    "failureThreshold": 6,
                },
            ],
        )
        self.assert_hosting_limits_and_rollout(apps)
        self.assertFalse(self.defaults["enablePublicEdge"])
        edge = module(self.main, "edge")
        self.assertEqual(edge["condition"], "[parameters('enablePublicEdge')]")
        compiled = edge["properties"]["template"]
        profile = resource(compiled, "Microsoft.Cdn/profiles")
        waf = resource(compiled, "Microsoft.Network/FrontDoorWebApplicationFirewallPolicies")
        self.assertEqual(profile["sku"]["name"], "Premium_AzureFrontDoor")
        self.assertEqual(waf["sku"]["name"], "Premium_AzureFrontDoor")
        self.assertEqual(waf["properties"]["policySettings"]["enabledState"], "Enabled")
        self.assertEqual(compiled["parameters"]["wafMode"]["defaultValue"], "Prevention")
        origin = resource(compiled, "Microsoft.Cdn/profiles/originGroups/origins")
        self.assertEqual(
            origin["properties"]["sharedPrivateLinkResource"]["groupId"], "managedEnvironments"
        )
        self.assertEqual(
            origin["properties"]["sharedPrivateLinkResource"]["privateLink"],
            {"id": "[parameters('environmentId')]"},
        )
        policy = resource(compiled, "Microsoft.Cdn/profiles/securityPolicies")
        self.assertEqual(
            policy["properties"]["parameters"]["wafPolicy"]["id"],
            "[resourceId('Microsoft.Network/FrontDoorWebApplicationFirewallPolicies', "
            "variables('wafName'))]",
        )
        route = resource(compiled, "Microsoft.Cdn/profiles/afdEndpoints/routes")
        self.assertEqual(route["properties"]["supportedProtocols"], ["Https"])
        self.assertEqual(route["properties"]["forwardingProtocol"], "HttpsOnly")

    def assert_hosting_limits_and_rollout(self, apps: dict) -> None:
        """Resource limits, single active revision and queue scale rules for every app."""
        by_name = {
            r["properties"]["template"]["containers"][0]["name"]: r["properties"]
            for r in resources(apps)
            if r["type"] == "Microsoft.App/containerApps"
        }
        for name, cpu, memory in (("api", "0.5", "1Gi"), ("agents", "0.5", "1Gi")):
            with self.subTest(app=name):
                limits = by_name[name]["template"]["containers"][0]["resources"]
                self.assertEqual(limits, {"cpu": f"[json('{cpu}')]", "memory": memory})
                # Single mode: rollback is a reviewed revert and release, not a traffic split.
                self.assertEqual(by_name[name]["configuration"]["activeRevisionsMode"], "Single")
        rule = by_name["agents"]["template"]["scale"]["rules"][0]
        self.assertEqual(rule["name"], "agent-task-queue")
        self.assertEqual(rule["custom"]["type"], "azure-queue")
        self.assertEqual(rule["custom"]["metadata"]["queueName"], "agent-tasks")
        self.assertEqual(rule["custom"]["metadata"]["queueLength"], "5")
        jobs = {
            r["properties"]["template"]["containers"][0]["name"]: r["properties"]["configuration"]
            for r in resources(apps)
            if r["type"] == "Microsoft.App/jobs"
        }
        self.assertEqual(jobs["import"]["eventTriggerConfig"]["scale"]["maxExecutions"], 2)
        self.assertEqual(jobs["import"]["eventTriggerConfig"]["scale"]["minExecutions"], 0)
        for name in ("orchestrator", "ledger-verify", "auth-renewal", "ranking-publish"):
            with self.subTest(job=name):
                self.assertEqual(jobs[name]["scheduleTriggerConfig"]["parallelism"], 1)
                self.assertGreater(jobs[name]["replicaTimeout"], 0)

    def test_defender_opt_in_does_not_downgrade_existing_subscription_plans(self) -> None:
        governance = compile_bicep("governance.bicep")
        self.assertFalse(governance["parameters"]["enableDefenderPlans"]["defaultValue"])
        pricing = resource(governance, "Microsoft.Security/pricings")
        self.assertEqual(pricing["condition"], "[parameters('enableDefenderPlans')]")
        self.assertEqual(pricing["properties"]["pricingTier"], "Standard")
        self.assertEqual(
            governance["parameters"]["defenderPlans"]["defaultValue"],
            ["StorageAccounts", "SqlServers", "KeyVaults", "Containers"],
        )
        self.assertEqual(
            governance["parameters"]["enforcementMode"]["defaultValue"], "DoNotEnforce"
        )

    def test_production_is_the_default_profile(self) -> None:
        self.assertEqual(self.defaults["deploymentProfile"], "production")
        self.assertIs(self.defaults["allowPublicNetworkAccess"], False)
        self.assertIs(self.defaults["keyVaultPurgeProtection"], True)
        self.assertIs(self.defaults["registryQuarantineEnabled"], True)
        self.assertIn(
            "param deploymentProfile = 'production'",
            (INFRA / "main.pilot.example.bicepparam").read_text(encoding="utf-8"),
        )

    def test_committed_environment_parameters_compile_and_match_the_contract(self) -> None:
        files = {
            "dev": "main.bicepparam",
            "test": "main.test.bicepparam",
            "pilot": "main.pilot.example.bicepparam",
        }
        guards = module(self.main, "parameter-guard")["properties"]["parameters"]
        for environment, filename in files.items():
            with self.subTest(environment=environment):
                result = subprocess.run(
                    ["az", "bicep", "build-params", "--file", str(INFRA / filename), "--stdout"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                compiled = json.loads(json.loads(result.stdout)["parametersJson"])["parameters"]
                values = {**self.defaults, **{k: v["value"] for k, v in compiled.items()}}
                self.assertEqual(values["environmentName"], environment)
                self.assertEqual(values["workload"], "forward")
                self.assertEqual(
                    values["deploymentProfile"],
                    "development" if environment == "dev" else "production",
                )
                self.assertIs(values["allowPublicNetworkAccess"], False)
                self.assertIs(values["keyVaultPurgeProtection"], environment != "dev")
                self.assertIs(values["registryQuarantineEnabled"], environment != "dev")
                self.assertIs(values["enableLocks"], environment == "pilot")
                self.assertIs(values["zoneRedundant"], False)
                self.assertEqual(values["regionCheckReference"], "")
                self.assertEqual(values["quotaCheckReference"], "")
                self.assertTrue(values["alertEmail"].endswith("@example.invalid"))
                self.assertEqual(
                    values["sqlAdminGroupObjectId"], "00000000-0000-0000-0000-000000000000"
                )
                self.assertEqual(values["entraClientId"], "")
                failures = {
                    name
                    for name, arg in guards.items()
                    if not evaluate(arg, values, self.main["variables"])["value"]
                }
                expected = {"regionCheckMustBeRecorded", "quotaCheckMustBeRecorded"}
                if environment == "pilot":
                    self.assertEqual(values["location"], "")
                    self.assertEqual(values["sqlLocation"], "")
                    expected.add("deploymentLocationsMustBeSelected")
                    expected.add("primaryLocationMustBeUKSouth")
                else:
                    self.assertEqual(values["location"], "uksouth")
                    self.assertEqual(values["sqlLocation"], "uksouth")
                self.assertEqual(failures, expected)
                source = (INFRA / filename).read_text(encoding="utf-8")
                for line in source.splitlines():
                    if "example.invalid" in line or "00000000-" in line or "= ''" in line:
                        self.assertIn("PLACEHOLDER", line)

    def test_naming_and_tags_are_forwarded_without_changing_existing_names(self) -> None:
        variables = self.main["variables"]
        self.assertEqual(
            variables["prefix"],
            "[format('{0}-{1}', parameters('workload'), parameters('environmentName'))]",
        )
        self.assertEqual(variables["compact"], "[replace(variables('prefix'), '-', '')]")
        self.assertEqual(
            variables["unique"],
            "[take(uniqueString(resourceGroup().id, parameters('location'), 'v2'), 5)]",
        )
        tags = variables["allTags"]
        for key in ("workload", "environment", "dataClassification", "purpose", "owner"):
            self.assertIn(f"'{key}'", tags)
        self.assertIn("union(parameters('tags'),", tags)
        self.assertIn("parameters('ownerTag')", tags)
        self.assertIn("parameters('environmentName')", tags)
        self.assertEqual(
            evaluate(
                tags,
                {
                    **self.defaults,
                    "environmentName": "test",
                    "ownerTag": "synthetic-resource-contact",
                    "tags": {
                        "environment": "wrong",
                        "owner": "wrong",
                        "extra": "retained",
                        "zava-forward-deployment-profile": "development",
                    },
                },
                variables,
            ),
            {
                "workload": "zava-forward-demonstrator",
                "environment": "test",
                "zava-forward-deployment-profile": "production",
                "dataClassification": "constructed-non-identifying",
                "purpose": "non-production-demonstrator",
                "owner": "synthetic-resource-contact",
                "extra": "retained",
            },
        )
        for item in self.main["resources"]:
            params = item.get("properties", {}).get("parameters", {})
            if item["name"] == "parameter-guard":
                continue
            if item["type"] == "Microsoft.Resources/deployments":
                self.assertEqual(params["tags"]["value"], "[variables('allTags')]", item["name"])
            elif "tags" in item:
                self.assertEqual(item["tags"], "[variables('allTags')]", item["name"])
        for name, expression in {
            "keyvault": "[format('kv-{0}-{1}', variables('compact'), variables('unique'))]",
            "storage": "[format('st{0}{1}', variables('compact'), variables('unique'))]",
            "registry": "[format('cr{0}{1}', variables('compact'), variables('unique'))]",
            "sql": "[format('sql-{0}-{1}', variables('prefix'), variables('unique'))]",
        }.items():
            self.assertEqual(
                module(self.main, name)["properties"]["parameters"]["name"]["value"], expression
            )

    def assert_orchestrator_image_contract(self, template: dict) -> None:
        self.assertEqual(template["parameters"]["orchestratorImage"]["defaultValue"], "")
        expression = module(template, "containerapps")["properties"]["parameters"][
            "orchestratorImage"
        ]
        for value in (None, "", "registry/image:release", "registry/image@sha256:abc123"):
            parameters = {
                "orchestratorImage": (
                    template["parameters"]["orchestratorImage"]["defaultValue"]
                    if value is None
                    else value
                )
            }
            self.assertEqual(
                evaluate(expression, parameters, template.get("variables", {})),
                {"value": value or "mcr.microsoft.com/k8se/quickstart:latest"},
            )

    def test_orchestrator_image_empty_means_placeholder_explicit_image_is_preserved(self) -> None:
        self.assert_orchestrator_image_contract(self.main)
        template = module_template(self.main, "containerapps")
        for name in ("orchestrator", "auth-renewal", "ledger-verify"):
            container = next(
                c
                for r in resources(template)
                for c in r.get("properties", {}).get("template", {}).get("containers", [])
                if c["name"] == name
            )
            self.assertEqual(container["image"], "[parameters('orchestratorImage')]")

    def test_orchestrator_image_contract_rejects_default_and_forwarding_mutations(self) -> None:
        for mutation in ("old-default", "empty-forwarding", "always-placeholder"):
            with self.subTest(mutation=mutation):
                template = deepcopy(self.main)
                if mutation == "old-default":
                    template["parameters"]["orchestratorImage"]["defaultValue"] = (
                        "mcr.microsoft.com/k8se/quickstart:latest"
                    )
                else:
                    module(template, "containerapps")["properties"]["parameters"][
                        "orchestratorImage"
                    ] = (
                        "[createObject('value', parameters('orchestratorImage'))]"
                        if mutation == "empty-forwarding"
                        else "[createObject('value', 'mcr.microsoft.com/k8se/quickstart:latest')]"
                    )
                with self.assertRaises(AssertionError):
                    self.assert_orchestrator_image_contract(template)

    def test_public_access_settings_follow_their_scoped_switches(self) -> None:
        self.assert_network_controls(self.main)

    def assert_network_controls(self, template: dict) -> None:
        for name, kinds in NETWORK_RESOURCES.items():
            nested = module_template(template, name)
            passed = module(template, name)["properties"]["parameters"]
            self.assertEqual(
                passed.get("allowPublicNetworkAccess"),
                {
                    "value": (
                        "[or(variables('publicAccess'), parameters('allowPublicFoundryAccess'))]"
                        if name == "foundry"
                        else "[variables('publicAccess')]"
                    )
                },
                name,
            )
            if name == "monitoring":
                self.assertEqual(
                    passed["allowPublicQueries"],
                    {"value": "[parameters('allowPublicMonitoringQueries')]"},
                )
            for kind, properties in kinds.items():
                matches = [r for r in resources(nested) if r["type"] == kind]
                self.assertEqual(len(matches), 1, f"{name}: missing/duplicate {kind}")
                for prop in properties:
                    expected = (
                        "[if(variables('externalEnvironment'), 'Enabled', 'Disabled')]"
                        if name == "containerapps"
                        else PUBLIC
                    )
                    if name == "monitoring" and prop == "publicNetworkAccessForQuery":
                        expected = (
                            "[if(or(parameters('allowPublicNetworkAccess'), "
                            "parameters('allowPublicQueries')), 'Enabled', 'Disabled')]"
                        )
                    self.assertEqual(matches[0]["properties"].get(prop), expected, f"{name}.{prop}")
        environment = resource(
            module_template(template, "containerapps"), "Microsoft.App/managedEnvironments"
        )
        self.assertEqual(
            environment["properties"]["vnetConfiguration"].get("internal"),
            "[not(variables('externalEnvironment'))]",
        )
        self.assertEqual(
            module_template(template, "containerapps")["variables"]["externalEnvironment"],
            "[or(parameters('demoDirectIngress'), parameters('allowPublicNetworkAccess'))]",
        )
        sql = module_template(template, "sql")
        self.assertNotIn("allowPublicNetworkAccess", sql["parameters"])
        self.assertNotIn(
            "allowPublicNetworkAccess", module(template, "sql")["properties"]["parameters"]
        )
        self.assertEqual(
            resource(sql, "Microsoft.Sql/servers")["properties"].get("publicNetworkAccess"),
            "Disabled",
        )
        self.assertFalse(
            any(r["type"] == "Microsoft.Sql/servers/firewallRules" for r in resources(sql))
        )

    def test_every_module_gets_the_computed_public_access(self) -> None:
        for module in self.main["resources"]:
            params = module.get("properties", {}).get("parameters", {})
            if "allowPublicNetworkAccess" in params:
                self.assertEqual(
                    params["allowPublicNetworkAccess"]["value"],
                    (
                        "[or(variables('publicAccess'), parameters('allowPublicFoundryAccess'))]"
                        if module["name"] == "foundry"
                        else "[variables('publicAccess')]"
                    ),
                    module["name"],
                )

    def test_production_profile_has_no_public_access(self) -> None:
        production = {**self.defaults, "deploymentProfile": "production"}
        self.assertFalse(
            evaluate(self.main["variables"]["publicAccess"], production, self.main["variables"])
        )
        self.assertTrue(
            evaluate(self.main["variables"]["purgeProtection"], production, self.main["variables"])
        )
        development = {
            **production,
            "deploymentProfile": "development",
            "allowPublicNetworkAccess": True,
        }
        self.assertTrue(
            evaluate(self.main["variables"]["publicAccess"], development, self.main["variables"])
        )

    def test_development_can_explicitly_keep_every_endpoint_private(self) -> None:
        parameters = {
            **self.defaults,
            "deploymentProfile": "development",
            "allowPublicNetworkAccess": False,
        }
        self.assertFalse(
            evaluate(self.main["variables"]["publicAccess"], parameters, self.main["variables"])
        )

    def test_monitoring_query_opt_in_preserves_ingestion_and_rejects_production(self) -> None:
        nested = module_template(self.main, "monitoring")
        self.assertIs(self.defaults["allowPublicMonitoringQueries"], False)
        gate = "publicMonitoringQueriesRequireDevelopmentProfile"
        self.assertEqual(self.guard["parameters"][gate]["minLength"], 1)
        for profile, enabled in product(("development", "production"), (False, True)):
            parameters = {
                **self.defaults,
                "deploymentProfile": profile,
                "allowPublicMonitoringQueries": enabled,
                "allowPublicNetworkAccess": False,
            }
            passed = module(self.main, "monitoring")["properties"]["parameters"]
            values = {
                key: evaluate(passed[key], parameters, self.main["variables"])["value"]
                for key in ("allowPublicNetworkAccess", "allowPublicQueries")
            }
            for kind in NETWORK_RESOURCES["monitoring"]:
                properties = resource(nested, kind)["properties"]
                self.assertEqual(
                    evaluate(properties["publicNetworkAccessForIngestion"], values, {}),
                    "Disabled",
                )
                self.assertEqual(
                    evaluate(properties["publicNetworkAccessForQuery"], values, {}),
                    "Enabled" if enabled else "Disabled",
                )
            checked = evaluate(
                self.guard_module["properties"]["parameters"][gate],
                parameters,
                self.main["variables"],
            )["value"]
            self.assertEqual(checked, "" if enabled and profile == "production" else "ok")

    def test_foundry_demo_opt_in_is_isolated_and_rejects_production(self) -> None:
        self.assertIs(self.defaults["allowPublicFoundryAccess"], False)
        gate = "publicFoundryAccessRequiresDevelopmentProfile"
        self.assertEqual(self.guard["parameters"][gate]["minLength"], 1)
        self.assertIn(f"[parameters('{gate}')]", self.guard["outputs"]["checked"]["value"])
        account = resource(
            module_template(self.main, "foundry"), "Microsoft.CognitiveServices/accounts"
        )
        for profile, enabled in product(("development", "production"), (False, True)):
            parameters = {
                **self.defaults,
                "deploymentProfile": profile,
                "allowPublicFoundryAccess": enabled,
                "allowPublicNetworkAccess": False,
            }
            for name in NETWORK_RESOURCES:
                passed = module(self.main, name)["properties"]["parameters"][
                    "allowPublicNetworkAccess"
                ]
                value = evaluate(passed, parameters, self.main["variables"])["value"]
                self.assertIs(value, enabled if name == "foundry" else False)
            values = {"allowPublicNetworkAccess": enabled}
            self.assertEqual(
                evaluate(account["properties"]["publicNetworkAccess"], values, {}),
                "Enabled" if enabled else "Disabled",
            )
            self.assertEqual(
                evaluate(account["properties"]["networkAcls"]["defaultAction"], values, {}),
                "Allow" if enabled else "Deny",
            )
            self.assertIs(account["properties"]["disableLocalAuth"], True)
            checked = evaluate(
                self.guard_module["properties"]["parameters"][gate],
                parameters,
                self.main["variables"],
            )["value"]
            self.assertEqual(checked, "" if enabled and profile == "production" else "ok")

    def test_foundry_connection_uses_project_identity_and_scoped_publisher(self) -> None:
        foundry = module_template(self.main, "foundry")
        connection = resource(foundry, "Microsoft.CognitiveServices/accounts/projects/connections")
        properties = connection["properties"]
        self.assertEqual(properties["authType"], "ProjectManagedIdentity")
        self.assertEqual(properties["category"], "AppInsights")
        self.assertEqual(
            properties["target"],
            "[resourceId('Microsoft.Insights/components', parameters('appInsightsName'))]",
        )
        self.assertEqual(properties["metadata"]["ResourceId"], properties["target"])
        self.assertIn(
            ".ConnectionString", properties["metadata"]["ApplicationInsightsConnectionString"]
        )
        publisher = next(
            item
            for item in resources(foundry)
            if item["type"] == "Microsoft.Authorization/roleAssignments"
            and "3913510d-42f4-4e42-8a64-420c390055eb" in item["properties"]["roleDefinitionId"]
        )
        self.assertEqual(publisher["scope"], properties["target"])
        self.assertIn(
            "Microsoft.CognitiveServices/accounts/projects", publisher["properties"]["principalId"]
        )
        self.assertTrue(publisher["properties"]["principalId"].endswith(".identity.principalId]"))
        self.assertEqual(publisher["properties"]["principalType"], "ServicePrincipal")
        self.assertTrue(
            any("monitoring-metrics-publisher" in item for item in connection["dependsOn"])
        )
        reader = next(
            item
            for item in resources(foundry)
            if item["type"] == "Microsoft.Authorization/roleAssignments"
            and "43d0d8ad-25c7-4714-9337-8ba259a9fe05" in item["properties"]["roleDefinitionId"]
        )
        self.assertEqual(reader["scope"], properties["target"])
        self.assertEqual(
            reader["properties"]["principalId"], publisher["properties"]["principalId"]
        )
        self.assertEqual(reader["properties"]["principalType"], "ServicePrincipal")
        self.assertTrue(any("monitoring-reader" in item for item in connection["dependsOn"]))
        passed = module(self.main, "foundry")["properties"]["parameters"]
        self.assertEqual(
            passed["appInsightsName"]["value"],
            "[reference(resourceId('Microsoft.Resources/deployments', 'monitoring'), "
            "'2025-04-01').outputs.appInsightsName.value]",
        )
        self.assertEqual(
            passed["appInsightsConnectionName"]["value"],
            "[parameters('foundryAppInsightsConnectionName')]",
        )

    def test_opt_in_collectors_authenticate_with_each_workloads_own_identity(self) -> None:
        self.assertIs(self.defaults["enableAgentTelemetry"], False)
        for workload, enabled in product(("api", "agents"), (False, True)):
            rendered = render_api_container(
                self.main,
                workload=workload,
                enableAgentTelemetry=enabled,
                identityClientIds={"api": "api-client", "agents": "worker-client"},
                appInsightsConnectionString="InstrumentationKey=synthetic",
                foundryProjectResourceId="/subscriptions/fixture/resourceGroups/fixture/providers/"
                "Microsoft.CognitiveServices/accounts/fixture/projects/fixture",
            )
            self.assertEqual(len(rendered["containers"]), 2 if enabled else 1)
            primary = rendered["containers"][0]
            env = {entry["name"]: entry["value"] for entry in primary["env"]}
            self.assertEqual(env.get("ZF_OTEL_EXPORTER"), "otlp" if enabled else None)
            self.assertNotIn("ZF_AGENT_RESULT_ROUTE", env)
            if not enabled:
                continue
            self.assertEqual(env["ZF_OTEL_ENDPOINT"], "http://127.0.0.1:4318")
            collector = rendered["containers"][1]
            self.assertRegex(collector["image"], r"^otel/.+@sha256:[a-f0-9]{64}$")
            config = json.loads(collector["env"][0]["value"])
            self.assertEqual(
                config["extensions"]["azureauth"],
                {
                    "managed_identity": {
                        "client_id": "api-client" if workload == "api" else "worker-client"
                    },
                    "scopes": ["https://monitor.azure.com/.default"],
                },
            )
            self.assertEqual(config["service"]["extensions"], ["azureauth"])
            self.assertEqual(
                config["exporters"]["azuremonitor"]["auth"], {"authenticator": "azureauth"}
            )
            self.assertEqual(
                config["receivers"]["otlp"]["protocols"],
                {"http": {"endpoint": "127.0.0.1:4318"}},
            )
            self.assertEqual(set(config["service"]["pipelines"]), {"traces", "metrics"})
            self.assertEqual(
                config["processors"]["resource/foundry"]["attributes"],
                [
                    {
                        "key": "microsoft.foundry.project.id",
                        "value": "/subscriptions/fixture/resourceGroups/fixture/providers/"
                        "Microsoft.CognitiveServices/accounts/fixture/projects/fixture",
                        "action": "upsert",
                    }
                ],
            )
            self.assertEqual(
                config["service"]["pipelines"]["traces"]["processors"],
                ["resource/foundry", "transform/foundry"],
            )
            self.assertNotIn("processors", config["service"]["pipelines"]["metrics"])
            self.assertEqual(config["processors"]["transform/foundry"]["error_mode"], "propagate")

    def test_external_registration_output_requires_deployed_ai_and_telemetry(self) -> None:
        value = self.main["outputs"]["foundryExternalAgentProjectEndpoint"]["value"]
        context = {
            "resourceGroup": lambda: SimpleNamespace(
                id="/subscriptions/fixture/resourceGroups/ama"
            ),
            "uniqueString": lambda *args: "fixture",
            "reference": lambda *args: SimpleNamespace(
                outputs=SimpleNamespace(projectName=SimpleNamespace(value="project"))
            ),
        }
        for telemetry, ai, deployed in product((False, True), repeat=3):
            parameters = {
                **self.defaults,
                "enableAgentTelemetry": telemetry,
                "enableApiAi": ai,
                "deployApplications": deployed,
            }
            endpoint = evaluate(value, parameters, self.main["variables"], context)
            if telemetry and ai and deployed:
                self.assertRegex(
                    endpoint, r"^https://aif-.+\.services\.ai\.azure\.com/api/projects/project$"
                )
            else:
                self.assertEqual(endpoint, "")

    def test_runtime_publisher_scopes_follow_enabled_workloads_only(self) -> None:
        foundry = module_template(self.main, "foundry")
        passed = module(self.main, "foundry")["properties"]["parameters"]
        identity = SimpleNamespace(
            outputs=SimpleNamespace(
                principalIds=SimpleNamespace(
                    value=SimpleNamespace(api="api-principal", agents="worker-principal")
                )
            )
        )
        for enabled, applications, background in product((False, True), repeat=3):
            values = {
                **self.defaults,
                "enableAgentTelemetry": enabled,
                "deployApplications": applications,
                "deployBackgroundWorkloads": background,
            }
            principals = evaluate(
                passed["telemetryPublisherPrincipalIds"],
                values,
                self.main["variables"],
                {"reference": lambda *args: identity},
            )["value"]
            expected = ["api-principal"] if enabled and applications else []
            if expected and background:
                expected.append("worker-principal")
            self.assertEqual(principals, expected)
        publisher = next(
            item
            for item in resources(foundry)
            if item["type"] == "Microsoft.Authorization/roleAssignments"
            and "copy" in item
            and "monitoring-metrics-publisher" in item["name"]
        )
        self.assertEqual(
            publisher["scope"],
            "[resourceId('Microsoft.Insights/components', parameters('appInsightsName'))]",
        )
        self.assertEqual(
            publisher["copy"]["count"], "[length(parameters('telemetryPublisherPrincipalIds'))]"
        )
        self.assertEqual(publisher["properties"]["principalType"], "ServicePrincipal")

    def test_ledger_alerts_use_azure_monitor_resource_specific_console_schema(self) -> None:
        alerts = [
            item
            for item in self.main["resources"]
            if item["type"] == "Microsoft.Insights/scheduledQueryRules"
            and "ledger-" in item["name"]
        ]
        self.assertEqual(len(alerts), 2)
        for alert in alerts:
            query = alert["properties"]["criteria"]["allOf"][0]["query"]
            self.assertIn("ContainerAppConsoleLogs | where JobName", query)
            self.assertIn(" and Log has ", query)
            self.assertNotIn("_CL", query)
            self.assertNotIn("Log_s", query)

    def test_ledger_alert_queries_match_the_verifier_markers(self) -> None:
        from zava_forward.core import ledger_digest_blob
        from zava_forward.orchestrator import digest_blob

        self.assertEqual(ledger_digest_blob.ALERT_MARKER, digest_blob.ALERT_MARKER)
        self.assertEqual(ledger_digest_blob.OK_MARKER, digest_blob.OK_MARKER)
        self.assertEqual(
            ledger_digest_blob.RECONCILE_ALERT_MARKER, digest_blob.RECONCILE_ALERT_MARKER
        )
        self.assertEqual(ledger_digest_blob.RECONCILE_OK_MARKER, digest_blob.RECONCILE_OK_MARKER)
        self.assert_ledger_verification_controls(self.main)

    def assert_ledger_verification_controls(self, template: dict) -> None:
        from zava_forward.core import ledger_digest_blob as core_digest

        rendered_default = render_ledger_verify_job(template)
        self.assertIs(rendered_default["condition"], True)
        self.assertIs(render_ledger_verify_job(template, deployWorkloads=False)["condition"], False)
        self.assertIs(
            render_ledger_verify_job(template, deployBackgroundWorkloads=False)["condition"], False
        )
        raw_apps = module_template(template, "containerapps")
        raw_job = next(
            r
            for r in resources(raw_apps)
            if r["type"] == "Microsoft.App/jobs"
            and r["properties"]["template"]["containers"][0]["name"] == "ledger-verify"
        )
        self.assertEqual(
            raw_job["condition"],
            "[and(parameters('deployWorkloads'), parameters('deployBackgroundWorkloads'))]",
        )
        cfg = rendered_default["properties"]["configuration"]
        self.assertEqual(cfg["triggerType"], "Schedule")
        self.assertEqual(cfg["replicaRetryLimit"], 0)
        sched = cfg["scheduleTriggerConfig"]
        self.assertEqual(sched["cronExpression"], "0 2 * * *")
        self.assertEqual(sched["parallelism"], 1)
        self.assertEqual(sched["replicaCompletionCount"], 1)
        container = rendered_default["properties"]["template"]["containers"][0]
        self.assertEqual(
            container["command"],
            ["python", "-m", "zava_forward.orchestrator.digest_blob", "--publish"],
        )
        env = {entry["name"]: entry["value"] for entry in container["env"]}
        self.assertEqual(
            env[core_digest.ACCOUNT_URL_VAR], "https://stfixture.blob.core.windows.net"
        )
        self.assertEqual(env[core_digest.CONTAINER_VAR], core_digest.DEFAULT_CONTAINER)
        self.assertEqual(env[core_digest.CLIENT_ID_VAR], "internal-client-id")
        self.assertEqual(env[core_digest.DIGEST_DIR_VAR], "/tmp/digests")
        self.assertEqual(env[core_digest.REQUIRE_LOCK_VAR], "true")
        self.assertEqual(env[core_digest.MIN_RETENTION_DAYS_VAR], "365")
        self.assertEqual(env["ZF_STORE"], "mssql")
        self.assertNotIn(core_digest.SAS_VAR, env)

        main_lock_spec = template["parameters"]["ledgerDigestRequireRetentionLock"]
        self.assertEqual(main_lock_spec.get("type"), "bool")
        self.assertIs(main_lock_spec.get("defaultValue"), True)
        apps_params = module(template, "containerapps")["properties"]["parameters"]
        self.assertEqual(
            apps_params["ledgerDigestRequireRetentionLock"],
            {"value": "[parameters('ledgerDigestRequireRetentionLock')]"},
        )
        self.assertEqual(
            apps_params["ledgerDigestMinRetentionDays"],
            {"value": "[parameters('ledgerDigestImmutabilityDays')]"},
        )

        rendered_custom = render_ledger_verify_job(
            template,
            ledgerDigestContainer="custom-ledger-digests",
            ledgerDigestRequireRetentionLock=False,
            ledgerDigestMinRetentionDays=730,
        )
        custom_env = {
            entry["name"]: entry["value"]
            for entry in rendered_custom["properties"]["template"]["containers"][0]["env"]
        }
        self.assertEqual(custom_env[core_digest.CONTAINER_VAR], "custom-ledger-digests")
        self.assertEqual(custom_env[core_digest.REQUIRE_LOCK_VAR], "false")
        self.assertEqual(custom_env[core_digest.MIN_RETENTION_DAYS_VAR], "730")

        alerts = [
            item
            for item in template["resources"]
            if item["type"] == "Microsoft.Insights/scheduledQueryRules"
            and "ledger-" in item["name"]
        ]
        self.assertEqual(len(alerts), 2)
        expected_scope = [
            "[reference(resourceId('Microsoft.Resources/deployments', 'monitoring'), "
            "'2025-04-01').outputs.workspaceId.value]"
        ]
        expected_actions = [
            "[reference(resourceId('Microsoft.Resources/deployments', 'monitoring'), "
            "'2025-04-01').outputs.actionGroupId.value]"
        ]
        by_kind = {
            kind: next(item for item in alerts if f"ledger-{kind}" in item["name"])
            for kind in ("digest-mismatch", "verify-missing")
        }
        for kind, alert in by_kind.items():
            self.assertEqual(
                alert.get("condition"),
                "[and(parameters('deployApplications'), parameters('deployBackgroundWorkloads'))]",
            )
            props = alert["properties"]
            self.assertIs(props.get("enabled"), True, kind)
            self.assertEqual(props.get("severity"), 1, kind)
            self.assertEqual(props.get("scopes"), expected_scope, kind)
            self.assertEqual(props.get("evaluationFrequency"), "PT1H", kind)
            self.assertEqual(props.get("actions", {}).get("actionGroups"), expected_actions, kind)
            all_of = props.get("criteria", {}).get("allOf", [])
            self.assertEqual(len(all_of), 1, kind)
            criterion = all_of[0]
            self.assertEqual(criterion.get("timeAggregation"), "Count", kind)
            self.assertEqual(
                criterion.get("failingPeriods"),
                {"numberOfEvaluationPeriods": 1, "minFailingPeriodsToAlert": 1},
                kind,
            )

        mismatch_props = by_kind["digest-mismatch"]["properties"]
        self.assertEqual(mismatch_props.get("windowSize"), "PT1H")
        mismatch_crit = mismatch_props["criteria"]["allOf"][0]
        self.assertEqual(mismatch_crit.get("operator"), "GreaterThan")
        self.assertEqual(mismatch_crit.get("threshold"), 0)

        missing_props = by_kind["verify-missing"]["properties"]
        self.assertEqual(missing_props.get("windowSize"), "P1D")
        self.assertEqual(missing_props.get("overrideQueryTimeRange"), "PT48H")
        missing_crit = missing_props["criteria"]["allOf"][0]
        self.assertEqual(missing_crit.get("operator"), "LessThan")
        self.assertEqual(missing_crit.get("threshold"), 1)

        base_params = {
            name: spec["defaultValue"]
            for name, spec in template["parameters"].items()
            if "defaultValue" in spec
        } | {"workload": "forward", "environmentName": "dev"}
        for demo in (False, True):
            params = {**base_params, "demoDirectIngress": demo}
            expected_job_name = render_ledger_verify_job(
                template,
                prefix=evaluate(
                    template["variables"]["applicationPrefix"], params, template["variables"]
                ),
                demoDirectIngress=demo,
            )["name"]
            mismatch_query = evaluate(mismatch_crit["query"], params, template["variables"])
            self.assertIn(
                f'ContainerAppConsoleLogs | where JobName startswith "{expected_job_name}"',
                mismatch_query,
            )
            self.assertIn(f'Log has "{core_digest.ALERT_MARKER}"', mismatch_query)
            missing_query = evaluate(missing_crit["query"], params, template["variables"])
            self.assertIn(
                f'ContainerAppConsoleLogs | where JobName startswith "{expected_job_name}"',
                missing_query,
            )
            self.assertIn(f'Log has "{core_digest.OK_MARKER}"', missing_query)
            self.assertIn("TimeGenerated > ago(26h)", missing_query)
        mismatch_desc = evaluate(mismatch_props["description"], base_params, template["variables"])
        missing_desc = evaluate(missing_props["description"], base_params, template["variables"])
        self.assertIn(core_digest.MISMATCH_RUNBOOK, mismatch_desc)
        self.assertIn(core_digest.PROPOSED_OWNER, mismatch_desc)
        self.assertIn(core_digest.MISSING_RUNBOOK, missing_desc)
        self.assertIn(core_digest.PROPOSED_OWNER, missing_desc)

    def test_environment_only_does_not_start_workloads(self) -> None:
        apps = module(self.main, "containerapps")
        self.assertEqual(
            apps["condition"],
            "[or(parameters('deployApplications'), parameters('deployEnvironmentOnly'))]",
        )
        self.assertEqual(
            apps["properties"]["parameters"]["deployWorkloads"]["value"],
            "[parameters('deployApplications')]",
        )
        template = module_template(self.main, "containerapps")
        for item in template["resources"]:
            if item["type"] in ("Microsoft.App/containerApps", "Microsoft.App/jobs"):
                self.assertIn("parameters('deployWorkloads')", item["condition"])

    def assert_demo_guard_controls(self, template: dict) -> None:
        passed = module(template, "parameter-guard")["properties"]["parameters"]
        defaults = {
            name: spec["defaultValue"]
            for name, spec in template["parameters"].items()
            if "defaultValue" in spec
        }
        for demo, profile, edge, public, apps, env_only, audience, bearer in product(
            (False, True),
            ("development", "production"),
            (False, True),
            (False, True),
            (False, True),
            (False, True),
            ("", "synthetic-audience"),
            (False, True),
        ):
            values = {
                **defaults,
                "demoDirectIngress": demo,
                "deploymentProfile": profile,
                "enablePublicEdge": edge,
                "allowPublicNetworkAccess": public,
                "deployApplications": apps,
                "deployEnvironmentOnly": env_only,
                "entraClientId": audience,
                "entraBearerOnly": bearer,
                "regionCheckReference": "synthetic-region-check",
                "quotaCheckReference": "synthetic-quota-check",
                "location": "uksouth",
                "sqlLocation": "offline-region",
            }
            expected = set()
            if demo:
                if profile != "development":
                    expected.add("demoRequiresDevelopmentProfile")
                if edge:
                    expected.add("demoForbidsPublicEdge")
                if public:
                    expected.add("demoRequiresPrivateBackingServices")
                if apps and (not audience or bearer):
                    expected.add("demoRequiresBrowserAuthentication")
            if profile == "production" and public:
                expected.add("productionProfileForbidsPublicNetworkAccess")
            if edge and (profile != "production" or public):
                expected.add("publicEdgeRequiresProductionProfile")
            if edge and not apps:
                expected.add("publicEdgeRequiresApplications")
            if bearer and not audience:
                expected.add("bearerOnlyRequiresAudience")
            actual = {
                name
                for name, expression in passed.items()
                if not evaluate(expression, values, template["variables"])["value"]
            }
            self.assertEqual(actual, expected, str(values))
        for name in (
            "demoRequiresDevelopmentProfile",
            "demoForbidsPublicEdge",
            "demoRequiresPrivateBackingServices",
            "demoRequiresBrowserAuthentication",
        ):
            self.assertEqual(self.guard["parameters"][name]["minLength"], 1)

    def test_demo_guard_matrix_including_environment_only_staging(self) -> None:
        self.assertIs(self.defaults["demoDirectIngress"], False)
        self.assertIs(self.defaults["deployBackgroundWorkloads"], True)
        self.assert_demo_guard_controls(self.main)

    def test_demo_guard_bypass_mutations_are_rejected(self) -> None:
        for name in (
            "demoRequiresDevelopmentProfile",
            "demoForbidsPublicEdge",
            "demoRequiresPrivateBackingServices",
            "demoRequiresBrowserAuthentication",
        ):
            with self.subTest(guard=name):
                mutated = deepcopy(self.main)
                module(mutated, "parameter-guard")["properties"]["parameters"][name] = {
                    "value": "ok"
                }
                self.assert_mutation_rejected(self.assert_demo_guard_controls, mutated)

    def test_demo_mode_is_external_with_no_internal_dns_and_direct_auth(self) -> None:
        apps = module(self.main, "containerapps")
        passed = apps["properties"]["parameters"]
        template = apps["properties"]["template"]
        environment = resource(template, "Microsoft.App/managedEnvironments")
        dns = next(
            r for r in template["resources"] if r["type"] == "Microsoft.Resources/deployments"
        )
        api = resource(template, "Microsoft.App/containerApps")
        auth = resource(template, "Microsoft.App/containerApps/authConfigs")
        for demo, public, edge in product((False, True), repeat=3):
            values = {
                **self.defaults,
                "demoDirectIngress": demo,
                "allowPublicNetworkAccess": public,
                "deploymentProfile": "development" if public or demo else "production",
                "enablePublicEdge": edge,
                "entraClientId": "synthetic-audience",
            }
            nested = {
                **values,
                **{
                    name: evaluate(passed[name], values, self.main["variables"])["value"]
                    for name in (
                        "demoDirectIngress",
                        "allowPublicNetworkAccess",
                        "behindPublicEdge",
                    )
                },
            }
            variables = template["variables"]
            self.assertEqual(
                evaluate(environment["properties"]["publicNetworkAccess"], nested, variables),
                "Enabled" if demo or public else "Disabled",
            )
            self.assertEqual(
                evaluate(
                    environment["properties"]["vnetConfiguration"]["internal"], nested, variables
                ),
                not (demo or public),
            )
            self.assertEqual(evaluate(dns["condition"], nested, variables), not (demo or public))
            forwarding = evaluate(
                auth["properties"]["httpSettings"]["forwardProxy"], nested, variables
            )
            self.assertEqual(forwarding["convention"], "Custom" if edge else "NoProxy")
            if demo and not edge:
                self.assertFalse(nested["behindPublicEdge"])
                self.assertEqual(
                    evaluate(
                        auth["properties"]["globalValidation"]["unauthenticatedClientAction"],
                        nested,
                        variables,
                    ),
                    "RedirectToLoginPage",
                )
                tags = evaluate(api["tags"], nested, variables)
                self.assertEqual(tags["zava-forward-ingress"], "direct")
                self.assertEqual(tags["zava-forward-role"], "api")
            elif not demo:
                self.assertNotIn("zava-forward-ingress", evaluate(api["tags"], nested, variables))
        self.assertEqual(
            api["properties"]["managedEnvironmentId"],
            "[resourceId('Microsoft.App/managedEnvironments', "
            "format('cae-{0}', parameters('prefix')))]",
        )
        self.assertIs(api["properties"]["configuration"]["ingress"]["external"], True)
        self.assertIs(api["properties"]["configuration"]["ingress"]["allowInsecure"], False)
        self.assertEqual(
            auth["properties"]["identityProviders"]["azureActiveDirectory"]["validation"][
                "allowedAudiences"
            ],
            "[if(parameters('entraBearerOnly'), createArray(parameters('entraClientId'), "
            "format('api://{0}', parameters('entraClientId'))), "
            "createArray(format('api://{0}', parameters('entraClientId'))))]",
        )

    def test_demo_preserves_private_backing_services_names_and_identity_inputs(self) -> None:
        demo = {
            **self.defaults,
            "demoDirectIngress": True,
            "deploymentProfile": "development",
            "entraClientId": "synthetic-audience",
        }
        self.assertFalse(
            evaluate(self.main["variables"]["publicAccess"], demo, self.main["variables"])
        )
        for name, kinds in NETWORK_RESOURCES.items():
            if name == "containerapps":
                continue
            passed = module(self.main, name)["properties"]["parameters"]
            nested = module_template(self.main, name)
            public = evaluate(passed["allowPublicNetworkAccess"], demo, self.main["variables"])[
                "value"
            ]
            self.assertIs(public, False, name)
            for kind, properties in kinds.items():
                item = resource(nested, kind)
                for prop in properties:
                    self.assertEqual(
                        evaluate(
                            item["properties"][prop],
                            {"allowPublicNetworkAccess": public, "allowPublicQueries": False},
                            {},
                        ),
                        "Disabled",
                        f"{name}.{prop}",
                    )
        self.assertEqual(
            resource(module_template(self.main, "sql"), "Microsoft.Sql/servers")["properties"][
                "publicNetworkAccess"
            ],
            "Disabled",
        )
        for item in self.main["resources"]:
            if item["type"] != "Microsoft.Resources/deployments" or item["name"] == "containerapps":
                continue
            passed = item["properties"]["parameters"]
            for key in ("name", "prefix"):
                if key not in passed:
                    continue
                # Stable fixture avoids evaluating Azure's resourceGroup()/uniqueString().
                variables = {**self.main["variables"], "unique": "fixed"}
                self.assertEqual(
                    evaluate(passed[key], demo, variables),
                    evaluate(passed[key], {**demo, "demoDirectIngress": False}, variables),
                    f"{item['name']}.{key}",
                )
        passed = module(self.main, "containerapps")["properties"]["parameters"]
        for name in ("identityIds", "identityClientIds"):
            output = "ids" if name == "identityIds" else "clientIds"
            self.assertEqual(
                passed[name]["value"],
                f"[reference(resourceId('Microsoft.Resources/deployments', 'identity'), "
                f"'2025-04-01').outputs.{output}.value]",
            )
        self.assert_endpoint_controls(self.main)
        self.assert_key_controls(self.main)

    def test_demo_names_are_workload_only_and_reuse_existing_uamis(self) -> None:
        apps = module_template(self.main, "containerapps")
        naming = module(self.main, "containerapps")["properties"]["parameters"]["prefix"]
        items = [
            r
            for r in resources(apps)
            if r["type"]
            in (
                "Microsoft.App/managedEnvironments",
                "Microsoft.App/containerApps",
                "Microsoft.App/jobs",
            )
        ]
        original = {
            "cae-forward-dev",
            "ca-forward-dev-api",
            "ca-forward-dev-agents",
            "job-forward-dev-auth-renewal",
            "job-forward-dev-orchestrator",
            "job-forward-dev-ledger-verify",
            "job-forward-dev-rank-publish",
            "job-forward-dev-import",
        }
        expected = {
            "cae-forward-dev-demo",
            "ca-forward-dev-demo-api",
            "ca-forward-dev-demo-agents",
            "job-forward-dev-demo-auth",
            "job-forward-dev-demo-orch",
            "job-forward-dev-demo-audit",
            "job-forward-dev-demo-rank",
            "job-forward-dev-demo-load",
        }
        for demo in (False, True):
            values = {**self.defaults, "demoDirectIngress": demo}
            prefix = evaluate(naming, values, self.main["variables"])["value"]
            nested = {
                "prefix": prefix,
                "demoDirectIngress": demo,
                "identityIds": SimpleNamespace(
                    api="existing-api",
                    agents="existing-agents",
                    orchestrator="existing-orchestrator",
                    import_="existing-import",
                    internal="existing-internal",
                ),
                "tokenMaintenanceIdentityId": "existing-token-maintenance",
            }
            actual = {evaluate(item["name"], nested, {}) for item in items}
            self.assertEqual(actual, expected if demo else original)
            for item in items:
                if "identity" not in item:
                    continue
                identity = item["identity"]
                self.assertEqual(identity["type"], "UserAssigned")
                keys = [
                    evaluate(key.replace(".import", ".import_"), nested, {})
                    for key in identity["userAssignedIdentities"]
                ]
                role = item["properties"]["template"]["containers"][0]["name"]
                expected_role = {
                    "auth-renewal": "token-maintenance",
                    "ledger-verify": "internal",
                    "ranking-publish": "internal",
                }.get(role, role)
                self.assertEqual(keys, ["existing-" + expected_role])

    def test_demo_names_fit_platform_bounds_and_ledger_alerts_match(self) -> None:
        apps = module_template(self.main, "containerapps")
        naming = module(self.main, "containerapps")["properties"]["parameters"]["prefix"]
        jobs = [item for item in apps["resources"] if item["type"] == "Microsoft.App/jobs"]
        for workload, environment in product(
            ("abc", "forward", "cutover", "abcdefghij"), ("dev", "test", "pilot")
        ):
            with self.subTest(workload=workload, environment=environment):
                values = {
                    **self.defaults,
                    "workload": workload,
                    "environmentName": environment,
                    "demoDirectIngress": True,
                }
                prefix = evaluate(naming, values, self.main["variables"])["value"]
                nested = {"prefix": prefix, "demoDirectIngress": True}
                names = [evaluate(job["name"], nested, {}) for job in jobs]
                self.assertEqual(len(set(names)), 5)
                for name in names:
                    self.assertLess(len(name), 32, name)
                    self.assertRegex(name, r"^[a-z][a-z0-9-]*[a-z0-9]$")
                    self.assertIn("-demo-", name)
                ledger_name = evaluate(
                    self.main["variables"]["ledgerJobName"], values, self.main["variables"]
                )
                self.assertIn(ledger_name, names)
                for item in self.main["resources"]:
                    if item["type"] == "Microsoft.Insights/scheduledQueryRules" and (
                        "ledger-" in item["name"]
                    ):
                        query = item["properties"]["criteria"]["allOf"][0]["query"]
                        self.assertIn(
                            f'JobName startswith "{ledger_name}"',
                            evaluate(query, values, self.main["variables"]),
                        )

    def test_demo_subnet_and_https_nsg_are_conditional_and_non_overlapping(self) -> None:
        template = module_template(self.main, "network")
        passed = module(self.main, "network")["properties"]["parameters"]
        self.assertEqual(
            passed["demoDirectIngress"], {"value": "[parameters('demoDirectIngress')]"}
        )
        defaults = {
            name: spec["defaultValue"]
            for name, spec in template["parameters"].items()
            if "defaultValue" in spec
        }
        defaults["prefix"] = "forward-dev"
        vnet = resource(template, "Microsoft.Network/virtualNetworks")
        demo_nsg = next(r for r in template["resources"] if "-aca-demo" in r["name"])
        before = evaluate(
            vnet["properties"]["subnets"], {**defaults, "demoDirectIngress": False}, {}
        )
        after = evaluate(vnet["properties"]["subnets"], {**defaults, "demoDirectIngress": True}, {})
        self.assertEqual([subnet["name"] for subnet in before], ["snet-aca", "snet-pe"])
        self.assertEqual(after[:2], before)
        self.assertEqual(
            [subnet["name"] for subnet in after], ["snet-aca", "snet-pe", "snet-aca-demo"]
        )
        demo_subnet = after[2]["properties"]
        self.assertEqual(demo_subnet["addressPrefix"], "10.40.6.0/23")
        for old in before:
            self.assertFalse(
                IPv4Network(demo_subnet["addressPrefix"]).overlaps(
                    IPv4Network(old["properties"]["addressPrefix"])
                )
            )
        self.assertTrue(
            IPv4Network(demo_subnet["addressPrefix"]).subnet_of(
                IPv4Network(defaults["vnetAddressPrefix"])
            )
        )
        self.assertEqual(
            demo_subnet["delegations"][0]["properties"]["serviceName"], "Microsoft.App/environments"
        )
        self.assertTrue(
            demo_subnet["networkSecurityGroup"]["id"].endswith("/nsg-forward-dev-aca-demo")
        )
        rules = demo_nsg["properties"]["securityRules"]
        self.assertEqual(
            [rule["properties"]["sourceAddressPrefix"] for rule in rules],
            ["Internet", "VirtualNetwork"],
        )
        internet = [
            rule["properties"]
            for rule in rules
            if rule["properties"]["sourceAddressPrefix"] == "Internet"
        ]
        self.assertEqual(len(internet), 1)
        self.assertEqual(
            {
                key: internet[0][key]
                for key in ("direction", "access", "protocol", "destinationPortRange")
            },
            {
                "direction": "Inbound",
                "access": "Allow",
                "protocol": "Tcp",
                "destinationPortRange": "443",
            },
        )
        for demo in (False, True):
            values = {**defaults, "demoDirectIngress": demo}
            self.assertEqual(evaluate(demo_nsg["condition"], values, {}), demo)
            output = evaluate(template["outputs"]["demoAcaSubnetId"]["value"], values, {})
            self.assertEqual(output.endswith("/vnet-forward-dev/snet-aca-demo"), demo)
        old_nsg = next(
            r
            for r in template["resources"]
            if r["name"] == "[format('nsg-{0}-aca', parameters('prefix'))]"
        )
        self.assertNotIn("condition", old_nsg)
        self.assertEqual(
            [
                r["properties"]["sourceAddressPrefix"]
                for r in old_nsg["properties"]["securityRules"]
            ],
            ["AzureFrontDoor.Backend", "VirtualNetwork"],
        )
        subnet_input = module(self.main, "containerapps")["properties"]["parameters"][
            "infrastructureSubnetId"
        ]
        if isinstance(subnet_input, dict):
            subnet_input = "[createObject('value', " + subnet_input["value"][1:-1] + ")]"
        for demo in (False, True):
            expression = subnet_input
            for output in ("acaSubnetId", "demoAcaSubnetId"):
                expression = expression.replace(
                    "reference(resourceId('Microsoft.Resources/deployments', 'network'), "
                    f"'2025-04-01').outputs.{output}.value",
                    f"parameters('{output}')",
                )
            self.assertEqual(
                evaluate(
                    expression,
                    {
                        "demoDirectIngress": demo,
                        "acaSubnetId": "old-subnet",
                        "demoAcaSubnetId": "demo-subnet",
                    },
                    {},
                )["value"],
                "demo-subnet" if demo else "old-subnet",
            )

    def assert_background_staging_controls(self, main: dict) -> None:
        module_resource = module(main, "containerapps")
        passed = module_resource["properties"]["parameters"]
        template = module_resource["properties"]["template"]
        self.assertEqual(
            passed["deployBackgroundWorkloads"],
            {"value": "[parameters('deployBackgroundWorkloads')]"},
        )
        self.assertIs(template["parameters"]["deployBackgroundWorkloads"]["defaultValue"], True)
        consumers = [
            item
            for item in resources(template)
            if item["type"] in ("Microsoft.App/containerApps", "Microsoft.App/jobs")
        ]
        self.assertEqual(len(consumers), 7)
        for demo, apps, env_only, background, maintenance in product((False, True), repeat=5):
            values = {
                **self.defaults,
                "demoDirectIngress": demo,
                "deployApplications": apps,
                "deployEnvironmentOnly": env_only,
                "deployBackgroundWorkloads": background,
            }
            nested = {
                "deployWorkloads": evaluate(passed["deployWorkloads"], values, main["variables"])[
                    "value"
                ],
                "deployBackgroundWorkloads": evaluate(
                    passed["deployBackgroundWorkloads"], values, main["variables"]
                )["value"],
                "tokenMaintenanceIdentityId": "existing-token-maintenance" if maintenance else "",
                "prefix": "fixture",
                "demoDirectIngress": demo,
                "rankingArchiveContainer": "ranking-archive",
            }
            self.assertEqual(
                evaluate(module_resource["condition"], values, main["variables"]), apps or env_only
            )
            for item in consumers:
                name = evaluate(item["name"], nested, {})
                expected = apps and (name.endswith("-api") or background)
                if item["properties"]["template"]["containers"][0]["name"] == "auth-renewal":
                    expected = expected and maintenance
                self.assertEqual(
                    evaluate(item["condition"], nested, template["variables"]), expected, name
                )
            job = evaluate(template["outputs"]["ledgerVerifyJobName"]["value"], nested, {})
            expected_job = "job-fixture-audit" if demo else "job-fixture-ledger-verify"
            self.assertEqual(job, expected_job if apps and background else "")
            for alert in main["resources"]:
                if (
                    alert["type"] == "Microsoft.Insights/scheduledQueryRules"
                    and "ledger-" in alert["name"]
                ):
                    self.assertEqual(
                        evaluate(alert["condition"], values, main["variables"]), apps and background
                    )

    def test_api_only_staging_omits_all_background_consumers(self) -> None:
        self.assert_background_staging_controls(self.main)

    def test_staging_rejects_background_condition_bypass_mutations(self) -> None:
        template = module_template(self.main, "containerapps")
        for item in template["resources"]:
            if (
                item["type"] not in ("Microsoft.App/jobs", "Microsoft.App/containerApps")
                or "-api" in item["name"]
            ):
                continue
            with self.subTest(resource=item["name"]):
                mutated = deepcopy(self.main)
                target = next(
                    r
                    for r in module_template(mutated, "containerapps")["resources"]
                    if r["name"] == item["name"]
                )
                target["condition"] = "[parameters('deployWorkloads')]"
                self.assert_mutation_rejected(self.assert_background_staging_controls, mutated)

    def test_bearer_only_keeps_validation_and_omits_browser_secret(self) -> None:
        template = module_template(self.main, "containerapps")
        self.assertEqual(
            template["parameters"]["entraClientSecretName"]["defaultValue"], "entra-client-secret"
        )
        apps = module(self.main, "containerapps")["properties"]["parameters"]
        self.assertEqual(
            apps["entraClientSecretName"]["value"], "[parameters('entraClientSecretName')]"
        )
        auth = resource(template, "Microsoft.App/containerApps/authConfigs")
        properties = auth["properties"]
        self.assertEqual(
            properties["globalValidation"]["unauthenticatedClientAction"],
            "[if(parameters('entraBearerOnly'), 'Return401', 'RedirectToLoginPage')]",
        )
        aad = properties["identityProviders"]["azureActiveDirectory"]
        self.assertIn("tenant().tenantId", aad["registration"]["openIdIssuer"])
        self.assertEqual(
            aad["registration"]["clientSecretSettingName"],
            "[if(parameters('entraBearerOnly'), null(), parameters('entraClientSecretName'))]",
        )
        self.assertIn("parameters('entraClientId')", aad["validation"]["allowedAudiences"])
        api = resource(template, "Microsoft.App/containerApps")
        self.assertIn(
            "not(parameters('entraBearerOnly'))", api["properties"]["configuration"]["secrets"]
        )
        self.assertIn(
            "parameters('entraClientSecretName')", api["properties"]["configuration"]["secrets"]
        )

    def test_existing_stack_edge_is_additive_and_single_origin(self) -> None:
        template = compile_bicep("public-edge-existing.bicep")
        self.assertEqual(
            {item["name"] for item in template["resources"]},
            {"edge-existing-guard", "edge-existing-auth", "public-edge-existing"},
        )
        guards = module(template, "edge-existing-guard")["properties"]
        private_guard = json.dumps(guards["parameters"]["privateEnvironment"])
        auth_guard = json.dumps(guards["parameters"]["authenticatedOrigin"])
        self.assertIn("'Disabled'", private_guard)
        self.assertIn(".internal", private_guard)
        self.assertIn("managedEnvironmentId", auth_guard)
        self.assertIn("platform.enabled", auth_guard)
        self.assertFalse(template["parameters"]["entraBearerOnly"]["defaultValue"])
        auth_template = module_template(template, "edge-existing-auth")
        browser_auth = resource(auth_template, "Microsoft.App/containerApps/authConfigs")
        self.assertIn("RedirectToLoginPage", browser_auth["properties"])
        for setting in ("'Custom'", "'X-Forwarded-Host'", "'X-Forwarded-Proto'"):
            self.assertIn(setting, browser_auth["properties"])
        self.assertNotIn("'Standard'", browser_auth["properties"])
        edge = module_template(template, "public-edge-existing")
        origins = [
            r for r in resources(edge) if r["type"] == "Microsoft.Cdn/profiles/originGroups/origins"
        ]
        self.assertEqual(len(origins), 1)
        origin = origins[0]["properties"]
        self.assertEqual(origin["hostName"], origin["originHostHeader"])
        self.assertTrue(origin["enforceCertificateNameCheck"])
        self.assertEqual(origin["sharedPrivateLinkResource"]["groupId"], "managedEnvironments")
        route = resource(edge, "Microsoft.Cdn/profiles/afdEndpoints/routes")["properties"]
        self.assertEqual(route["patternsToMatch"], ["/*"])
        self.assertEqual(route["supportedProtocols"], ["Https"])
        self.assertNotIn("cacheConfiguration", route)
        self.assertNotIn("ruleSets", route)
        probe = resource(edge, "Microsoft.Cdn/profiles/originGroups")["properties"][
            "healthProbeSettings"
        ]
        self.assertEqual((probe["probePath"], probe["probeRequestType"]), ("/healthz", "GET"))
        waf = resource(edge, "Microsoft.Network/FrontDoorWebApplicationFirewallPolicies")
        self.assertEqual(waf["properties"]["policySettings"]["mode"], "[parameters('wafMode')]")
        self.assertEqual(
            module(template, "public-edge-existing")["properties"]["parameters"]["wafMode"][
                "value"
            ],
            "Prevention",
        )

    def test_edge_auth_trusts_only_front_door_overwritten_headers(self) -> None:
        template = module_template(self.main, "containerapps")
        auth = resource(template, "Microsoft.App/containerApps/authConfigs")
        expression = auth["properties"]["httpSettings"]["forwardProxy"]
        for behind_edge, expected in (
            (False, {"convention": "NoProxy"}),
            (
                True,
                {
                    "convention": "Custom",
                    "customHostHeaderName": "X-Forwarded-Host",
                    "customProtoHeaderName": "X-Forwarded-Proto",
                },
            ),
        ):
            self.assertEqual(evaluate(expression, {"behindPublicEdge": behind_edge}, {}), expected)

    def assert_existing_edge_client_guard(self, template: dict) -> None:
        guard = module(template, "edge-existing-guard")
        definition = module_template(template, "edge-existing-guard")["parameters"][
            "registeredClient"
        ]
        self.assertEqual(definition["minLength"], 1)
        self.assertIn("python3 infra/scripts/setup-entra.py", definition["metadata"]["description"])
        self.assertIn("edge-existing-guard", module(template, "edge-existing-auth")["dependsOn"][0])
        self.assertIn(
            "edge-existing-auth", module(template, "public-edge-existing")["dependsOn"][0]
        )
        expression = guard["properties"]["parameters"]["registeredClient"]
        client_read = (
            "coalesce(tryGet(reference(resourceId('Microsoft.App/containerApps/authConfigs', "
            "parameters('apiName'), 'current'), '2025-07-01')"
            ".identityProviders.azureActiveDirectory.registration, 'clientId'), '')"
        )
        self.assertIn(client_read, expression)
        expression = expression.replace(client_read, "coalesce(parameters('clientId'), '')")
        valid = "01234567-89ab-cdef-0123-456789abcdef"
        cases: tuple[tuple[str | None, bool], ...] = (
            (None, False),
            ("", False),
            ("systemAssignedIdentity", False),
            ("not-an-application", False),
            (valid, True),
            (valid.upper(), True),
            (valid.replace("-", ""), False),
            ("{" + valid + "}", False),
            (" " + valid[1:], False),
            (valid[:-1] + "g", False),
            (valid[:-1] + "-", False),
            (valid.replace("-", "_"), False),
            (valid[:7] + "-" + valid[8:9] + valid[10:], False),
            (valid + "0", False),
            (valid[:-1], False),
        )
        cases += tuple(
            (valid[:index] + valid[index + 1] + "-" + valid[index + 2 :], False)
            for index in (8, 13, 18, 23)
        )
        for client_id, accepted in cases:
            value = evaluate(expression, {"clientId": client_id}, {})["value"]
            self.assertEqual(len(value) >= definition["minLength"], accepted, repr(client_id))

    def test_existing_edge_requires_uuid_before_auth_or_edge_write(self) -> None:
        self.assert_existing_edge_client_guard(compile_bicep("public-edge-existing.bicep"))

    def test_existing_edge_client_guard_mutations_are_rejected(self) -> None:
        template = compile_bicep("public-edge-existing.bicep")
        for mutation in ("nonempty-only", "always-ok", "constraint-removed", "auth-unordered"):
            with self.subTest(mutation=mutation):
                mutated = deepcopy(template)
                guard = module(mutated, "edge-existing-guard")
                if mutation == "nonempty-only":
                    expression = guard["properties"]["parameters"]["registeredClient"]
                    client = re.search(r"coalesce\(tryGet\(.*?'clientId'\), ''\)", expression)
                    self.assertIsNotNone(client)
                    assert client is not None
                    guard["properties"]["parameters"]["registeredClient"] = (
                        f"[if(not(empty({client.group()})), "
                        "createObject('value', 'ok'), createObject('value', ''))]"
                    )
                elif mutation == "always-ok":
                    guard["properties"]["parameters"]["registeredClient"] = {"value": "ok"}
                elif mutation == "constraint-removed":
                    guard["properties"]["template"]["parameters"]["registeredClient"][
                        "minLength"
                    ] = 0
                else:
                    module(mutated, "edge-existing-auth")["dependsOn"] = ["unrelated"]
                self.assert_mutation_rejected(self.assert_existing_edge_client_guard, mutated)

    def test_bearer_only_guard_requires_identified_audience(self) -> None:
        guard = module(self.main, "parameter-guard")["properties"]["parameters"]
        expression = guard["bearerOnlyRequiresAudience"]
        for overrides, expected in (
            ({"entraBearerOnly": True}, ""),
            ({"entraBearerOnly": True, "entraClientId": "audience"}, "ok"),
            (
                {
                    "entraBearerOnly": True,
                    "entraClientId": "audience",
                    "enableEntraTokenStore": True,
                },
                "",
            ),
            ({"entraBearerOnly": False}, "ok"),
        ):
            self.assertEqual(
                evaluate(expression, {**self.defaults, **overrides}, self.main["variables"])[
                    "value"
                ],
                expected,
            )

    def test_no_keys_or_sql_logins(self) -> None:
        self.assert_key_controls(self.main)

    def assert_key_controls(self, template: dict) -> None:
        text = json.dumps(template).lower()
        for function in FORBIDDEN_KEY_FUNCTIONS:
            self.assertNotIn(function.lower(), text)
        by_type: dict[str, list[dict]] = {}
        for resource in resources(template):
            by_type.setdefault(resource["type"], []).append(resource.get("properties", {}))
        for props in by_type["Microsoft.Storage/storageAccounts"]:
            self.assertIs(props.get("allowSharedKeyAccess"), False)
            self.assertIs(props.get("allowBlobPublicAccess"), False)
        for props in by_type["Microsoft.ContainerRegistry/registries"]:
            self.assertIs(props.get("adminUserEnabled"), False)
        for props in by_type["Microsoft.CognitiveServices/accounts"]:
            self.assertIs(props.get("disableLocalAuth"), True)
        for props in by_type["Microsoft.Insights/components"]:
            self.assertIs(props.get("DisableLocalAuth"), True)
        for props in by_type["Microsoft.Devices/IotHubs"]:
            self.assertIs(props.get("disableLocalAuth"), True)
            self.assertIs(props.get("disableModuleSAS"), True)
        for props in by_type["Microsoft.OperationalInsights/workspaces"]:
            self.assertIs(props.get("features", {}).get("disableLocalAuth"), True)

    def test_sql_is_entra_only(self) -> None:
        self.assert_sql_controls(self.main)

    def assert_sql_controls(self, template: dict) -> None:
        servers = [
            r["properties"] for r in resources(template) if r["type"] == "Microsoft.Sql/servers"
        ]
        self.assertTrue(servers)
        for props in servers:
            self.assertIs(props.get("administrators", {}).get("azureADOnlyAuthentication"), True)
            self.assertNotIn("administratorLogin", props)
            self.assertNotIn("administratorLoginPassword", props)

    def test_key_vault_purge_protection_follows_profile(self) -> None:
        self.assert_purge_controls(self.main)

    def assert_purge_controls(self, template: dict) -> None:
        vaults = [
            r["properties"] for r in resources(template) if r["type"] == "Microsoft.KeyVault/vaults"
        ]
        self.assertTrue(vaults)
        for props in vaults:
            self.assertEqual(
                props.get("enablePurgeProtection"),
                "[if(parameters('purgeProtection'), true(), null())]",
            )
            self.assertIs(props.get("enableRbacAuthorization"), True)
            self.assertIs(props.get("enableSoftDelete"), True)
            self.assertEqual(
                props.get("softDeleteRetentionInDays"), "[if(parameters('purgeProtection'), 90, 7)]"
            )
        keyvault = module(template, "keyvault")
        self.assertEqual(
            keyvault["properties"]["parameters"].get("purgeProtection"),
            {"value": "[variables('purgeProtection')]"},
        )

    def test_audit_containers_have_immutability_policies(self) -> None:
        self.assert_retention_controls(self.main)

    def assert_retention_controls(self, template: dict) -> None:
        from zava_forward.core import ledger_digest_blob as core_digest

        storage = module_template(template, "storage")
        policies = [
            r
            for r in resources(storage)
            if r["type"].endswith("/immutabilityPolicies") and "ranking-archive" not in r["name"]
        ]
        self.assertEqual(len(policies), 2)
        names = {}
        for policy in policies:
            name = evaluate(policy["name"], {"name": "fixture"}, storage["variables"])
            names[name] = policy
        for container, param, append in (
            ("audit-archive", "auditImmutabilityDays", True),
            ("ledger-digests", "ledgerDigestImmutabilityDays", False),
        ):
            name = f"fixture/default/{container}/default"
            self.assertIn(name, names, f"missing policy on {container}")
            if container == "audit-archive":
                self.assertNotIn("condition", names[name])
            else:
                self.assertEqual(
                    names[name].get("condition"),
                    "[parameters('ledgerDigestImmutableStorage')]",
                )
                self.assertIs(
                    evaluate(
                        names[name]["condition"],
                        {"ledgerDigestImmutableStorage": True},
                        storage["variables"],
                    ),
                    True,
                )
                self.assertIs(
                    evaluate(
                        names[name]["condition"],
                        {"ledgerDigestImmutableStorage": False},
                        storage["variables"],
                    ),
                    False,
                )
            props = names[name]["properties"]
            self.assertEqual(
                props.get("immutabilityPeriodSinceCreationInDays"), f"[parameters('{param}')]"
            )
            self.assertIs(props.get("allowProtectedAppendWrites"), append)
            self.assertNotIn("allowProtectedAppendWritesAll", props)
            self.assertNotIn("state", props)
            spec = storage["parameters"][param]
            self.assertGreaterEqual(spec.get("minValue", 0), 1, param)
            self.assertGreaterEqual(spec["defaultValue"], spec["minValue"], param)

        storage_immutable_spec = storage["parameters"]["ledgerDigestImmutableStorage"]
        self.assertEqual(storage_immutable_spec.get("type"), "bool")
        self.assertIs(storage_immutable_spec.get("defaultValue"), True)
        main_immutable_spec = template["parameters"]["ledgerDigestImmutableStorage"]
        self.assertEqual(main_immutable_spec.get("type"), "bool")
        self.assertIs(main_immutable_spec.get("defaultValue"), True)
        self.assertEqual(
            module(template, "storage")["properties"]["parameters"]["ledgerDigestImmutableStorage"],
            {"value": "[parameters('ledgerDigestImmutableStorage')]"},
        )

        main_digest_spec = template["parameters"]["ledgerDigestImmutabilityDays"]
        self.assertEqual(main_digest_spec.get("type"), "int")
        self.assertGreaterEqual(main_digest_spec.get("minValue", 0), 1)
        self.assertGreaterEqual(
            main_digest_spec["defaultValue"], max(365, main_digest_spec["minValue"])
        )
        self.assertEqual(
            module(template, "storage")["properties"]["parameters"]["ledgerDigestImmutabilityDays"],
            {"value": "[parameters('ledgerDigestImmutabilityDays')]"},
        )
        digest_container = evaluate(
            storage["outputs"]["ledgerDigestContainer"]["value"], {}, storage["variables"]
        )
        self.assertEqual(digest_container, core_digest.DEFAULT_CONTAINER)
        self.assertEqual(
            module(template, "containerapps")["properties"]["parameters"]["ledgerDigestContainer"][
                "value"
            ],
            "[reference(resourceId('Microsoft.Resources/deployments', 'storage'), "
            "'2025-04-01').outputs.ledgerDigestContainer.value]",
        )

        containers_list = evaluate(storage["variables"]["containers"], {}, storage["variables"])
        self.assertIn(core_digest.DEFAULT_CONTAINER, containers_list)
        container_copy = next(
            r
            for r in resources(storage)
            if r["type"] == "Microsoft.Storage/storageAccounts/blobServices/containers"
            and "copy" in r
        )
        digest_container_props: dict | None = None
        for idx, container_name in enumerate(containers_list):
            evaluated_container_props = evaluate(
                container_copy["properties"],
                {"ledgerDigestImmutableStorage": True},
                storage["variables"],
                {"copyIndex": lambda *_, i=idx: i},
            )
            if container_name == core_digest.DEFAULT_CONTAINER:
                self.assertEqual(
                    evaluated_container_props,
                    {
                        "publicAccess": "None",
                        "immutableStorageWithVersioning": {"enabled": True},
                    },
                )
                digest_container_props = evaluated_container_props
                disabled_container_props = evaluate(
                    container_copy["properties"],
                    {"ledgerDigestImmutableStorage": False},
                    storage["variables"],
                    {"copyIndex": lambda *_, i=idx: i},
                )
                self.assertEqual(
                    disabled_container_props,
                    {"publicAccess": "None", "immutableStorageWithVersioning": None},
                )
            else:
                self.assertEqual(
                    evaluated_container_props,
                    {"publicAccess": "None", "immutableStorageWithVersioning": None},
                )
        self.assertIsNotNone(digest_container_props)

        lifecycle = next(
            r
            for r in resources(storage)
            if r["type"] == "Microsoft.Storage/storageAccounts/managementPolicies"
        )
        rules = lifecycle["properties"]["policy"]["rules"]
        self.assertGreaterEqual(len(rules), 1)
        lifecycle_prefixes: list[str] = []
        for rule in rules:
            prefixes = rule["definition"]["filters"].get("prefixMatch", [])
            self.assertGreaterEqual(len(prefixes), 1)
            lifecycle_prefixes.extend(prefixes)

        evaluated_digest_props = evaluate(
            names[f"fixture/default/{core_digest.DEFAULT_CONTAINER}/default"]["properties"],
            {"ledgerDigestImmutabilityDays": main_digest_spec["defaultValue"]},
            storage["variables"],
        )
        report = core_digest.verify_container_retention_lock(
            evaluated_digest_props,
            container_properties=digest_container_props,
            lifecycle_prefixes=lifecycle_prefixes,
            container_name=digest_container,
            require_locked=False,
            require_immutable_versioning=True,
            min_retention_days=main_digest_spec["defaultValue"],
        )
        self.assertTrue(report["intact"], report["problems"])
        self.assertFalse(report["locked"])
        self.assertEqual(report["immutability_policy_state"], "Unlocked")
        self.assertEqual(report["retention_days"], main_digest_spec["defaultValue"])

    def test_ranking_archive_blob_wiring_is_opt_in_private_and_matches_the_provider(self) -> None:
        provider = (
            Path(__file__).resolve().parents[2]
            / "src/core/src/zava_forward/core/ranking_archive_blob.py"
        ).read_text(encoding="utf-8")
        selector = re.search(r'^SELECTOR = "(\w+)"', provider, re.MULTILINE)
        container_var = re.search(r'^CONTAINER_VAR = "(\w+)"', provider, re.MULTILINE)
        self.assertTrue(selector and container_var)
        storage = module_template(self.main, "storage")
        apps = module_template(self.main, "containerapps")
        for template, flag in (
            (self.main, "enableRankingArchiveBlob"),
            (storage, "enableRankingArchive"),
        ):
            self.assertIs(template["parameters"][flag]["defaultValue"], False)
        for template, name in (
            (self.main, "rankingArchiveImmutabilityDays"),
            (storage, "rankingArchiveImmutabilityDays"),
        ):
            self.assertEqual(template["parameters"][name]["defaultValue"], 0)
            self.assertEqual(template["parameters"][name]["minValue"], 0)
        self.assertEqual(apps["parameters"]["rankingArchiveContainer"]["defaultValue"], "")
        main_args = module(self.main, "storage")["properties"]["parameters"]
        self.assertEqual(
            main_args["enableRankingArchive"], {"value": "[parameters('enableRankingArchiveBlob')]"}
        )
        self.assertEqual(
            module(self.main, "containerapps")["properties"]["parameters"][
                "rankingArchiveContainer"
            ]["value"],
            "[reference(resourceId('Microsoft.Resources/deployments', 'storage'), "
            "'2025-04-01').outputs.rankingArchiveContainer.value]",
        )
        kind = "Microsoft.Storage/storageAccounts/blobServices/containers"
        by_name = {
            evaluate(r["name"], {"name": "fixture"}, storage["variables"]): r
            for r in resources(storage)
            if r["type"] == kind and "condition" in r
        }
        container = by_name["fixture/default/ranking-archive"]
        self.assertEqual(container["properties"], {"publicAccess": "None"})
        policy = next(
            r
            for r in resources(storage)
            if r["type"].endswith("/immutabilityPolicies")
            and "condition" in r
            and "ranking-archive" in r["name"]
        )
        self.assertEqual(policy["properties"].get("allowProtectedAppendWrites"), False)
        self.assertNotIn("state", policy["properties"])
        self.assertEqual(
            policy["properties"]["immutabilityPeriodSinceCreationInDays"],
            "[parameters('rankingArchiveImmutabilityDays')]",
        )
        output = storage["outputs"]["rankingArchiveContainer"]["value"]
        env = next(
            r
            for r in resources(apps)
            if r["type"] == "Microsoft.App/containerApps"
            and r["properties"]["template"]["containers"][0]["name"] == "api"
        )["properties"]["template"]["containers"][0]["env"]
        piece = re.search(r"if\(empty\(parameters\('rankingArchiveContainer'\)\).*?\)\)\)\)", env)
        self.assertIsNotNone(piece)
        self.assertEqual(env.count("ZF_RANKING"), 2)
        ranking_env = "[" + piece.group(0) + "]"
        for flag, days, container_on, policy_on in (
            (False, 0, False, False),
            (False, 30, False, False),
            (True, 0, True, False),
            (True, 30, True, True),
        ):
            with self.subTest(flag=flag, days=days):
                values = {
                    "enableRankingArchive": flag,
                    "rankingArchiveImmutabilityDays": days,
                }
                self.assertIs(
                    evaluate(container["condition"], values, storage["variables"]), container_on
                )
                self.assertIs(
                    evaluate(policy["condition"], values, storage["variables"]), policy_on
                )
                name = evaluate(output, values, storage["variables"])
                self.assertEqual(name, "ranking-archive" if flag else "")
                evaluated = evaluate(ranking_env, {"rankingArchiveContainer": name}, {})
                ranking = {e["name"]: e["value"] for e in evaluated}
                self.assertEqual(
                    ranking,
                    {selector.group(1): "azure-blob", container_var.group(1): "ranking-archive"}
                    if flag
                    else {},
                )
        text = json.dumps([container, policy, env])
        for forbidden in (
            "ZF_BLOB_SAS",
            "connectionString",
            "AccountKey",
            *FORBIDDEN_KEY_FUNCTIONS,
        ):
            self.assertNotIn(forbidden, text)
        self.assertIs(self.main["parameters"]["allowPublicNetworkAccess"]["defaultValue"], False)

    def test_ranking_publication_job_is_scheduled_only_with_the_blob_archive(self) -> None:
        apps = module_template(self.main, "containerapps")
        job = next(
            r
            for r in resources(apps)
            if r["type"] == "Microsoft.App/jobs"
            and r["properties"]["template"]["containers"][0]["name"] == "ranking-publish"
        )
        config = job["properties"]["configuration"]
        self.assertEqual(config["triggerType"], "Schedule")
        self.assertEqual(config["scheduleTriggerConfig"]["cronExpression"], "30 2 * * *")
        self.assertEqual(config["scheduleTriggerConfig"]["parallelism"], 1)
        container = job["properties"]["template"]["containers"][0]
        self.assertEqual(
            container["command"], ["python", "-m", "zava_forward.orchestrator.ranking_publish"]
        )
        env = container["env"]
        for fragment in (
            "'ZF_RANKING_ARCHIVE', 'value', 'azure-blob'",
            "'ZF_RANKING_BLOB_CONTAINER', 'value', parameters('rankingArchiveContainer')",
            "'ZF_STORE', 'value', 'mssql'",
            "'ZF_BLOB_CLIENT_ID'",
        ):
            self.assertIn(fragment, env)
        for forbidden in ("ZF_BLOB_SAS", "connectionString", "AccountKey", "--exercise"):
            self.assertNotIn(forbidden, json.dumps(job))
        base = {"deployWorkloads": True, "deployBackgroundWorkloads": True, "prefix": "fixture"}
        for container_name, workloads, background, expected in (
            ("ranking-archive", True, True, True),
            ("", True, True, False),
            ("ranking-archive", False, True, False),
            ("ranking-archive", True, False, False),
        ):
            with self.subTest(container=container_name, workloads=workloads, bg=background):
                values = {
                    **base,
                    "rankingArchiveContainer": container_name,
                    "deployWorkloads": workloads,
                    "deployBackgroundWorkloads": background,
                }
                self.assertIs(evaluate(job["condition"], values, apps["variables"]), expected)
        monitoring = module(self.main, "operational-monitoring")["properties"]["parameters"][
            "jobNames"
        ]
        self.assertIn("parameters('enableRankingArchiveBlob')", monitoring)
        self.assertIn("-rank-publish", monitoring)

    def test_pilot_ranking_archive_requires_a_configured_retention_duration(self) -> None:
        guard = "pilotRankingArchiveRequiresConfiguredRetention"
        expression = module(self.main, "parameter-guard")["properties"]["parameters"][guard]
        for environment, flag, days, ok in (
            ("pilot", True, 0, False),
            ("pilot", True, 1, True),
            ("pilot", False, 0, True),
            ("test", True, 0, True),
            ("dev", True, 0, True),
        ):
            with self.subTest(environment=environment, flag=flag, days=days):
                values = {
                    "environmentName": environment,
                    "enableRankingArchiveBlob": flag,
                    "rankingArchiveImmutabilityDays": days,
                }
                self.assertIs(
                    bool(evaluate(expression, values, self.main["variables"])["value"]), ok
                )

    def test_each_data_service_has_a_private_endpoint(self) -> None:
        self.assert_endpoint_controls(self.main)

    def assert_endpoint_controls(self, template: dict) -> None:
        for name, (kind, groups) in SERVICES.items():
            nested = module_template(template, name)
            endpoints = [
                r
                for r in nested["resources"]
                if r["type"] == "Microsoft.Resources/deployments"
                and "groupId" in r["properties"].get("parameters", {})
            ]
            self.assertEqual(len(endpoints), len(groups), name)
            self.assertEqual(
                {r["properties"]["parameters"]["groupId"]["value"] for r in endpoints},
                set(groups),
                name,
            )
            self.assertEqual(
                module(template, name)["properties"]["parameters"].get("peSubnetId"),
                {
                    "value": "[reference(resourceId('Microsoft.Resources/deployments', "
                    "'network'), '2025-04-01').outputs.peSubnetId.value]"
                },
                name,
            )
            for endpoint in endpoints:
                self.assertNotIn("condition", endpoint, name)
                params = endpoint["properties"]["parameters"]
                group = params["groupId"]["value"]
                target_kind = (
                    "Microsoft.EventHub/namespaces"
                    if name == "iothub" and group == "namespace"
                    else kind
                )
                target = resource(nested, target_kind)
                self.assertEqual(
                    params.get("targetResourceId"),
                    {"value": f"[resourceId('{target_kind}', {target['name'][1:-1]})]"},
                    name,
                )
                self.assertEqual(
                    params.get("subnetId"), {"value": "[parameters('peSubnetId')]"}, name
                )
                expected_zones = []
                for zone in groups[group]:
                    param, _, field = zone.partition(".")
                    expected_zones.append(f"[parameters('{param}'){'.' + field if field else ''}]")
                self.assertEqual(params.get("dnsZoneIds"), {"value": expected_zones}, name)
                pe_template = endpoint["properties"]["template"]
                pes = [
                    r
                    for r in resources(pe_template)
                    if r["type"] == "Microsoft.Network/privateEndpoints"
                ]
                self.assertEqual(len(pes), 1, name)
                self.assertNotIn("condition", pes[0], name)
                self.assertEqual(
                    pes[0]["properties"].get("subnet"), {"id": "[parameters('subnetId')]"}, name
                )
                connections = pes[0]["properties"].get("privateLinkServiceConnections", [])
                self.assertEqual(len(connections), 1, name)
                self.assertEqual(
                    connections[0]["properties"],
                    {
                        "privateLinkServiceId": "[parameters('targetResourceId')]",
                        "groupIds": ["[parameters('groupId')]"],
                    },
                    name,
                )
                dns = [
                    r
                    for r in resources(pe_template)
                    if r["type"] == "Microsoft.Network/privateEndpoints/privateDnsZoneGroups"
                ]
                self.assertEqual(len(dns), 1, name)
                self.assertNotIn("condition", dns[0], name)
                self.assertEqual(
                    evaluate(dns[0]["name"], {"name": "fixture"}, {}),
                    evaluate(pes[0]["name"], {"name": "fixture"}, {}) + "/default",
                    name,
                )
                self.assertEqual(
                    dns[0]["properties"].get("copy"),
                    [
                        {
                            "name": "privateDnsZoneConfigs",
                            "count": "[length(parameters('dnsZoneIds'))]",
                            "input": {
                                "name": "[format('zone{0}', copyIndex('privateDnsZoneConfigs'))]",
                                "properties": {
                                    "privateDnsZoneId": "[parameters('dnsZoneIds')"
                                    "[copyIndex('privateDnsZoneConfigs')]]"
                                },
                            },
                        }
                    ],
                    name,
                )

    def test_unsupported_parameter_combinations_are_rejected_with_a_named_check(self) -> None:
        self.assert_parameter_controls(self.main)

    def render_api_container(self, **overrides) -> dict:
        return render_api_container(self.main, **overrides)

    def test_public_simulation_lane_binding_is_default_off_guarded_and_keeps_accounting(
        self,
    ) -> None:
        apps = module_template(self.main, "containerapps")
        for template in (self.main, apps):
            self.assertIs(
                template["parameters"]["enablePublicSimulationLane"]["defaultValue"], False
            )
        self.assertEqual(
            module(self.main, "containerapps")["properties"]["parameters"][
                "enablePublicSimulationLane"
            ],
            {"value": "[parameters('enablePublicSimulationLane')]"},
        )
        sim_guards = {n for n in self.guard["parameters"] if n.startswith("publicSimulation")}
        self.assertEqual(len(sim_guards), 5)

        passed = module(self.main, "parameter-guard")["properties"]["parameters"]
        defaults = {
            k: v["defaultValue"] for k, v in self.main["parameters"].items() if "defaultValue" in v
        }

        def failures(**overrides) -> set[str]:
            values = {
                **defaults,
                "location": "uksouth",
                "sqlLocation": "offline-sql-region",
                "regionCheckReference": "synthetic-region-check",
                "quotaCheckReference": "synthetic-quota-check",
                **overrides,
            }
            return {
                name
                for name, arg in passed.items()
                if not evaluate(arg, values, self.main["variables"])["value"]
            }

        valid = {
            "enablePublicSimulationLane": True,
            "demoDirectIngress": True,
            "deploymentProfile": "development",
            "entraClientId": "synthetic-client",
            "apiImage": "registry.example/api:fixture",
        }
        self.assertEqual(failures(), set())
        self.assertEqual(failures(**valid), set())
        self.assertEqual(failures(**valid, apiMinReplicas=1), set())
        self.assertEqual(failures(**valid, enableApiAi=True), set())
        refusals: dict[str, tuple[dict[str, object], str]] = {
            "production": (
                {"deploymentProfile": "production"},
                "publicSimulationRequiresDirectDemo",
            ),
            "non-demo": ({"demoDirectIngress": False}, "publicSimulationRequiresDirectDemo"),
            "unauthenticated": (
                {"entraClientId": ""},
                "publicSimulationRequiresBrowserAuthentication",
            ),
            "bearer-only": (
                {"entraBearerOnly": True},
                "publicSimulationRequiresBrowserAuthentication",
            ),
            "no applications": (
                {"deployApplications": False},
                "publicSimulationRequiresApplications",
            ),
            "placeholder image": (
                {"apiImage": defaults["apiImage"]},
                "publicSimulationRequiresRealApiImage",
            ),
            "two replicas": ({"apiMinReplicas": 2}, "publicSimulationRequiresSingleReplica"),
            "four replicas": ({"apiMinReplicas": 4}, "publicSimulationRequiresSingleReplica"),
        }
        for label, (override, expected) in refusals.items():
            with self.subTest(label):
                self.assertIn(expected, failures(**{**valid, **override}))
                self.assertNotIn(
                    expected, failures(**{**valid, **override, "enablePublicSimulationLane": False})
                )

        off = self.render_api_container(enableApiAi=True)
        on = self.render_api_container(enablePublicSimulationLane=True, enableApiAi=True)
        off_container, on_container = off["containers"][0], on["containers"][0]
        self.assertIsNone(off_container["command"])
        self.assertEqual(off["scale"]["maxReplicas"], 4)
        self.assertFalse([e for e in off_container["env"] if e["name"].startswith("ZF_SIM_")])
        self.assertEqual(
            {k: v for k, v in on_container.items() if k not in ("command", "env")},
            {k: v for k, v in off_container.items() if k not in ("command", "env")},
        )
        self.assertEqual(
            {k: v for k, v in on["scale"].items() if k != "maxReplicas"},
            {k: v for k, v in off["scale"].items() if k != "maxReplicas"},
        )
        self.assertEqual(on["scale"]["maxReplicas"], 1)
        added = [e for e in on_container["env"] if e not in off_container["env"]]
        self.assertEqual(
            added,
            [
                {"name": "ZF_SIM_STORE", "value": "/state/public-simulation/store.sqlite"},
                {"name": "ZF_SIM_KEY_FILE", "value": "/state/public-simulation/hmac.key"},
            ],
        )
        self.assertEqual(len(on_container["env"]), len(off_container["env"]) + 2)
        env = {e["name"]: e.get("value") for e in on_container["env"]}
        self.assertEqual(env["ZF_STORE"], "mssql")
        self.assertIn("AI_ENDPOINT", env)
        self.assertFalse(env["ZF_SIM_STORE"].startswith("/state/mssql"))
        command = on_container["command"]
        self.assertEqual(command[:2], ["python", "-c"])
        self.assertEqual(len(command), 3)
        recipe = command[2]
        for literal in (env["ZF_SIM_STORE"], env["ZF_SIM_KEY_FILE"]):
            self.assertIn(f'"{literal}"', recipe)
        self.assertIn("os.path.lexists(store) and not os.path.lexists(key)", recipe)
        for forbidden in (
            "os.environ",
            "getenv",
            "urandom",
            "token_bytes",
            "secrets",
            "observe",
            "request",
        ):
            self.assertNotIn(forbidden, recipe)
        self.assertNotIn("listKeys", json.dumps(self.main))

    def assert_parameter_controls(self, template: dict) -> None:
        guard_parameters = self.guard["parameters"]
        defaults = {
            k: v["defaultValue"] for k, v in template["parameters"].items() if "defaultValue" in v
        }
        for name, spec in guard_parameters.items():
            self.assertEqual(spec["minLength"], 1, name)
            self.assertIn("Empty means", spec["metadata"]["description"], name)
        passed = module(template, "parameter-guard")["properties"]["parameters"]
        self.assertEqual(set(passed), set(guard_parameters))

        def failures(**overrides) -> set[str]:
            values = {
                **defaults,
                "location": "uksouth",
                "sqlLocation": "offline-sql-region",
                "regionCheckReference": "synthetic-region-check",
                "quotaCheckReference": "synthetic-quota-check",
                "entraTokenStoreReady": False,
                **overrides,
            }
            return {
                name
                for name, arg in passed.items()
                if not evaluate(arg, values, template["variables"])["value"]
            }

        self.assertEqual(failures(), set())
        self.assertEqual(defaults["entraCredentialStore"], "keyvault")
        self.assertEqual(
            failures(
                entraCredentialStore="app",
                demoDirectIngress=True,
                deploymentProfile="development",
                entraClientId="synthetic-client",
            ),
            {"appCredentialBlocksApplicationDeployment"},
        )
        self.assertEqual(
            failures(
                entraCredentialStore="app",
                demoDirectIngress=True,
                deploymentProfile="development",
                entraClientId="synthetic-client",
                deployApplications=False,
            ),
            set(),
        )
        self.assertEqual(failures(regionCheckReference=""), {"regionCheckMustBeRecorded"})
        self.assertEqual(failures(quotaCheckReference=""), {"quotaCheckMustBeRecorded"})
        self.assertEqual(
            failures(regionCheckReference="", quotaCheckReference=""),
            {"regionCheckMustBeRecorded", "quotaCheckMustBeRecorded"},
        )
        for name in ("location", "sqlLocation"):
            expected = {"deploymentLocationsMustBeSelected"}
            if name == "location":
                expected.add("primaryLocationMustBeUKSouth")
            self.assertEqual(failures(**{name: ""}), expected)
        self.assertEqual(
            failures(registryQuarantineEnabled=False),
            {"productionProfileRequiresRegistryQuarantine"},
        )
        self.assertEqual(
            failures(deploymentProfile="development", registryQuarantineEnabled=False), set()
        )
        self.assertEqual(
            module(template, "registry")["properties"]["parameters"]["quarantine"],
            {"value": "[parameters('registryQuarantineEnabled')]"},
        )
        self.assertEqual(
            failures(deploymentProfile="development", allowPublicNetworkAccess=True), set()
        )
        self.assertEqual(
            failures(allowPublicNetworkAccess=True), {"productionProfileForbidsPublicNetworkAccess"}
        )
        self.assertEqual(
            failures(keyVaultPurgeProtection=False),
            {"productionProfileRequiresKeyVaultPurgeProtection"},
        )
        self.assertEqual(
            failures(deploymentProfile="development", keyVaultPurgeProtection=False), set()
        )
        self.assertEqual(
            failures(ledgerDigestImmutableStorage=False),
            {"productionProfileRequiresImmutableLedgerDigests"},
        )
        self.assertEqual(
            failures(ledgerDigestRequireRetentionLock=False),
            {"productionProfileRequiresImmutableLedgerDigests"},
        )
        self.assertEqual(
            failures(
                ledgerDigestImmutableStorage=False,
                ledgerDigestRequireRetentionLock=False,
            ),
            {"productionProfileRequiresImmutableLedgerDigests"},
        )
        self.assertEqual(
            failures(
                deploymentProfile="development",
                ledgerDigestImmutableStorage=False,
                ledgerDigestRequireRetentionLock=False,
            ),
            set(),
        )
        self.assertEqual(
            failures(evidenceStore="sharepoint", sharePointSiteId=""),
            {"sharePointEvidenceStoreRequiresSiteId"},
        )
        self.assertEqual(failures(evidenceStore="sharepoint", sharePointSiteId="site"), set())
        self.assertEqual(
            failures(entraTokenStoreReady=True, enableEntraTokenStore=False),
            {"tokenStoreReadyRequiresTokenStore"},
        )
        self.assertEqual(
            failures(entraRoleMap={"a": "b"}, entraClientId=""),
            {"entraRoleMapRequiresEntraClientId"},
        )
        self.assertEqual(failures(entraRoleMap={"a": "b"}, entraClientId="id"), set())
        for profile, public, purge, quarantine in product(
            ("production", "development"), (False, True), (False, True), (False, True)
        ):
            expected = set()
            if profile == "production":
                if public:
                    expected.add("productionProfileForbidsPublicNetworkAccess")
                if not purge:
                    expected.add("productionProfileRequiresKeyVaultPurgeProtection")
                if not quarantine:
                    expected.add("productionProfileRequiresRegistryQuarantine")
            overrides = {
                "deploymentProfile": profile,
                "allowPublicNetworkAccess": public,
                "keyVaultPurgeProtection": purge,
                "registryQuarantineEnabled": quarantine,
            }
            self.assertEqual(failures(**overrides), expected, str(overrides))
            if not expected:
                self.assertEqual(
                    evaluate(
                        template["variables"]["publicAccess"],
                        {**defaults, **overrides},
                        template["variables"],
                    ),
                    profile == "development" and public,
                    str(overrides),
                )
                self.assertEqual(
                    evaluate(
                        template["variables"]["purgeProtection"],
                        {**defaults, **overrides},
                        template["variables"],
                    ),
                    profile == "production" or purge,
                    str(overrides),
                )
            edge_expected = expected | (
                {"publicEdgeRequiresProductionProfile"}
                if profile != "production" or public
                else set()
            )
            self.assertEqual(failures(**overrides, enablePublicEdge=True), edge_expected)
            pilot_expected = expected | (
                {"pilotRequiresProductionProfile"} if profile != "production" or public else set()
            )
            for environment, locks in product(("dev", "test", "pilot"), (False, True)):
                environment_expected = expected
                if environment == "pilot":
                    environment_expected = pilot_expected | (
                        set() if locks else {"pilotRequiresLocks"}
                    )
                self.assertEqual(
                    failures(**overrides, environmentName=environment, enableLocks=locks),
                    environment_expected,
                    str({**overrides, "environmentName": environment, "enableLocks": locks}),
                )
        self.assertEqual(
            failures(enablePublicEdge=True, deployApplications=False),
            {"publicEdgeRequiresApplications"},
        )
        guard = "serverlessAutoPauseDelayMustBeSupported"
        for tier, delay in product(("serverless", "provisioned"), (-1, 0, 14, 15, 10080, 10081)):
            valid = tier == "provisioned" or delay in (-1, 15, 10080)
            self.assertEqual(
                failures(sqlTier=tier, sqlAutoPauseDelayMinutes=delay),
                set() if valid else {guard},
                f"{tier} {delay}",
            )
        dtu_guard = "dtuTierRequiresDevelopmentProfile"
        self.assertEqual(failures(sqlTier="dtu"), {dtu_guard})
        self.assertEqual(failures(sqlTier="dtu", deploymentProfile="development"), set())
        self.assertEqual(
            failures(sqlTier="dtu", deploymentProfile="development", sqlAutoPauseDelayMinutes=0),
            set(),
        )

    def assert_mutation_rejected(self, assertion, mutated: dict) -> None:
        with self.assertRaises(AssertionError):
            assertion(mutated)

    def test_mutations_reject_missing_or_public_network_controls(self) -> None:
        for name, kinds in NETWORK_RESOURCES.items():
            for kind, properties in kinds.items():
                for prop, remove in product(properties, (False, True)):
                    with self.subTest(module=name, property=prop, remove=remove):
                        mutated = deepcopy(self.main)
                        props = resource(module_template(mutated, name), kind)["properties"]
                        if remove:
                            del props[prop]
                        else:
                            props[prop] = "Enabled"
                        self.assert_mutation_rejected(self.assert_network_controls, mutated)
            with self.subTest(module=name, forwarding="removed"):
                mutated = deepcopy(self.main)
                del module(mutated, name)["properties"]["parameters"]["allowPublicNetworkAccess"]
                self.assert_mutation_rejected(self.assert_network_controls, mutated)
        mutated = deepcopy(self.main)
        resource(module_template(mutated, "containerapps"), "Microsoft.App/managedEnvironments")[
            "properties"
        ]["vnetConfiguration"]["internal"] = False
        self.assert_mutation_rejected(self.assert_network_controls, mutated)
        for change in ("public", "missing", "firewall", "switch"):
            with self.subTest(sql=change):
                mutated = deepcopy(self.main)
                sql = module_template(mutated, "sql")
                props = resource(sql, "Microsoft.Sql/servers")["properties"]
                if change == "public":
                    props["publicNetworkAccess"] = "Enabled"
                elif change == "missing":
                    del props["publicNetworkAccess"]
                elif change == "switch":
                    sql["parameters"]["allowPublicNetworkAccess"] = {"type": "bool"}
                else:
                    sql["resources"].append(
                        {
                            "type": "Microsoft.Sql/servers/firewallRules",
                            "name": "mutated-firewall",
                        }
                    )
                self.assert_mutation_rejected(self.assert_network_controls, mutated)

    def test_mutations_reject_key_auth_and_key_functions(self) -> None:
        controls = [
            ("storage", "Microsoft.Storage/storageAccounts", "allowSharedKeyAccess", True),
            ("auth-token-store", "Microsoft.Storage/storageAccounts", "allowSharedKeyAccess", True),
            ("registry", "Microsoft.ContainerRegistry/registries", "adminUserEnabled", True),
            ("foundry", "Microsoft.CognitiveServices/accounts", "disableLocalAuth", False),
            ("monitoring", "Microsoft.Insights/components", "DisableLocalAuth", False),
            ("iothub", "Microsoft.Devices/IotHubs", "disableLocalAuth", False),
            ("iothub", "Microsoft.Devices/IotHubs", "disableModuleSAS", False),
        ]
        for name, kind, prop, value in controls:
            for remove in (False, True):
                with self.subTest(module=name, property=prop, remove=remove):
                    mutated = deepcopy(self.main)
                    props = resource(module_template(mutated, name), kind)["properties"]
                    if remove:
                        del props[prop]
                    else:
                        props[prop] = value
                    self.assert_mutation_rejected(self.assert_key_controls, mutated)
        mutated = deepcopy(self.main)
        resource(
            module_template(mutated, "monitoring"), "Microsoft.OperationalInsights/workspaces"
        )["properties"]["features"]["disableLocalAuth"] = False
        self.assert_mutation_rejected(self.assert_key_controls, mutated)
        for function in FORBIDDEN_KEY_FUNCTIONS:
            with self.subTest(function=function):
                mutated = deepcopy(self.main)
                mutated.setdefault("outputs", {})["credential"] = {
                    "type": "string",
                    "value": f"[{function}('fixture', '2024-01-01')]",
                }
                self.assert_mutation_rejected(self.assert_key_controls, mutated)

    def test_mutations_reject_sql_and_purge_control_removal(self) -> None:
        for remove in (False, True):
            with self.subTest(control="entra-only", remove=remove):
                mutated = deepcopy(self.main)
                admin = resource(module_template(mutated, "sql"), "Microsoft.Sql/servers")[
                    "properties"
                ]["administrators"]
                if remove:
                    del admin["azureADOnlyAuthentication"]
                else:
                    admin["azureADOnlyAuthentication"] = False
                self.assert_mutation_rejected(self.assert_sql_controls, mutated)
            with self.subTest(control="purge", remove=remove):
                mutated = deepcopy(self.main)
                props = resource(module_template(mutated, "keyvault"), "Microsoft.KeyVault/vaults")[
                    "properties"
                ]
                if remove:
                    del props["enablePurgeProtection"]
                else:
                    props["enablePurgeProtection"] = False
                self.assert_mutation_rejected(self.assert_purge_controls, mutated)
        mutated = deepcopy(self.main)
        module(mutated, "keyvault")["properties"]["parameters"]["purgeProtection"]["value"] = False
        self.assert_mutation_rejected(self.assert_purge_controls, mutated)

    def test_mutations_reject_missing_wrong_or_zero_retention(self) -> None:
        kind = "Microsoft.Storage/storageAccounts/blobServices/containers/immutabilityPolicies"
        for index in (0, 1):
            for change in ("remove", "target", "zero", "disabled"):
                with self.subTest(policy=index, change=change):
                    mutated = deepcopy(self.main)
                    storage = module_template(mutated, "storage")
                    policies = [r for r in resources(storage) if r["type"] == kind]
                    policy = policies[index]
                    if change == "remove":
                        storage["resources"].remove(policy)
                    elif change == "target":
                        policy["name"] = (
                            "[format('{0}/default/evidence/default', parameters('name'))]"
                        )
                    elif change == "disabled":
                        policy["condition"] = False
                    else:
                        policy["properties"]["immutabilityPeriodSinceCreationInDays"] = 0
                    self.assert_mutation_rejected(self.assert_retention_controls, mutated)
        for param in ("auditImmutabilityDays", "ledgerDigestImmutabilityDays"):
            mutated = deepcopy(self.main)
            del module_template(mutated, "storage")["parameters"][param]["minValue"]
            self.assert_mutation_rejected(self.assert_retention_controls, mutated)

        def mutate_digest_policy(mutator) -> None:
            mutated = deepcopy(self.main)
            storage = module_template(mutated, "storage")
            digest_policy = next(
                r
                for r in resources(storage)
                if r["type"] == kind
                and "ledger-digests"
                in evaluate(r["name"], {"name": "fixture"}, storage["variables"])
            )
            mutator(mutated, storage, digest_policy)
            self.assert_mutation_rejected(self.assert_retention_controls, mutated)

        for label, fn in (
            (
                "allow-append-true",
                lambda _m, _s, p: p["properties"].__setitem__("allowProtectedAppendWrites", True),
            ),
            (
                "mutually-exclusive-append-all-false",
                lambda _m, _s, p: p["properties"].__setitem__(
                    "allowProtectedAppendWritesAll", False
                ),
            ),
            (
                "mutually-exclusive-append-all-true",
                lambda _m, _s, p: p["properties"].__setitem__(
                    "allowProtectedAppendWritesAll", True
                ),
            ),
            (
                "readonly-state-in-arm-put",
                lambda _m, _s, p: p["properties"].__setitem__("state", "Locked"),
            ),
            (
                "main-min-value-removed",
                lambda m, _s, _p: m["parameters"]["ledgerDigestImmutabilityDays"].pop(
                    "minValue", None
                ),
            ),
            (
                "main-default-below-365",
                lambda m, _s, _p: m["parameters"]["ledgerDigestImmutabilityDays"].__setitem__(
                    "defaultValue", 30
                ),
            ),
            (
                "storage-param-forwarding-broken",
                lambda m, _s, _p: module(m, "storage")["properties"]["parameters"][
                    "ledgerDigestImmutabilityDays"
                ].__setitem__("value", 365),
            ),
            (
                "storage-output-wrong-container",
                lambda _m, s, _p: s["outputs"]["ledgerDigestContainer"].__setitem__(
                    "value", "evidence"
                ),
            ),
            (
                "containerapps-forwarding-broken",
                lambda m, _s, _p: module(m, "containerapps")["properties"]["parameters"][
                    "ledgerDigestContainer"
                ].__setitem__("value", "ledger-digests"),
            ),
            (
                "public-container-access",
                lambda _m, s, _p: next(
                    r
                    for r in resources(s)
                    if r["type"] == "Microsoft.Storage/storageAccounts/blobServices/containers"
                    and "copy" in r
                ).__setitem__("properties", {"publicAccess": "Blob"}),
            ),
            (
                "container-immutable-versioning-removed",
                lambda _m, s, _p: next(
                    r
                    for r in resources(s)
                    if r["type"] == "Microsoft.Storage/storageAccounts/blobServices/containers"
                    and "copy" in r
                ).__setitem__("properties", {"publicAccess": "None"}),
            ),
            (
                "main-immutable-default-false",
                lambda m, _s, _p: m["parameters"]["ledgerDigestImmutableStorage"].__setitem__(
                    "defaultValue", False
                ),
            ),
            (
                "storage-immutable-param-forwarding-broken",
                lambda m, _s, _p: module(m, "storage")["properties"]["parameters"][
                    "ledgerDigestImmutableStorage"
                ].__setitem__("value", True),
            ),
            (
                "lifecycle-overlaps-ledger-digests",
                lambda _m, s, _p: next(
                    r
                    for r in resources(s)
                    if r["type"] == "Microsoft.Storage/storageAccounts/managementPolicies"
                )["properties"]["policy"]["rules"][0]["definition"]["filters"][
                    "prefixMatch"
                ].append("ledger-digests/"),
            ),
            (
                "lifecycle-blank-wildcard-prefix",
                lambda _m, s, _p: next(
                    r
                    for r in resources(s)
                    if r["type"] == "Microsoft.Storage/storageAccounts/managementPolicies"
                )["properties"]["policy"]["rules"][0]["definition"]["filters"][
                    "prefixMatch"
                ].__setitem__(0, ""),
            ),
        ):
            with self.subTest(digest_mutation=label):
                mutate_digest_policy(fn)

    def test_mutations_reject_weakened_ledger_verification_and_mismatch_alerts(self) -> None:
        def find_alert(template: dict, kind: str) -> dict:
            return next(
                r
                for r in template["resources"]
                if r["type"] == "Microsoft.Insights/scheduledQueryRules"
                and f"ledger-{kind}" in r["name"]
            )

        def find_job(template: dict) -> dict:
            apps = module_template(template, "containerapps")
            return next(
                r
                for r in resources(apps)
                if r["type"] == "Microsoft.App/jobs"
                and r["properties"]["template"]["containers"][0]["name"] == "ledger-verify"
            )

        mutations = (
            (
                "remove-mismatch-alert",
                lambda m: m["resources"].remove(find_alert(m, "digest-mismatch")),
            ),
            (
                "remove-missing-alert",
                lambda m: m["resources"].remove(find_alert(m, "verify-missing")),
            ),
            (
                "disable-mismatch-alert",
                lambda m: find_alert(m, "digest-mismatch")["properties"].__setitem__(
                    "enabled", False
                ),
            ),
            (
                "disable-missing-alert",
                lambda m: find_alert(m, "verify-missing")["properties"].__setitem__(
                    "enabled", False
                ),
            ),
            (
                "lower-mismatch-severity",
                lambda m: find_alert(m, "digest-mismatch")["properties"].__setitem__("severity", 2),
            ),
            (
                "raise-mismatch-threshold",
                lambda m: find_alert(m, "digest-mismatch")["properties"]["criteria"]["allOf"][
                    0
                ].__setitem__("threshold", 1),
            ),
            (
                "flip-mismatch-operator",
                lambda m: find_alert(m, "digest-mismatch")["properties"]["criteria"]["allOf"][
                    0
                ].__setitem__("operator", "LessThan"),
            ),
            (
                "lower-missing-threshold",
                lambda m: find_alert(m, "verify-missing")["properties"]["criteria"]["allOf"][
                    0
                ].__setitem__("threshold", 0),
            ),
            (
                "remove-missing-time-range-override",
                lambda m: find_alert(m, "verify-missing")["properties"].pop(
                    "overrideQueryTimeRange", None
                ),
            ),
            (
                "empty-mismatch-action-groups",
                lambda m: find_alert(m, "digest-mismatch")["properties"]["actions"].__setitem__(
                    "actionGroups", []
                ),
            ),
            (
                "wrong-mismatch-scope",
                lambda m: find_alert(m, "digest-mismatch")["properties"].__setitem__(
                    "scopes", ["/subscriptions/wrong/workspace"]
                ),
            ),
            (
                "wrong-mismatch-marker",
                lambda m: find_alert(m, "digest-mismatch")["properties"]["criteria"]["allOf"][
                    0
                ].__setitem__(
                    "query",
                    '[format(\'ContainerAppConsoleLogs | where JobName startswith "{0}" '
                    "and Log has \"WRONG_ALERT\"', variables('ledgerJobName'))]",
                ),
            ),
            (
                "wrong-missing-marker",
                lambda m: find_alert(m, "verify-missing")["properties"]["criteria"]["allOf"][
                    0
                ].__setitem__(
                    "query",
                    '[format(\'ContainerAppConsoleLogs | where JobName startswith "{0}" '
                    'and Log has "WRONG_OK" | where TimeGenerated > ago(26h)\', '
                    "variables('ledgerJobName'))]",
                ),
            ),
            (
                "manual-trigger-job",
                lambda m: find_job(m)["properties"]["configuration"].__setitem__(
                    "triggerType", "Manual"
                ),
            ),
            (
                "nonzero-retry-limit",
                lambda m: find_job(m)["properties"]["configuration"].__setitem__(
                    "replicaRetryLimit", 1
                ),
            ),
            (
                "wrong-schedule-cron",
                lambda m: find_job(m)["properties"]["configuration"][
                    "scheduleTriggerConfig"
                ].__setitem__("cronExpression", "0 0 1 * *"),
            ),
            (
                "hardcoded-container-env-ignoring-param",
                lambda m: find_job(m)["properties"]["template"]["containers"][0].__setitem__(
                    "env",
                    find_job(m)["properties"]["template"]["containers"][0]["env"].replace(
                        "parameters('ledgerDigestContainer')", "'ledger-digests'"
                    ),
                ),
            ),
            (
                "injected-sas-env",
                lambda m: find_job(m)["properties"]["template"]["containers"][0].__setitem__(
                    "env",
                    find_job(m)["properties"]["template"]["containers"][0]["env"][:-3]
                    + ", createObject('name', 'ZF_DIGEST_SAS', 'value', 'sv=2024')))]",
                ),
            ),
            (
                "require-lock-forwarding-broken",
                lambda m: module(m, "containerapps")["properties"]["parameters"][
                    "ledgerDigestRequireRetentionLock"
                ].__setitem__("value", False),
            ),
            (
                "min-retention-forwarding-broken",
                lambda m: module(m, "containerapps")["properties"]["parameters"][
                    "ledgerDigestMinRetentionDays"
                ].__setitem__("value", 30),
            ),
        )
        for label, mutate in mutations:
            with self.subTest(ledger_mutation=label):
                mutated = deepcopy(self.main)
                mutate(mutated)
                self.assert_mutation_rejected(self.assert_ledger_verification_controls, mutated)

    def test_mutations_reject_missing_or_disconnected_private_endpoints(self) -> None:
        for name in SERVICES:
            for change in ("remove", "target", "subnet", "zones", "resource", "connection", "dns"):
                with self.subTest(module=name, change=change):
                    mutated = deepcopy(self.main)
                    nested = module_template(mutated, name)
                    endpoint = next(
                        r
                        for r in nested["resources"]
                        if "groupId" in r.get("properties", {}).get("parameters", {})
                    )
                    params = endpoint["properties"]["parameters"]
                    pe_template = endpoint["properties"]["template"]
                    if change == "remove":
                        nested["resources"].remove(endpoint)
                    elif change in ("target", "subnet", "zones"):
                        key = {
                            "target": "targetResourceId",
                            "subnet": "subnetId",
                            "zones": "dnsZoneIds",
                        }[change]
                        params[key]["value"] = [] if change == "zones" else "wrong-resource"
                    elif change == "resource":
                        pe_template["resources"].remove(
                            resource(pe_template, "Microsoft.Network/privateEndpoints")
                        )
                    elif change == "connection":
                        resource(pe_template, "Microsoft.Network/privateEndpoints")["properties"][
                            "privateLinkServiceConnections"
                        ] = []
                    else:
                        pe_template["resources"].remove(
                            resource(
                                pe_template,
                                "Microsoft.Network/privateEndpoints/privateDnsZoneGroups",
                            )
                        )
                    self.assert_mutation_rejected(self.assert_endpoint_controls, mutated)

    def test_mutations_reject_production_guard_bypass(self) -> None:
        for name in (
            "productionProfileForbidsPublicNetworkAccess",
            "productionProfileRequiresKeyVaultPurgeProtection",
            "productionProfileRequiresRegistryQuarantine",
            "productionProfileRequiresImmutableLedgerDigests",
            "regionCheckMustBeRecorded",
            "quotaCheckMustBeRecorded",
            "deploymentLocationsMustBeSelected",
            "pilotRequiresLocks",
            "serverlessAutoPauseDelayMustBeSupported",
        ):
            with self.subTest(guard=name):
                mutated = deepcopy(self.main)
                module(mutated, "parameter-guard")["properties"]["parameters"][name] = {
                    "value": "ok"
                }
                self.assert_mutation_rejected(self.assert_parameter_controls, mutated)
        mutated = deepcopy(self.main)
        module(mutated, "registry")["properties"]["parameters"]["quarantine"]["value"] = False
        self.assert_mutation_rejected(self.assert_parameter_controls, mutated)
        for variable, value in (("publicAccess", True), ("purgeProtection", False)):
            with self.subTest(variable=variable):
                mutated = deepcopy(self.main)
                mutated["variables"][variable] = value
                self.assert_mutation_rejected(self.assert_parameter_controls, mutated)


if __name__ == "__main__":
    unittest.main()
