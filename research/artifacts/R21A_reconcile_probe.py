#!/usr/bin/env python3
"""R21A local-only synthetic change-reconciliation probe; no LMS access.
Run: python3 R21A_reconcile_probe.py
Requires only the Python standard library.
"""
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS observations (
            source TEXT, requirement TEXT, field TEXT, value TEXT,
            content_hash TEXT, source_revision TEXT,
            PRIMARY KEY(source, requirement, field));
        CREATE TABLE IF NOT EXISTS source_scans (
            source TEXT PRIMARY KEY, cursor TEXT, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events (
            event_key TEXT PRIMARY KEY, source TEXT, requirement TEXT,
            field TEXT, old_value TEXT, new_value TEXT);
        CREATE TABLE IF NOT EXISTS artifact_dependencies (
            artifact TEXT, requirement TEXT, field TEXT,
            invalidated INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY(artifact, requirement, field));
        """)
        self.db.commit()

    def depend(self, artifact, requirement, field):
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO artifact_dependencies (artifact,requirement,field) VALUES (?,?,?)', (artifact,requirement,field))

    def scan(self, source, records, cursor, complete=True, source_revision='unknown', full_snapshot=False):
        """Advance data and cursor together only after a complete scan.
        records is (requirement, field, exact extracted clause).
        Inaccessible/partial sources must never overwrite records with emptiness.
        """
        if not complete:
            with self.db:
                self.db.execute('INSERT INTO source_scans VALUES (?,?,?) ON CONFLICT(source) DO UPDATE SET status=excluded.status', (source, self.cursor(source), 'incomplete'))
            return []
        records = list(records)
        emitted = []
        with self.db:
            for requirement, field, value in records:
                previous = self.db.execute('SELECT value,content_hash FROM observations WHERE source=? AND requirement=? AND field=?', (source,requirement,field)).fetchone()
                h = digest(value)
                if previous and previous[1] == h:
                    continue
                old = previous[0] if previous else None
                self.db.execute('''INSERT INTO observations VALUES (?,?,?,?,?,?)
                    ON CONFLICT(source,requirement,field) DO UPDATE SET value=excluded.value, content_hash=excluded.content_hash, source_revision=excluded.source_revision''', (source,requirement,field,value,h,source_revision))
                event_key = digest((source, requirement, field, h))
                self.db.execute('INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?)', (event_key,source,requirement,field,old,value))
                if previous:
                    self.db.execute('UPDATE artifact_dependencies SET invalidated=1 WHERE requirement=? AND field=?', (requirement,field))
                emitted.append((requirement,field,old,value))
            if full_snapshot:
                present = {(r, f) for r, f, _ in records}
                previous_rows = self.db.execute('SELECT requirement,field,value FROM observations WHERE source=?', (source,)).fetchall()
                for requirement, field, old in previous_rows:
                    if (requirement, field) in present:
                        continue
                    self.db.execute('DELETE FROM observations WHERE source=? AND requirement=? AND field=?', (source,requirement,field))
                    event_key = digest((source,requirement,field,'deleted',old))
                    self.db.execute('INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?)', (event_key,source,requirement,field,old,None))
                    self.db.execute('UPDATE artifact_dependencies SET invalidated=1 WHERE requirement=? AND field=?', (requirement,field))
                    emitted.append((requirement,field,old,None))
            self.db.execute('INSERT INTO source_scans VALUES (?,?,?) ON CONFLICT(source) DO UPDATE SET cursor=excluded.cursor,status=excluded.status', (source,cursor,'complete'))
        return emitted

    def cursor(self, source):
        r = self.db.execute('SELECT cursor FROM source_scans WHERE source=?', (source,)).fetchone()
        return r[0] if r else None

    def status(self, source):
        r = self.db.execute('SELECT status FROM source_scans WHERE source=?', (source,)).fetchone()
        return r[0] if r else 'unscanned'

    def conflicts(self, requirement, field):
        vals = self.db.execute('SELECT source,value FROM observations WHERE requirement=? AND field=? ORDER BY source', (requirement,field)).fetchall()
        return vals if len(set(v for _,v in vals)) > 1 else []

    def invalidated(self, artifact):
        return bool(self.db.execute('SELECT 1 FROM artifact_dependencies WHERE artifact=? AND invalidated=1', (artifact,)).fetchone())

    def all_clear(self, required_sources):
        # ONLY channel coverage, NOT actual absence of academic work.
        return all(self.status(source) == 'complete' for source in required_sources)

    def event_count(self):
        return self.db.execute('SELECT count(*) FROM events').fetchone()[0]

    def close(self):
        self.db.close()

def test():
    tests = []
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / 'ledger.sqlite'
        l = Ledger(p)
        pdf = [('task-A','format','PDF, two pages'),('task-A','deadline','2026-11-12')]
        assert len(l.scan('drive:file-1',pdf,'token-1',source_revision='v1')) == 2
        assert l.cursor('drive:file-1') == 'token-1'
        tests.append('initial snapshot and durable cursor')
        assert l.scan('drive:file-1',pdf,'token-2',source_revision='v2') == []
        assert l.event_count() == 2
        tests.append('unchanged rescan never generates a new alert')
        l.depend('draft-A','task-A','format')
        revision = [('task-A','format','PDF, three pages'),('task-A','deadline','2026-11-12')]
        change = l.scan('drive:file-1',revision,'token-3',source_revision='v3')
        assert change == [('task-A','format','PDF, two pages','PDF, three pages')]
        assert l.invalidated('draft-A')
        tests.append('edited attachment invalidates the dependent draft')
        l.scan('classroom:announcement-2',[('task-A','deadline','2026-11-13')],'page-end')
        assert len(l.conflicts('task-A','deadline')) == 2
        tests.append('disagreeing sources remain an explicit conflict')
        old_events, old_cursor = l.event_count(), l.cursor('drive:file-1')
        assert l.scan('drive:file-1',[('task-A','format','PDF, four pages')],'token-4',complete=False) == []
        assert l.cursor('drive:file-1') == old_cursor and l.event_count() == old_events
        assert l.status('drive:file-1') == 'incomplete'
        tests.append('failed page does not advance the cursor or mutate observations')
        assert not l.all_clear(['drive:file-1','classroom:announcement-2','classroom:comments'])
        tests.append('unscanned and partial channels forbid all-clear')
        l.close()
        l = Ledger(p)
        assert l.cursor('drive:file-1') == 'token-3' and l.invalidated('draft-A')
        assert len(l.conflicts('task-A','deadline')) == 2
        tests.append('restart retains cursor, dependencies and conflicts')
        assert len(l.scan('drive:file-1',revision,'token-5',source_revision='v5')) == 0
        assert l.status('drive:file-1') == 'complete'
        tests.append('recovery scan resumes idempotently')
        assert len(l.scan('drive:file-1',[('task-A','format','PDF, five pages')],'token-6',source_revision='v5')) == 1
        tests.append('same upstream revision but changed extracted content is still detected')
        removed = l.scan('drive:file-1',[('task-A','format','PDF, five pages')],'token-7',full_snapshot=True)
        assert removed == [('task-A','deadline','2026-11-12',None)]
        assert not l.conflicts('task-A','deadline')
        tests.append('complete full-snapshot tombstone removes outdated conflicting clause')
        l.close()
    print(f'PASS: {len(tests)} deterministic synthetic checks')
    for i, name in enumerate(tests,1):
        print(f'  {i}. {name}')
    print('LIMITATION: local synthetic state-machine probe, not a live LMS integration or user study.')

if __name__ == '__main__':
    test()
