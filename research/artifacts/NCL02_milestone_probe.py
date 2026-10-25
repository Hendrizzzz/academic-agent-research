"""Synthetic NCL02 milestone reconciliation regression tests (stdlib only).
No private files, network calls, LMS access or real account edits.
Run: python -m unittest -v NCL02_milestone_probe.py
"""
import copy
import unittest

COURSE = 'COURSE-SYN-A'
PDF_ID = 'guideline-syn-v1'

# Derived from anonymized schedule categories in an October 2026 read-only
# reconnaissance, NOT a new read/parse of the private PDF.
SCHEDULE = [
    ('proposals', '2026-11-03', '2026-11-06', 'at least three ranked proposals'),
    ('approval', None, None, 'proposal approval prerequisite (not a dated hand-in)'),
    ('consultations', '2026-11-09', '2026-12-01', 'consultations and writing, overlaps drafts'),
    ('intro_methods', '2026-11-16', '2026-11-16', 'Introduction and Methods'),
    ('revised_sections', '2026-11-23', '2026-11-23', 'revised Results, Discussion, Conclusion'),
    ('finalize', '2026-11-24', '2026-12-01', 'finalize paper, models, prototype'),
    ('submission', '2026-12-02', '2026-12-02', 'final project submission'),
    ('defenses', '2026-12-03', '2026-12-10', 'defense window'),
]

# A dependency is NOT necessarily a teacher-imposed assignment.
# Kind='teacher_gate' is explicit as reconstructed by reconnaissance;
# kind='planning' is our own project-management inference.
DEPENDENCIES = [
    ('proposals', 'approval', 'teacher_gate'),
    ('approval', 'intro_methods', 'teacher_gate'),
    ('approval', 'revised_sections', 'teacher_gate'),
    ('approval', 'finalize', 'teacher_gate'),
    ('intro_methods', 'finalize', 'planning'),
    ('revised_sections', 'finalize', 'planning'),
    ('finalize', 'submission', 'planning'),
    ('submission', 'defenses', 'planning'),
]


def initial_ledger():
    return {
        key: {
            'id': key, 'course': COURSE, 'kind': 'guideline_milestone',
            'label': label, 'start': start, 'end': end, 'time': None,
            'source': PDF_ID, 'source_history': [PDF_ID],
            'date_history': [{'version': PDF_ID, 'start': start, 'end': end}],
            'lms_event_id': None, 'lms_due': None,
            'event_status': 'not_checked', 'flags': [],
            'submission_receipt': None, 'verified_submitted': False,
        }
        for key, start, end, label in SCHEDULE
    }


def reconcile(ledger, events, coverage='complete_inspected_snapshot', confirmed_links=None):
    """Reconcile *only* confirmed (course, event id)->milestone links.

    Even complete coverage supports 'not observed now', not nonexistence.
    Suspicious same-name events are candidates, never auto-authoritative links.
    """
    confirmed_links = confirmed_links or {}
    result = copy.deepcopy(ledger)
    events_by_id = {(e['course'], e['id']): e for e in events}
    candidates = []
    for key, node in result.items():
        linked = next((identity for identity, target in confirmed_links.items()
                       if target == key and identity[0] == node['course']), None)
        event = events_by_id.get(linked) if linked else None
        if event:
            node['lms_event_id'] = event['id']
            node['lms_due'] = event.get('due')
            node['event_status'] = 'confirmed_link'
            if (node['start'] is not None and event.get('due') and
                    not (node['start'] <= event['due'] <= node['end'])):
                node['flags'].append('deadline_conflict')
        else:
            node['event_status'] = ('linked_not_seen_this_scan' if node['lms_event_id']
                                    else 'not_observed_in_inspected_scope'
                                    if coverage == 'complete_inspected_snapshot'
                                    else 'coverage_unknown')
        if not event:
            for e in events:
                if (e['course'] == node['course'] and e['title'].casefold() == node['label'].casefold()):
                    candidates.append((key, e['id']))
    return result, candidates


def revise_pdf(ledger, new_version, changes):
    next_ledger = copy.deepcopy(ledger)
    for key, (new_start, new_end) in changes.items():
        node = next_ledger[key]
        node['source_history'].append(new_version)
        node['date_history'].append({'version': new_version, 'start': new_start, 'end': new_end})
        node['source'] = new_version
        node['start'] = new_start
        node['end'] = new_end
        node['flags'].append('pdf_date_revised_review_lms')
    return next_ledger


def can_proceed(ledger, key, approved):
    gates = [up for up, down, kind in DEPENDENCIES
             if down == key and kind == 'teacher_gate']
    return all(approved.get(up, False) for up in gates)


class SyntheticRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.ledger = initial_ledger()

    def test_pdf_milestones_are_not_lms_assignments(self):
        self.assertEqual(8, len(self.ledger))
        self.assertTrue(all(n['kind'] == 'guideline_milestone' and
                            n['lms_event_id'] is None for n in self.ledger.values()))

    def test_missing_lms_event_preserves_source_plan(self):
        outcome, _ = reconcile(self.ledger, [])
        self.assertEqual('2026-12-02', outcome['submission']['start'])
        self.assertEqual('not_observed_in_inspected_scope', outcome['submission']['event_status'])
        self.assertIsNone(outcome['submission']['lms_event_id'])

    def test_unreadable_or_partial_scan_is_unknown_not_absent(self):
        outcome, _ = reconcile(self.ledger, [], coverage='attachment_blocked')
        self.assertEqual('coverage_unknown', outcome['submission']['event_status'])

    def test_matching_title_is_candidate_not_assignment(self):
        e = {'course': COURSE, 'id': 'CW-777', 'title': 'final project submission', 'due': '2026-12-02'}
        outcome, candidates = reconcile(self.ledger, [e])
        self.assertIn(('submission', 'CW-777'), candidates)
        self.assertIsNone(outcome['submission']['lms_event_id'])

    def test_confirmed_link_promotes_only_target_milestone(self):
        e = {'course': COURSE, 'id': 'CW-777', 'title': 'final project submission', 'due': '2026-12-02'}
        outcome, _ = reconcile(self.ledger, [e], confirmed_links={(COURSE, 'CW-777'): 'submission'})
        self.assertEqual('CW-777', outcome['submission']['lms_event_id'])
        self.assertEqual('confirmed_link', outcome['submission']['event_status'])
        self.assertIsNone(outcome['defenses']['lms_event_id'])

    def test_new_lms_due_conflict_keeps_both_dates(self):
        e = {'course': COURSE, 'id': 'CW-777', 'title': 'final project submission', 'due': '2026-12-04'}
        outcome, _ = reconcile(self.ledger, [e], confirmed_links={(COURSE, 'CW-777'): 'submission'})
        self.assertEqual('2026-12-02', outcome['submission']['start'])
        self.assertEqual('2026-12-04', outcome['submission']['lms_due'])
        self.assertIn('deadline_conflict', outcome['submission']['flags'])

    def test_pdf_revision_is_versioned_not_silent(self):
        revised = revise_pdf(self.ledger, 'guideline-syn-v2', {'proposals': ('2026-11-05', '2026-11-08')})
        self.assertEqual(['guideline-syn-v1', 'guideline-syn-v2'], revised['proposals']['source_history'])
        self.assertEqual('2026-11-03', revised['proposals']['date_history'][0]['start'])
        self.assertEqual('2026-11-03', self.ledger['proposals']['start'])
        self.assertIn('pdf_date_revised_review_lms', revised['proposals']['flags'])

    def test_same_day_assignment_in_other_course_never_joins(self):
        unrelated = {'course': 'COURSE-SYN-B', 'id': 'CW-111', 'title': 'final project submission', 'due': '2026-12-02'}
        outcome, candidates = reconcile(self.ledger, [unrelated])
        self.assertEqual([], candidates)
        self.assertIsNone(outcome['submission']['lms_event_id'])

    def test_previously_linked_event_disappears_preserve_receipt(self):
        e = {'course': COURSE, 'id': 'CW-777', 'title': 'final project submission', 'due': '2026-12-02'}
        seen, _ = reconcile(self.ledger, [e], confirmed_links={(COURSE, 'CW-777'): 'submission'})
        missed, _ = reconcile(seen, [], coverage='attachment_blocked')
        self.assertEqual('linked_not_seen_this_scan', missed['submission']['event_status'])
        self.assertEqual('CW-777', missed['submission']['lms_event_id'])
        self.assertFalse(missed['submission']['verified_submitted'])

    def test_repeated_reconciliation_is_idempotent(self):
        e = {'course': COURSE, 'id': 'CW-777', 'title': 'final project submission', 'due': '2026-12-02'}
        first, _ = reconcile(self.ledger, [e], confirmed_links={(COURSE, 'CW-777'): 'submission'})
        second, _ = reconcile(first, [e], confirmed_links={(COURSE, 'CW-777'): 'submission'})
        self.assertEqual(first, second)
        self.assertEqual(8, len(second))

    def test_linked_event_is_not_submission_receipt(self):
        e = {'course': COURSE, 'id': 'CW-777', 'title': 'final project submission', 'due': '2026-12-02'}
        outcome, _ = reconcile(self.ledger, [e], confirmed_links={(COURSE, 'CW-777'): 'submission'})
        self.assertFalse(outcome['submission']['verified_submitted'])
        self.assertIsNone(outcome['submission']['submission_receipt'])

    def test_approval_gate_is_undated_and_required(self):
        self.assertIsNone(self.ledger['approval']['start'])
        self.assertFalse(can_proceed(self.ledger, 'intro_methods', {'approval': False}))
        self.assertTrue(can_proceed(self.ledger, 'intro_methods', {'approval': True}))

    def test_no_fabricated_due_time(self):
        self.assertTrue(all(node['time'] is None for node in self.ledger.values()))

    def test_consultations_overlap_draft_not_hard_finish_dependency(self):
        self.assertLess(self.ledger['consultations']['start'], self.ledger['intro_methods']['start'])
        self.assertGreater(self.ledger['consultations']['end'], self.ledger['intro_methods']['end'])
        self.assertNotIn(('consultations', 'intro_methods', 'teacher_gate'), DEPENDENCIES)

    def test_all_dependencies_reference_known_nodes_and_are_acyclic(self):
        keys = set(self.ledger)
        self.assertTrue(all(a in keys and b in keys for a, b, _ in DEPENDENCIES))
        visiting, visited = set(), set()
        edges = {key: [] for key in keys}
        for a, b, _ in DEPENDENCIES:
            edges[a].append(b)
        def visit(n):
            self.assertNotIn(n, visiting, 'dependency cycle')
            if n in visited:
                return
            visiting.add(n)
            for child in edges[n]:
                visit(child)
            visiting.remove(n)
            visited.add(n)
        for node in keys:
            visit(node)


if __name__ == '__main__':
    unittest.main(verbosity=2)
