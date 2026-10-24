#!/usr/bin/env python3
"""R19D local-only, synthetic handoff and crash test. Python 3.9+, stdlib.
Run: python R19D_workspace_probe.py (does not contact any service).
An intentionally small *test oracle*, not a production LMS integration.
"""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

TESTS = []
def check(name, actual, expected=True):
    ok = actual == expected
    TESTS.append({"name": name, "pass": ok, "observed": actual, "expected": expected})
    if not ok:
        raise AssertionError(f"{name}: {actual!r} != {expected!r}")

def connect(path):
    conn = sqlite3.connect(str(path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    conn.execute("CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL)")
    conn.commit()
    return conn

def append(conn, event_id, kind, payload):
    with conn:
        conn.execute("INSERT OR IGNORE INTO events VALUES (?,?,?)",
                     (event_id, kind, json.dumps(payload, sort_keys=True)))

def replay(conn):
    rows = conn.execute("SELECT id,kind,payload FROM events ORDER BY rowid").fetchall()
    data = {"sources": {}, "milestones": {}, "action": {}, "artifact": {}}
    for event_id, kind, raw in rows:
        p = json.loads(raw)
        if kind == "source":
            data["sources"][p["key"]] = p
        if kind == "milestone":
            data["milestones"][p["key"]] = p
        if kind == "action":
            data["action"][p["key"]] = p
        if kind == "artifact":
            data["artifact"][p["key"]] = p
    data["event_count"] = len(rows)
    return data

def readiness(data, key, stack=None):
    stack = stack or set()
    if key in stack:
        return "dependency_cycle"
    stage = data["milestones"].get(key)
    if not stage:
        return "not_found"
    for dep in stage.get("deps", []):
        r = readiness(data, dep, stack | {key})
        if r != "valid":
            return "blocked_dependency:" + dep + ":" + r
    for source_key, expected_version in stage.get("requires", {}).items():
        source = data["sources"].get(source_key)
        if not source or not source.get("accessible", False):
            return "source_unverified:" + source_key
        if source["version"] != expected_version:
            return "stale_evidence:" + source_key
    if stage["state"] != "complete":
        return "work_not_complete"
    return "valid"

def action_status(data, key):
    a = data["action"].get(key)
    if not a or not a.get("receipt_verified", False):
        return "not_proven_submitted"
    if not a.get("authorized", False):
        return "not_proven_submitted"
    return "receipt_verified"

def crash_worker(path, mode):
    c = connect(path)
    c.execute("BEGIN IMMEDIATE")
    c.execute("INSERT INTO events VALUES (?,?,?)", ("crash-marker", "source", '{"key":"tmp","version":"v1","accessible":true}'))
    if mode == "commit":
        c.commit()
    os._exit(79)

def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--verify-capsule":
        saved = json.loads(Path(sys.argv[2]).read_text(encoding="utf8"))
        print(json.dumps({"final":readiness(saved,"final"),"group_submission":action_status(saved,"group_upload")},sort_keys=True))
        return
    if len(sys.argv) == 4 and sys.argv[1] == "--worker":
        crash_worker(sys.argv[2], sys.argv[3]); return
    with tempfile.TemporaryDirectory(prefix="r19d_synthetic_") as temp:
        db = Path(temp) / "workspace.sqlite"
        c = connect(db)
        append(c,"s-stream-v1","source",{"key":"stream_post","version":"v1","accessible":True,"observed":"synthetic"})
        append(c,"s-pdf-v1","source",{"key":"project_pdf","version":"v1","accessible":True,"observed":"synthetic"})
        append(c,"s-attachment-denied","source",{"key":"drive_attachment","version":"unknown","accessible":False,"observed":"synthetic"})
        append(c,"m-essay","milestone",{"key":"essay","state":"complete","deps":[],"requires":{"stream_post":"v1"}})
        append(c,"m-proposal","milestone",{"key":"proposal","state":"complete","deps":[],"requires":{"project_pdf":"v1"}})
        append(c,"m-approval","milestone",{"key":"approval","state":"complete","deps":["proposal"],"requires":{}})
        append(c,"m-final","milestone",{"key":"final","state":"complete","deps":["approval"],"requires":{"project_pdf":"v1"}})
        append(c,"m-blocked","milestone",{"key":"appendix","state":"complete","deps":[],"requires":{"drive_attachment":"v1"}})
        append(c,"m-group","milestone",{"key":"group_upload","state":"complete","deps":[],"requires":{"project_pdf":"v1"}})
        append(c,"a-group-intent","action",{"key":"group_upload","authorized":True,"receipt_verified":False,"actor":"peer-uploader"})
        append(c,"a-essay-intent","action",{"key":"essay","authorized":False,"receipt_verified":False,"actor":"student"})
        artifact = Path(temp)/"draft.txt"
        artifact.write_text("synthetic report revision 1\n",encoding="utf8")
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        append(c,"art-r1","artifact",{"key":"draft","sha256":digest,"path":"draft.txt"})
        v1 = replay(c)
        check("new-session replay valid essay",readiness(v1,"essay"),"valid")
        check("multi-stage dependency valid",readiness(v1,"final"),"valid")
        check("inaccessible Drive attachment blocks appendix",readiness(v1,"appendix"),"source_unverified:drive_attachment")
        check("teammate intent is not a submission receipt",action_status(v1,"group_upload"),"not_proven_submitted")
        check("prepared-but-unapproved essay not submitted",action_status(v1,"essay"),"not_proven_submitted")
        # A real process death BEFORE COMMIT must not leave a partial event.
        proc = subprocess.run([sys.executable,__file__,"--worker",str(db),"uncommitted"],check=False)
        check("worker actually terminated before commit",proc.returncode,79)
        c.close();c = connect(db)
        check("uncommitted crash rolled back",replay(c)["event_count"],v1["event_count"])
        # A process death AFTER COMMIT must preserve exactly one durable event.
        proc = subprocess.run([sys.executable,__file__,"--worker",str(db),"commit"],check=False)
        check("worker actually terminated after commit",proc.returncode,79)
        c.close();c=connect(db)
        check("committed crash state retained",replay(c)["event_count"],v1["event_count"]+1)
        # Same ingestion id cannot double-apply after crash/retry.
        append(c,"s-stream-v1","source",{"key":"stream_post","version":"v1","accessible":True,"observed":"synthetic"})
        check("deduplicated event replay",replay(c)["event_count"],v1["event_count"]+1)
        # Later rubric/PDF version invalidates downstream completed deliverable even if stage still claims complete.
        append(c,"s-pdf-v2","source",{"key":"project_pdf","version":"v2","accessible":True,"observed":"synthetic"})
        v2 = replay(c)
        check("changed PDF invalidates proposal",readiness(v2,"proposal"),"stale_evidence:project_pdf")
        check("transitive invalidation reaches final",readiness(v2,"final").startswith("blocked_dependency:approval:"))
        check("unrelated essay remains valid",readiness(v2,"essay"),"valid")
        # Negative control: a naive status-only dashboard would still claim completion.
        check("negative control falsely shows final complete",v2["milestones"]["final"]["state"],"complete")
        check("evidence-aware final contradicts naive status",readiness(v2,"final") != "valid")
        # Artifact tampering remains detectable independent of conversation/context.
        check("original artifact matches manifest",hashlib.sha256(artifact.read_bytes()).hexdigest()==v2["artifact"]["draft"]["sha256"])
        artifact.write_text("synthetic report revision 2; quietly edited\n",encoding="utf8")
        check("silent artifact alteration detected",hashlib.sha256(artifact.read_bytes()).hexdigest()!=v2["artifact"]["draft"]["sha256"])
        # Export only anonymous, portable handoff data and reload independently (without event DB or chat transcript).
        capsule = Path(temp)/"handoff.json"
        capsule.write_text(json.dumps({"schema":1,"sources":v2["sources"],"milestones":v2["milestones"],"action":v2["action"],"artifact":v2["artifact"]},sort_keys=True),encoding="utf8")
        imported = json.loads(capsule.read_text(encoding="utf8"))
        check("portable capsule yields equivalent readiness",readiness(imported,"final"),readiness(v2,"final"))
        check("portable capsule retains receipt uncertainty",action_status(imported,"group_upload"),"not_proven_submitted")
        fresh = subprocess.run([sys.executable,__file__,"--verify-capsule",str(capsule)],check=True,capture_output=True,text=True)
        fresh_result = json.loads(fresh.stdout)
        check("fresh interpreter recovers milestone status",fresh_result["final"],readiness(v2,"final"))
        check("fresh interpreter preserves pending group receipt",fresh_result["group_submission"],"not_proven_submitted")
        check("all synthetic example IDs are anonymous",set(imported["milestones"])=={"essay","proposal","approval","final","appendix","group_upload"})
        # Corrupt SQLite fails closed rather than fabricating clearance.
        try:
            bad = Path(temp)/"corrupt.sqlite"; bad.write_bytes(b"not a database at all")
            sqlite3.connect(bad).execute("SELECT * FROM events").fetchall()
            corruption_reported=False
        except sqlite3.DatabaseError:
            corruption_reported=True
        check("database corruption surfaced as error",corruption_reported)
        print(json.dumps({"test_suite":"R19D synthetic SQLite handoff/crash probe","date":"2026-10-25","python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"count":len(TESTS),"passed":sum(t["pass"] for t in TESTS),"failed":sum(not t["pass"] for t in TESTS),"tests":TESTS,"limitations":["No live LMS account, provider, model, or genuine student session tested","This oracle models rechecks, not natural-language requirement inference","Crash subprocess uses os._exit, not power-loss or filesystem-failure injection","Internal idempotency is not exactly-once external action delivery","Capsule exported by test and read in a fresh Python interpreter, not tested with two distinct AI agents"]},indent=2))

if __name__ == "__main__":
    main()
