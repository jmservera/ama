"""Versioned law store seeded from the dated local regulatory snapshots (ADR 0005, phase 1).

Sources, versions and provisions are append-only: a newer retrieval becomes a new
version and existing rows and snapshot files are never changed. The deployed backend
is Azure SQL (MssqlDb, append-only ledger tables) with snapshots in an immutable Azure
Blob container (AzureBlobSnapshots). sqlite3 (SqliteDb) and a local folder
(LocalSnapshots) are the local test doubles only. Snapshots are written once and
content addressed. The keyword retrieval index is derived and is rebuilt from the
provision table. Reading needs no AI. Missing sources are gaps and
are answered as "no source held". Nothing here is legal advice or approval.
"""
import hashlib
import json
import os
import re
import sqlite3
import stat
import sys
import threading
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from zava_forward.core import telemetry

REGISTER = Path(__file__).resolve().parent / "law" / "law-source-register.json"
NO_SOURCE = "No source is held for this topic. Do not rely on this system; ask the named owner."
PARTIAL = "This source is held only in part, so the answer may be incomplete."
NOT_REVIEWED = "Not yet reviewed by a named owner. This is a reference copy, not legal advice."
FUTURE_PHASE = "Uncommenced future phase, not an active operational rule."
STATUSES = ("in_force", "guidance", "consultation", "future_phase", "historical")
COMPLETENESS = ("full", "partial")

APPEND_ONLY = ("reg_source", "reg_version", "reg_provision", "reg_gap")
SQLITE_DDL = (
    "CREATE TABLE IF NOT EXISTS reg_source (id TEXT PRIMARY KEY, title TEXT NOT NULL, official_url TEXT, authority_type TEXT NOT NULL, jurisdiction TEXT NOT NULL, owner TEXT NOT NULL, change_likelihood TEXT NOT NULL, cadence TEXT NOT NULL, local_file TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS reg_version (source_id TEXT NOT NULL, version INTEGER NOT NULL, status TEXT NOT NULL, effective TEXT, retrieved TEXT NOT NULL, reviewed TEXT, review_status TEXT NOT NULL, content_hash TEXT NOT NULL, blob_path TEXT NOT NULL, parse_result TEXT NOT NULL, completeness TEXT NOT NULL, completeness_note TEXT, PRIMARY KEY (source_id, version))",
    "CREATE TABLE IF NOT EXISTS reg_provision (id TEXT PRIMARY KEY, source_id TEXT NOT NULL, version INTEGER NOT NULL, ordinal INTEGER NOT NULL, heading_path TEXT NOT NULL, text TEXT NOT NULL, hash TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS reg_gap (id TEXT PRIMARY KEY, topic TEXT NOT NULL, keywords TEXT NOT NULL, reason TEXT NOT NULL, recorded TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS reg_index (term TEXT NOT NULL, provision_id TEXT NOT NULL, hits INTEGER NOT NULL, PRIMARY KEY (term, provision_id))",
)
MSSQL_DDL = (
    "CREATE TABLE reg_source (id VARCHAR(100) PRIMARY KEY, title NVARCHAR(400) NOT NULL, official_url NVARCHAR(1000) NULL, authority_type VARCHAR(40) NOT NULL, jurisdiction VARCHAR(40) NOT NULL, owner NVARCHAR(200) NOT NULL, change_likelihood NVARCHAR(100) NOT NULL, cadence NVARCHAR(200) NOT NULL, local_file NVARCHAR(300) NOT NULL)",
    "CREATE TABLE reg_version (source_id VARCHAR(100) NOT NULL, version INT NOT NULL, status VARCHAR(20) NOT NULL, effective VARCHAR(10) NULL, retrieved VARCHAR(10) NOT NULL, reviewed VARCHAR(10) NULL, review_status VARCHAR(40) NOT NULL, content_hash CHAR(64) NOT NULL, blob_path NVARCHAR(400) NOT NULL, parse_result VARCHAR(40) NOT NULL, completeness VARCHAR(10) NOT NULL, completeness_note NVARCHAR(400) NULL, PRIMARY KEY (source_id, version))",
    "CREATE TABLE reg_provision (id VARCHAR(140) PRIMARY KEY, source_id VARCHAR(100) NOT NULL, version INT NOT NULL, ordinal INT NOT NULL, heading_path NVARCHAR(600) NOT NULL, text NVARCHAR(MAX) NOT NULL, hash CHAR(64) NOT NULL)",
    "CREATE TABLE reg_gap (id VARCHAR(100) PRIMARY KEY, topic NVARCHAR(200) NOT NULL, keywords NVARCHAR(400) NOT NULL, reason NVARCHAR(400) NOT NULL, recorded VARCHAR(10) NOT NULL)",
    "CREATE TABLE reg_index (term VARCHAR(100) NOT NULL, provision_id VARCHAR(140) NOT NULL, hits INT NOT NULL, PRIMARY KEY (term, provision_id))",
)
LEDGER_SUFFIX = " WITH (LEDGER = ON (APPEND_ONLY = ON))"

URL = re.compile(r"Converted from the \[[^\]]*\]\((https?://[^)\s]+)\)")
HEADING = re.compile(r"^(#{1,4})\s+(.+?)\s*$")
TOKEN = re.compile(r"[a-z0-9]{3,}")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def _split(text):
    """Yield (heading_path, body, first_line, last_line) per provision; lines index text.split("\n"), last inclusive."""
    lines = text.split("\n")
    offset = 0
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
        offset = end + 1
    stack, out, buf, path = [], [], [], "Introduction"
    start = offset

    def flush(stop):
        body = "\n".join(buf).strip()
        if body:
            out.append((path, body, start, stop))

    for i in range(offset, len(lines)):
        m = HEADING.match(lines[i])
        if m:
            flush(i - 1)
            buf.clear()
            start = i
            level = len(m.group(1))
            stack[:] = [(lv, t) for lv, t in stack if lv < level] + [(level, m.group(2))]
            path = " > ".join(t for _, t in stack)
        else:
            buf.append(lines[i])
    flush(len(lines) - 1)
    return out


def split_provisions(text):
    """Split Markdown into (heading_path, text) provisions at headings, skipping the frontmatter."""
    return [(path, body) for path, body, _, _ in _split(text)]


class SnapshotIntegrityError(Exception):
    """The saved copy no longer matches its recorded hash."""


def terms(text):
    return TOKEN.findall(text.lower())


class LocalSnapshots:
    """Test double for the snapshot store: write-once files in a folder. Not for deployment."""

    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def put(self, rel, raw):
        """Write a snapshot once. Identical bytes are a no-op; different bytes under the same name raise FileExistsError."""
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(p, "xb") as fh:
                fh.write(raw)
        except FileExistsError:
            if p.read_bytes() != raw:
                raise
            return
        p.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

    def get(self, rel):
        return (self.root / rel).read_bytes()


class AzureBlobSnapshots:
    """Snapshots in an Azure Blob container. Writes never overwrite; the container should also carry an
    immutability (WORM) policy, which is infrastructure and is not proven by this code."""

    def __init__(self, container):
        self.container = container

    @classmethod
    def from_env(cls, env=None):
        env = os.environ if env is None else env
        url, name = env.get("ZF_LAW_BLOB_ACCOUNT_URL"), env.get("ZF_LAW_BLOB_CONTAINER")
        if not url or not name:
            raise SystemExit("ZF_LAW_STORE=mssql needs ZF_LAW_BLOB_ACCOUNT_URL and ZF_LAW_BLOB_CONTAINER.")
        from azure.identity import DefaultAzureCredential
        from azure.storage.blob import BlobServiceClient
        return cls(BlobServiceClient(url, credential=DefaultAzureCredential()).get_container_client(name))

    def put(self, rel, raw):
        from azure.core.exceptions import ResourceExistsError
        try:
            self.container.upload_blob(rel, raw, overwrite=False)
        except ResourceExistsError:
            if self.get(rel) != raw:
                raise FileExistsError(rel)

    def get(self, rel):
        return self.container.download_blob(rel).readall()


class SqliteDb:
    """Local test double for the SQL backend."""
    dialect = "sqlite"
    ledger = False
    dberror = sqlite3.DatabaseError

    def __init__(self, path=None, connection=None):
        self.lock = threading.RLock()
        self.db = connection if connection is not None else sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        for ddl in SQLITE_DDL:
            self.db.execute(ddl)
        for t in APPEND_ONLY:
            for op in ("UPDATE", "DELETE"):
                self.db.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_no_{op.lower()} BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT, '{t} is append-only'); END")
        self.db.commit()

    def all(self, sql, args=()):
        with self.lock:
            return [dict(r) for r in self.db.execute(sql, args).fetchall()]

    def begin(self):
        self.db.execute("BEGIN IMMEDIATE")

    @property
    def integrity_error(self):
        return sqlite3.IntegrityError

    def run(self, sql, args=()):
        self.db.execute(sql, args)

    def many(self, sql, rows):
        self.db.executemany(sql, rows)

    def insert_ignore(self, table, key, sql, args):
        if not self.all(f"SELECT {key} FROM {table} WHERE {key}=?", (args[0],)):
            self.run(sql, args)

    def limited(self, sql):
        return sql + " LIMIT ?"

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()

    def close(self):
        self.db.close()


class MssqlDb:
    """Azure SQL (or SQL Server in CI) backend reusing the store's connection settings (ZF_SQL_*)."""
    dialect = "mssql"

    def __init__(self, env=None):
        from zava_forward.core.mssqlstore import LOCK_RETRY_ATTEMPTS, _Conn, connection_string
        env = os.environ if env is None else env
        self.lock = threading.RLock()
        self.db = _Conn(connection_string(env), env.get("ZF_SQL_TOKEN"))
        # A long SQL writer must delay start-up, not exit the process (issue #2244); LawStore ends this once seeded.
        self.db.startup_retries = LOCK_RETRY_ATTEMPTS - 1
        self.ledger = bool(self.db.execute("SELECT is_ledger_on FROM sys.databases WHERE name = DB_NAME()").fetchone()[0])
        self.in_tran = False
        if self._schema_current():
            return
        self.db.execute("BEGIN IMMEDIATE")
        try:
            for t, ddl in zip(APPEND_ONLY + ("reg_index",), MSSQL_DDL):
                ddl = ddl + LEDGER_SUFFIX if self.ledger and t in APPEND_ONLY else ddl
                self.db.execute(f"IF OBJECT_ID(N'{t}', N'U') IS NULL {ddl}")
            if self.ledger:
                for t in APPEND_ONLY:
                    kind = self.db.execute(f"SELECT ledger_type_desc FROM sys.tables WHERE name = N'{t}'").fetchone()[0]
                    if kind != "APPEND_ONLY_LEDGER_TABLE":
                        raise SystemExit(f"{t} is a {kind}, not an append-only ledger table; drop and recreate it before starting.")
            else:
                for t in APPEND_ONLY:
                    self.db.execute(f"IF OBJECT_ID(N'{t}_append_only', N'TR') IS NULL EXEC(N'CREATE TRIGGER {t}_append_only ON {t} "
                                    f"INSTEAD OF UPDATE, DELETE AS THROW 50001, ''{t} is append-only'', 1')")
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        self.in_tran = False

    def _schema_current(self):
        """Read-only: every table and append-only guard exists, so start-up needs no write lock (issue #2244).

        A wrong ledger kind is not current; the locked path reports it."""
        have = {r[0] for r in self.db.execute("SELECT name FROM sys.tables").fetchall()}
        if not set(APPEND_ONLY + ("reg_index",)) <= have:
            return False
        if self.ledger:
            kinds = {r[0]: r[1] for r in self.db.execute("SELECT name, ledger_type_desc FROM sys.tables").fetchall()}
            return all(kinds.get(t) == "APPEND_ONLY_LEDGER_TABLE" for t in APPEND_ONLY)
        triggers = {r[0] for r in self.db.execute("SELECT name FROM sys.triggers").fetchall()}
        return {f"{t}_append_only" for t in APPEND_ONLY} <= triggers

    def end_startup(self):
        self.db.startup_retries = 0

    @property
    def dberror(self):
        import mssql_python
        return mssql_python.Error

    def all(self, sql, args=()):
        with self.lock:
            cur = self.db.execute(sql, args)
            names = [d[0] for d in cur.cur.description]
            return [dict(zip(names, r)) for r in cur.fetchall()]

    def begin(self):
        self._begin()

    @property
    def integrity_error(self):
        import mssql_python
        return mssql_python.IntegrityError

    def run(self, sql, args=()):
        self._begin()
        self.db.execute(sql, args)

    def many(self, sql, rows):
        self._begin()
        self.db.executemany(sql, rows)

    def _begin(self):
        if not self.in_tran:
            self.db.execute("BEGIN IMMEDIATE")
            self.in_tran = True

    def insert_ignore(self, table, key, sql, args):
        self.run(f"IF NOT EXISTS (SELECT 1 FROM {table} WHERE {key} = ?) {sql}", (args[0],) + tuple(args))

    def limited(self, sql):
        return sql + " OFFSET 0 ROWS FETCH NEXT ? ROWS ONLY"

    def commit(self):
        if self.in_tran:
            self.db.execute("COMMIT")
            self.in_tran = False

    def rollback(self):
        if self.in_tran:
            self.db.execute("ROLLBACK")
            self.in_tran = False

    def close(self):
        self.db.close()


class LawStore:
    def __init__(self, db_path=None, blob_dir=None, db=None, blobs=None):
        """Local test double by default (sqlite file and blob folder); pass db and blobs for Azure SQL and Azure Blob."""
        self.sql = db or SqliteDb(db_path)
        self.blobs = blobs or LocalSnapshots(blob_dir)
        from zava_forward.core.rulecards import RuleCardStore
        try:
            self.rules = RuleCardStore(self.sql)
            self.rules.seed()
        finally:
            end_startup = getattr(self.sql, "end_startup", None)
            if end_startup:
                end_startup()

    @contextmanager
    def transaction(self):
        with self.sql.lock:
            self.sql.begin()
            try:
                yield
                self.sql.commit()
            except BaseException:
                self.sql.rollback()
                raise

    @classmethod
    def from_env(cls, env=None):
        env = os.environ if env is None else env
        if (env.get("ZF_LAW_STORE") or "sqlite").lower() == "mssql":
            return cls(db=MssqlDb(env), blobs=AzureBlobSnapshots.from_env(env))
        if not env.get("ZF_LAW_DB"):
            return None
        return cls(env["ZF_LAW_DB"], env.get("ZF_LAW_BLOBS", "/state/law-blobs"))

    def close(self):
        self.sql.close()

    def seed(self, regulatory_dir, register_path=REGISTER, today=None):
        with self.sql.lock:
            with self.transaction():
                report = self._seed(regulatory_dir, register_path, today)
            self.rebuild_index()
            return report

    def _seed(self, regulatory_dir, register_path, today):
        """Load the register and snapshots. Idempotent: an unchanged hash adds nothing; a changed one adds a version."""
        reg = json.loads(Path(register_path).read_text())
        root, report = Path(regulatory_dir), dict(added=[], unchanged=[], missing_files=[])
        today = today or date.today().isoformat()
        for s in reg["sources"]:
            f = root / s["file"]
            if not f.is_file():
                report["missing_files"].append(s["id"])
                continue
            raw = f.read_bytes()
            digest = sha256(raw)
            last = self.sql.all("SELECT MAX(version) v FROM reg_version WHERE source_id=?", (s["id"],))[0]["v"] or 0
            if last and self.sql.all("SELECT 1 x FROM reg_version WHERE source_id=? AND version=? AND content_hash=?", (s["id"], last, digest)):
                report["unchanged"].append(s["id"])
                continue
            text = raw.decode("utf-8")
            m = URL.search(text)
            if not self.sql.all("SELECT 1 x FROM reg_source WHERE id=?", (s["id"],)):
                self.sql.run("INSERT INTO reg_source VALUES (?,?,?,?,?,?,?,?,?)", (
                    s["id"], s["title"], m.group(1) if m else None, s["authority_type"], "UK", reg["owner"],
                    s["change_likelihood"], s["cadence"], s["file"]))
            v = last + 1
            blob = self._write_blob(s["id"], v, digest, raw)
            provisions = split_provisions(text)
            self.sql.run("INSERT INTO reg_version VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                s["id"], v, s["status"], s.get("effective"), reg["retrieved"], None, "not_reviewed", digest, blob,
                "ok" if provisions else "empty", s["completeness"], s.get("completeness_note")))
            for i, (path, body) in enumerate(provisions, 1):
                self.sql.run("INSERT INTO reg_provision VALUES (?,?,?,?,?,?,?)", (
                    f"{s['id']}@v{v}#{i:04d}", s["id"], v, i, path, body, sha256(body.encode())))
            if last:
                self.rules._source_changed(s["id"], v, today, s.get("effective"), last)
            report["added"].append(f"{s['id']}@v{v}")
        for g in reg["gaps"]:
            self.sql.insert_ignore("reg_gap", "id", "INSERT INTO reg_gap VALUES (?,?,?,?,?)", (g["id"], g["topic"], json.dumps(g["keywords"]), g["reason"], today))
        return report

    def _write_blob(self, source_id, version, digest, raw):
        rel = f"{source_id}/v{version}-{digest[:16]}.md"
        self.blobs.put(rel, raw)
        return rel

    def verify_snapshot(self, source_id, version):
        rows = self.sql.all("SELECT content_hash, blob_path FROM reg_version WHERE source_id=? AND version=?", (source_id, version))
        if not rows:
            raise KeyError(source_id)
        return sha256(self.blobs.get(rows[0]["blob_path"])) == rows[0]["content_hash"]

    def rebuild_index(self):
        """Derive the retrieval index from SQL only. Current versions only; older ones stay readable but are not retrieved."""
        with self.transaction():
            return self._rebuild_index()

    def _rebuild_index(self):
        self.sql.run("DELETE FROM reg_index")
        rows = self.sql.all("SELECT p.id, p.heading_path, p.text FROM reg_provision p JOIN (SELECT source_id, MAX(version) v FROM reg_version GROUP BY source_id) c ON c.source_id=p.source_id AND c.v=p.version")
        for r in rows:
            counts = {}
            for t in terms(r["heading_path"] + " " + r["text"]):
                counts[t] = counts.get(t, 0) + 1
            self.sql.many("INSERT INTO reg_index VALUES (?,?,?)", [(t, r["id"], n) for t, n in counts.items()])
        return len(rows)

    def _source(self, row):
        d = dict(row)
        d["caveats"] = self._caveats(d)
        return d

    @staticmethod
    def _caveats(d):
        out = []
        if d.get("completeness") == "partial":
            out.append(PARTIAL + (" " + d["completeness_note"] if d.get("completeness_note") else ""))
        if d.get("status") == "historical":
            out.append("Historical source. Not the current operational authority.")
        if d.get("status") == "consultation":
            out.append("Consultation material, not a final rule.")
        if d.get("status") == "future_phase":
            out.append(FUTURE_PHASE)
        if d.get("review_status") != "reviewed":
            out.append(NOT_REVIEWED)
        return out

    def sources(self):
        with telemetry.operation("reference.read") as observation:
            out = self._sources()
            observation.reference("sources", results=len(out["sources"]))
            return out

    def _sources(self):
        rows = self.sql.all("SELECT s.*, v.version, v.status, v.effective, v.retrieved, v.reviewed, v.review_status, v.content_hash, v.completeness, v.completeness_note FROM reg_source s JOIN reg_version v ON v.source_id=s.id AND v.version=(SELECT MAX(version) FROM reg_version WHERE source_id=s.id) ORDER BY s.id")
        return dict(sources=[self._source(r) for r in rows], gaps=self.gaps())

    def gaps(self):
        return [dict(id=r["id"], topic=r["topic"], keywords=json.loads(r["keywords"]), reason=r["reason"], recorded=r["recorded"], answer=NO_SOURCE)
                for r in self.sql.all("SELECT * FROM reg_gap ORDER BY id")]

    def source(self, source_id):
        with telemetry.operation("reference.read") as observation:
            observation.reference("source", source_id=source_id)
            out = self._source_detail(source_id)
            observation.reference("source", results=len(out["provisions"]))
            return out

    def _source_detail(self, source_id):
        found = self.sql.all("SELECT * FROM reg_source WHERE id=?", (source_id,))
        if not found:
            raise KeyError(source_id)
        s = found[0]
        versions = [self._source(dict(r, **{"title": s["title"]})) for r in self.sql.all("SELECT * FROM reg_version WHERE source_id=? ORDER BY version DESC", (source_id,))]
        provisions = self.sql.all("SELECT id, version, ordinal, heading_path, hash FROM reg_provision WHERE source_id=? AND version=? ORDER BY ordinal", (source_id, versions[0]["version"]))
        return dict(source=s, versions=versions, provisions=provisions)

    def provision(self, pid):
        with telemetry.operation("reference.read") as observation:
            out = self._provision(pid)
            observation.reference(
                "provision", source_id=out["source_id"], version=out["version"], ordinal=out["ordinal"]
            )
            return out

    def provisions(self, pids):
        """Many provisions in one read, in the order asked; a missing id raises KeyError."""
        pids = list(pids)
        with telemetry.operation("reference.read") as observation:
            found = self._provisions(pids)
            observation.reference("provision", results=len(pids))
            return [found[pid] for pid in pids]

    def _provision(self, pid):
        found = self.sql.all("SELECT p.*, v.status, v.effective, v.retrieved, v.review_status, v.completeness, v.completeness_note, s.title, s.official_url, s.authority_type FROM reg_provision p JOIN reg_version v ON v.source_id=p.source_id AND v.version=p.version JOIN reg_source s ON s.id=p.source_id WHERE p.id=?", (pid,))
        if not found:
            raise KeyError(pid)
        return self._source(found[0])

    def _provisions(self, pids):
        """One query for many provisions (same columns as _provision), keyed by id."""
        if not pids:
            return {}
        marks = ",".join("?" * len(pids))
        rows = self.sql.all("SELECT p.*, v.status, v.effective, v.retrieved, v.review_status, v.completeness, v.completeness_note, s.title, s.official_url, s.authority_type FROM reg_provision p JOIN reg_version v ON v.source_id=p.source_id AND v.version=p.version JOIN reg_source s ON s.id=p.source_id WHERE p.id IN (" + marks + ")", tuple(pids))
        found = {row["id"]: self._source(row) for row in rows}
        for pid in pids:
            if pid not in found:
                raise KeyError(pid)
        return found

    def document(self, pid):
        """Whole saved document behind one provision id, verified against its recorded hash.

        The id binds source, saved version and ordinal, so a newer version is never substituted.
        The cited range is returned only when the re-split provision matches the stored text and hash.
        """
        with telemetry.operation("reference.read") as observation:
            return self._document(pid, observation)

    def _document(self, pid, observation):
        prov = self._provision(pid)
        observation.reference(
            "document", source_id=prov["source_id"], version=prov["version"], ordinal=prov["ordinal"]
        )
        rows = self.sql.all(
            "SELECT content_hash, blob_path FROM reg_version WHERE source_id=? AND version=?",
            (prov["source_id"], prov["version"]),
        )
        if not rows:
            raise KeyError(pid)
        raw = self.blobs.get(rows[0]["blob_path"])
        if sha256(raw) != rows[0]["content_hash"]:
            observation.annotate(outcome="integrity_failed")
            raise SnapshotIntegrityError(pid)
        observation.reference("document", size=len(raw))
        text = raw.decode("utf-8")
        latest = self.sql.all(
            "SELECT MAX(version) v FROM reg_version WHERE source_id=?", (prov["source_id"],)
        )[0]["v"]
        cited, reason = (
            None,
            "The saved copy was read in full, but the cited passage could not be matched to an exact location in it.",
        )
        parts = _split(text)
        if 0 < prov["ordinal"] <= len(parts):
            path, body, first, last = parts[prov["ordinal"] - 1]
            if (
                path == prov["heading_path"]
                and body == prov["text"]
                and sha256(body.encode()) == prov["hash"]
            ):
                cited, reason = (
                    dict(
                        ordinal=prov["ordinal"], heading_path=path, start_line=first, end_line=last
                    ),
                    "",
                )
        return dict(
            id=prov["id"],
            source_id=prov["source_id"],
            version=prov["version"],
            latest_version=latest,
            title=prov["title"],
            heading_path=prov["heading_path"],
            authority_type=prov["authority_type"],
            status=prov["status"],
            effective=prov["effective"],
            retrieved=prov["retrieved"],
            review_status=prov["review_status"],
            completeness=prov["completeness"],
            caveats=prov["caveats"],
            official_url=prov["official_url"],
            content_hash=rows[0]["content_hash"],
            text=text,
            cited=cited,
            cited_reason=reason,
        )

    def search(self, query, limit=10, *, source_ids=None):
        """Keyword retrieval with caveats. Gap topics are answered as no source held, never guessed."""
        if source_ids is not None and (
            not isinstance(source_ids, (list, tuple))
            or not 1 <= len(source_ids) <= 32
            or any(not isinstance(s, str) or not 1 <= len(s) <= 128 for s in source_ids)
        ):
            raise ValueError("Reference source scope must contain 1-32 bounded source IDs.")
        with telemetry.operation("reference.read") as observation:
            out = self._search(query, limit, source_ids)
            observation.reference("search", results=len(out["results"]), query=query)
            return out

    def _search(self, query, limit, source_ids):
        q = query.lower()
        no_source = [g for g in self.gaps() if any(k in q for k in g["keywords"])]
        words = sorted(set(terms(q)))
        results = []
        if words:
            marks = ",".join("?" * len(words))
            scope = ""
            params = words
            if source_ids is not None:
                scope = " AND provision_id IN (SELECT id FROM reg_provision WHERE source_id IN (" + ",".join("?" * len(source_ids)) + "))"
                params = [*words, *source_ids]
            ranked = self.sql.all(self.sql.limited(f"SELECT provision_id, SUM(hits) score FROM reg_index WHERE term IN ({marks}){scope} GROUP BY provision_id ORDER BY score DESC, provision_id"), (*params, limit))
            by_id = self._provisions([r["provision_id"] for r in ranked])
            for r in ranked:
                p = dict(by_id[r["provision_id"]])
                p["text"] = p["text"][:400]
                p["score"] = r["score"]
                results.append(p)
        caveats = sorted({c for r in results for c in r["caveats"]})
        return dict(query=query, results=results, caveats=caveats, no_source_held=no_source,
                    answer=None if results else NO_SOURCE)


def main(argv=None):
    a = argv or sys.argv[1:]
    if (os.environ.get("ZF_LAW_STORE") or "").lower() == "mssql":
        if len(a) != 1:
            sys.exit("usage: ZF_LAW_STORE=mssql python -m zava_forward.core.lawstore REGULATORY_DIR (Azure SQL and Blob settings from ZF_SQL_* and ZF_LAW_BLOB_*)")
        store = LawStore.from_env()
    elif len(a) != 3:
        sys.exit("usage: python -m zava_forward.core.lawstore REGULATORY_DIR DB_FILE BLOB_DIR")
    else:
        store = LawStore(a[1], a[2])
    print(json.dumps(store.seed(a[0]), indent=2))


if __name__ == "__main__":
    main()
