#!/usr/bin/env python3
"""R30C: dependency-free, local-only ambiguous-commit recovery probe.

Run: python3 R30C_recovery_probe.py test
This is a fault-injection demonstration, NOT a Classroom connector.
"""
import argparse
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def db(path, ddl):
    c = sqlite3.connect(str(path))
    c.execute('PRAGMA busy_timeout=3000')
    c.executescript(ddl)
    c.commit()
    return c


def local(root):
    return db(root / 'local.db', '''
    CREATE TABLE IF NOT EXISTS intents(
      id TEXT PRIMARY KEY, task TEXT NOT NULL, kind TEXT NOT NULL,
      source_rev TEXT NOT NULL, status TEXT NOT NULL,
      attempts INTEGER NOT NULL DEFAULT 0, receipt TEXT);
    CREATE TABLE IF NOT EXISTS seen_events(
      event_id TEXT PRIMARY KEY, task TEXT NOT NULL);
    ''')


def remote(root):
    return db(root / 'remote.db', '''
    CREATE TABLE IF NOT EXISTS submissions(
      task TEXT PRIMARY KEY, state TEXT NOT NULL,
      source_rev TEXT NOT NULL, mutation_count INTEGER NOT NULL DEFAULT 0);
    ''')


def setup(root):
    with local(root), remote(root) as r:
        r.execute('INSERT OR IGNORE INTO submissions VALUES (?,?,?,0)',
                  ('synthetic-assignment', 'ASSIGNED', 'rev1'))


def plan(root, intent='intent-1', kind='submit', source_rev='rev1'):
    with local(root) as c:
        c.execute('INSERT OR IGNORE INTO intents VALUES (?,?,?,?,?,0,NULL)',
                  (intent, 'synthetic-assignment', kind, source_rev, 'PENDING'))


def dispatch(root, crash='none', auth=True):
    with local(root) as l:
        row = l.execute('SELECT task,kind,source_rev,status FROM intents WHERE id=?', ('intent-1',)).fetchone()
        assert row is not None
        task, kind, revision, status = row
        if status != 'PENDING':
            return status  # Never repeat a prior ambiguous external action.
        if not auth:
            l.execute("UPDATE intents SET status='AUTH_REQUIRED' WHERE id='intent-1'")
            return 'AUTH_REQUIRED'
        with remote(root) as r:
            current = r.execute('SELECT source_rev FROM submissions WHERE task=?', (task,)).fetchone()
        if current is None or current[0] != revision:
            l.execute("UPDATE intents SET status='STALE_SOURCE' WHERE id='intent-1'")
            return 'STALE_SOURCE'
        if kind == 'read':
            l.execute("UPDATE intents SET status='CONFIRMED',receipt='local read' WHERE id='intent-1'")
            return 'CONFIRMED'
        # Before a non-idempotent external action, durably record an ambiguous attempt.
        l.execute("UPDATE intents SET status='UNCERTAIN',attempts=attempts+1 WHERE id='intent-1'")
    if crash == 'before-remote':
        os._exit(73)
    # Different SQLite database models remote service with independent transaction.
    with remote(root) as r:
        r.execute("UPDATE submissions SET state='TURNED_IN', mutation_count=mutation_count+1 WHERE task=?", (task,))
    if crash == 'after-remote':
        os._exit(74)  # No durable acknowledgement, even though remote commit happened.
    return reconcile(root)


def reconcile(root, accessible=True):
    with local(root) as l:
        row = l.execute("SELECT task,status FROM intents WHERE id='intent-1'").fetchone()
        assert row
        task, status = row
        if status != 'UNCERTAIN':
            return status
        if not accessible:
            l.execute("UPDATE intents SET status='NEEDS_REVIEW' WHERE id='intent-1'")
            return 'NEEDS_REVIEW'
        with remote(root) as r:
            observed = r.execute('SELECT state FROM submissions WHERE task=?', (task,)).fetchone()
        if observed and observed[0] == 'TURNED_IN':
            l.execute("UPDATE intents SET status='CONFIRMED',receipt='remote:TURNED_IN' WHERE id='intent-1'")
            return 'CONFIRMED'
        # A negative/non-current observation does not establish a lost request was not applied.
        l.execute("UPDATE intents SET status='NEEDS_REVIEW' WHERE id='intent-1'")
        return 'NEEDS_REVIEW'


def record_event(root, event_id):
    with local(root) as l:
        c = l.execute('INSERT OR IGNORE INTO seen_events VALUES (?,?)',
                      (event_id, 'synthetic-assignment'))
        return bool(c.rowcount)


def all_clear(formal_count, missing_count, stream_checked, stream_only_pending,
              fully_paged, attachments_verified, conflicts):
    return (formal_count == 48 and missing_count == 0 and stream_checked
            and not stream_only_pending and fully_paged and
            attachments_verified and not conflicts)


class FaultTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        setup(self.root)
        plan(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def child(self, *args):
        return subprocess.run([sys.executable, str(Path(__file__).resolve()),
                               'dispatch', str(self.root), *args], capture_output=True)

    def status(self):
        with local(self.root) as l:
            return l.execute("SELECT status,attempts,receipt FROM intents WHERE id='intent-1'").fetchone()

    def mutations(self):
        with remote(self.root) as r:
            return r.execute("SELECT mutation_count FROM submissions WHERE task='synthetic-assignment'").fetchone()[0]

    def test_01_ack_lost_after_remote_commit_process_crash(self):
        self.assertEqual(self.child('--crash', 'after-remote').returncode, 74)
        self.assertEqual(self.status()[:2], ('UNCERTAIN', 1))
        self.assertEqual(reconcile(self.root), 'CONFIRMED')
        self.assertEqual(self.status()[2], 'remote:TURNED_IN')
        self.assertEqual(dispatch(self.root), 'CONFIRMED')
        self.assertEqual(self.mutations(), 1)

    def test_02_crash_before_remote_commit_not_retried(self):
        self.assertEqual(self.child('--crash', 'before-remote').returncode, 73)
        self.assertEqual(reconcile(self.root), 'NEEDS_REVIEW')
        self.assertEqual(dispatch(self.root), 'NEEDS_REVIEW')
        self.assertEqual(self.mutations(), 0)

    def test_03_auth_expiry(self):
        self.assertEqual(dispatch(self.root, auth=False), 'AUTH_REQUIRED')
        self.assertEqual(self.mutations(), 0)

    def test_04_source_revision_changed(self):
        with remote(self.root) as r:
            r.execute("UPDATE submissions SET source_rev='rev2'")
        self.assertEqual(dispatch(self.root), 'STALE_SOURCE')
        self.assertEqual(self.mutations(), 0)

    def test_05_duplicate_events(self):
        self.assertTrue(record_event(self.root, 'event-A'))
        self.assertFalse(record_event(self.root, 'event-A'))
        self.assertTrue(record_event(self.root, 'event-B'))

    def test_06_incomplete_eight_course_scan_never_all_clear(self):
        self.assertFalse(all_clear(48, 14, True, True, True, True, False))
        self.assertFalse(all_clear(48, 0, False, False, True, True, False))
        self.assertFalse(all_clear(48, 0, True, False, False, True, False))
        self.assertFalse(all_clear(48, 0, True, False, True, False, False))
        self.assertFalse(all_clear(48, 0, True, False, True, True, True))
        self.assertTrue(all_clear(48, 0, True, False, True, True, False))

    def test_07_remote_inaccessible_after_uncertain(self):
        self.assertEqual(self.child('--crash', 'after-remote').returncode, 74)
        self.assertEqual(reconcile(self.root, accessible=False), 'NEEDS_REVIEW')
        self.assertEqual(self.mutations(), 1)

    def test_08_read_is_locally_confirmed(self):
        with local(self.root) as l:
            l.execute("UPDATE intents SET kind='read'")
        self.assertEqual(dispatch(self.root), 'CONFIRMED')
        self.assertEqual(self.mutations(), 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['test', 'dispatch'])
    ap.add_argument('root', nargs='?')
    ap.add_argument('--crash', choices=['none', 'before-remote', 'after-remote'], default='none')
    args = ap.parse_args()
    if args.command == 'test':
        unittest.main(argv=[sys.argv[0]], verbosity=2)
    else:
        print(dispatch(Path(args.root), crash=args.crash))


if __name__ == '__main__':
    main()
