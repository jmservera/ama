"""Page-level embeddings retrieval for staff chat reference grounding.

One row per document page, taken from the extracted text already held in `reg_provision`
(`### Page N` headings). Sources without page headings are not indexed and stay on keyword
retrieval. Every failure returns no hits so the caller falls back to the current retrieval.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import math
import os
import re
import struct
import time
import urllib.request
from collections.abc import Callable, Sequence
from typing import Any, Protocol

TOP_K = 4
RETRY_AFTER_SECONDS = 60
DEFAULT_DEPLOYMENT = "text-embedding-3-small"
API_VERSION = "2024-10-21"
MAX_INPUT_CHARS = 24000  # about 6000 tokens, under the model's 8191-token input limit
BATCH = 16
PRICE_USD_PER_MILLION_TOKENS = 0.02  # text-embedding-3-small list price, an estimate
PAGE_HEADING = re.compile(r"(?:^|>)\s*Page (\d+)\s*$")
LOG = logging.getLogger(__name__)

SQLITE_DDL = (
    "CREATE TABLE IF NOT EXISTS reg_page_embedding "
    "(provision_id TEXT NOT NULL, model TEXT NOT NULL, "
    "source_id TEXT NOT NULL, version INTEGER NOT NULL, page INTEGER NOT NULL, "
    "text_hash TEXT NOT NULL, "
    "vector TEXT NOT NULL, PRIMARY KEY (provision_id, model))"
)
MSSQL_DDL = (
    "IF OBJECT_ID(N'reg_page_embedding', N'U') IS NULL CREATE TABLE reg_page_embedding ("
    "provision_id VARCHAR(140) NOT NULL, model VARCHAR(100) NOT NULL, "
    "source_id VARCHAR(100) NOT NULL, "
    "version INT NOT NULL, page INT NOT NULL, text_hash CHAR(64) NOT NULL, "
    "vector NVARCHAR(MAX) NOT NULL, "
    "CONSTRAINT pk_reg_page_embedding PRIMARY KEY (provision_id, model))"
)


class Embedder(Protocol):
    model: str

    def embed(self, texts: Sequence[str]) -> list[list[float]]: ...


class AzureEmbedder:
    """The deployed text-embedding-3-small deployment, called with a managed-identity token."""

    def __init__(
        self,
        endpoint: str,
        deployment: str = DEFAULT_DEPLOYMENT,
        token: Callable[[], str] | None = None,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.model = deployment
        self.token = token or _managed_identity_token

    @classmethod
    def from_env(cls, env: Any = None) -> AzureEmbedder | None:
        env = os.environ if env is None else env
        endpoint = env.get("AI_ENDPOINT", "")
        if not endpoint:
            return None
        return cls(endpoint, env.get("AI_EMBEDDING_DEPLOYMENT", DEFAULT_DEPLOYMENT))

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        url = (
            f"{self.endpoint}/openai/deployments/{self.model}/embeddings?api-version={API_VERSION}"
        )
        body = json.dumps({"input": [t[:MAX_INPUT_CHARS] for t in texts]}).encode()
        request = urllib.request.Request(
            url,
            body,
            {"Authorization": f"Bearer {self.token()}", "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
        data = payload["data"]
        tokens = int(payload.get("usage", {}).get("total_tokens", 0))
        LOG.info(
            "AI_EMBEDDING_USAGE model=%s inputs=%d tokens=%d est_cost_usd=%.6f",
            self.model,
            len(texts),
            tokens,
            tokens * PRICE_USD_PER_MILLION_TOKENS / 1_000_000,
        )
        return [row["embedding"] for row in sorted(data, key=lambda r: r["index"])]


_cached: dict[str, Any] = {}


def _managed_identity_token() -> str:
    import time

    from zava_forward.core.ai import SCOPE, Ai

    if _cached.get("token") and time.time() < _cached["expires"] - 120:
        return str(_cached["token"])
    _cached["token"], _cached["expires"] = Ai._mi_token(SCOPE)  # type: ignore[no-untyped-call]
    return str(_cached["token"])


def pack(vector: Sequence[float]) -> str:
    return base64.b64encode(struct.pack(f"<{len(vector)}f", *vector)).decode()


def unpack(text: str) -> list[float]:
    raw = base64.b64decode(text)
    return list(struct.unpack(f"<{len(raw) // 4}f", raw))


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


def ensure_table(law: Any) -> None:
    with law.transaction():
        law.sql.run(MSSQL_DDL if law.sql.dialect == "mssql" else SQLITE_DDL)


def page_number(heading_path: str) -> int | None:
    match = PAGE_HEADING.search(heading_path)
    return int(match.group(1)) if match else None


def index_pages(law: Any, embedder: Embedder) -> dict[str, int]:
    """Embed every current-version page that has no row for this model and text. Idempotent."""
    ensure_table(law)
    sql = law.sql
    rows = sql.all(
        "SELECT p.id, p.source_id, p.version, p.heading_path, p.text FROM reg_provision p "
        "JOIN (SELECT source_id, MAX(version) v FROM reg_version GROUP BY source_id) c "
        "ON c.source_id=p.source_id AND c.v=p.version ORDER BY p.id"
    )
    have = {
        (r["provision_id"], r["text_hash"])
        for r in sql.all(
            "SELECT provision_id, text_hash FROM reg_page_embedding WHERE model=?",
            (embedder.model,),
        )
    }
    pages = [(r, page_number(r["heading_path"])) for r in rows]
    todo = []
    for r, page in pages:
        digest = hashlib.sha256(r["text"].encode()).hexdigest()
        if page is not None and (r["id"], digest) not in have:
            todo.append((r, page, digest))
    for start in range(0, len(todo), BATCH):
        chunk = todo[start : start + BATCH]
        vectors = embedder.embed([r["text"] for r, _, _ in chunk])
        if len(vectors) != len(chunk):
            raise ValueError("The embedder returned a different number of vectors than pages.")
        with law.transaction():
            for (r, page, digest), vector in zip(chunk, vectors, strict=True):
                sql.run(
                    "DELETE FROM reg_page_embedding WHERE provision_id=? AND model=?",
                    (r["id"], embedder.model),
                )
                sql.run(
                    "INSERT INTO reg_page_embedding "
                    "(provision_id, model, source_id, version, page, text_hash, vector) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (
                        r["id"],
                        embedder.model,
                        r["source_id"],
                        r["version"],
                        page,
                        digest,
                        pack(vector),
                    ),
                )
    return dict(pages=sum(1 for _, page in pages if page is not None), embedded=len(todo))


class PageRetriever:
    """Top-k pages by cosine similarity to the question; no hits when anything is unavailable."""

    def __init__(self, sql: Any, embedder: Embedder, k: int = TOP_K) -> None:
        self.sql, self.embedder, self.k = sql, embedder, k
        self._queries: dict[str, list[float]] = {}
        self._down_until = 0.0  # after a failure, skip the embedder so chat is not delayed

    def _query_vector(self, question: str) -> list[float]:
        # Chat grounds twice per turn; one vector keeps both bundles identical.
        if question not in self._queries:
            if len(self._queries) >= 64:
                self._queries.clear()
            self._queries[question] = self.embedder.embed([question])[0]
        return self._queries[question]

    def __call__(self, question: str, source_ids: Sequence[str]) -> list[dict[str, Any]]:
        if not question.strip() or not source_ids or time.monotonic() < self._down_until:
            return []
        try:
            vector = self._query_vector(question[:500])
            marks = ",".join("?" * len(source_ids))
            rows = self.sql.all(
                "SELECT e.provision_id, e.source_id, e.page, e.vector FROM reg_page_embedding e "
                "JOIN (SELECT source_id, MAX(version) v FROM reg_version GROUP BY source_id) c "
                "ON c.source_id=e.source_id AND c.v=e.version "
                f"WHERE e.model=? AND e.source_id IN ({marks})",
                (self.embedder.model, *source_ids),
            )
            scored = sorted(
                ((cosine(vector, unpack(r["vector"])), r["provision_id"], r) for r in rows),
                key=lambda t: (-t[0], t[1]),
            )[: self.k]
            return [
                dict(id=r["provision_id"], source_id=r["source_id"], page=r["page"], score=score)
                for score, _, r in scored
            ]
        except Exception:
            self._down_until = time.monotonic() + RETRY_AFTER_SECONDS
            LOG.warning(
                "Page embeddings retrieval unavailable; using keyword retrieval.", exc_info=True
            )
            return []


def from_law(law: Any, env: Any = None) -> PageRetriever | None:
    """A retriever for this law store, or None when no embedding endpoint or SQL adapter exists."""
    embedder = AzureEmbedder.from_env(env)
    sql = getattr(law, "sql", None)
    return PageRetriever(sql, embedder) if embedder is not None and sql is not None else None
