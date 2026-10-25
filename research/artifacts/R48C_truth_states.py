from dataclasses import dataclass
from enum import Enum

class State(str, Enum):
    SCHEDULED = "SCHEDULED"
    READY = "READY"
    BLOCKED = "BLOCKED"
    RECONCILE = "RECONCILE"
    AWAITING_PROOF = "AWAITING_PROOF"
    VERIFIED = "VERIFIED"
    COVERAGE_GAP = "COVERAGE_GAP"

@dataclass
class Item:
    title: str
    future: bool = False
    blocked: bool = False
    conflict: bool = False
    attempted: bool = False
    receipt: bool = False
    source_verified: bool = False
    coverage_gap: bool = False

def derive(item: Item) -> State:
    # Ordering is intentional: uncertainty beats apparent success.
    if item.coverage_gap:
        return State.COVERAGE_GAP
    if item.conflict:
        return State.RECONCILE
    if item.blocked:
        return State.BLOCKED
    if item.attempted and not (item.receipt and item.source_verified):
        return State.AWAITING_PROOF
    if item.receipt and item.source_verified:
        return State.VERIFIED
    if item.future:
        return State.SCHEDULED
    return State.READY

CASES = [
    Item("Formal assignment"),
    Item("Stream-only essay"),
    Item("PDF milestone", future=True),
    Item("To-do/detail disagreement", conflict=True),
    Item("Group handoff", receipt=True, source_verified=True),
    Item("Agent clicked submit, no receipt", attempted=True),
    Item("External form, evidence unavailable", attempted=True),
    Item("Unreadable/inaccessible source", coverage_gap=True),
]

EXPECTED = [
    "READY", "READY", "SCHEDULED", "RECONCILE",
    "VERIFIED", "AWAITING_PROOF", "AWAITING_PROOF", "COVERAGE_GAP",
]

def run_fixture() -> None:
    got = [derive(x).value for x in CASES]
    # The list assertion covers eight scenario expectations; the next three
    # are explicit truthfulness invariants: 11 checks in all.
    assert got == EXPECTED
    assert derive(Item("Attempt only", attempted=True)) != State.VERIFIED
    assert derive(Item("Blocked", blocked=True)) != State.VERIFIED
    assert derive(Item("Conflict", conflict=True, receipt=True, source_verified=True)) == State.RECONCILE
    print("R48C truth-state fixture: 11/11 assertions passed")
    for case, state in zip(CASES, got):
        print(f"{state:16} {case.title}")

if __name__ == "__main__":
    run_fixture()
