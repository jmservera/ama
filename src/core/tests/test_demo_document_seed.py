import json
import os
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from typing import Any

import dataset as _dataset
from zava_forward.core import demo_document_seed as seed
from zava_forward.core.store import Store as _Store

Store: Any = _Store
OWNER = "Aadi Kapoor"


def build() -> dict[str, Any]:
    cases = []
    for n in range(10):
        c = _dataset.case(f"ZF-S{n:02d}")  # type: ignore[no-untyped-call]
        c["owner"] = OWNER
        cases.append(c)
    other = _dataset.case("ZF-OTHER")  # type: ignore[no-untyped-call]
    cases.append(other)
    return dict(_dataset.DATA, cases=cases)


class DemoDocumentSeed(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        path = Path(self.tmp.name) / "zavaforward.json"
        path.write_text(json.dumps(build()))
        self.store = Store(
            str(path),
            os.path.join(self.tmp.name, "live.json"),
            os.path.join(self.tmp.name, "audit.jsonl"),
        )

    def seeded(self, cid: str) -> list[dict[str, Any]]:
        return [d for d in self.store.cases[cid]["documents"] if seed.MARK in d]

    def test_inspect_writes_nothing(self) -> None:
        before = deepcopy(self.store.cases)
        report = seed.run(self.store, apply=False)
        self.assertEqual(
            (report["owner_cases"], report["cases_to_seed"], report["applied"]), (10, 10, False)
        )
        self.assertEqual(self.store.cases, before)

    def test_every_owned_case_gets_readable_files_and_others_are_untouched(self) -> None:
        report = seed.run(self.store, apply=True)
        self.assertTrue(report["applied"])
        for n in range(10):
            docs = self.seeded(f"ZF-S{n:02d}")
            self.assertTrue(docs)
            for d in docs:
                self.assertFalse(d["generated"])
                self.assertEqual(d["ai_derivative"], "synthetic_safe")
                self.assertTrue(d["scan"]["status"])
                data = self.store.docstore.get(f"ZF-S{n:02d}", d["id"])
                self.assertIn(f"ZF-S{n:02d}".encode(), data)
        self.assertEqual(self.seeded("ZF-OTHER"), [])

    def test_at_least_thirty_percent_have_a_deliberate_gap(self) -> None:
        report = seed.run(self.store, apply=True)
        self.assertEqual(report["gap_cases"], 4)
        self.assertGreaterEqual(report["gap_cases"] / report["owner_cases"], 0.3)
        no_consent = [c for c in self.store.cases if self.seeded(c) and len(self.seeded(c)) == 3]
        self.assertEqual(sorted(no_consent), ["ZF-S01", "ZF-S06"])
        for cid in ("ZF-S03", "ZF-S08"):
            texts = {
                d["kind"]: self.store.docstore.get(cid, d["id"]).decode() for d in self.seeded(cid)
            }
            self.assertIn("template only", texts["Design"])
            self.assertIn("not signed", texts["Consent"])
        complete = {
            d["kind"]: self.store.docstore.get("ZF-S00", d["id"]).decode()
            for d in self.seeded("ZF-S00")
        }
        self.assertEqual(sorted(complete), sorted(seed.KINDS))
        self.assertIn("signed by the resident", complete["Consent"])

    def test_text_is_synthetic_and_names_no_resident(self) -> None:
        seed.run(self.store, apply=True)
        for d in self.seeded("ZF-S00"):
            text = self.store.docstore.get("ZF-S00", d["id"]).decode()
            self.assertNotIn("Pat Test", text)
            self.assertIn("Synthetic demo document", text)

    def test_apply_twice_adds_nothing_and_audits_once(self) -> None:
        seed.run(self.store, apply=True)
        count = sum(len(self.seeded(c)) for c in self.store.cases)
        again = seed.run(self.store, apply=True)
        self.assertEqual((again["cases_to_seed"], again["applied"]), (0, False))
        self.assertEqual(sum(len(self.seeded(c)) for c in self.store.cases), count)

    def test_revert_removes_records_and_files(self) -> None:
        before = deepcopy(self.store.cases)
        seed.run(self.store, apply=True)
        ids = [(c, d["id"]) for c in self.store.cases for d in self.seeded(c)]
        result = seed.revert(self.store)
        self.assertEqual(result["files_removed"], len(ids))
        self.assertEqual(self.store.cases, before)
        for cid, did in ids:
            with self.assertRaises(KeyError):
                self.store.docstore.get(cid, did)


class BaselineCase(unittest.TestCase):
    """ZF-2025-0031 keeps Design and Consent as Need whatever its position (Refs #2782)."""

    def setUp(self) -> None:
        data = build()
        base = _dataset.case(seed.BASELINE_CASE)  # type: ignore[no-untyped-call]
        base["owner"] = OWNER
        data["cases"] = [base] + data["cases"]  # position 0 would otherwise get all four files
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        path = Path(self.tmp.name) / "zavaforward.json"
        path.write_text(json.dumps(data))
        self.store = Store(
            str(path),
            os.path.join(self.tmp.name, "live.json"),
            os.path.join(self.tmp.name, "audit.jsonl"),
        )

    def seeded(self, cid: str) -> list[dict[str, Any]]:
        return [d for d in self.store.cases[cid]["documents"] if seed.MARK in d]

    def kinds(self) -> list[str]:
        return sorted(d["kind"] for d in self.seeded(seed.BASELINE_CASE))

    def test_baseline_case_stores_epc_and_survey_only(self) -> None:
        seed.run(self.store, apply=True)
        self.assertEqual(self.kinds(), ["EPC", "Survey"])
        checklist = {
            x["kind"]: x["present"] for x in Store.checklist(self.store.cases[seed.BASELINE_CASE])
        }
        self.assertEqual(
            checklist, {"EPC": True, "Survey": True, "Design": False, "Consent": False}
        )

    def test_repair_removes_only_seeded_design_and_consent(self) -> None:
        case = self.store.cases[seed.BASELINE_CASE]
        seed.run(self.store, apply=True)
        for kind in seed.BASELINE_MISSING:
            did = f"stale-{kind}"
            self.store.docstore.put(seed.BASELINE_CASE, did, b"x", "text/plain")
            case["documents"].append({"id": did, "kind": kind, "name": "x.txt", seed.MARK: {}})
        own = {"id": "own", "kind": "Other", "name": "own.txt", "generated": True}
        case["documents"].append(own)
        result = seed.repair_baseline(self.store)
        self.assertEqual(result["files_removed"], 2)
        self.assertEqual(self.kinds(), ["EPC", "Survey"])
        self.assertIn(own, case["documents"])
        self.assertEqual(seed.repair_baseline(self.store)["files_removed"], 0)

    def test_repair_retires_unmarked_probe_uploads_filed_as_design_or_consent(self) -> None:
        case = self.store.cases[seed.BASELINE_CASE]
        seed.run(self.store, apply=True)
        for i, kind in enumerate(("Design", "Design", "Consent")):
            did = f"probe-{i}"
            self.store.docstore.put(seed.BASELINE_CASE, did, b"x", "text/plain")
            case["documents"].append({"id": did, "kind": kind, "name": "live-async-2.txt"})
        generated = {"id": "gen", "kind": "Design", "name": "g.pdf", "generated": True}
        case["documents"].append(generated)
        result = seed.repair_baseline(self.store)
        self.assertEqual(result["files_removed"], 3)
        self.assertEqual(self.kinds(), ["EPC", "Survey"])
        self.assertEqual(
            [d["id"] for d in case["documents"] if d["kind"] in seed.BASELINE_MISSING], ["gen"]
        )

    def test_repair_retires_unmarked_strays_and_refreshes_an_outdated_epc(self) -> None:
        case = self.store.cases[seed.BASELINE_CASE]
        seed.run(self.store, apply=True)
        strays = ("epc-43-twyford-close.txt", "epic113-probe-pending.txt", "live-proof-p9b.txt")
        for name in (*strays, *seed.BASELINE_KEEP_FILES):
            self.store.docstore.put(seed.BASELINE_CASE, f"id-{name}", b"x", "text/plain")
            case["documents"].append({"id": f"id-{name}", "kind": "Other", "name": name})
        epc = next(d for d in self.seeded(seed.BASELINE_CASE) if d["kind"] == "EPC")
        epc["content_sha256"] = "outdated"
        result = seed.repair_baseline(self.store)
        names = [d["name"] for d in case["documents"]]
        self.assertEqual(result["files_removed"], 4)
        for name in strays:
            self.assertNotIn(name, names)
        for name in seed.BASELINE_KEEP_FILES:
            self.assertIn(name, names)
        self.assertEqual(self.kinds(), ["EPC", "Survey"])
        self.assertNotIn(epc, case["documents"])
        self.assertEqual(seed.repair_baseline(self.store)["files_removed"], 0)

    def test_repair_pins_waiting_on_to_the_owner_once_and_audits(self) -> None:
        case = self.store.cases[seed.BASELINE_CASE]
        case["owner"], case["waiting_on"] = OWNER, "Helen Marsden"
        result = seed.repair_baseline(self.store)
        self.assertTrue(result["waiting_on_pinned"])
        self.assertEqual(case["waiting_on"], OWNER)
        self.assertEqual(case[seed.PIN_MARK]["waiting_on_was"], "Helen Marsden")
        entries = [
            e for e in self.store.audit_entries() if e["action"].endswith("_baseline_repaired")
        ]
        self.assertEqual(len(entries), 1)
        self.assertIn("demo baseline reset", entries[0]["detail"])
        self.assertFalse(seed.repair_baseline(self.store)["applied"])


if __name__ == "__main__":
    unittest.main()
