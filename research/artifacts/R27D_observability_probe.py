#!/usr/bin/env python3
"""R27D: reproducible, anonymized synthetic tests. Stdlib only; no network or school data.
Run: python3 R27D_observability_probe.py
"""
import copy
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path

NOW = 1000  # synthetic clock in minutes; thresholds below are test assumptions
TTL = 60
CHANNELS = ("coursework", "stream", "comments", "attachments", "submission", "todo")
COURSES = {f"C{i}": count for i, count in enumerate((20, 3, 2, 9, 5, 9, 0, 0), 1)}


def fixture():
    # No student, teacher, course name, URL, or content from the private recon.
    return {c: {s: {"state": "complete", "age": 5, "pages_done": True}
                for s in CHANNELS} for c in COURSES}


def naive(m):
    return all(s["coursework"]["state"] == "complete" for s in m.values())


def guarded(m, disagreement=False, observer_gap=False):
    if disagreement or observer_gap:
        return False
    return all(rec["state"] == "complete" and rec["pages_done"] and
               rec["age"] <= TTL for sources in m.values()
               for rec in sources.values())


def scenario(name, mutate, true_safe, **kwargs):
    m = fixture()
    mutate(m)
    return dict(name=name, oracle_safe=true_safe, naive=naive(m),
                guarded=guarded(m, **kwargs))


def unchanged(_):
    pass


def bad(channel, field, value):
    def change(m):
        m["C6"][channel][field] = value
    return change


def record(conn, key, payload, run_id, fail=False):
    """A run is atomic; unchanged poll updates observed timestamp but not diff count."""
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    try:
        with conn:
            if conn.execute("SELECT 1 FROM runs WHERE id=?", (run_id,)).fetchone():
                return "replayed"
            previous = conn.execute("SELECT digest FROM observed WHERE src=?", (key,)).fetchone()
            conn.execute("INSERT INTO runs(id) VALUES(?)", (run_id,))
            conn.execute("INSERT INTO observed(src, digest) VALUES (?, ?) "
                         "ON CONFLICT(src) DO UPDATE SET digest=excluded.digest", (key, digest))
            if previous is None or previous[0] != digest:
                conn.execute("INSERT INTO changes(src, digest) VALUES(?, ?)", (key, digest))
            if fail:
                raise RuntimeError("synthetic interruption before commit")
        return "changed" if previous is None or previous[0] != digest else "unchanged"
    except RuntimeError:
        return "rolled_back"


def replay_tests():
    with tempfile.TemporaryDirectory(prefix="r27d-") as folder:
        path = str(Path(folder) / "observed.sqlite3")
        db = sqlite3.connect(path)
        db.executescript("CREATE TABLE observed(src TEXT PRIMARY KEY, digest TEXT NOT NULL);"
                         "CREATE TABLE changes(seq INTEGER PRIMARY KEY, src TEXT, digest TEXT);"
                         "CREATE TABLE runs(id TEXT PRIMARY KEY);")
        assert record(db, "C6:coursework", {"due": "day-2"}, "r1") == "changed"
        assert record(db, "C6:coursework", {"due": "day-2"}, "r2") == "unchanged"
        assert record(db, "C6:coursework", {"due": "day-9"}, "r3", fail=True) == "rolled_back"
        db.close()  # simulate process restart
        db = sqlite3.connect(path)
        assert record(db, "C6:coursework", {"due": "day-2"}, "r1") == "replayed"
        assert db.execute("SELECT COUNT(*) FROM runs").fetchone()[0] == 2
        assert record(db, "C6:coursework", {"due": "day-9"}, "r4") == "changed"
        changes = db.execute("SELECT COUNT(*) FROM changes").fetchone()[0]
        assert changes == 2, changes
        assert db.execute("SELECT COUNT(*) FROM runs").fetchone()[0] == 3
        db.close()
        return dict(synthetic_ingest_calls=5, semantic_changes=changes,
                    duplicate_change_alerts=0, rollback_preserved=True,
                    restart_replay_idempotent=True)


def main():
    cases = [
        scenario("all-listed-sources-fresh", unchanged, True),
        scenario("stream-only-instruction-in-unread-feed", bad("stream", "state", "blocked"), False),
        scenario("attachment-has-future-milestones-unread", bad("attachments", "state", "blocked"), False),
        scenario("missing-comments-permission", bad("comments", "state", "blocked"), False),
        scenario("partial-classwork-page-has-next-token", bad("coursework", "pages_done", False), False),
        scenario("transient-429-marks-scan-partial", bad("coursework", "state", "partial"), False),
        scenario("stale-coursework-61min", bad("coursework", "age", 61), False),
        scenario("sleep-gap-on-resume", unchanged, False, observer_gap=True),
        scenario("todo-detail-state-disagreement", unchanged, False, disagreement=True),
        scenario("submitted-attachment-not-readback", bad("submission", "state", "blocked"), False),
        scenario("external-hand-in-unverified", bad("attachments", "state", "partial"), False),
        scenario("teacher-spoke-offline-no-observable-update", unchanged, False),
    ]
    assert sum(COURSES.values()) == 48 and len(COURSES) == 8
    for x in cases:
        # Only the invisible oral instruction is intentionally not detectable.
        assert (x["guarded"] == x["oracle_safe"]) == (x["name"] != "teacher-spoke-offline-no-observable-update"), x
    fn = lambda k: sum(not x["oracle_safe"] and x[k] for x in cases)
    result = dict(date="2026-10-25", fixture="8 artificial courses, 48 fictional formal cards; private baseline used only for shape",
                  cases=len(cases), true_unsafe=sum(not x["oracle_safe"] for x in cases),
                  naive_false_all_clear=fn("naive"), guarded_false_all_clear=fn("guarded"),
                  true_safe_rejected=sum(x["oracle_safe"] and not x["guarded"] for x in cases),
                  records=replay_tests(), cases_detail=cases,
                  limits="No live LMS/API/browser/UX tests; unknown oral instruction is unobservable")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
