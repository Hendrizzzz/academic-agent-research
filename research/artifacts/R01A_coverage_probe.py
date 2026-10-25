"""R01A deterministic OFFLINE contract tests; synthetic records, no account/API calls.

Run: python3 -m unittest -v R01A_coverage_probe.py
Tests decision-policy behavior, NOT Google's runtime permissions.
"""
import unittest


def summarize_course(work_pages, announcement_pages, submissions, comments_supported=False,
                     attachment_extractable=False, permission_error=None):
    """Join sampled items and expose uninspected sources as incomplete."""
    source = {'coursework': 'ok', 'announcements': 'ok',
              'submissions': 'ok' if submissions is not None else 'unknown',
              'comments': 'ok' if comments_supported else 'unsupported',
              'attachments': 'ok' if attachment_extractable else 'unverified'}
    if permission_error:
        source['coursework'] = 'denied'
    work = [item for p in work_pages for item in p['items']]
    announcements = [item for p in announcement_pages for item in p['items']]
    if any(p.get('nextPageToken') for p in work_pages):
        source['coursework'] = 'truncated'
    if any(p.get('nextPageToken') for p in announcement_pages):
        source['announcements'] = 'truncated'
    sub = {item['courseWorkId']: item for item in submissions or []}
    tasks = [{'id': item['id'], 'origin': 'coursework',
              'status': (sub[item['id']]['state'] if item['id'] in sub else 'unknown')}
             for item in work]
    for announcement in announcements:
        if announcement.get('explicitTask'):
            tasks.append({'id': announcement['id'], 'origin': 'announcement',
                          'status': 'unknown'})
    return {'tasks': tasks, 'sources': source,
            'coverageComplete': all(s == 'ok' for s in source.values()),
            'canSayNoTasks': len(tasks) == 0 and all(s == 'ok' for s in source.values())}


class R01AContracts(unittest.TestCase):
    def test_stream_only_task_visible_if_announcements_scanned(self):
        r = summarize_course([{'items': [{'id': 'w1'}]}],
                             [{'items': [{'id': 'a1', 'explicitTask': True}]}],
                             [{'courseWorkId': 'w1', 'state': 'TURNED_IN'}])
        self.assertEqual([t['origin'] for t in r['tasks']], ['coursework', 'announcement'])
        self.assertFalse(r['coverageComplete'])  # comments and PDF are not covered

    def test_missing_submission_is_unknown_not_missing(self):
        r = summarize_course([{'items': [{'id': 'w1'}]}], [{'items': []}], [])
        self.assertEqual(r['tasks'][0]['status'], 'unknown')

    def test_page_continuation_prevents_false_all_clear(self):
        r = summarize_course([{'items': [], 'nextPageToken': 'more'}], [{'items': []}], [])
        self.assertEqual(r['sources']['coursework'], 'truncated')
        self.assertFalse(r['canSayNoTasks'])

    def test_admin_denial_prevents_false_all_clear(self):
        r = summarize_course([{'items': []}], [{'items': []}], None,
                             permission_error='403: admin_policy_enforced')
        self.assertEqual(r['sources']['coursework'], 'denied')
        self.assertFalse(r['canSayNoTasks'])

    def test_even_zero_formal_items_is_not_proof_of_no_work(self):
        r = summarize_course([{'items': []}], [{'items': []}], [],
                             comments_supported=False, attachment_extractable=False)
        self.assertEqual(len(r['tasks']), 0)
        self.assertFalse(r['canSayNoTasks'])

    def test_fully_scanned_synthetic_contract_can_clear(self):
        r = summarize_course([{'items': []}], [{'items': []}], [],
                             comments_supported=True, attachment_extractable=True)
        self.assertTrue(r['canSayNoTasks'])


if __name__ == '__main__':
    unittest.main()
