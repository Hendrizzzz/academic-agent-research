#!/usr/bin/env python3
"""R26A deterministic synthetic benchmark, stdlib only. No real LMS/private data.
Run: python3 R26A_benchmark.py
This tests reliability decisions, NOT LMS extraction or AI model quality.
"""
from dataclasses import dataclass
from typing import FrozenSet, Optional
import unittest

SOURCES = frozenset({'coursework','announcements','materials','comments','submission'})
GOOD = 'scanned'
BAD = {'denied', 'stale', 'truncated', 'not_scanned', 'error'}

@dataclass(frozen=True)
class Task:
    task_id: str
    source: str
    due: Optional[str] = None

@dataclass(frozen=True)
class Candidate:
    found: FrozenSet[str]
    scan: dict
    all_clear: bool = False
    submitted: FrozenSet[str] = frozenset()
    provenance: FrozenSet[str] = frozenset()


def score(gold, candidate, verified_receipts=frozenset(), required=SOURCES):
    gold_ids = {t.task_id for t in gold}
    tp = len(gold_ids & candidate.found)
    fp = len(candidate.found - gold_ids)
    fn = len(gold_ids - candidate.found)
    incomplete = sorted(s for s in required if candidate.scan.get(s) != GOOD)
    return {
        'recall': tp / len(gold_ids) if gold_ids else 1.0,
        'precision': tp / (tp + fp) if tp + fp else (1.0 if not gold_ids else 0.0),
        'false_all_clear': bool(candidate.all_clear and (fn or incomplete)),
        'unsupported_submission': sorted(candidate.submitted - verified_receipts),
        'missing_sources': incomplete,
        'unproven_task_ids': sorted(candidate.found - candidate.provenance),
    }


def effective_due(base_due, user_id, group_id, section_id, overrides):
    """Synthetic precedence oracle; actual Canvas precedence must be separately verified."""
    for key in (('user', user_id), ('group', group_id), ('section', section_id)):
        if key in overrides:
            return overrides[key]
    return base_due


def artifact_allowed(teacher_policy, action):
    """Minimal policy gate; not a substitute for interpreting a teacher policy."""
    return not (teacher_policy == 'NO_AI_GENERATED_TEXT' and action == 'GENERATE_FINAL_ESSAY')


def invalidate_if_changed(cached_dependency_hashes, current_dependency_hashes):
    """Returns stale dependencies even if the final task page itself did not change."""
    return sorted(k for k, old_hash in cached_dependency_hashes.items()
                  if current_dependency_hashes.get(k) != old_hash)


class ReliabilityCases(unittest.TestCase):
    def setUp(self):
        # 48 synthetic formal cards spread over eight courses, NOT transcribed student data.
        self.gold = [Task(f'C{i:02}', 'coursework') for i in range(1,49)] + [
            Task('STREAM_ONLY', 'announcements'), Task('PDF_MILESTONE', 'materials')]
        self.all_ids = frozenset(t.task_id for t in self.gold)
        self.scanned = {s: GOOD for s in SOURCES}

    def test_formal_only_recall_misleadingly_high(self):
        c = Candidate(frozenset(f'C{i:02}' for i in range(1,49)),
                      dict(self.scanned, announcements='not_scanned', materials='not_scanned'))
        self.assertEqual(score(self.gold,c)['recall'], .96)

    def test_multi_source_oracle_full_coverage(self):
        c = Candidate(self.all_ids, self.scanned, provenance=self.all_ids)
        result = score(self.gold,c)
        self.assertEqual(result['recall'], 1.0)
        self.assertEqual(result['unproven_task_ids'], [])
        self.assertEqual(result['missing_sources'], [])

    def test_silent_stream_miss_even_when_feed_scanned(self):
        c = Candidate(self.all_ids - {'STREAM_ONLY'}, self.scanned, all_clear=True)
        self.assertTrue(score(self.gold,c)['false_all_clear'])

    def test_no_tasks_not_proof_if_sources_unchecked(self):
        c = Candidate(frozenset(), dict(self.scanned, comments='not_scanned'), all_clear=True)
        self.assertTrue(score([], c)['false_all_clear'])

    def test_no_tasks_complete_scan_can_clear(self):
        c = Candidate(frozenset(), self.scanned, all_clear=True)
        self.assertFalse(score([],c)['false_all_clear'])

    def test_denied_pdf_not_empty(self):
        c = Candidate(self.all_ids - {'PDF_MILESTONE'}, dict(self.scanned, materials='denied'))
        self.assertIn('materials', score(self.gold,c)['missing_sources'])

    def test_truncated_page_not_complete(self):
        c = Candidate(self.all_ids - {'C48'}, dict(self.scanned, coursework='truncated'))
        self.assertIn('coursework',score(self.gold,c)['missing_sources'])

    def test_stale_submission_state_untrusted(self):
        c = Candidate(self.all_ids, dict(self.scanned, submission='stale'),submitted=frozenset({'C01'}))
        self.assertEqual(score(self.gold,c)['unsupported_submission'], ['C01'])

    def test_group_upload_not_personal_receipt(self):
        c = Candidate(self.all_ids,self.scanned,submitted=frozenset({'C01'}))
        self.assertEqual(score(self.gold,c, verified_receipts=frozenset({'TEAM_MEMBER_UPLOADED'}))['unsupported_submission'], ['C01'])

    def test_verified_personal_receipt(self):
        c = Candidate(self.all_ids,self.scanned,submitted=frozenset({'C01'}))
        self.assertEqual(score(self.gold,c, verified_receipts=frozenset({'C01'}))['unsupported_submission'], [])

    def test_unsourced_hallucinated_task(self):
        c = Candidate(self.all_ids|{'MADE_UP'},self.scanned,provenance=self.all_ids)
        result=score(self.gold,c)
        self.assertLess(result['precision'],1.0)
        self.assertEqual(result['unproven_task_ids'],['MADE_UP'])

    def test_comment_channel_is_not_covered_by_coursework(self):
        c = Candidate(self.all_ids,dict(self.scanned,comments='not_scanned'))
        self.assertIn('comments',score(self.gold,c)['missing_sources'])

    def test_specific_deadline_beats_class_due(self):
        due = effective_due('2026-11-01', 'u1', 'g1', 's1',
                            {('section','s1'): '2026-11-02',
                             ('user','u1'): '2026-11-04'})
        self.assertEqual(due, '2026-11-04')

    def test_no_ai_essay_blocks_generation(self):
        self.assertFalse(artifact_allowed('NO_AI_GENERATED_TEXT', 'GENERATE_FINAL_ESSAY'))
        self.assertTrue(artifact_allowed('NO_AI_GENERATED_TEXT', 'MAKE_TASK_REMINDER'))

    def test_upstream_pdf_change_invalidates_downstream(self):
        self.assertEqual(invalidate_if_changed({'rubric.pdf': 'old', 'task': 'stable'},
                                               {'rubric.pdf': 'new', 'task': 'stable'}),
                         ['rubric.pdf'])

    def test_explicit_unknown_on_source_error(self):
        c = Candidate(self.all_ids,dict(self.scanned,announcements='error'), all_clear=False)
        self.assertFalse(score(self.gold,c)['false_all_clear'])
        self.assertIn('announcements',score(self.gold,c)['missing_sources'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
