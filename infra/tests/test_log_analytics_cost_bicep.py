"""Log Analytics ingestion and retention controls that keep AI evidence (issue 2870)."""

import re
import unittest
from pathlib import Path

INFRA = Path(__file__).resolve().parents[1]
MONITORING = (INFRA / "modules" / "monitoring.bicep").read_text(encoding="utf-8")
MAIN = (INFRA / "main.bicep").read_text(encoding="utf-8")
ALL_BICEP = [p.read_text(encoding="utf-8") for p in INFRA.rglob("*.bicep")]

AI_EVIDENCE_TABLES = (
    "AzureDiagnostics",
    "AppDependencies",
    "AppRequests",
    "AppGenAIContent",
    "ContainerAppConsoleLogs",
)


class LogAnalyticsCostTests(unittest.TestCase):
    def test_workspace_retention_is_31_days_in_development_and_90_otherwise(self) -> None:
        self.assertIn("retentionInDays: isDev ? 31 : 90", MAIN)

    def test_workspace_default_retention_stays_90_days(self) -> None:
        self.assertIn("param retentionInDays int = 90", MONITORING)
        self.assertIn("retentionInDays: retentionInDays", MONITORING)

    def test_only_non_ai_tables_get_shorter_retention(self) -> None:
        match = re.search(r"for table in \[([^\]]*)\]", MONITORING)
        assert match
        tables = re.findall(r"'(\w+)'", match.group(1))
        self.assertEqual(tables, ["ContainerAppHTTPLogs", "ContainerAppSystemLogs"])
        for evidence in AI_EVIDENCE_TABLES:
            self.assertNotIn(evidence, tables)
            self.assertNotRegex(MONITORING, rf"name: '{evidence}'")

    def test_table_retention_is_31_days_in_development_and_90_otherwise(self) -> None:
        self.assertIn("ordinaryTableRetentionDays: isDev ? 31 : 90", MAIN)
        self.assertIn("@minValue(30)", MONITORING)
        self.assertIn("totalRetentionInDays: ordinaryTableRetentionDays", MONITORING)

    def test_console_logs_stay_on_analytics_because_alerts_query_them(self) -> None:
        self.assertNotIn("'Basic'", re.sub(r"category: 'Basic'", "", "".join(ALL_BICEP)))
        self.assertIn("ContainerAppConsoleLogs | where Log has", "".join(ALL_BICEP))

    def test_ingestion_warning_alert_without_daily_cap(self) -> None:
        alert = re.search(r"resource ingestionWarning .*?^}", MONITORING, re.MULTILINE | re.DOTALL)
        assert alert
        self.assertIn("Usage | where IsBillable == true", alert.group(0))
        self.assertIn("actions: { actionGroups: [actionGroup.id] }", alert.group(0))
        self.assertIn("Warning only, not a cap", alert.group(0))
        for source in ALL_BICEP:
            self.assertNotRegex(source, r"dailyQuotaGb|workspaceCapping")


if __name__ == "__main__":
    unittest.main()
