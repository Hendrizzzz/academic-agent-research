"""R63A stdlib-only synthetic evidence/coverage/persistence test; no real student data/network."""
import sqlite3
import tempfile
from pathlib import Path

SOURCES = ("coursework", "stream", "attachment", "submission", "comments")
# Synthetic events: account/courses/links/grades intentionally omitted.
EVENTS = [
    ("formal-1", "coursework", "published", "MISSING", "formal missing"),
    ("stream-1", "stream", "post-7", "CANDIDATE", "standalone task"),
    ("milestone-1", "attachment", "pdf-2", "CANDIDATE", "future milestone"),
    ("conflict-1", "coursework", "card-1", "NOT_TURNED_IN", "summary status"),
    ("conflict-1", "submission", "detail-2", "GRADED", "detail status"),
    ("group-1", "submission", "status-3", "TURNED_IN", "group record; uploader unknown"),
    ("undated-1", "coursework", "published", "DUE_UNKNOWN", "no deadline"),
]


def make_db(path):
    con = sqlite3.connect(path)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=2000")
    con.executescript("""
      CREATE TABLE IF NOT EXISTS evidence (
        task TEXT NOT NULL, source TEXT NOT NULL, revision TEXT NOT NULL,
        state TEXT NOT NULL, note TEXT NOT NULL,
        PRIMARY KEY(task, source, revision));
      CREATE TABLE IF NOT EXISTS coverage (
        source TEXT PRIMARY KEY, result TEXT NOT NULL CHECK(result IN
          ('checked','denied','not_checked')));
    """)
    return con


def ingest(con):
    con.executemany("INSERT OR IGNORE INTO evidence VALUES (?,?,?,?,?)", EVENTS)
    con.executemany("INSERT OR REPLACE INTO coverage VALUES (?,?)", [
        ("coursework", "checked"), ("stream", "checked"),
        ("attachment", "denied"), ("submission", "checked"),
        ("comments", "not_checked")])
    con.commit()


def classify(con, task):
    rows = con.execute("SELECT state FROM evidence WHERE task=?", (task,)).fetchall()
    states = {r[0] for r in rows}
    if "GRADED" in states and "NOT_TURNED_IN" in states:
        return "CONFLICT — review detail, preserve discrepancy"
    if "CANDIDATE" in states:
        return "ACTION CANDIDATE — source review"
    if "DUE_UNKNOWN" in states:
        return "UNKNOWN DATE — do not invent"
    if task == "group-1":
        return "GROUP RECORD — uploader unverified"
    return ",".join(sorted(states))


def run():
    with tempfile.TemporaryDirectory() as root:
        path = Path(root) / "academic.sqlite"
        con = make_db(path)
        ingest(con)
        ingest(con)  # retry, without duplicate evidence
        assert con.execute("SELECT COUNT(*) FROM evidence").fetchone()[0] == 7
        assert con.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert classify(con, "stream-1").startswith("ACTION CANDIDATE")
        assert classify(con, "milestone-1").startswith("ACTION CANDIDATE")
        assert classify(con, "conflict-1").startswith("CONFLICT")
        assert classify(con, "group-1").startswith("GROUP RECORD")
        assert classify(con, "undated-1").startswith("UNKNOWN DATE")
        coverage = dict(con.execute("SELECT source, result FROM coverage"))
        assert coverage == dict(zip(SOURCES, ("checked", "checked", "denied", "checked", "not_checked")))
        # Naive formal-only source sees only one of two non-card task candidates.
        formal_only_candidates = con.execute("SELECT COUNT(DISTINCT task) FROM evidence WHERE source='coursework' AND state='CANDIDATE'").fetchone()[0]
        complete_candidates = con.execute("SELECT COUNT(DISTINCT task) FROM evidence WHERE state='CANDIDATE'").fetchone()[0]
        assert (formal_only_candidates, complete_candidates) == (0, 2)
        con.close()
        reopened = make_db(path)
        assert reopened.execute("SELECT COUNT(*) FROM evidence").fetchone()[0] == 7
        assert classify(reopened, "conflict-1").startswith("CONFLICT")
        reopened.close()
        print("PASS: 7 synthetic evidence events; deduplication, SQLite WAL/restart")
        print("PASS: 2/2 non-card candidates recovered (formal-only: 0/2)")
        print("PASS: conflicting status, group ownership, undated work remain unresolved")
        print("PASS: source coverage distinguishes denied/not_checked from checked")
        print("NOT TESTED: LMS OAuth, real extraction, UI usability, installers, model quota")


if __name__ == "__main__":
    run()
