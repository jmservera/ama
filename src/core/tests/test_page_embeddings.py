"""Page-level embeddings retrieval with a fake embedder; synthetic text, no network."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
import unittest.mock
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from zava_forward.core import page_embeddings
from zava_forward.core.lawstore import LawStore
from zava_forward.core.reference_grounding import ReferenceGrounding

ANNEX = "whshf-technical-annex-2025"
RESPONSE = "mees-government-response-2026"
NOW = datetime(2026, 12, 1, tzinfo=UTC)
WORDS = ("insulation", "ventilation", "heat", "evidence", "tenant", "funding", "boiler", "grant")


def vectorise(text: str) -> list[float]:
    lowered = text.lower()
    return [float(len(re.findall(w, lowered))) + 0.01 for w in WORDS]


class FakeEmbedder:
    model = "fake-embedding"

    def __init__(self, fail: bool = False) -> None:
        self.calls: list[list[str]] = []
        self.fail = fail

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        if self.fail:
            raise RuntimeError("deployment unavailable")
        self.calls.append(list(texts))
        return [vectorise(t) for t in texts]


def snapshot(title: str, pages: list[str]) -> str:
    head = (
        f"---\ntitle: {title}\n---\n\n> [!NOTE]\n"
        "> Converted from the [original PDF](https://www.gov.uk/government/synthetic.pdf) "
        "on 1 December 2026.\n\n"
        "## Extraction note\n\nText was extracted page by page.\n\n"
    )
    return head + "".join(
        f"### Page {n}\n\n````text\n{t}\n````\n\n" for n, t in enumerate(pages, 1)
    )


class Fixture:
    def __init__(self, test: unittest.TestCase, annex_pages: list[str] | None = None) -> None:
        self.dir = tempfile.TemporaryDirectory()
        test.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)
        pages = annex_pages or [
            "Grant allocation uses boiler age and funding bands.",
            "Evidence of insulation and ventilation is kept per home.\n" * 30
            + "The final line says heat pump evidence needs a tenant signature.",
            "Tenant funding evidence and grant claims are checked.",
            "Insulation grant evidence for funding claims.",
            "Another funding evidence page about a grant.",
            "Unrelated administrative page.",
        ]
        (self.root / "annex.md").write_text(snapshot("Annex", pages))
        (self.root / "response.md").write_text(
            "---\ntitle: Response\n---\n\n"
            "> Converted from the [original](https://www.gov.uk/synthetic) on 1 December 2026.\n\n"
            "## Heat pump grants\n\nBoiler replacement grant funding for social landlords.\n"
        )
        meta = dict(
            authority_type="funding_condition",
            status="guidance",
            completeness="full",
            change_likelihood="Low",
            cadence="Monthly",
            effective=None,
        )
        register = dict(
            owner="owner",
            retrieved="2026-12-01",
            sources=[
                dict(id=ANNEX, file="annex.md", title="Annex", **meta),
                dict(id=RESPONSE, file="response.md", title="Response", **meta),
            ],
            gaps=[
                dict(
                    id="gap-trustmark",
                    topic="TrustMark",
                    keywords=["trustmark"],
                    reason="No TrustMark scheme rules are held locally.",
                )
            ],
        )
        (self.root / "register.json").write_text(json.dumps(register))
        self.law = LawStore(str(self.root / "law.db"), str(self.root / "blobs"))  # type: ignore[no-untyped-call]
        test.addCleanup(self.law.close)
        self.law.seed(  # type: ignore[no-untyped-call]
            self.root, self.root / "register.json", today="2026-12-01"
        )


class PageEmbeddingsTests(unittest.TestCase):
    def ground(self, fx: Fixture, embedder: FakeEmbedder, question: str) -> dict[str, Any]:
        retriever = fx.__dict__.setdefault("retrievers", {}).setdefault(
            id(embedder), page_embeddings.PageRetriever(fx.law.sql, embedder)
        )
        grounding = ReferenceGrounding(fx.law, clock=lambda: NOW, pages=retriever)
        return grounding("funding-evidence", question)

    def test_index_is_idempotent_and_one_row_per_page(self) -> None:
        fx, emb = Fixture(self), FakeEmbedder()
        first = page_embeddings.index_pages(fx.law, emb)
        self.assertEqual(first, dict(pages=6, embedded=6))
        rows = fx.law.sql.all("SELECT page, source_id FROM reg_page_embedding ORDER BY page")
        self.assertEqual([r["page"] for r in rows], [1, 2, 3, 4, 5, 6])
        self.assertEqual({r["source_id"] for r in rows}, {ANNEX})
        self.assertEqual(page_embeddings.index_pages(fx.law, emb), dict(pages=6, embedded=0))
        self.assertEqual(sum(len(c) for c in emb.calls), 6)

    def test_changed_page_text_is_reembedded(self) -> None:
        fx, emb = Fixture(self), FakeEmbedder()
        page_embeddings.index_pages(fx.law, emb)
        fx.law.sql.run("UPDATE reg_page_embedding SET text_hash='stale' WHERE page=3")
        fx.law.sql.commit()
        self.assertEqual(page_embeddings.index_pages(fx.law, emb)["embedded"], 1)

    def test_top_four_pages_with_page_numbers_and_late_match_excerpt(self) -> None:
        fx, emb = Fixture(self), FakeEmbedder()
        page_embeddings.index_pages(fx.law, emb)
        bundle = self.ground(fx, emb, "funding evidence grant insulation ventilation")
        paged = [s for s in bundle["sources"] if "page" in s]
        self.assertEqual(len(paged), 4)
        self.assertEqual(len({s["id"] for s in paged}), 4)
        self.assertTrue(all(s["provision"].endswith(f"Page {s['page']}") for s in paged))
        self.assertTrue(all(s["link"].startswith("/api/law/provisions/") for s in paged))
        late = self.ground(fx, emb, "heat pump tenant signature")
        page2 = next(s for s in late["sources"] if s.get("page") == 2)
        self.assertIn("heat pump evidence needs a tenant signature", page2["text"])
        self.assertTrue(page2["excerpt_truncated"])

    def test_unpaged_source_and_gap_stay_on_keyword_retrieval(self) -> None:
        fx, emb = Fixture(self), FakeEmbedder()
        page_embeddings.index_pages(fx.law, emb)
        bundle = self.ground(fx, emb, "TrustMark boiler grant funding for social landlords")
        ids = [s["id"] for s in bundle["sources"]]
        self.assertTrue(any(i.startswith(RESPONSE) for i in ids))
        self.assertTrue(any("page" in s for s in bundle["sources"]))
        self.assertIn("No TrustMark scheme rules are held locally.", bundle["gaps"])

    def test_falls_back_to_current_retrieval(self) -> None:
        fx = Fixture(self)
        question = "boiler grant funding"
        plain = ReferenceGrounding(fx.law, clock=lambda: NOW)("funding-evidence", question)
        self.assertTrue(plain["sources"])
        # No table yet, then a failing deployment, then an empty table: all give the plain bundle.
        self.assertEqual(self.ground(fx, FakeEmbedder(), question), plain)
        page_embeddings.ensure_table(fx.law)
        self.assertEqual(self.ground(fx, FakeEmbedder(fail=True), question), plain)
        self.assertEqual(self.ground(fx, FakeEmbedder(), question), plain)

    def test_failed_embedder_is_not_retried_straight_away(self) -> None:
        fx, emb = Fixture(self), FakeEmbedder(fail=True)
        retriever = page_embeddings.PageRetriever(fx.law.sql, emb)
        with self.assertLogs(page_embeddings.LOG, "WARNING"):
            self.assertEqual(retriever("funding evidence", [ANNEX]), [])
        emb.fail = False
        self.assertEqual(retriever("funding evidence", [ANNEX]), [])
        self.assertEqual(emb.calls, [])

    def test_question_with_prohibited_content_is_not_sent_to_the_embedder(self) -> None:
        fx, emb = Fixture(self), FakeEmbedder()
        page_embeddings.index_pages(fx.law, emb)
        calls = len(emb.calls)
        bundle = self.ground(fx, emb, "grant for resident jane@example.org funding")
        self.assertEqual(len(emb.calls), calls)
        self.assertFalse(any("page" in s for s in bundle["sources"]))

    def test_second_grounding_reuses_the_query_vector(self) -> None:
        fx, emb = Fixture(self), FakeEmbedder()
        page_embeddings.index_pages(fx.law, emb)
        calls = len(emb.calls)
        first = self.ground(fx, emb, "funding evidence grant")
        emb.fail = True
        self.assertEqual(self.ground(fx, emb, "funding evidence grant"), first)
        self.assertEqual(len(emb.calls), calls + 1)

    def test_embedding_call_logs_measured_tokens_and_estimated_cost(self) -> None:
        reply = json.dumps(
            {"data": [{"index": 0, "embedding": [0.1]}], "usage": {"total_tokens": 500000}}
        ).encode()

        class Response:
            def __enter__(self) -> Response:
                return self

            def __exit__(self, *exc: object) -> None:
                return None

            def read(self, *_: object) -> bytes:
                return reply

        embedder = page_embeddings.AzureEmbedder("https://x", token=lambda: "t")
        with (
            unittest.mock.patch.object(
                page_embeddings.urllib.request, "urlopen", return_value=Response()
            ),
            self.assertLogs(page_embeddings.LOG, "INFO") as logs,
        ):
            embedder.embed(["a page"])
        self.assertIn("tokens=500000 est_cost_usd=0.010000", logs.output[0])

    def test_sql_file_mirrors_the_indexer_ddl(self) -> None:
        sql = (
            Path(__file__).resolve().parents[3] / "infra" / "sql" / "page-embeddings.sql"
        ).read_text()
        self.assertIn(page_embeddings.MSSQL_DDL + ";", sql)


if __name__ == "__main__":
    unittest.main()
