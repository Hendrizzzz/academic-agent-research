#!/usr/bin/env python3
"""
R48E proof-carrying progress prototype.

The reducer intentionally separates:
1) work phase (discovered/prepared/executed)
2) truth state (ready/blocked/receipt-only/verified/reconcile/unknown)

It never treats an agent's action description as proof that the action succeeded.
"""
from dataclasses import dataclass
from enum import Enum
import unittest

class Truth(str, Enum):
    DISCOVERED = "discovered"
    READY = "ready"
    BLOCKED_HUMAN = "blocked-human"
    RECEIPT_ONLY = "receipt-only"
    VERIFIED = "verified"
    RECONCILE = "reconcile"
    UNKNOWN = "unknown"

@dataclass(frozen=True)
class Evidence:
    discovered: bool = True
    prepared: bool = False
    human_only: bool = False
    human_evidence_present: bool = False
    controlling_sources_checked: bool = True
    source_changed_since_prepare: bool = False
    conflicting_claims: bool = False
    action_attempted: bool = False
    execution_receipt: bool = False
    postcondition_verified: bool = False

def reduce_truth(e: Evidence) -> Truth:
    if e.conflicting_claims or (e.prepared and e.source_changed_since_prepare):
        return Truth.RECONCILE
    if e.human_only and not e.human_evidence_present:
        return Truth.BLOCKED_HUMAN
    if not e.controlling_sources_checked:
        return Truth.UNKNOWN
    if e.action_attempted:
        if e.execution_receipt and e.postcondition_verified:
            return Truth.VERIFIED
        if e.execution_receipt:
            return Truth.RECEIPT_ONLY
        return Truth.UNKNOWN
    if e.prepared:
        return Truth.READY
    return Truth.DISCOVERED

FIXTURES = {
    "formal_task_prepared": (Evidence(prepared=True), Truth.READY),
    "human_reflection_rule": (
        Evidence(prepared=True, human_only=True, human_evidence_present=False),
        Truth.BLOCKED_HUMAN,
    ),
    "group_handoff_claim_only": (
        Evidence(prepared=True, action_attempted=True, execution_receipt=True,
                 postcondition_verified=False),
        Truth.RECEIPT_ONLY,
    ),
    "external_form_direct_confirmation": (
        Evidence(prepared=True, action_attempted=True, execution_receipt=True,
                 postcondition_verified=True),
        Truth.VERIFIED,
    ),
    "todo_vs_detail_conflict": (
        Evidence(prepared=True, conflicting_claims=True, action_attempted=True,
                 execution_receipt=True, postcondition_verified=True),
        Truth.RECONCILE,
    ),
    "teacher_revision_after_prepare": (
        Evidence(prepared=True, source_changed_since_prepare=True),
        Truth.RECONCILE,
    ),
    "unreadable_attachment": (
        Evidence(prepared=True, controlling_sources_checked=False),
        Truth.UNKNOWN,
    ),
    "click_described_but_no_receipt": (
        Evidence(prepared=True, action_attempted=True, execution_receipt=False),
        Truth.UNKNOWN,
    ),
}

class TruthLedgerTests(unittest.TestCase):
    def test_fixture_matrix(self):
        for name, (evidence, expected) in FIXTURES.items():
            with self.subTest(name=name):
                self.assertEqual(reduce_truth(evidence), expected)

    @unittest.expectedFailure
    def test_falsifier_hidden_source_misreported_as_covered(self):
        """
        Deliberate falsifier: a reducer cannot detect an unseen Stream/PDF obligation if
        the collector falsely claims controlling_sources_checked=True.
        This is why the UI needs a coverage receipt generated from traversal evidence,
        not a boolean supplied by the agent.
        """
        hidden_obligation_exists = True
        collector_claim = Evidence(prepared=True, controlling_sources_checked=True)
        state = reduce_truth(collector_claim)
        self.assertNotEqual(state, Truth.READY if hidden_obligation_exists else state)

if __name__ == "__main__":
    print("R48E truth-state fixture results")
    for name, (evidence, expected) in FIXTURES.items():
        got = reduce_truth(evidence)
        print(f"{name:32s} -> {got.value:14s} expected={expected.value}")
    print()
    unittest.main(argv=["r48e"], exit=False)
