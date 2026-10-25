"""NCL03: synthetic, read-only LMS evidence and reversal probe.

Run: python -m unittest -v NCL03_state_probe.py
No OAuth credentials, network calls, or real student data.
This is a reference *policy*, not a proven Classroom adapter.
"""
from dataclasses import dataclass, field
import unittest


@dataclass(frozen=True)
class Fact:
    # seq is ingestion order. For api_history, observed_at is API stateTimestamp;
    # for other channels it is observation/readback time (synthetic same clock).
    seq: int
    channel: str  # api, detail, todo, acceptance, peer, external
    field: str    # state, display, grade, attachment_count, open, receipt
    value: object
    observed_at: int
    ref: str = "synthetic://fixture"


@dataclass
class Disagreement:
    id: str
    transitions: list = field(default_factory=list)
    latest_evidence: list = field(default_factory=list)

    @property
    def active(self):
        return bool(self.transitions) and self.transitions[-1][0] != 'resolved'

    def update(self, conflict: bool, refs: list, seq: int):
        target = 'active' if conflict else 'resolved'
        prev = self.transitions[-1][0] if self.transitions else None
        if prev is None and not conflict:
            return
        if prev is None or (prev == 'resolved') != (not conflict):
            self.transitions.append((('reopened' if prev == 'resolved' and conflict else target), seq))
        self.latest_evidence = refs


class Ledger:
    def __init__(self, course='C1', work='W1', student='S1'):
        self.key = (course, work, student)
        self.facts = []
        self.conflicts = {}

    def add(self, channel, field, value, observed_at, ref='synthetic://fixture'):
        self.facts.append(Fact(len(self.facts) + 1, channel, field, value, observed_at, ref))
        return self

    def latest(self, channel, field):
        matches = [e for e in self.facts if e.channel == channel and e.field == field]
        return max(matches, key=lambda x: (x.observed_at, x.seq)) if matches else None

    def resolve(self):
        api = self.latest('api', 'state')
        detail = self.latest('detail', 'display')
        todo = self.latest('todo', 'display')
        grade = self.latest('api', 'grade') or self.latest('detail', 'grade')
        closed = self.latest('acceptance', 'open')
        peer = self.latest('peer', 'receipt')
        external = self.latest('external', 'receipt')
        hist = [f for f in self.facts if f.channel == 'api_history' and f.field == 'state']
        # Replayed history rows retain their original stateTimestamp; merely seeing
        # an old TURNED_IN row again never certifies a new turn-in after reclaim.
        last_reclaim_time = max((f.observed_at for f in hist if f.value == 'RECLAIMED_BY_STUDENT'), default=-1)
        history_turnin_current_cycle = any(f.value == 'TURNED_IN' and f.observed_at > last_reclaim_time for f in hist)
        readback = self.latest('api', 'turnin_readback')
        current_readback = bool(readback and readback.value and readback.observed_at > last_reclaim_time)
        authoritative_turnin = history_turnin_current_cycle or current_readback

        # Explicit precedence by kind; no inference from due-date, attachment counts, or grade.
        if api:
            state = {'NEW': 'not_submitted', 'CREATED': 'not_submitted',
                     'TURNED_IN': 'submitted', 'RETURNED': 'returned',
                     'RECLAIMED_BY_STUDENT': 'reclaimed'}.get(api.value, 'unknown')
        else:
            state = 'ui_graded_unverified' if detail and detail.value == 'GRADED' else 'unknown'
        receipt = bool(api and api.value in ('TURNED_IN', 'RETURNED') and authoritative_turnin)
        if api and api.value == 'TURNED_IN':
            receipt = authoritative_turnin
        if api and api.value == 'RETURNED' and not authoritative_turnin:
            receipt = False  # Grading/return alone does not demonstrate an upload.

        conflict = bool(detail and todo and detail.value != todo.value)
        d = self.conflicts.setdefault('ui_detail_vs_todo', Disagreement('ui_detail_vs_todo'))
        d.update(conflict, [f.ref for f in [detail, todo] if f], self.facts[-1].seq if self.facts else 0)

        if api and detail and api.value in ('NEW', 'CREATED', 'RECLAIMED_BY_STUDENT') and detail.value == 'GRADED':
            # Could be graded without a turn-in. Flag separately; don't label as impossible.
            x = self.conflicts.setdefault('grade_without_current_turnin', Disagreement('grade_without_current_turnin'))
            x.update(True, [api.ref, detail.ref], self.facts[-1].seq)
        elif 'grade_without_current_turnin' in self.conflicts:
            self.conflicts['grade_without_current_turnin'].update(False, [], self.facts[-1].seq)

        return {
            'key': self.key, 'state': state,
            'grade': grade.value if grade else None,
            'classroom_receipt': receipt,
            'acceptance': ('open' if closed.value else 'closed') if closed else 'unknown',
            'peer_receipt': bool(peer and peer.value),
            'external_receipt': bool(external and external.value),
            'conflicts_active': sorted(k for k, v in self.conflicts.items() if v.active),
        }


class SyntheticTransitions(unittest.TestCase):
    def test_01_to_04_submission_lifecycle(self):
        x = Ledger().add('api', 'state', 'NEW', 1)
        self.assertEqual(x.resolve()['state'], 'not_submitted')
        x.add('api_history', 'state', 'TURNED_IN', 2).add('api', 'state', 'TURNED_IN', 3)
        self.assertTrue(x.resolve()['classroom_receipt'])
        x.add('api_history', 'state', 'RECLAIMED_BY_STUDENT', 4).add('api', 'state', 'RECLAIMED_BY_STUDENT', 5)
        self.assertFalse(x.resolve()['classroom_receipt'])
        x.add('api_history', 'state', 'TURNED_IN', 6).add('api', 'state', 'TURNED_IN', 7)
        self.assertTrue(x.resolve()['classroom_receipt'])

    def test_05_stale_todo_disagreement_can_resolve_and_reopen(self):
        x = Ledger().add('todo', 'display', 'MISSING', 1, 'todo-v1')
        x.add('detail', 'display', 'GRADED', 2, 'detail-v1')
        self.assertEqual(x.resolve()['conflicts_active'], ['ui_detail_vs_todo'])
        x.add('todo', 'display', 'GRADED', 3, 'todo-v2')
        self.assertEqual(x.resolve()['conflicts_active'], [])
        x.add('todo', 'display', 'MISSING', 4, 'todo-v3')
        self.assertEqual(x.resolve()['conflicts_active'], ['ui_detail_vs_todo'])
        self.assertEqual([t[0] for t in x.conflicts['ui_detail_vs_todo'].transitions], ['active', 'resolved', 'reopened'])

    def test_06_grade_not_upload_proof(self):
        x = Ledger().add('api', 'state', 'NEW', 1).add('api', 'grade', 68, 2)
        self.assertFalse(x.resolve()['classroom_receipt'])
        self.assertEqual(x.resolve()['grade'], 68)

    def test_07_draft_zero_not_receipt(self):
        x = Ledger().add('api', 'state', 'CREATED', 1).add('api', 'grade', 0, 2)
        self.assertFalse(x.resolve()['classroom_receipt'])

    def test_08_returned_no_history_not_upload_proof(self):
        x = Ledger().add('api', 'state', 'RETURNED', 1).add('api', 'grade', 90, 2)
        self.assertFalse(x.resolve()['classroom_receipt'])

    def test_09_grade_vs_missing(self):
        x = Ledger().add('api', 'state', 'NEW', 1).add('detail', 'display', 'GRADED', 2)
        x.add('todo', 'display', 'MISSING', 3)
        self.assertEqual(set(x.resolve()['conflicts_active']), {'ui_detail_vs_todo', 'grade_without_current_turnin'})

    def test_10_closed_not_due(self):
        x = Ledger().add('acceptance', 'open', False, 1)
        self.assertEqual(x.resolve()['acceptance'], 'closed')
        self.assertEqual(x.resolve()['state'], 'unknown')
        x.add('acceptance', 'open', True, 2)
        self.assertEqual(x.resolve()['acceptance'], 'open')

    def test_11_due_or_overdue_cannot_prove_closed(self):
        x = Ledger().add('detail', 'due', 'synthetic-past', 1)
        self.assertEqual(x.resolve()['acceptance'], 'unknown')

    def test_12_peer_upload_not_own_receipt(self):
        x = Ledger().add('peer', 'receipt', True, 1)
        self.assertFalse(x.resolve()['classroom_receipt'])
        self.assertTrue(x.resolve()['peer_receipt'])

    def test_13_own_turnin_without_attachment_is_valid(self):
        x = Ledger().add('api', 'attachment_count', 0, 1)
        x.add('api_history', 'state', 'TURNED_IN', 2).add('api', 'state', 'TURNED_IN', 3)
        self.assertTrue(x.resolve()['classroom_receipt'])

    def test_14_external_receipt_not_lms_receipt(self):
        x = Ledger().add('external', 'receipt', True, 1)
        self.assertTrue(x.resolve()['external_receipt'])
        self.assertFalse(x.resolve()['classroom_receipt'])

    def test_15_upload_without_turnin(self):
        x = Ledger().add('api', 'attachment_count', 1, 1).add('api', 'state', 'CREATED', 2)
        self.assertFalse(x.resolve()['classroom_receipt'])

    def test_16_late_is_not_closed(self):
        x = Ledger().add('api', 'late', True, 1).add('api', 'state', 'TURNED_IN', 2)
        x.add('api', 'turnin_readback', True, 3)
        self.assertTrue(x.resolve()['classroom_receipt'])
        self.assertEqual(x.resolve()['acceptance'], 'unknown')

    def test_17_remote_scope_independent(self):
        x = Ledger(student='S1').add('api', 'state', 'TURNED_IN', 1).add('api', 'turnin_readback', True, 2)
        y = Ledger(student='S2').add('api', 'state', 'NEW', 1)
        self.assertTrue(x.resolve()['classroom_receipt'])
        self.assertFalse(y.resolve()['classroom_receipt'])
        self.assertNotEqual(x.key, y.key)

    def test_19_old_history_replay_does_not_create_receipt(self):
        x = Ledger().add('api_history', 'state', 'TURNED_IN', 2)
        x.add('api_history', 'state', 'RECLAIMED_BY_STUDENT', 5)
        x.add('api', 'state', 'TURNED_IN', 8)
        self.assertFalse(x.resolve()['classroom_receipt'])
        x.add('api_history', 'state', 'TURNED_IN', 2)  # same old event replayed
        self.assertFalse(x.resolve()['classroom_receipt'])
        x.add('api_history', 'state', 'TURNED_IN', 9)  # genuine later event
        self.assertTrue(x.resolve()['classroom_receipt'])

    def test_18_cached_old_ui_no_api_gives_unverified_grade(self):
        x = Ledger().add('detail', 'display', 'GRADED', 1)
        self.assertEqual(x.resolve()['state'], 'ui_graded_unverified')
        self.assertFalse(x.resolve()['classroom_receipt'])


if __name__ == '__main__':
    unittest.main()
