"""R16A synthetic, offline admission-controller probe. No network, credentials or LMS writes.

This tests the decision boundary, NOT remote providers' reliability or model quality.
"""
from dataclasses import dataclass
from typing import FrozenSet
import unittest

@dataclass(frozen=True)
class Worker:
    name: str
    tasks: FrozenSet[str]
    zero_incremental_cost: bool
    consented: bool
    private_ok: bool
    available: bool = True
    exhausted: bool = False
    paid_fallback: bool = False


def route(kind, *, private=False, personal=False, conflicting=False,
          write=False, source_unreadable=False, workers=()):
    """Returns (decision, explanation). No provider probes, charges or remote actions."""
    if personal:
        return ('human-authorship', 'Teacher demands a personal firsthand artifact')
    if write:
        return ('approval-and-receipt', 'Never infer submission from generation')
    if conflicting or source_unreadable:
        return ('source-reconciliation', 'Models cannot repair missing/contradictory authority')
    if kind in ('normalize', 'date-parse', 'diff'):
        return ('local-rules', 'No inference needed')
    for worker in workers:
        if (worker.zero_incremental_cost and worker.consented and worker.available
            and not worker.exhausted and not worker.paid_fallback
            and kind in worker.tasks and (not private or worker.private_ok)):
            return (worker.name, 'Admitted: budget=0; capability, consent, privacy and health passed')
    return ('manual-or-parked', 'No eligible zero-cash worker: preserve the task and reason')


PUBLIC_FREE = Worker('opencode-free', frozenset({'draft', 'research'}), True, True, False)
GEMINI_FREE = Worker('gemini-api-free', frozenset({'draft', 'extract'}), True, True, False)
PLUS = Worker('opencode-chatgpt-token-share', frozenset({'draft','research','extract'}), True, True, True)
ANTIGRAVITY = Worker('antigravity-signed-in', frozenset({'draft','research'}), True, True, False)
PAID = Worker('paid-api', frozenset({'draft','extract'}), False, True, True, paid_fallback=True)

class RouterProbe(unittest.TestCase):
    def test_01_no_model(self):
        self.assertEqual(route('diff', workers=(PUBLIC_FREE,))[0], 'local-rules')
    def test_02_public_free_first(self):
        self.assertEqual(route('research', workers=(PUBLIC_FREE, PLUS))[0], 'opencode-free')
    def test_03_private_not_to_free(self):
        self.assertEqual(route('draft', private=True, workers=(PUBLIC_FREE, PLUS))[0], PLUS.name)
    def test_04_no_private_consent(self):
        self.assertEqual(route('draft', private=True, workers=(PUBLIC_FREE, Worker('plus', PLUS.tasks, True, False, True)))[0], 'manual-or-parked')
    def test_05_shared_free_limit(self):
        failed = Worker('opencode-free-other-model', PUBLIC_FREE.tasks, True, True, False, exhausted=True)
        self.assertEqual(route('research', workers=(failed, PLUS))[0], PLUS.name)
    def test_06_api_not_in_subscription(self):
        self.assertEqual(route('extract', private=True, workers=(PAID,))[0], 'manual-or-parked')
    def test_07_classroom_stream_only(self):
        self.assertEqual(route('extract', source_unreadable=True, workers=(PLUS,))[0], 'source-reconciliation')
    def test_08_classroom_conflicting_status(self):
        self.assertEqual(route('extract', conflicting=True, workers=(PLUS,))[0], 'source-reconciliation')
    def test_09_no_ai_personal_reflection(self):
        self.assertEqual(route('draft', personal=True, workers=(PLUS,))[0], 'human-authorship')
    def test_10_external_form_submission(self):
        self.assertEqual(route('draft', write=True, workers=(PLUS,))[0], 'approval-and-receipt')
    def test_11_missing_capability(self):
        self.assertEqual(route('extract', workers=(PUBLIC_FREE,))[0], 'manual-or-parked')
    def test_12_antigravity_cli_alternative(self):
        self.assertEqual(route('research', workers=(Worker('free-down', PUBLIC_FREE.tasks, True, True, False, available=False), ANTIGRAVITY))[0], ANTIGRAVITY.name)
    def test_13_gemini_free_disallowed_for_private(self):
        self.assertEqual(route('extract', private=True, workers=(GEMINI_FREE,))[0], 'manual-or-parked')
    def test_14_disabled_subscription(self):
        self.assertEqual(route('research', workers=(Worker('plus', PLUS.tasks, True, True, True, exhausted=True),))[0], 'manual-or-parked')
    def test_15_no_spend_under_all_fallbacks(self):
        self.assertEqual(route('draft', workers=(PAID,))[0], 'manual-or-parked')

if __name__ == '__main__':
    unittest.main(verbosity=2)
