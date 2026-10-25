"""R21C synthetic, read-only requirement drift experiment (Python 3.10+, stdlib).
Run: python3 R21C_change_probe.py
No network/OAuth/school data. Deliberately conservative: absence != deletion.
"""
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path


def digest(fields):
    payload = json.dumps(fields, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


class EvidenceTape:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path))
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
          id TEXT PRIMARY KEY, channel TEXT NOT NULL, facts TEXT NOT NULL,
          hash TEXT NOT NULL, revision TEXT NOT NULL, access TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS coverage (
          channel TEXT PRIMARY KEY, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY, source_id TEXT NOT NULL, type TEXT NOT NULL,
          old_hash TEXT, new_hash TEXT);
        CREATE TABLE IF NOT EXISTS artifacts (
          id TEXT PRIMARY KEY, dependencies TEXT NOT NULL, sealed_hashes TEXT NOT NULL,
          state TEXT NOT NULL);
        """)
        self.db.commit()

    def ingest(self, channel, rows, *, complete):
        """rows are source dicts with id, facts, revision; collection must be authoritative.
        Incomplete scan does not erase previously seen records or certify absence.
        """
        new_events = []
        with self.db:
            self.db.execute("REPLACE INTO coverage VALUES (?,?)",
                            (channel, 'complete' if complete else 'incomplete'))
            for row in rows:
                h = digest(row['facts'])
                old = self.db.execute("SELECT hash,access FROM sources WHERE id=?", (row['id'],)).fetchone()
                kind = ('created' if old is None else 'changed' if old[0] != h else
                        'reappeared' if old[1] == 'absent_unconfirmed' else None)
                self.db.execute("REPLACE INTO sources VALUES (?,?,?,?,?,?)",
                                (row['id'], channel, json.dumps(row['facts'], sort_keys=True),
                                 h, row['revision'], 'seen'))
                if kind:
                    self.db.execute("INSERT INTO events(source_id,type,old_hash,new_hash) VALUES (?,?,?,?)",
                                    (row['id'],kind,old[0] if old else None,h))
                    new_events.append((row['id'],kind))
                    for artifact_id,deps,hashes in self.db.execute(
                        "SELECT id, dependencies, sealed_hashes FROM artifacts"
                    ).fetchall():
                        if row['id'] in json.loads(deps) and json.loads(hashes).get(row['id']) != h:
                            self.db.execute("UPDATE artifacts SET state='needs_recheck' WHERE id=?",
                                            (artifact_id,))
            if complete:
                seen = {row['id'] for row in rows}
                previous = self.db.execute(
                    "SELECT id,hash,access FROM sources WHERE channel=?", (channel,)
                ).fetchall()
                for source_id, old_hash, access in previous:
                    if source_id not in seen and access != 'absent_unconfirmed':
                        # Absence is a reviewable event, NEVER a proven deletion.
                        self.db.execute("UPDATE sources SET access='absent_unconfirmed' WHERE id=?",
                                        (source_id,))
                        self.db.execute(
                            "INSERT INTO events(source_id,type,old_hash,new_hash) VALUES (?,?,?,?)",
                            (source_id,'unobserved',old_hash,None))
                        new_events.append((source_id,'unobserved'))
                        for artifact_id,deps in self.db.execute(
                            "SELECT id,dependencies FROM artifacts").fetchall():
                            if source_id in json.loads(deps):
                                self.db.execute("UPDATE artifacts SET state='needs_recheck' WHERE id=?",
                                                (artifact_id,))
            # Even a complete list can be filtered/permission-limited; no tombstone.
        return new_events

    def seal(self, artifact_id, dependencies):
        hashes = {}
        for source_id in dependencies:
            row = self.db.execute("SELECT hash FROM sources WHERE id=?", (source_id,)).fetchone()
            if row is None:
                raise ValueError('unobserved dependency: '+source_id)
            hashes[source_id] = row[0]
        with self.db:
            self.db.execute("REPLACE INTO artifacts VALUES (?,?,?,?)",
                            (artifact_id,json.dumps(dependencies),json.dumps(hashes),'current'))

    def conflicts(self):
        facts_by_task = {}
        for (facts_text,) in self.db.execute("SELECT facts FROM sources"):
            f = json.loads(facts_text)
            if 'task' in f and 'submission_state' in f:
                facts_by_task.setdefault(f['task'], set()).add(f['submission_state'])
        return sorted(task for task,states in facts_by_task.items() if len(states)>1)

    def coverage_debt(self):
        return [c for c,s in self.db.execute("SELECT channel,status FROM coverage") if s!='complete']

    def state(self, artifact_id):
        return self.db.execute("SELECT state FROM artifacts WHERE id=?",(artifact_id,)).fetchone()[0]

    def safe_all_clear(self):
        return not self.coverage_debt() and not self.conflicts() and not self.db.execute(
            "SELECT 1 FROM sources WHERE access!='seen' LIMIT 1").fetchone() and not self.db.execute(
            "SELECT 1 FROM artifacts WHERE state!='current' LIMIT 1").fetchone()

    def close(self):
        self.db.close()


def source(id, task, **facts):
    return {'id':id,'revision':'fixture-r1','facts':{'task':task,**facts}}


def run():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'ledger.sqlite3'
        a = EvidenceTape(path)
        # Synthetic fragments inspired by *types* of coverage failure, not real student data.
        formal = [source('classwork:A','project', due='2026-11-03')]
        stream = [source('stream:B','essay', due='2026-10-30', format='one page')]
        pdf = [source('pdf:C','essay', milestone='draft', words=800)]
        todo = [source('todo:D','report', submission_state='missing')]
        detail = [source('detail:E','report', submission_state='turned_in')]
        assert len(a.ingest('classwork',formal,complete=True)) == 1
        assert len(a.ingest('stream',stream,complete=True)) == 1
        assert len(a.ingest('attachments',pdf,complete=False)) == 1  # another file blocked
        a.ingest('todo',todo,complete=True)
        a.ingest('detail',detail,complete=True)
        a.seal('essay-draft',['stream:B','pdf:C'])
        assert a.state('essay-draft') == 'current'
        assert a.conflicts() == ['report']
        assert a.coverage_debt() == ['attachments']
        assert not a.safe_all_clear()
        assert a.ingest('classwork',formal,complete=True) == []  # naive formal-only scan
        # Fresh session, late post edit; then a changed PDF without a changed card.
        a.close()
        b = EvidenceTape(path)
        revised_stream = [source('stream:B','essay',due='2026-10-28',format='one page')]
        revised_pdf = [source('pdf:C','essay',milestone='draft',words=1200)]
        assert b.ingest('stream',revised_stream,complete=True) == [('stream:B','changed')]
        assert b.ingest('attachments',revised_pdf,complete=False) == [('pdf:C','changed')]
        assert b.state('essay-draft') == 'needs_recheck'
        assert b.ingest('stream',revised_stream,complete=True) == []
        assert b.ingest('attachments',revised_pdf,complete=False) == []
        # No automatic overwrite of teacher truth based on an inconsistent status.
        assert b.conflicts() == ['report']
        assert not b.safe_all_clear()
        events = b.db.execute('SELECT source_id,type FROM events ORDER BY id').fetchall()
        assert len(events) == 7, events  # five initial entries + two real updates
        b.close()
        c = EvidenceTape(path)
        assert c.state('essay-draft') == 'needs_recheck'  # survives another restart
        assert c.db.execute("SELECT count(*) FROM events").fetchone()[0] == 7
        # Full channel rescan no longer sees a post: hold as *unconfirmed absence*.
        assert c.ingest('stream',[],complete=True) == [('stream:B','unobserved')]
        assert c.ingest('stream',[],complete=True) == []
        assert c.db.execute("SELECT access FROM sources WHERE id='stream:B'").fetchone()[0] == 'absent_unconfirmed'
        assert not c.safe_all_clear()
        c.close()
        print('PASS: 22 assertions; 5 initial observations, 2 changed-source alerts,')
        print('0 alerts on unchanged repoll, persistent invalidation across 2 restarts;')
        print('an unresolved status conflict and blocked source prevent all-clear.')
        print('NAIVE classwork-only repoll: 0 changed cards while 2 requirement sources changed.')


if __name__ == '__main__':
    run()
