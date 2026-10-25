#!/usr/bin/env python3
"""R47C deterministic attention/approval gate prototype.

This is a synthetic policy harness, not an LMS integration. It intentionally
does not call a model, network, browser, or school service.

Run:
    python research/artifacts/R47C_attention_gate.py
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Action(str, Enum):
    SILENT = "silent"
    DIGEST = "digest"
    INTERRUPT = "interrupt"
    ASK_HUMAN = "ask_human"
    APPROVE_TARGET = "approve_target"
    RECONCILE = "reconcile"


@dataclass(frozen=True)
class Event:
    name: str
    hours_until_due: Optional[float] = None
    changed: bool = False
    deadline_moved_hours: float = 0.0  # positive means earlier
    source_conflict: bool = False
    coverage_gap: bool = False
    acknowledged: bool = False
    requires_personal_fact: bool = False
    subjective_choice: bool = False
    irreversible_external_write: bool = False
    hidden_channel: bool = False
    active_undated: bool = False


def classify(event: Event) -> Action:
    """Map one already-extracted event to an attention/approval action."""
    # Authentic participation and genuinely subjective choices stay human.
    if event.requires_personal_fact or event.subjective_choice:
        return Action.ASK_HUMAN

    # Never guess through contradictory authoritative sources.
    if event.source_conflict:
        return Action.RECONCILE

    # Consequential external writes require a one-shot, target-exact approval.
    if event.irreversible_external_write:
        return Action.APPROVE_TARGET

    # An acknowledgement suppresses repeats until the underlying state changes.
    material_change = (
        event.changed
        or event.deadline_moved_hours >= 12
        or event.source_conflict
    )
    if event.acknowledged and not material_change:
        return Action.SILENT

    # Materially earlier deadlines deserve interruption inside the active week.
    if (
        event.deadline_moved_hours >= 12
        and event.hours_until_due is not None
        and event.hours_until_due <= 168
    ):
        return Action.INTERRUPT

    # A near-term source-coverage failure is itself actionable.
    if event.coverage_gap:
        if event.hours_until_due is not None and event.hours_until_due <= 72:
            return Action.INTERRUPT
        return Action.DIGEST

    # Keep undated work undated; surface it without inventing urgency.
    if event.active_undated:
        return Action.DIGEST

    if event.hours_until_due is not None and event.hours_until_due <= 24:
        return Action.INTERRUPT

    # New/changed/hidden-source obligations go to the batched review.
    if event.changed or event.hidden_channel:
        return Action.DIGEST

    # Ordinary work inside one week is digest-worthy, not push-worthy.
    if event.hours_until_due is not None and event.hours_until_due <= 168:
        return Action.DIGEST

    return Action.SILENT


FIXTURES = [
    (Event("formal due in 18h", hours_until_due=18), Action.INTERRUPT),
    (
        Event("stream-only task", hours_until_due=96, hidden_channel=True),
        Action.DIGEST,
    ),
    (
        Event("future PDF milestone", hours_until_due=240, hidden_channel=True),
        Action.DIGEST,
    ),
    (
        Event(
            "deadline moved earlier",
            hours_until_due=50,
            changed=True,
            deadline_moved_hours=36,
        ),
        Action.INTERRUPT,
    ),
    (
        Event("status conflict", hours_until_due=72, source_conflict=True),
        Action.RECONCILE,
    ),
    (Event("group ownership conflict", source_conflict=True), Action.RECONCILE),
    (
        Event(
            "personal reflection",
            hours_until_due=48,
            requires_personal_fact=True,
        ),
        Action.ASK_HUMAN,
    ),
    (
        Event("image choice", hours_until_due=48, subjective_choice=True),
        Action.ASK_HUMAN,
    ),
    (Event("undated form", active_undated=True), Action.DIGEST),
    (
        Event("connector gap near due", hours_until_due=60, coverage_gap=True),
        Action.INTERRUPT,
    ),
    (
        Event(
            "submit action",
            hours_until_due=2,
            irreversible_external_write=True,
        ),
        Action.APPROVE_TARGET,
    ),
    (Event("stable future item", hours_until_due=300), Action.SILENT),
]


def run_fixture_tests() -> int:
    failed = 0
    for event, expected in FIXTURES:
        actual = classify(event)
        ok = actual == expected
        print(
            f"{'PASS' if ok else 'FAIL'} | "
            f"{event.name:26} | {actual.value}"
        )
        failed += 0 if ok else 1
    print(f"\n{len(FIXTURES) - failed}/{len(FIXTURES)} fixtures passed")
    return failed


if __name__ == "__main__":
    failed = run_fixture_tests()
    if failed:
        raise AssertionError(f"{failed} fixture(s) failed")
