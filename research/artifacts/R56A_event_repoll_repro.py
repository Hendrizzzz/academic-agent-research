"""R56A: isolated reproduction of ClassroomScout agents/db.py event timestamp bug.

No network, school data, or third-party dependencies. This mirrors the
relevant SQLite upsert and recent-events predicate. It DOES NOT execute the
upstream ClassroomScout application.
"""
import sqlite3

SCHEMA = """CREATE TABLE events (
 event_id TEXT PRIMARY KEY, course_id TEXT NOT NULL,
 event_type TEXT NOT NULL, item_id TEXT NOT NULL,
 item_ts INTEGER, title TEXT, text TEXT,
 raw_json TEXT NOT NULL, updated_ts INTEGER NOT NULL
)"""

ORIGINAL = """INSERT INTO events
(event_id, course_id, event_type, item_id, item_ts, title, text, raw_json, updated_ts)
VALUES (?,?,?,?,?,?,?,?,?)
ON CONFLICT(event_id) DO UPDATE SET
 title=excluded.title, text=excluded.text,
 raw_json=excluded.raw_json, updated_ts=excluded.updated_ts"""

GUARDED = ORIGINAL + "\nWHERE events.raw_json IS NOT excluded.raw_json"


def unchanged_event_flagged_new(upsert_sql):
    db = sqlite3.connect(":memory:")
    db.execute(SCHEMA)
    def ingest(timestamp):
        db.execute(upsert_sql, (
            "coursework:42", "courseA", "coursework", "42", None,
            "Weekly work", "same content", '{"id":"42","title":"Weekly work"}', timestamp
        ))
    ingest(1000)
    ingest(1010)  # Same source item on next poll.
    flagged = db.execute(
        "SELECT event_id FROM events WHERE course_id=? AND updated_ts>=?",
        ("courseA", 1001)
    ).fetchall()
    db.close()
    return bool(flagged)


if __name__ == "__main__":
    original = unchanged_event_flagged_new(ORIGINAL)
    guarded = unchanged_event_flagged_new(GUARDED)
    print("Unchanged item flagged new on second poll (current SQL):", original)
    print("Unchanged item flagged new (illustrative guarded SQL):", guarded)
    assert original is True and guarded is False
    print("PASS: isolated SQLite reproduction")
