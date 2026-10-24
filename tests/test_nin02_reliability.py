"""Deterministic synthetic invariant checks; not a student user study."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'prototypes'))
from NIN02_reliability import dispatch, exception_alerts, replay

NOW = '2026-11-02T09:00:00+08:00'


def base():
    return [{'task': 'a', 'kind': 'discovered', 'due': '2026-11-02T12:00:00+08:00',
             'hours_left': 2, 'source': 'manual note'}]


class ReliabilityProbe(unittest.TestCase):
    def test_missing_receipt_never_means_done(self):
        events = base() + [{'task': 'a', 'kind': k} for k in
                           ('requirements_checked', 'artifact_ready', 'destination_checked', 'submission_claimed')]
        state = replay(events)
        self.assertEqual('awaiting_receipt', state['a']['stage'])
        self.assertEqual('check_submission_receipt', exception_alerts(state, NOW)[0]['action'])
        state = replay(events + [{'task': 'a', 'kind': 'receipt_confirmed', 'evidence': 'simulated receipt #42'}])
        self.assertEqual('done', state['a']['stage'])
        self.assertEqual([], exception_alerts(state, NOW))

    def test_unchecked_submission_rejected(self):
        with self.assertRaises(ValueError):
            replay(base() + [{'task': 'a', 'kind': 'submission_claimed'}])

    def test_interruption_reopens_destination_check(self):
        events = base() + [{'task': 'a', 'kind': k} for k in
                           ('requirements_checked', 'artifact_ready', 'destination_checked', 'interrupted')]
        with self.assertRaises(ValueError):
            replay(events + [{'task': 'a', 'kind': 'submission_claimed'}])

    def test_wip_limit_and_emergency_lane(self):
        events = []
        for key in ('a', 'b', 'c'):
            events.append({'task': key, 'kind': 'discovered', 'due': '2026-11-02T10:00:00+08:00',
                           'hours_left': 2})
        events += [{'task': 'a', 'kind': 'started'}, {'task': 'b', 'kind': 'started'}]
        with self.assertRaisesRegex(ValueError, 'WIP limit'):
            replay(events + [{'task': 'c', 'kind': 'started'}])
        self.assertTrue(any(t['task'] == 'c' and t['exception'] for t in dispatch(replay(events), NOW)))
        self.assertEqual('active', replay(events + [{'task': 'c', 'kind': 'started', 'exception': True}])['c']['stage'])

    def test_corrected_due_date_preserves_history(self):
        events = base() + [{'task': 'a', 'kind': 'due_changed',
                            'due': '2026-11-05T12:00:00+08:00', 'source': 'teacher correction'}]
        self.assertEqual('2026-11-05T12:00:00+08:00', replay(events)['a']['due'])
        self.assertEqual(2, len(events))
        self.assertEqual('2026-11-02T12:00:00+08:00', events[0]['due'])

    def test_public_fixture_behaves(self):
        fixture = json.loads((Path(__file__).resolve().parents[1] / 'prototypes' / 'NIN02_scenarios.json').read_text())
        state = replay(fixture['events'])
        self.assertEqual('awaiting_receipt', state['slides']['stage'])
        self.assertTrue(any(x['task'] == 'quiz' and x['exception'] for x in dispatch(state, fixture['now'])))
        self.assertTrue(any(x['action'] == 'resolve_blocker' for x in exception_alerts(state, fixture['now'])))


if __name__ == '__main__':
    unittest.main()
