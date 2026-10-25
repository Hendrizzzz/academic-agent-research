#!/usr/bin/env python3
"""R27C: deterministic, local-only observation watchdog spike; Python 3.10+ stdlib.

This is NOT a Classroom connector or a production scheduler. It stores only synthetic
source identifiers, source health, semantic fingerprints and submission receipts.
Run: python R27C_watchdog_probe.py --test
     python R27C_watchdog_probe.py --demo
"""
import argparse
import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

CHANNELS = ('classwork', 'stream', 'comments', 'attachment', 'external')
TTL = 3600  # synthetic policy: explicit test assumption, not a provider SLA


def fingerprint(payload):
    """Stable hash of a synthetic semantic payload, no raw payload persistence."""
    wire = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
    return hashlib.sha256(wire.encode('utf-8')).hexdigest()


class Witness:
    def __init__(self, filename):
        self.conn = sqlite3.connect(str(filename))
        self.conn.execute('PRAGMA busy_timeout=2000')
        self.conn.executescript('''
        CREATE TABLE IF NOT EXISTS checks (
          source TEXT PRIMARY KEY, checked_at INTEGER NOT NULL,
          outcome TEXT NOT NULL CHECK(outcome IN ('ok','denied','error')));
        CREATE TABLE IF NOT EXISTS versions (
          source TEXT PRIMARY KEY, digest TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS exceptions (
          key TEXT PRIMARY KEY, kind TEXT NOT NULL, source TEXT NOT NULL,
          first_at INTEGER NOT NULL, last_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS actions (
          operation TEXT PRIMARY KEY, intent_at INTEGER NOT NULL,
          remote_receipt TEXT, confirmed_at INTEGER);
        ''')
        self.conn.commit()

    def observe(self, source, at, *, outcome='ok', payload=None):
        if source not in CHANNELS:
            raise ValueError('unknown channel')
        if outcome not in ('ok', 'denied', 'error'):
            raise ValueError('invalid outcome')
        with self.conn:
            self.conn.execute('''INSERT INTO checks VALUES(?,?,?)
              ON CONFLICT(source) DO UPDATE SET checked_at=excluded.checked_at,
              outcome=excluded.outcome''', (source, at, outcome))
            if outcome != 'ok':
                return self._exception('source:' + source, outcome, source, at)
            if payload is not None:
                digest = fingerprint(payload)
                previous = self.conn.execute('SELECT digest FROM versions WHERE source=?', (source,)).fetchone()
                self.conn.execute('''INSERT INTO versions VALUES(?,?)
                  ON CONFLICT(source) DO UPDATE SET digest=excluded.digest''', (source, digest))
                if previous and previous[0] != digest:
                    return self._exception('changed:' + source + ':' + digest, 'changed', source, at)
        return False

    def _exception(self, key, kind, source, at):
        row = self.conn.execute('SELECT key FROM exceptions WHERE key=?', (key,)).fetchone()
        self.conn.execute('''INSERT INTO exceptions VALUES(?,?,?,?,?)
          ON CONFLICT(key) DO UPDATE SET last_at=excluded.last_at''',
          (key, kind, source, at, at))
        return row is None

    def discrepancy(self, task_key, kind, at):
        """Records an unresolved synthetic task discrepancy once across restarts."""
        with self.conn:
            return self._exception('discrepancy:' + task_key + ':' + kind, kind, 'task', at)

    def action_intent(self, operation, at):
        """No outbound action; just an intention, preventing unsafe automatic replay."""
        with self.conn:
            self.conn.execute('INSERT OR IGNORE INTO actions VALUES(?,?,NULL,NULL)', (operation, at))

    def readback(self, operation, remote_receipt, at):
        """Only explicit, non-empty mock source read-back counts as verified."""
        if not remote_receipt:
            raise ValueError('must have remote receipt')
        with self.conn:
            updated = self.conn.execute('''UPDATE actions
                 SET remote_receipt=?, confirmed_at=? WHERE operation=?''',
                (remote_receipt, at, operation)).rowcount
            if not updated:
                raise ValueError('unknown operation')

    def status(self, now):
        checks = dict((src, (at, outcome)) for src, at, outcome in
                      self.conn.execute('SELECT source, checked_at, outcome FROM checks'))
        debt = []
        for ch in CHANNELS:
            if ch not in checks:
                debt.append((ch, 'never_checked'))
            else:
                at, outcome = checks[ch]
                if outcome != 'ok':
                    debt.append((ch, outcome))
                elif now - at > TTL:
                    debt.append((ch, 'stale'))
        unresolved = self.conn.execute('SELECT COUNT(*) FROM exceptions').fetchone()[0]
        unverified = self.conn.execute('SELECT COUNT(*) FROM actions WHERE confirmed_at IS NULL').fetchone()[0]
        # Closed-world toy model: clear only relative to declared channel set, not all school reality.
        return {'all_clear_within_declared_channels': not debt and not unresolved and not unverified,
                'coverage_debt': debt, 'exceptions': unresolved, 'unverified_actions': unverified}

    def close(self):
        self.conn.close()


class WitnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / 'witness.sqlite'
        self.w = Witness(self.db)

    def tearDown(self):
        self.w.close()
        self.tmp.cleanup()

    def fill(self, at=100):
        for ch in CHANNELS:
            self.w.observe(ch, at, payload={'items': []})

    def test_complete_declared_feeds_only(self):
        self.fill()
        self.assertTrue(self.w.status(101)['all_clear_within_declared_channels'])

    def test_empty_task_list_without_stream_scan_is_not_clear(self):
        for ch in CHANNELS:
            if ch != 'stream':
                self.w.observe(ch, 100, payload={'items': []})
        self.assertIn(('stream', 'never_checked'), self.w.status(101)['coverage_debt'])

    def test_denied_link_does_not_look_empty(self):
        self.fill()
        self.assertTrue(self.w.observe('attachment', 101, outcome='denied'))
        self.assertIn(('attachment', 'denied'), self.w.status(102)['coverage_debt'])

    def test_unannounced_stream_change_fires_once(self):
        self.fill()
        self.assertTrue(self.w.observe('stream', 101, payload={'essay': 'Oct 30'}))
        self.assertFalse(self.w.observe('stream', 102, payload={'essay': 'Oct 30'}))
        self.assertEqual(self.w.status(102)['exceptions'], 1)

    def test_persisted_dedup_after_restart(self):
        self.fill()
        self.assertTrue(self.w.observe('stream', 101, payload={'essay': 'Oct 30'}))
        self.w.close()
        self.w = Witness(self.db)
        self.assertFalse(self.w.observe('stream', 102, payload={'essay': 'Oct 30'}))
        self.assertEqual(self.w.status(102)['exceptions'], 1)

    def test_conflicting_submission_state_not_cleared_by_green_scan(self):
        self.fill()
        self.assertTrue(self.w.discrepancy('mock-task', 'todo_vs_detail', 101))
        self.assertFalse(self.w.status(102)['all_clear_within_declared_channels'])

    def test_stale_after_computer_offline(self):
        self.fill()
        self.assertEqual(len(self.w.status(3801)['coverage_debt']), len(CHANNELS))

    def test_unknown_turnin_result_never_marked_submitted(self):
        self.fill()
        self.w.action_intent('mock-turnin-1', 100)
        self.assertEqual(self.w.status(101)['unverified_actions'], 1)
        self.w.action_intent('mock-turnin-1', 101)
        self.assertEqual(self.w.status(102)['unverified_actions'], 1)
        self.w.readback('mock-turnin-1', 'remote-turned-in', 103)
        self.assertEqual(self.w.status(104)['unverified_actions'], 0)

    def test_second_semantic_revision_is_distinct(self):
        self.fill()
        self.assertTrue(self.w.observe('attachment', 101, payload={'milestone': 'draft'}))
        self.assertTrue(self.w.observe('attachment', 102, payload={'milestone': 'approved'}))
        self.assertEqual(self.w.status(103)['exceptions'], 2)

    def test_nonsemantic_key_order_change_is_not_revision(self):
        self.fill()
        self.assertTrue(self.w.observe('comments', 101, payload={'a': 1, 'b': 2}))
        self.assertFalse(self.w.observe('comments', 102, payload={'b': 2, 'a': 1}))


def demo():
    with tempfile.TemporaryDirectory() as td:
        w = Witness(Path(td) / 'watch.sqlite')
        for ch in CHANNELS:
            if ch != 'comments':
                w.observe(ch, 100, payload={'items': []})
        w.observe('attachment', 101, outcome='denied')
        w.discrepancy('mock-submission', 'todo_vs_detail', 101)
        w.action_intent('mock-turnin', 102)
        print(json.dumps(w.status(103), indent=2, sort_keys=True))
        w.close()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--test', action='store_true')
    p.add_argument('--demo', action='store_true')
    args = p.parse_args()
    if args.test:
        unittest.main(argv=['R27C_watchdog_probe.py'], verbosity=2)
    elif args.demo:
        demo()
    else:
        p.print_help()
