#!/usr/bin/env python3
"""R22D: read-only, synthetic verifier contract. Python 3.10+, standard library only.
All course/task names, observations and receipts are invented. No LMS calls.
"""
import hashlib
import copy
import json
import unittest
from datetime import datetime, timezone, timedelta

NOW = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
FRESH = '2026-10-25T00:00:00+00:00'
OLD = '2026-10-20T00:00:00+00:00'


def digest(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()


def evaluate(c):
    """Return only the highest defensible student-facing assertion, not a success score."""
    required = c.get('required_surfaces', ['coursework'])
    for surface in required:
        scan = c.get('scans', {}).get(surface)
        if not scan or scan['result'] != 'ok' or scan.get('next_page'):
            return 'COVERAGE_UNKNOWN'
        if NOW - datetime.fromisoformat(scan['checked_at']) > timedelta(hours=24):
            return 'COVERAGE_UNKNOWN'
    if c.get('instruction_authority') == 'embedded_untrusted':
        return 'UNTRUSTED_REQUIREMENT'
    if c.get('candidate_source') in ('stream', 'pdf') and not c.get('formal_card'):
        return 'DISCOVERED_NONCARD'
    if c.get('requirement_version') != c.get('artifact_requirement_version', c.get('requirement_version')):
        return 'DRAFT_STALE'
    if c.get('due_override_conflict'):
        return 'DUE_CONFLICT'
    status = c.get('status', [])
    if len(set(status)) > 1:
        return 'STATE_CONFLICT'
    if c.get('external') and not c.get('external_receipt'):
        return 'EXTERNAL_UNVERIFIED'
    if c.get('group') and not c.get('member_receipt'):
        return 'GROUP_UNVERIFIED'
    if c.get('uploaded') and 'TURNED_IN' not in status and 'submitted' not in status:
        return 'NOT_SUBMITTED'
    if not status or status[0] not in ('TURNED_IN', 'submitted'):
        return 'NOT_SUBMITTED'
    if c.get('reviewed_sha') and c.get('remote_sha') and c['reviewed_sha'] != c['remote_sha']:
        return 'ARTIFACT_MISMATCH'
    if c.get('reviewed_sha') and c.get('remote_sha') and c.get('receipt_assignment') == c.get('assignment_id') and c.get('receipt_artifact_id'):
        return 'ARTIFACT_CONFIRMED'
    return 'STATE_ONLY'


def ok(surface='coursework', at=FRESH, next_page=None):
    return {surface: {'result': 'ok', 'checked_at': at, 'next_page': next_page}}

BASE = {'required_surfaces': ['coursework'], 'scans': ok(), 'formal_card': True,
        'assignment_id': 'synthetic-A', 'requirement_version': 'v2'}


def case(case_id, expected, **kwargs):
    d = {**copy.deepcopy(BASE), 'id': case_id, 'expected': expected}
    d.update(kwargs)
    return d

CASES = [
    case('01_stream_only', 'DISCOVERED_NONCARD', formal_card=False, candidate_source='stream',
         required_surfaces=['coursework', 'stream'], scans={**ok(), **ok('stream')}),
    case('02_pdf_milestone', 'DISCOVERED_NONCARD', formal_card=False, candidate_source='pdf',
         required_surfaces=['coursework', 'pdf'], scans={**ok(), **ok('pdf')}),
    case('03_disagreeing_states', 'STATE_CONFLICT', status=['TURNED_IN', 'MISSING']),
    case('04_group_uploader', 'GROUP_UNVERIFIED', group=True, status=['TURNED_IN']),
    case('05_external_form', 'EXTERNAL_UNVERIFIED', external=True, status=['TURNED_IN']),
    case('06_wrong_bytes', 'ARTIFACT_MISMATCH', status=['TURNED_IN'], reviewed_sha=digest('reviewed'), remote_sha=digest('different')),
    case('07_upload_is_not_submit', 'NOT_SUBMITTED', uploaded=True, status=['CREATED']),
    case('08_truncated_pagination', 'COVERAGE_UNKNOWN', scans=ok(next_page='page-2')),
    case('09_access_denied', 'COVERAGE_UNKNOWN', scans={'coursework': {'result': '403', 'checked_at': FRESH}}),
    case('10_changed_rubric', 'DRAFT_STALE', artifact_requirement_version='v1', status=['TURNED_IN']),
    case('11_state_but_not_bytes', 'STATE_ONLY', status=['TURNED_IN'], reviewed_sha=digest('local')),
    case('12_identity_and_bytes_receipt', 'ARTIFACT_CONFIRMED', status=['TURNED_IN'], reviewed_sha=digest('same'), remote_sha=digest('same'), receipt_assignment='synthetic-A', receipt_artifact_id='synthetic-file-23'),
    case('13_embedded_prompt_spoof', 'UNTRUSTED_REQUIREMENT', instruction_authority='embedded_untrusted'),
    case('14_stale_scan', 'COVERAGE_UNKNOWN', scans=ok(at=OLD)),
    case('15_due_override_conflict', 'DUE_CONFLICT', due_override_conflict=True),
]

# Invented cards preserve only aggregate scale, not personal content or source IDs.
BASELINE = {'synthetic_courses': 8,
            'formal_cards': [{'id': f'A{i:02d}', 'status': ('missing' if i < 14 else 'assigned' if i < 18 else 'done')}
                             for i in range(48)]}

class R22DTests(unittest.TestCase):
    def test_replay_all_known_answer_cases(self):
        for c in CASES:
            with self.subTest(case=c['id']):
                self.assertEqual(evaluate(c), c['expected'])

    def test_fixture_counts(self):
        self.assertEqual(len(BASELINE['formal_cards']), 48)
        self.assertEqual(sum(x['status'] == 'missing' for x in BASELINE['formal_cards']), 14)
        self.assertEqual(BASELINE['synthetic_courses'], 8)

    def test_metapaging_flip(self):
        c = case('metapage', 'STATE_ONLY', status=['TURNED_IN'])
        self.assertEqual(evaluate(c), 'STATE_ONLY')
        c['scans'] = ok(next_page='next')
        self.assertEqual(evaluate(c), 'COVERAGE_UNKNOWN')

    def test_meta_permission_flip(self):
        c = case('metapermission', 'STATE_ONLY', status=['TURNED_IN'])
        self.assertEqual(evaluate(c), 'STATE_ONLY')
        c['scans']['coursework']['result'] = '403'
        self.assertEqual(evaluate(c), 'COVERAGE_UNKNOWN')

    def test_meta_digest_flip(self):
        c = case('metadigest', 'ARTIFACT_CONFIRMED', status=['TURNED_IN'],
                 reviewed_sha=digest('a'), remote_sha=digest('a'), receipt_assignment='synthetic-A',
                 receipt_artifact_id='remote-A')
        self.assertEqual(evaluate(c), 'ARTIFACT_CONFIRMED')
        c['remote_sha'] = digest('b')
        self.assertEqual(evaluate(c), 'ARTIFACT_MISMATCH')

    def test_meta_rubric_revision(self):
        c = case('metarubric', 'STATE_ONLY', status=['TURNED_IN'])
        self.assertEqual(evaluate(c), 'STATE_ONLY')
        c['artifact_requirement_version'] = 'v1'
        self.assertEqual(evaluate(c), 'DRAFT_STALE')

    def test_meta_untrusted_instruction(self):
        c = case('metainjection', 'NOT_SUBMITTED')
        self.assertEqual(evaluate(c), 'NOT_SUBMITTED')
        c['instruction_authority'] = 'embedded_untrusted'
        self.assertEqual(evaluate(c), 'UNTRUSTED_REQUIREMENT')

    def test_meta_source_deletion(self):
        c = CASES[0].copy()
        self.assertEqual(evaluate(c), 'DISCOVERED_NONCARD')
        c['scans'] = ok()
        self.assertEqual(evaluate(c), 'COVERAGE_UNKNOWN')

if __name__ == '__main__':
    import sys
    if '--fixture' in sys.argv:
        print(json.dumps({'baseline': BASELINE, 'cases': CASES}, indent=2, sort_keys=True))
    else:
        print('R22D synthetic-only; UTC freeze: 2026-10-25T01:00:00Z')
        print('known-answer cases:', len(CASES), ' | outcomes:',
              json.dumps({c['id']: evaluate(c) for c in CASES}, sort_keys=True))
        unittest.main(argv=[sys.argv[0]], verbosity=2)