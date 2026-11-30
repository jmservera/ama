"""Issue #146 monitoring regressions: alert owners, runbook links, gates and workbook panels."""

import json
import re
import subprocess
import unittest
from pathlib import Path

INFRA = Path(__file__).resolve().parents[1]
MODULE = INFRA / "modules" / "operationalMonitoring.bicep"
RUNBOOK = INFRA / "monitoring-runbooks.md"


def _anchors(text: str) -> set[str]:
    heads = re.findall(r"^#{2,4} (.+)$", text, flags=re.MULTILINE)
    return {re.sub(r"[^a-z0-9 -]", "", h.lower()).strip().replace(" ", "-") for h in heads}


def _workbook_queries() -> dict[str, str]:
    workbook = json.loads((INFRA / "monitoring-workbook.json").read_text(encoding="utf-8"))
    return {i["name"]: i["content"]["query"] for i in workbook["items"] if i["type"] == 3}


class AlertOwnerAndRunbookTests(unittest.TestCase):
    def test_new_rules_name_owner_and_resolvable_runbook(self) -> None:
        source = MODULE.read_text(encoding="utf-8")
        anchors = _anchors(RUNBOOK.read_text(encoding="utf-8"))
        for rule, anchor in (
            ("agent-tasks-poison", "agent-tasks-poison"),
            ("ai-limits", "ai-limits"),
        ):
            with self.subTest(rule=rule):
                self.assertIn(f"alert-${{prefix}}-{rule}", source)
                self.assertIn(f"${{runbookBase}}#{anchor}", source)
                self.assertIn(anchor, anchors)
        self.assertEqual(source.count("proposed owner"), source.count("Runbook: ${runbookBase}#"))

    def test_new_rules_have_separate_disabled_by_default_gates(self) -> None:
        main = (INFRA / "main.bicep").read_text(encoding="utf-8")
        source = MODULE.read_text(encoding="utf-8")
        for gate in ("enablePoisonQueueAlertCandidate", "enableAiLimitAlertCandidate"):
            self.assertRegex(main, rf"param {gate} bool = false")
        self.assertIn("candidateAlertsEnabled && enablePoisonQueueAlerts", source)
        self.assertIn("candidateAlertsEnabled && enableAiLimitAlerts", source)

    def test_queue_diagnostics_use_resource_specific_tables(self) -> None:
        storage = (INFRA / "modules" / "storage.bicep").read_text(encoding="utf-8")
        self.assertIn("logAnalyticsDestinationType: 'Dedicated'", storage)

    def test_compiled_rules_are_disabled_by_default(self) -> None:
        result = subprocess.run(
            ["az", "bicep", "build", "--file", str(MODULE), "--stdout"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            self.skipTest("az bicep unavailable")
        template = json.loads(result.stdout)
        rules = {
            r["name"]: r
            for r in template["resources"]
            if r["type"] == "Microsoft.Insights/scheduledQueryRules"
        }
        named = [n for n in rules if "agent-tasks-poison" in n or "ai-limits" in n]
        self.assertEqual(len(named), 2)
        for name in named:
            self.assertIn(
                "candidateAlertsEnabled", json.dumps(rules[name]["properties"]["enabled"])
            )

    def test_ranking_archive_job_failure_alert_routes_to_job_rank_runbook(self) -> None:
        source = MODULE.read_text(encoding="utf-8")
        anchors = _anchors(RUNBOOK.read_text(encoding="utf-8"))
        self.assertIn("job-rank", anchors)
        self.assertIn("endsWith(jobName, '-rank') || endsWith(jobName, '-rank-publish')", source)
        result = subprocess.run(
            ["az", "bicep", "build", "--file", str(MODULE), "--stdout"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            self.skipTest("az bicep unavailable")
        template = json.loads(result.stdout)
        job_rule = next(
            r
            for r in template["resources"]
            if r["type"] == "Microsoft.Insights/metricAlerts" and "jobName" in r["name"]
        )
        desc_expr = job_rule["properties"]["description"]
        self.assertIn("'-rank'", desc_expr)
        self.assertIn("'-rank-publish'", desc_expr)
        self.assertIn("'job-rank'", desc_expr)
        self.assertLess(desc_expr.index("'job-rank'"), desc_expr.index("'job-auth'"))

    def test_installed_ledger_alerts_name_owner_resolvable_runbook_and_core_markers(self) -> None:
        from zava_forward.core import ledger_digest_blob, monitoring_coverage

        main = (INFRA / "main.bicep").read_text(encoding="utf-8")
        anchors = _anchors(RUNBOOK.read_text(encoding="utf-8"))
        coverage_by_id = {entry.anchor: entry for entry in monitoring_coverage.ALERTS}
        for rule_id, marker in (
            ("ledger-digest-mismatch", ledger_digest_blob.ALERT_MARKER),
            ("ledger-verify-missing", ledger_digest_blob.OK_MARKER),
        ):
            with self.subTest(rule=rule_id):
                self.assertIn(f"alert-${{applicationPrefix}}-{rule_id}", main)
                self.assertIn(f"${{runbookBase}}#{rule_id}", main)
                self.assertIn(rule_id, anchors)
                self.assertIn(marker, main)
                self.assertIn(ledger_digest_blob.PROPOSED_OWNER, main)
                self.assertIn(rule_id, coverage_by_id)
                self.assertEqual(coverage_by_id[rule_id].status, monitoring_coverage.INSTALLED)


def _compiled_resources(path: Path) -> list[dict]:
    result = subprocess.run(
        ["az", "bicep", "build", "--file", str(path), "--stdout"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise unittest.SkipTest("az bicep unavailable")
    found: list[dict] = []

    def walk(resources: list[dict]) -> None:
        for resource in resources:
            found.append(resource)
            nested = resource.get("properties", {}).get("template", {})
            walk(nested.get("resources", []))

    walk(json.loads(result.stdout)["resources"])
    return found


class CompiledMainTemplateTests(unittest.TestCase):
    """Compile main.bicep (all nested modules) and check the issue #2314 alert set."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.resources = _compiled_resources(INFRA / "main.bicep")

    def _ours(self, needle: str) -> list[dict]:
        return [
            r
            for r in self.resources
            if r["type"].startswith("Microsoft.Insights/") and needle in json.dumps(r["name"])
        ]

    def test_job_failure_poison_and_ledger_digest_rules_compile(self) -> None:
        for kind, needle in (
            ("Microsoft.Insights/metricAlerts", "failed"),
            ("Microsoft.Insights/scheduledQueryRules", "job-failure-events"),
            ("Microsoft.Insights/scheduledQueryRules", "agent-tasks-poison"),
            ("Microsoft.Insights/scheduledQueryRules", "ledger-digest-mismatch"),
            ("Microsoft.Insights/scheduledQueryRules", "ledger-verify-missing"),
        ):
            with self.subTest(rule=needle):
                self.assertTrue([r for r in self._ours(needle) if r["type"] == kind])

    def test_every_compiled_alert_description_names_owner_and_runbook(self) -> None:
        rules = [
            r
            for r in self.resources
            if r["type"]
            in ("Microsoft.Insights/metricAlerts", "Microsoft.Insights/scheduledQueryRules")
        ]
        self.assertGreaterEqual(len(rules), 10)
        for rule in rules:
            with self.subTest(rule=str(rule["name"])[:60]):
                description = json.dumps(rule["properties"].get("description", ""))
                self.assertIn("wner", description)
                self.assertIn("unbook", description)

    def test_saved_query_compiles_with_capability_period_and_variance(self) -> None:
        saved = [r for r in self.resources if r["type"].endswith("/savedSearches")]
        self.assertEqual(len(saved), 1)
        query = saved[0]["properties"]["query"]
        for text in ("by Capability, Period", "UnreconciledVariance", "AzureCostRecord"):
            self.assertIn(text, query)


class WorkbookPanelTests(unittest.TestCase):
    def test_cost_vs_budget_shows_unreconciled_variance(self) -> None:
        query = _workbook_queries()["cost-vs-budget"]
        for text in ("ConfiguredMonthlyBudget", "AzureActualCost='Unknown'", "Unreconciled"):
            self.assertIn(text, query)

    def test_ai_usage_by_capability_and_period_beside_cost_record(self) -> None:
        query = _workbook_queries()["ai-usage-by-capability"]
        for text in (
            "by Capability, Period",
            "AzureCostRecord",
            "UnreconciledVariance",
            "Non-authoritative",
        ):
            self.assertIn(text, query)

    def test_ai_limit_holds_name_owner_and_runbook(self) -> None:
        query = _workbook_queries()["ai-limit-breaches"]
        self.assertIn("AI_LIMIT_BREACH", query)
        self.assertIn("monitoring-runbooks.md#ai-limits", query)
        self.assertIn("Owner=", query)

    def test_panels_never_report_missing_data_as_zero(self) -> None:
        workbook = json.loads((INFRA / "monitoring-workbook.json").read_text(encoding="utf-8"))
        for item in workbook["items"]:
            if item["name"] in ("ai-usage-by-capability", "ai-limit-breaches"):
                self.assertTrue(item["content"]["noDataMessage"].startswith("Insufficient"))

    def test_saved_query_shows_usage_by_capability_period_and_variance(self) -> None:
        source = MODULE.read_text(encoding="utf-8")
        self.assertIn("workspaces/savedSearches@", source)
        self.assertIn("by Capability, Period", source)
        self.assertIn("Unreconciled, not zero", source)
        self.assertIn("ai-usage-saved-query", _anchors(RUNBOOK.read_text(encoding="utf-8")))

    def test_saved_query_parse_pattern_matches_emitted_usage_line(self) -> None:
        source = MODULE.read_text(encoding="utf-8")
        query = re.search(r"query: '(ContainerAppConsoleLogs[^']*AI_USAGE[^']*)'", source)
        assert query is not None
        parse = re.search(r"parse Log with \* (.+?) \| where", query.group(1))
        assert parse is not None
        emitter = (INFRA.parent / "src/core/src/zava_forward/core/ai_consumption.py").read_text(
            encoding="utf-8"
        )
        fmt = re.search(r'"(AI_USAGE capability=%s[^"]*)"', emitter)
        assert fmt is not None
        literals = re.findall(r'"([^"]*)"', parse.group(1))
        columns = re.findall(r"(\w+)(?::long)?(?= \"|$)", parse.group(1))
        self.assertEqual(
            [lit.strip().rstrip("=") for lit in literals],
            re.findall(r"(?:AI_USAGE capability|period|calls|tokens|usage|outcome)", fmt.group(1)),
        )
        self.assertEqual(
            columns, ["Capability", "Period", "Calls", "Tokens", "UsageState", "Outcome"]
        )
        # The workbook panel must parse the same line shape as the saved query.
        panel = _workbook_queries()["ai-usage-by-capability"]
        self.assertIn(parse.group(1).replace('"', "'"), panel)

    def test_saved_query_groups_real_plain_and_structured_console_lines(self) -> None:
        import logging
        import sys

        sys.path.insert(0, str(INFRA.parent / "src/core/src"))
        from zava_forward.core import diagnostic_logging as dl

        source = MODULE.read_text(encoding="utf-8")
        parse = re.search(r"\| parse Log with \* (.+?) \| where", source)
        assert parse is not None
        pattern = ""
        # Translate the KQL parse into a regex: quoted literals are literal, bare names capture.
        parts = re.findall(r'"([^"]*)"|(\w+)(?::long)?', parse.group(1))
        for literal, name in parts:
            pattern += re.escape(literal) if literal else f"(?P<{name}>.*?)"
        regex = re.compile(r"(?s).*?" + pattern + r"$")

        record = logging.LogRecord(
            "zava_forward.core.ai_consumption",
            logging.INFO,
            __file__,
            0,
            "AI_USAGE capability=%s period=%s calls=1 tokens=%d usage=%s outcome=%s",
            ("assessment", "2026-10", 220, "known", "ok"),
            None,
        )
        plain = "2026-10-01 00:00:00 zava_forward.core.ai_consumption INFO " + record.getMessage()
        structured = dl.StructuredFormatter().format(record)
        for label, line in (("plain", plain), ("structured", structured)):
            with self.subTest(line=label):
                match = regex.match(line)
                assert match is not None
                self.assertEqual(
                    (match["Capability"], match["Period"], match["UsageState"]),
                    ("assessment", "2026-10", "known"),
                )
                self.assertEqual((int(match["Calls"]), int(match["Tokens"])), (1, 220))


if __name__ == "__main__":
    unittest.main()
