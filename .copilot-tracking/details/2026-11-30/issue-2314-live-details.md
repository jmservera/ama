# Details: issue #2314

Edit `infra/tests/test_monitoring_alerts.py`: helper `_compiled_resources` walks nested deployment templates; class `CompiledMainTemplateTests` asserts rule classes, owner/runbook text in every compiled alert description, and one savedSearches resource with Capability/Period/UnreconciledVariance.
