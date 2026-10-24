#!/usr/bin/env python3
"""R19C standalone synthetic project-handoff probe. Python 3.9+, stdlib only.
Run: python R19C_workspace_probe.py --self-test
No school credentials, network, LLM, or real submissions.
"""
import argparse
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path


def encode(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path))
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("""CREATE TABLE IF NOT EXISTS events(
            seq INTEGER PRIMARY KEY, event_key TEXT UNIQUE NOT NULL,
            kind TEXT NOT NULL, payload TEXT NOT NULL, digest TEXT NOT NULL)""")

    def close(self):
        self.db.close()

    def append(self, key, kind, **payload):
        if kind not in ("task", "source", "artifact", "receipt", "lms_status"):
            raise ValueError("unknown event kind")
        body = encode(payload)
        with self.db:
            prior = self.db.execute(
                "SELECT kind,payload FROM events WHERE event_key=?", (key,)).fetchone()
            if prior:
                if prior != (kind, body):
                    raise ValueError("idempotency key reused with different content")
                return False
            prev = self.db.execute(
                "SELECT digest FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            prev_hash = prev[0] if prev else "GENESIS"
            digest = hashlib.sha256((prev_hash + kind + body + key).encode()).hexdigest()
            self.db.execute(
                "INSERT INTO events(event_key,kind,payload,digest) VALUES(?,?,?,?)",
                (key, kind, body, digest))
            return True

    def events(self):
        prev = "GENESIS"
        for key, kind, body, digest in self.db.execute(
                "SELECT event_key,kind,payload,digest FROM events ORDER BY seq"):
            expected = hashlib.sha256((prev + kind + body + key).encode()).hexdigest()
            if expected != digest:
                raise ValueError("event chain integrity failure")
            prev = digest
            yield kind, json.loads(body)

    def snapshot(self):
        tasks, sources, artifacts, receipts, observed = {}, {}, {}, {}, {}
        for kind, data in self.events():
            if kind == "task":
                tasks[data["id"]] = data
            elif kind == "source":
                sources[data["id"]] = data
            elif kind == "artifact":
                artifacts[data["task"]] = data
            elif kind == "receipt":
                receipts[data["task"]] = data
            elif kind == "lms_status":
                observed.setdefault(data["task"], {})[data["surface"]] = data["state"]

        output, active = {}, set()

        def assess(task_id):
            if task_id in output:
                return output[task_id]
            if task_id in active:
                raise ValueError("cycle in milestone dependencies")
            active.add(task_id)
            task = tasks[task_id]
            missing = [sid for sid in task.get("sources", [])
                       if sid not in sources or sources[sid]["access"] != "ok"]
            dependency_states = [assess(dep)["state"] for dep in task.get("depends", [])]
            art = artifacts.get(task_id)
            conflicting = len(set(observed.get(task_id, {}).values())) > 1
            stale = bool(art) and any(
                art.get("versions", {}).get(sid) != sources[sid].get("version")
                for sid in task.get("sources", []) if sid in sources
            )
            if missing:
                state = "coverage_unknown"
            elif conflicting:
                state = "status_conflict"
            elif stale or any(s not in ("prepared", "confirmed") for s in dependency_states):
                state = "recheck_required"
            elif art is None:
                state = "not_prepared"
            else:
                rec = receipts.get(task_id, {})
                state = ("confirmed" if rec.get("verified") is True
                         and bool(rec.get("evidence")) and bool(rec.get("destination"))
                         and rec.get("scope") == "individual" else "prepared")
            output[task_id] = {"state": state, "source_gaps": missing,
                               "status_views": observed.get(task_id, {}),
                               "receipt_scope": receipts.get(task_id, {}).get("scope")}
            active.remove(task_id)
            return output[task_id]

        for name in tasks:
            assess(name)
        return output

    def handoff(self, path):
        states = self.snapshot()
        lines = ["# Project handoff (synthetic probe)", "",
                 "Generated from a verified local event chain; never infer LMS submission.",
                 ""]
        for task_id, info in states.items():
            lines.append(f"- **{task_id}**: {info['state']}; unreadable/unchecked: "
                         f"{', '.join(info['source_gaps']) or 'none'}")
        Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def probe():
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "project.sqlite"
        L = Ledger(db)
        # 48 synthetic formal items plus a 49th actionable Stream-only requirement
        for i in range(48):
            L.append(f"src-{i}", "source", id=f"card-{i}", access="ok", version="v1")
            L.append(f"task-{i}", "task", id=f"task-{i}", sources=[f"card-{i}"])
        L.append("src-stream", "source", id="stream", access="ok", version="v1")
        L.append("task-stream", "task", id="essay", sources=["stream"])
        L.append("task-milestone", "task", id="final", sources=["guide"], depends=["essay"])
        L.append("source-guide", "source", id="guide", access="ok", version="v1")
        L.append("essay-artifact", "artifact", task="essay", versions={"stream": "v1"})
        L.append("final-artifact", "artifact", task="final", versions={"guide": "v1"})
        assert L.snapshot()["final"]["state"] == "prepared"
        assert L.append("essay-artifact", "artifact", task="essay", versions={"stream": "v1"}) is False
        L.close()

        L = Ledger(db)  # simulate fresh process and thread/model handoff
        assert len(L.snapshot()) == 50
        L.append("stream-revision", "source", id="stream", access="ok", version="v2")
        assert L.snapshot()["essay"]["state"] == "recheck_required"
        assert L.snapshot()["final"]["state"] == "recheck_required"
        L.append("one-receipt", "receipt", task="task-0", verified=True,
                 scope="group", evidence="browser-visible", destination="Classroom")
        assert L.snapshot()["task-0"]["state"] == "not_prepared"
        L.append("task-1-artifact", "artifact", task="task-1", versions={"card-1": "v1"})
        L.append("task-1-receipt", "receipt", task="task-1", verified=True,
                 scope="group", evidence="group upload", destination="Classroom")
        assert L.snapshot()["task-1"]["state"] == "prepared"
        L.append("status-a", "lms_status", task="task-1", surface="to-do", state="missing")
        L.append("status-b", "lms_status", task="task-1", surface="detail", state="turned-in")
        assert L.snapshot()["task-1"]["state"] == "status_conflict"
        L.append("bad-source", "source", id="card-2", access="denied", version="?")
        assert L.snapshot()["task-2"]["state"] == "coverage_unknown"
        L.handoff(Path(tmp) / "HANDOFF.md")
        assert "coverage_unknown" in (Path(tmp) / "HANDOFF.md").read_text()
        try:
            L.append("task-1-artifact", "artifact", task="task-1", versions={"card-1": "v2"})
            raise AssertionError("idempotency protection failed")
        except ValueError:
            pass
        L.db.execute("UPDATE events SET payload='{}' WHERE event_key='status-a'")
        L.db.commit()
        try:
            L.snapshot()
            raise AssertionError("integrity check failed")
        except ValueError as e:
            assert "integrity" in str(e)
        L.close()
    print("PASS: restart, 50 tasks, idempotence, transitive invalidation, group receipt,")
    print("      contradictory LMS status, denied source, handoff export, tamper detection")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        probe()
    else:
        parser.error("Use --self-test; this is a synthetic offline probe, not an LMS agent.")
