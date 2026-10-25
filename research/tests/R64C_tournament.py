#!/usr/bin/env python3
"""R64C synthetic offline architecture probe; Python 3.9+ stdlib only.
Run: python R64C_tournament.py
No school accounts, network, paid models or submissions are touched.
"""
import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

DDL = '''CREATE TABLE IF NOT EXISTS evidence (
 task TEXT NOT NULL, origin TEXT NOT NULL, revision TEXT NOT NULL,
 payload TEXT NOT NULL, PRIMARY KEY(task, origin, revision)
)'''
WEIGHTS = {"detail": 100, "todo": 20, "formal": 70, "stream": 60, "pdf": 60}

class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute(DDL)
        self.db.commit()

    def add(self, task, origin, **facts):
        canonical = json.dumps(facts, sort_keys=True, separators=(",", ":"))
        revision = hashlib.sha256(canonical.encode()).hexdigest()
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO evidence VALUES (?,?,?,?)',
                            (task, origin, revision, canonical))

    def all(self):
        rows = self.db.execute('SELECT task,origin,payload FROM evidence').fetchall()
        return [(t, s, json.loads(v)) for t, s, v in rows]

    def view(self, task):
        observations = [(s, d) for t, s, d in self.all() if t == task]
        if not observations:
            return None
        statuses = [(s, d['status']) for s, d in observations if 'status' in d]
        ranked = sorted(statuses, key=lambda x: WEIGHTS.get(x[0], 0), reverse=True)
        due = [d['due'] for s, d in observations if 'due' in d and d['due'] is not None]
        constraints = [d['restriction'] for s, d in observations if d.get('restriction')]
        return {'status': ranked[0][1] if ranked else 'unknown',
                'conflict': len({v for _, v in statuses}) > 1,
                'sources': sorted({s for s, _ in observations}),
                'due': due[0] if len(set(due)) == 1 else None,
                'due_conflict': len(set(due)) > 1,
                'restrictions': sorted(set(constraints))}

    def can_mark_submitted(self, task, receipts):
        v = self.view(task)
        # This is only a decision rule; it cannot submit to an LMS.
        return bool(v and not v['conflict'] and
                    not v['restrictions'] and
                    receipts and all(r.get('verified') and r.get('destination')
                                     for r in receipts))

    def close(self):
        self.db.close()

def synthetic_fixture(ledger):
    for i in range(48):
        ledger.add(f'card-{i:02}', 'formal', status='missing' if i < 14 else 'assigned')
    ledger.add('stream-only', 'stream', restriction='teacher prohibits AI-written essay')
    ledger.add('project-phase', 'pdf', due='2026-11-16')
    ledger.add('card-00', 'todo', status='not_submitted')
    ledger.add('card-00', 'detail', status='graded')
    ledger.add('external-form', 'stream', restriction='external form requires human confirmation')
    ledger.add('team-upload', 'formal', restriction='team-owner receipt required')

class Probe(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.file = str(Path(self.tmp.name) / 'ledger.sqlite')
        self.log = Ledger(self.file)
        synthetic_fixture(self.log)

    def tearDown(self):
        self.log.close()
        self.tmp.cleanup()

    def test_baseline_counts(self):
        formal = [t for t, s, _ in self.log.all() if s == 'formal']
        self.assertEqual(len(formal), 49)  # 48 cards plus 1 distinct team fixture
        self.assertEqual(sum(t.startswith('card-') for t in formal), 48)
        self.assertEqual(sum(d.get('status') == 'missing' for t, s, d in self.log.all() if s == 'formal'), 14)

    def test_off_card_work_is_seen(self):
        self.assertEqual(self.log.view('stream-only')['sources'], ['stream'])
        self.assertEqual(self.log.view('project-phase')['sources'], ['pdf'])

    def test_conflict_does_not_convert_to_done(self):
        v = self.log.view('card-00')
        self.assertEqual(v['status'], 'graded')
        self.assertTrue(v['conflict'])
        self.assertFalse(self.log.can_mark_submitted('card-00', [{'verified': True, 'destination':'classroom'}]))

    def test_replay_is_idempotent(self):
        before = len(self.log.all())
        synthetic_fixture(self.log)
        self.assertEqual(len(self.log.all()), before)

    def test_restart_preserves_provenance(self):
        before = self.log.view('card-00')
        self.log.close()
        self.log = Ledger(self.file)
        self.assertEqual(self.log.view('card-00'), before)

    def test_submission_requires_receipt(self):
        self.assertFalse(self.log.can_mark_submitted('card-01', []))
        self.assertFalse(self.log.can_mark_submitted('card-01', [{'verified': False, 'destination': 'classroom'}]))
        self.assertTrue(self.log.can_mark_submitted('card-01', [{'verified': True, 'destination': 'classroom'}]))

    def test_human_and_external_gates(self):
        receipt = [{'verified': True, 'destination':'external'}]
        for task in ['stream-only', 'external-form', 'team-upload']:
            self.assertFalse(self.log.can_mark_submitted(task, receipt))

    def test_undated_and_conflicting_deadlines(self):
        self.assertIsNone(self.log.view('card-02')['due'])
        self.log.add('project-phase', 'stream', due='2026-11-20')
        self.assertTrue(self.log.view('project-phase')['due_conflict'])
        self.assertIsNone(self.log.view('project-phase')['due'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
