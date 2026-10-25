#!/usr/bin/env python3
"""R64A: standard-library synthetic contract probe; NO LMS/API/network calls.
Run: python3 R64A_architecture_probe.py
Synthetic IDs and outcomes are NOT observations about a real student.
"""
import hashlib, json, sqlite3, tempfile
from pathlib import Path

def db(path):
    cx = sqlite3.connect(path, isolation_level=None, timeout=5)
    cx.execute("PRAGMA journal_mode=WAL")
    cx.executescript("""
    CREATE TABLE IF NOT EXISTS evidence(
      sid TEXT PRIMARY KEY, channel TEXT NOT NULL, revision INTEGER NOT NULL,
      content_hash TEXT NOT NULL, observed_state TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS actions(
      action_key TEXT PRIMARY KEY, state TEXT NOT NULL, lease_until INTEGER,
      attempt INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS receipts(
      action_key TEXT PRIMARY KEY, principal TEXT NOT NULL,
      target TEXT NOT NULL, artifact_sha TEXT NOT NULL, authority TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS coverage(
      channel TEXT PRIMARY KEY, checked_at INTEGER, status TEXT NOT NULL);
    """)
    return cx

def ingest(cx, sid, channel, revision, state):
    digest = hashlib.sha256(f"{sid}:{channel}:{revision}:{state}".encode()).hexdigest()
    cx.execute("""INSERT INTO evidence VALUES (?,?,?,?,?)
      ON CONFLICT(sid) DO UPDATE SET channel=excluded.channel,
      revision=excluded.revision, content_hash=excluded.content_hash,
      observed_state=excluded.observed_state
      WHERE excluded.revision > evidence.revision""",
      (sid, channel, revision, digest, state))

def reserve(cx, key, now=100, lease=20):
    cx.execute("BEGIN IMMEDIATE")
    try:
        cx.execute("INSERT OR IGNORE INTO actions(action_key,state) VALUES (?, 'pending')", (key,))
        updated = cx.execute("""UPDATE actions SET state='running', lease_until=?,
           attempt=attempt+1 WHERE action_key=?
           AND (state='pending' OR (state='running' AND lease_until<?))""",
           (now+lease, key, now)).rowcount
        cx.execute("COMMIT")
        return bool(updated)
    except Exception:
        cx.execute("ROLLBACK")
        raise

def verdict(cx, key, principal, target, artifact):
    row = cx.execute("SELECT principal,target,artifact_sha,authority FROM receipts WHERE action_key=?", (key,)).fetchone()
    if row and row == (principal, target, artifact, "platform"):
        return "verified-submitted"
    return "unverified"

def run():
    checks = {}
    with tempfile.TemporaryDirectory() as td:
        path = str(Path(td) / "student.db")
        a = db(path)
        for i in range(48):
            ingest(a, f"formal-{i}", "coursework", 1, "assigned")
        ingest(a, "stream-essay", "announcement", 1, "possible")
        ingest(a, "pdf-milestone", "attachment", 1, "possible")
        checks["api_only_formal_count"] = a.execute("SELECT count(*) FROM evidence WHERE channel='coursework'").fetchone()[0]
        checks["cross_channel_evidence_count"] = a.execute("SELECT count(*) FROM evidence").fetchone()[0]
        assert (checks["api_only_formal_count"], checks["cross_channel_evidence_count"]) == (48, 50)

        ingest(a, "formal-7", "coursework", 2, "detail-done/todo-missing")
        ingest(a, "formal-7", "coursework", 1, "assigned")
        checks["stale_revision_rejected"] = a.execute(
            "SELECT revision,observed_state FROM evidence WHERE sid='formal-7'").fetchone() == (2, "detail-done/todo-missing")
        assert checks["stale_revision_rejected"]

        a.execute("INSERT OR REPLACE INTO coverage VALUES ('coursework',101,'checked')")
        a.execute("INSERT OR REPLACE INTO coverage VALUES ('announcement',NULL,'blocked')")
        checks["blocked_coverage_not_empty"] = a.execute("SELECT status FROM coverage WHERE channel='announcement'").fetchone()[0] == "blocked"
        assert checks["blocked_coverage_not_empty"]

        checks["first_lease_acquired"] = reserve(a, "draft:stream-essay")
        b = db(path)
        checks["second_worker_cannot_claim"] = not reserve(b, "draft:stream-essay", now=101)
        checks["lease_reclaimed_after_expiry"] = reserve(b, "draft:stream-essay", now=125)
        assert all(checks[k] for k in ("first_lease_acquired","second_worker_cannot_claim","lease_reclaimed_after_expiry"))
        checks["restart_persists_attempt_count"] = b.execute(
            "SELECT attempt FROM actions WHERE action_key='draft:stream-essay'").fetchone()[0] == 2
        assert checks["restart_persists_attempt_count"]

        # A model's own output is not evidence of an LMS submission.
        key, principal, target, sha = "submit:formal-1", "school-account-A", "assignment-A", "abc123"
        checks["model_success_is_not_platform_receipt"] = verdict(b, key, principal,target,sha) == "unverified"
        b.execute("INSERT INTO receipts VALUES (?,?,?,?,?)", (key,principal,target,sha,"worker"))
        checks["worker_receipt_not_authoritative"] = verdict(b,key,principal,target,sha) == "unverified"
        b.execute("UPDATE receipts SET authority='platform' WHERE action_key=?", (key,))
        checks["platform_receipt_verifies"] = verdict(b,key,principal,target,sha) == "verified-submitted"
        checks["wrong_identity_rejected"] = verdict(b,key,"wrong-user",target,sha) == "unverified"
        checks["wrong_artifact_rejected"] = verdict(b,key,principal,target,"different") == "unverified"
        assert all(checks[k] for k in ("model_success_is_not_platform_receipt",
                                       "worker_receipt_not_authoritative",
                                       "platform_receipt_verifies",
                                       "wrong_identity_rejected",
                                       "wrong_artifact_rejected"))

        # Crash between external effect and durable receipt is deliberately UNKNOWN:
        # lease expiry alone cannot safely authorize another external submission.
        checks["post_crash_without_receipt_remains_unknown"] = verdict(b,"submit:formal-2",principal,target,sha) == "unverified"
        assert checks["post_crash_without_receipt_remains_unknown"]
        a.close(); b.close()
        c=db(path)
        checks["persisted_evidence_after_reopen"] = c.execute("SELECT count(*) FROM evidence").fetchone()[0] == 50
        checks["persisted_receipt_after_reopen"] = verdict(c,key,principal,target,sha) == "verified-submitted"
        assert checks["persisted_evidence_after_reopen"] and checks["persisted_receipt_after_reopen"]
        c.close()

    result = {"investigated_at":"2026-10-25",
              "test_type":"offline synthetic standard-library SQLite fixture",
              "cases_passed":sum(isinstance(x,bool) and x for x in checks.values())+2,
              "checks":checks,
              "not_tested":["live Classroom OAuth","real browser extraction","external submission idempotency",
                            "student usability","multi-device synchronization","LangGraph/Temporal runtime"]}
    print(json.dumps(result,indent=2))
if __name__ == "__main__":
    run()
