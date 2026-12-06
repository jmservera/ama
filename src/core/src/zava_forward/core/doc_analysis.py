"""Automatic, asynchronous AI summary and gap analysis of an uploaded document (Refs #2767).

`schedule` records `analysis.state = queued` on the document and returns at once. A small worker
pool then reads the document (the existing `read_document` path, which stores the summary) and
runs the existing read-only gap check, and records a bounded result on the document. Nothing here
approves, edits or files anything: the summary and the gap items stay AI proposals for a person.

Only fixed labels are stored, never exception text. A document left `queued` or `running` for more
than 15 minutes with no job in this process (for example after a restart) is reported as
`interrupted`; a younger one may be running on another replica and stays pending.
`ZF_AUTO_DOC_ANALYSIS=0` turns the automatic run off.
"""

import logging
import os
import threading
from concurrent.futures import Executor, Future, ThreadPoolExecutor
from copy import deepcopy
from datetime import UTC, datetime
from typing import Any

from . import gap_check

PENDING = ("queued", "running")
STALE_SECONDS = 900
FAILED_TEXT = "The automatic check could not finish. Use Read with AI or Check Documents for Gaps."
INTERRUPTED_TEXT = (
    "The automatic check was interrupted. Use Read with AI or Check Documents for Gaps."
)

log = logging.getLogger(__name__)


def enabled(env: Any = None) -> bool:
    return (os.environ if env is None else env).get("ZF_AUTO_DOC_ANALYSIS", "1") != "0"


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _stale(queued_at: Any) -> bool:
    """A pending job may run on another replica, so only an old or undated one counts as lost."""
    try:
        queued = datetime.fromisoformat(str(queued_at))
    except ValueError:
        return True
    if queued.tzinfo is None:
        queued = queued.replace(tzinfo=UTC)
    return (datetime.now(UTC) - queued).total_seconds() > STALE_SECONDS


class DocAnalysis:
    def __init__(self, store: Any, executor: Executor | None = None, workers: int = 2) -> None:
        self.store = store
        self.executor = executor or ThreadPoolExecutor(
            max_workers=workers, thread_name_prefix="doc-analysis"
        )
        self.active: set[tuple[str, str]] = set()
        self.futures: list[Future[None]] = []
        self.guard = threading.Lock()

    def _doc(self, case_id: str, doc_id: str) -> dict[str, Any] | None:
        return next((d for d in self.store._case(case_id)["documents"] if d["id"] == doc_id), None)

    def _set(self, case_id: str, doc_id: str, **fields: Any) -> None:
        with self.store.lock:
            doc = self._doc(case_id, doc_id)
            if doc is not None:
                doc["analysis"] = dict(doc.get("analysis") or {}, **fields)
                self.store.save()

    def schedule(self, user: dict[str, Any], case_id: str, doc_id: str) -> bool:
        """Queue the analysis and return at once; False when it is off or the document is gone."""
        if not enabled():
            return False
        key = (case_id, doc_id)
        with self.store.lock:
            if self._doc(case_id, doc_id) is None:
                return False
            with self.guard:
                self.active.add(key)
            self._set(case_id, doc_id, state="queued", queued_at=_now(), finished_at=None)
        self.futures = [f for f in self.futures if not f.done()]
        try:
            self.futures.append(self.executor.submit(self._job, dict(user), case_id, doc_id))
        except Exception:
            log.exception("Could not queue the automatic document analysis")
            with self.guard:
                self.active.discard(key)
            self._set(case_id, doc_id, state="failed", finished_at=_now(), message=FAILED_TEXT)
            return False
        return True

    def _job(self, user: dict[str, Any], case_id: str, doc_id: str) -> None:
        key = (case_id, doc_id)
        try:
            self._set(case_id, doc_id, state="running")
            summary_source = None
            try:
                read = self.store.read_document(user, case_id, doc_id)
                summary_source = read.get("source")
            except Exception:
                log.exception("Automatic document read failed")
            gap: dict[str, Any] | None = None
            try:
                gap = gap_check.run(self.store, user, case_id)
            except Exception:
                log.exception("Automatic gap check failed")
            if summary_source is None and gap is None:
                self._set(case_id, doc_id, state="failed", finished_at=_now(), message=FAILED_TEXT)
                return
            self._set(
                case_id,
                doc_id,
                state="done",
                finished_at=_now(),
                summary_source=summary_source,
                gap=None
                if gap is None
                else dict(
                    outcome=gap["outcome"],
                    source=gap["source"],
                    model=gap.get("model"),
                    reason=gap.get("reason"),
                    items=[
                        dict(kind=i["kind"], status=i["status"], probability=i["probability"])
                        for i in gap["items"]
                    ],
                ),
            )
        except Exception:
            log.exception("Automatic document analysis failed")
            try:
                self._set(case_id, doc_id, state="failed", finished_at=_now(), message=FAILED_TEXT)
            except Exception:
                log.exception("Could not record the failed analysis")
        finally:
            with self.guard:
                self.active.discard(key)

    def view(self, user: dict[str, Any], case_id: str) -> list[dict[str, Any]] | None:
        """One row per analysed document from the role-projected case; None without access."""
        detail = self.store.detail(case_id, user)
        if detail is None:
            return None
        rows = []
        with self.guard:
            active = set(self.active)
        for doc in detail.get("documents", []):
            analysis = deepcopy(doc.get("analysis"))
            if not isinstance(analysis, dict):
                continue
            if (
                analysis.get("state") in PENDING
                and (case_id, doc["id"]) not in active
                and _stale(analysis.get("queued_at"))
            ):
                analysis.update(state="interrupted", message=INTERRUPTED_TEXT)
            rows.append(
                dict(
                    id=doc["id"],
                    name=doc.get("name"),
                    kind=doc.get("kind"),
                    state=analysis.get("state"),
                    message=analysis.get("message"),
                    summary=doc.get("summary") or None,
                    summary_source=analysis.get("summary_source"),
                    gap=analysis.get("gap"),
                )
            )
        return rows

    def wait(self, timeout: float = 10.0) -> None:
        """Test and shutdown helper: wait for the queued jobs."""
        for future in list(self.futures):
            future.result(timeout)

    def shutdown(self) -> None:
        self.executor.shutdown(wait=False)
