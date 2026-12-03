import json
import os
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from typing import Any

import dataset as _dataset
from zava_forward.core import demo_document_seed as seed
from zava_forward.core.documents import DocumentStoreError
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
            with self.assertRaises(DocumentStoreError):
                self.store.docstore.get(cid, did)


if __name__ == "__main__":
    unittest.main()
