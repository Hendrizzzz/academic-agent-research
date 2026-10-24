"""R31A anonymized, synthetic Classroom audit fixture. No school data or API calls.
Run: python results/R31A_fixture.py
"""
from dataclasses import dataclass, field
import unittest

@dataclass
class Fact:
    task_id: str
    source: str
    kind: str
    title: str
    due: str | None = None
    status: str | None = None
    evidence_id: str | None = None

@dataclass
class Task:
    task_id: str
    title: str
    due: str | None
    status: str | None
    sources: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

def reconcile(facts):
    """Conservative evidence ledger. Entity linking by explicit task_id is presupposed."""
    grouped = {}
    for f in facts:
        grouped.setdefault(f.task_id, []).append(f)
    tasks = {}
    for tid, records in grouped.items():
        primary = next((f for f in records if f.source == 'assignment_detail'), records[0])
        chosen_due = primary.due or next((f.due for f in records if f.due), None)
        statuses = [(f.source, f.status) for f in records if f.status]
        warnings = []
        if len({s for _, s in statuses}) > 1:
            warnings.append('status_conflict:' + ','.join(f'{src}={s}' for src, s in statuses))
        if not chosen_due:
            warnings.append('deadline_unknown')
        if any(f.kind == 'stream_only' for f in records):
            warnings.append('not_formal_card')
        if any(f.kind == 'pdf_milestone' for f in records):
            warnings.append('milestone_not_formal_card')
        tasks[tid] = Task(
            tid, primary.title, chosen_due, primary.status,
            [f'{f.source}:{f.evidence_id or f.task_id}' for f in records], warnings)
    return tasks

# All course codes, titles, and IDs are synthetic.
FACTS = [
    Fact('a', 'assignment_detail', 'formal', 'Weekly activity', '2026-10-26', 'ASSIGNED'),
    Fact('b', 'assignment_detail', 'formal', 'Personal journal', '2026-10-30', 'ASSIGNED'),
    Fact('c', 'assignment_detail', 'formal', 'Undated online quiz', None, 'ASSIGNED'),
    Fact('d', 'assignment_detail', 'formal', 'Group report', '2026-11-03', 'ASSIGNED'),
    Fact('e', 'assignment_detail', 'formal', 'Previously graded examination', '2026-10-04', 'GRADED'),
    Fact('e', 'todo_preview', 'formal', 'Previously graded examination', None, 'NOT_TURNED_IN'),
    Fact('f', 'stream_announcement', 'stream_only', 'One-page topic essay', '2026-10-30', 'UNKNOWN'),
    Fact('g', 'linked_pdf', 'pdf_milestone', 'Proposal approval gate', '2026-11-06', 'UNTRACKED'),
]

class EvidenceLedgerFixtureTest(unittest.TestCase):
    def setUp(self):
        self.tasks = reconcile(FACTS)

    def test_formal_only_misses_hidden_tasks(self):
        cards_only = reconcile([f for f in FACTS if f.kind == 'formal'])
        self.assertNotIn('f', cards_only)
        self.assertNotIn('g', cards_only)
        self.assertEqual(len(cards_only), 5)
        self.assertEqual(len(self.tasks), 7)

    def test_preserves_conflict_without_overwriting_detail(self):
        self.assertEqual(self.tasks['e'].status, 'GRADED')
        self.assertTrue(any(w.startswith('status_conflict:') for w in self.tasks['e'].warnings))

    def test_undated_not_fabricated(self):
        self.assertIsNone(self.tasks['c'].due)
        self.assertIn('deadline_unknown', self.tasks['c'].warnings)

    def test_milestone_not_conflated_with_card(self):
        self.assertIn('not_formal_card', self.tasks['f'].warnings)
        self.assertIn('milestone_not_formal_card', self.tasks['g'].warnings)

    def test_sources_are_retained(self):
        self.assertEqual(len(self.tasks['e'].sources), 2)

if __name__ == '__main__':
    unittest.main(verbosity=2)
