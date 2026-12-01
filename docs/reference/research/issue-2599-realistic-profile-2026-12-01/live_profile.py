"""Live-size synthetic profile of the proposals listing (issue 2599). Run from src/api:
PYTHONPATH=src:tests:../core/src:../agents/src:../core/tests:../agents/tests python3 PROFILE.py [--cprofile]"""
import cProfile, importlib, io, json, pstats, sys, time, unittest, tempfile
from pathlib import Path
from unittest.mock import patch

REPO = Path.cwd().parents[1]
sys.path.insert(0, str(REPO / "support/synthetic-data/retrofit-flow/zava-forward-year-one/generator"))
sys.path.insert(0, str(REPO / "src/core/tests"))
builder = importlib.import_module("build_mvp_dataset")
import test_generated_dataset as tg
import test_mvp, test_quality_sensors as tq
from zava_forward.core.assistants import PURPOSE

MIX = [("funding-evidence", 18), ("assessment-preparation", 18), ("quality-evidence", 11), ("works-resident-coordination", 3)]


def generate():
    out = Path(tempfile.mkdtemp()) / "seed.json"
    with patch.object(builder, "load_register", return_value=tg.register()):
        with patch.object(sys, "argv", ["b", "--seed", "20260901", "--as-of", "2026-10-13", "--out", str(out)]):
            builder.main()
    return json.loads(out.read_text())


class Live(tq.Seed):
    def setUp(self):
        data = generate()
        cases = [c for c in data["cases"] if not c["closed"]][:46]
        test_mvp.DATA = dict(test_mvp.DATA, cases=cases)
        tq.ta.test_mvp.DATA = test_mvp.DATA
        super().setUp()

    def build(self):
        self.mock()
        with self.service.transaction() as db:
            ids = [r[0] for r in db.execute("SELECT id FROM cases WHERE closed=0 ORDER BY id")]
        quality_homes = ids[:11]
        for h in quality_homes:
            for i in range(3):
                self.controls[f"S-{h}-{i}"] = (h, "granted")
        self.configure()
        for h in quality_homes:
            self.add_readings(3, h, sensor=f"S-{h}-1")
        plan = []
        for cap, n in MIX:
            plan += [(cap, ids[i % 46]) for i in range(n)] if cap != "quality-evidence" else [(cap, h) for h in quality_homes]
        # 50 tasks over 46 cases: spread so 4 cases hold two tasks
        used = []
        non_q = [p for p in plan if p[0] != "quality-evidence"]
        cases_cycle = ids[11:] + ids[:11]
        for k, (cap, _) in enumerate(non_q):
            used.append((cap, cases_cycle[k % len(cases_cycle)] if k < 35 else cases_cycle[k - 35]))
        used += [p for p in plan if p[0] == "quality-evidence"]
        with self.service.transaction() as db:
            for cap, cid in used:
                c = json.loads(db.execute("SELECT body FROM cases WHERE id=?", (cid,)).fetchone()[0])
                self.service._enqueue(db, cap, c, "proactive", PURPOSE)
        return used

    def runTest(self):
        used = self.build()
        if "--execute" in sys.argv:
            with self.service.transaction() as db:
                tids = [r[0] for r in db.execute("SELECT id FROM assistant_tasks")]
            for t in tids:
                try:
                    self.service.execute(t)
                except Exception as e:
                    print("exec", t, type(e).__name__)
        with self.service._read_connection() as db:
            self.service._listing(db, self.pm, None, "")  # warm
        stm = []
        with self.service._read_connection() as db:
            raw = getattr(db, "conn", db)
            raw.set_trace_callback(stm.append)
            t = time.perf_counter()
            res = self.service._listing(db, self.pm, None, "")
            wall = time.perf_counter() - t
            raw.set_trace_callback(None)
        body = json.dumps(res)
        print(f"tasks={len(res['proposals'])} cases={len({p['case_id'] for p in res['proposals']})} bytes={len(body)} wall={wall:.3f}s statements={len(stm)}")
        from collections import Counter
        print(Counter(p["capability"] for p in res["proposals"]))
        if "--cprofile" in sys.argv:
            pr = cProfile.Profile()
            with self.service._read_connection() as db:
                pr.enable()
                self.service._listing(db, self.pm, None, "")
                pr.disable()
            s = io.StringIO()
            ps = pstats.Stats(pr, stream=s)
            ps.sort_stats("cumulative").print_stats(35)
            ps.sort_stats("tottime").print_stats(25)
            print(s.getvalue())

if __name__ == "__main__":
    sys.argv, rest = [sys.argv[0]], sys.argv[1:]
    sys.argv += rest
    r = unittest.TextTestRunner().run(Live())
