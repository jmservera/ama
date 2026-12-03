from __future__ import annotations

import sys
import unittest
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import demo_consent_mix as mix

HOMES = [f"ZF-2025-{n:04d}" for n in range(29, 49)]
NOW = datetime(2026, 11, 21, 0, 37, 12, tzinfo=UTC)


class ConsentMixPlan(unittest.TestCase):
    def test_half_granted_half_declined_and_window_is_slot_aligned(self) -> None:
        policy, controls, cohort = mix.plan(HOMES, NOW)
        consents = [c.consent for c in controls]
        self.assertEqual(10, consents.count("granted"))
        self.assertEqual(10, consents.count("declined"))
        self.assertEqual(HOMES, cohort)
        self.assertEqual("2026-11-20T22:35:00Z", policy.window_start)
        self.assertEqual({policy.window_start}, {c.mapping_start for c in controls})
        self.assertLessEqual(len({c.sensor_id for c in controls}), 20)

    def test_window_days_moves_the_expiry_past_a_demo_date(self) -> None:
        policy, _, _ = mix.plan(HOMES, NOW, window_days=30)
        self.assertEqual("2026-12-21T00:35:00Z", policy.window_end)
        default, _, _ = mix.plan(HOMES, NOW)
        self.assertEqual("2026-12-04T00:35:00Z", default.window_end)

    def test_merge_changes_only_the_named_homes_and_never_shrinks_the_window(self) -> None:
        policy, controls, _ = mix.plan(HOMES, NOW)
        other = controls[0]
        named = [c.home_id for c in controls[1:4]]
        new_policy, merged = mix.merge_plan(
            policy,
            controls,
            [named[0], "ZF-2025-0900"],
            named[1:],
            datetime(2026, 12, 3, 12, 53, tzinfo=UTC),
            18,
        )
        self.assertEqual("2026-12-21T12:50:00Z", new_policy.window_end)
        self.assertEqual(other, merged[0])
        by_home = {c.home_id: c for c in merged}
        self.assertEqual("granted", by_home[named[0]].consent)
        self.assertEqual("declined", by_home[named[1]].consent)
        self.assertEqual("granted", by_home["ZF-2025-0900"].consent)
        self.assertEqual(len(controls) + 1, len(merged))
        self.assertTrue(
            all(by_home[h].mapping_end >= "2026-12-21" for h in [*named, "ZF-2025-0900"])
        )
        earlier, _ = mix.merge_plan(new_policy, merged, [named[0]], [], NOW)
        self.assertEqual(new_policy.window_end, earlier.window_end)
        with self.assertRaises(ValueError):
            mix.merge_plan(policy, controls, [named[0]], [named[0]], NOW)

    def test_select_cohort_covers_at_least_half_of_all_homes_with_a_consent_mix(self) -> None:
        everything = [f"ZF-2025-{n:04d}" for n in range(1, 342)]
        cohort = mix.select_cohort(everything)
        self.assertGreaterEqual(len(cohort) * 2, len(everything))
        self.assertEqual(len(set(cohort)), len(cohort))
        self.assertEqual(cohort, mix.select_cohort(list(reversed(everything))))
        _, controls, _ = mix.plan(cohort, NOW)
        granted = [c.consent for c in controls].count("granted")
        self.assertLessEqual(abs(granted - (len(cohort) - granted)), 1)
        self.assertEqual(len({c.consent for c in controls[:4]}), 2)

    def test_select_cohort_refuses_an_empty_or_oversized_fleet(self) -> None:
        with self.assertRaises(ValueError):
            mix.select_cohort([])
        with self.assertRaises(ValueError):
            mix.select_cohort([f"ZF-2025-{n:04d}" for n in range(1, 1100)])

    def test_reading_cohort_stores_readings_for_half_of_all_homes_and_keeps_a_declined_minority(
        self,
    ) -> None:
        everything = [f"ZF-2025-{n:04d}" for n in range(1, 444)]
        cohort, granted = mix.select_reading_cohort(everything)
        self.assertGreaterEqual(granted * (1 - mix.HEADROOM), len(everything) * 0.5)
        self.assertGreater(len(cohort), granted)
        self.assertEqual(len(set(cohort)), len(cohort))
        _, controls, _ = mix.plan(cohort, NOW, granted)
        consents = [c.consent for c in controls]
        self.assertEqual(granted, consents.count("granted"))
        self.assertEqual(len(cohort) - granted, consents.count("declined"))
        self.assertEqual(len({c.consent for c in controls[:12]}), 2)

    def test_reading_cohort_and_granted_count_are_validated(self) -> None:
        with self.assertRaises(ValueError):
            mix.select_reading_cohort([f"ZF-2025-{n:04d}" for n in range(1, 1100)])
        with self.assertRaises(ValueError):
            mix.select_reading_cohort(HOMES[:2])
        for bad in (0, len(HOMES)):
            with self.assertRaises(ValueError):
                mix.plan(HOMES, NOW, bad)

    def test_refuses_duplicate_or_empty_cohort(self) -> None:
        with self.assertRaises(ValueError):
            mix.plan([], NOW)
        with self.assertRaises(ValueError):
            mix.plan([HOMES[0], HOMES[0]], NOW)

    def test_control_document_expires_within_fourteen_days(self) -> None:
        doc = mix.control_document("owner", "REF-1", HOMES, NOW)
        self.assertEqual("2026-12-04T00:37:12Z", doc["expires_at"])
        self.assertTrue(doc["enabled"])


if __name__ == "__main__":
    unittest.main()
