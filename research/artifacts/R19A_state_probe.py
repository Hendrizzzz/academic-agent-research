#!/usr/bin/env python3
"""R19A read-only, synthetic workspace-state probe. Standard library only.

No LMS authentication or submission. Do not use this as a production connector.
Run: python R19A_state_probe.py
"""
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
          id TEXT PRIMARY KEY, channel TEXT NOT NULL, revision TEXT NOT NULL,
          content_hash TEXT NOT NULL, observed_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS tasks (
          id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(id),
          source_hash TEXT NOT NULL, requirement_hash TEXT NOT NULL,
          deps TEXT NOT NULL, stage TEXT NOT NULL DEFAULT 'discovered',
          artifact_hash TEXT, personal_submission TEXT NOT NULL DEFAULT 'unknown');
        CREATE TABLE IF NOT EXISTS observations (
          key TEXT PRIMARY KEY, source_id TEXT NOT NULL, content_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS receipts (
          task_id TEXT NOT NULL, actor TEXT NOT NULL, evidence TEXT NOT NULL,
          PRIMARY KEY(task_id,actor,evidence));
        """)
        self.db.commit()

    def ingest(self, sid, channel, revision, tasks, observed_at):
        """Idempotent for identical observations; revisions don't imply task completeness."""
        snapshot = dict(channel=channel, revision=revision, tasks=tasks)
        digest = fingerprint(snapshot)
        key = fingerprint([sid, digest])
        if self.db.execute("SELECT 1 FROM observations WHERE key=?", (key,)).fetchone():
            with self.db:
                self.db.execute("UPDATE sources SET observed_at=? WHERE id=?", (observed_at,sid))
            return False
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO sources VALUES (?,?,?,?,?)",
                            (sid, channel, revision, digest, observed_at))
            for t in tasks:
                req_hash = fingerprint(t["requirements"])
                old = self.db.execute("SELECT requirement_hash,stage FROM tasks WHERE id=?",
                                      (t["id"],)).fetchone()
                stage = "needs_review" if old and old[0] != req_hash else (old[1] if old else "discovered")
                self.db.execute("""INSERT INTO tasks
                  (id,source_id,source_hash,requirement_hash,deps,stage)
                  VALUES (?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                  source_id=excluded.source_id,source_hash=excluded.source_hash,
                  requirement_hash=excluded.requirement_hash,deps=excluded.deps,
                  stage=excluded.stage""",
                  (t["id"],sid,digest,req_hash,json.dumps(t.get("deps",[])),stage))
            # Invalidate checked downstream milestones, transitively, after edits.
            while True:
                invalid = []
                for tid,deps,stage in self.db.execute("SELECT id,deps,stage FROM tasks WHERE stage='artifact_checked'"):
                    for dep in json.loads(deps):
                        other = self.db.execute("SELECT stage FROM tasks WHERE id=?", (dep,)).fetchone()
                        if not other or other[0] != 'artifact_checked':
                            invalid.append(tid)
                            break
                if not invalid: break
                self.db.executemany("UPDATE tasks SET stage='needs_review' WHERE id=?",
                                    [(tid,) for tid in invalid])
            self.db.execute("INSERT INTO observations VALUES (?,?,?)", (key,sid,digest))
        return True

    def check_artifact(self, tid, expected_requirements, artifact_bytes):
        record = self.db.execute("SELECT requirement_hash,deps FROM tasks WHERE id=?", (tid,)).fetchone()
        if not record or record[0] != expected_requirements:
            raise ValueError("requirements changed; re-read before approving artifact")
        for dep in json.loads(record[1]):
            other = self.db.execute("SELECT stage FROM tasks WHERE id=?", (dep,)).fetchone()
            if not other or other[0] != "artifact_checked":
                raise ValueError(f"blocked by {dep}")
        digest = hashlib.sha256(artifact_bytes).hexdigest()
        with self.db:
            self.db.execute("UPDATE tasks SET stage='artifact_checked',artifact_hash=? WHERE id=?", (digest,tid))
        return digest

    def record_team_receipt(self, tid, actor, evidence):
        """Record a claim; never infer the student's own submission from teammates."""
        if not evidence:
            raise ValueError("missing receipt evidence")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO receipts VALUES (?,?,?)", (tid,actor,evidence))

    def task(self, tid):
        row = self.db.execute("SELECT stage,requirement_hash,personal_submission,artifact_hash FROM tasks WHERE id=?", (tid,)).fetchone()
        return dict(zip(("stage","requirement_hash","personal_submission","artifact_hash"),row)) if row else None

    def close(self):
        self.db.close()


def tests():
    with tempfile.TemporaryDirectory() as tmp:
        file = str(Path(tmp)/"workspace.sqlite")
        db = Ledger(file)
        pdf = [{"id":"milestone","requirements":{"format":"PDF","pages":2}},
               {"id":"final","requirements":{"format":"PDF","pages":4},"deps":["milestone"]}]
        assert db.ingest("pdf-1","pdf","rev-1",pdf,"2026-10-25T00:00:00Z")
        assert not db.ingest("pdf-1","pdf","rev-1",pdf,"2026-10-25T00:01:00Z")
        assert db.db.execute("SELECT COUNT(*) FROM observations").fetchone()[0] == 1
        try: db.check_artifact("final",db.task("final")["requirement_hash"],b"final")
        except ValueError as e: assert "blocked" in str(e)
        else: raise AssertionError("dependency guard failed")
        initial_hash = db.task("milestone")["requirement_hash"]
        db.check_artifact("milestone",initial_hash,b"a checked file")
        db.check_artifact("final",db.task("final")["requirement_hash"],b"checked final")
        assert db.task("final")["stage"] == "artifact_checked"
        db.close()
        db = Ledger(file)
        assert db.task("final")["stage"] == "artifact_checked", "restart lost state"
        revised = [{"id":"milestone","requirements":{"format":"PDF","pages":3}},pdf[1]]
        assert db.ingest("pdf-1","pdf","rev-2",revised,"2026-10-25T01:00:00Z")
        assert db.task("milestone")["stage"] == "needs_review"
        try: db.check_artifact("milestone",initial_hash,b"old artifact")
        except ValueError as e: assert "changed" in str(e)
        else: raise AssertionError("stale requirement accepted")
        assert db.task("final")["stage"] == "needs_review", "dependent task not invalidated"
        assert db.ingest("stream-7","stream","post-a",[{"id":"stream-essay","requirements":{"deadline":"2026-10-30"}}],"2026-10-25T02:00:00Z")
        assert db.task("stream-essay")["stage"] == "discovered"
        db.record_team_receipt("final","teammate","synthetic-confirmation-token")
        assert db.task("final")["personal_submission"] == "unknown"
        assert db.db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0] == 1
        db.close()
    print("PASS 8: duplicate ingestion; dependency guard; persisted restart; requirement invalidation; transitive invalidation; stale-artifact rejection; stream-only discovery; teammate vs self receipt")
    print("NOT TESTED: live Classroom/Drive permissions, update coverage, genuine submission receipts, model/harness integrations, portability or performance")


if __name__ == "__main__":
    tests()
