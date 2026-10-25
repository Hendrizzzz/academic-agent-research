#!/usr/bin/env python3
"""R50C synthetic cognitive-load tournament.

No private student data is embedded. The seven fixtures are de-identified
patterns derived from the reconnaissance: formal work, Stream-only work,
file-embedded milestones, conflicting status, group handoff, human-only
reflection, and an undated external form.

This probe does NOT measure human cognitive load. It tests two narrower
engineering properties before a user study:
  1) obligation/source coverage and unsafe interpretation defects;
  2) how many primary choices the UI exposes after reconciliation.
"""
from dataclasses import dataclass
from typing import FrozenSet

@dataclass(frozen=True)
class Case:
    name: str
    truth: str
    sources: FrozenSet[str]
    conflict: bool = False
    human_only: bool = False
    undated: bool = False

CASES = [
    Case("formal_due", "needs_action", frozenset({"coursework", "todo"})),
    Case("stream_only", "needs_action", frozenset({"announcement"})),
    Case("pdf_milestone", "needs_action", frozenset({"attachment_body"})),
    Case("status_conflict", "needs_reconcile", frozenset({"todo", "detail"}), conflict=True),
    Case("group_handoff", "done", frozenset({"detail", "private_comment"})),
    Case("human_reflection", "needs_human", frozenset({"coursework"}), human_only=True),
    Case("undated_form", "needs_date", frozenset({"coursework", "external_form"}), undated=True),
]

POLICIES = {
    "formal_due_only": dict(
        sources={"coursework", "todo"},
        conflict_aware=False, human_guard=False, undated_support=False,
        primary_mode="all",
    ),
    "api_union": dict(
        sources={"coursework", "todo", "announcement", "detail", "external_form"},
        conflict_aware=True, human_guard=False, undated_support=True,
        primary_mode="all",
    ),
    "browser_union_all": dict(
        sources={"coursework", "todo", "announcement", "detail", "private_comment",
                 "external_form", "attachment_body"},
        conflict_aware=True, human_guard=True, undated_support=True,
        primary_mode="all",
    ),
    "focus_reconciler": dict(
        sources={"coursework", "todo", "announcement", "detail", "private_comment",
                 "external_form", "attachment_body"},
        conflict_aware=True, human_guard=True, undated_support=True,
        primary_mode="one_next",
    ),
}

RELEVANT = {"needs_action", "needs_reconcile", "needs_human", "needs_date"}

def evaluate(policy):
    surfaced, defects = [], []
    for case in CASES:
        visible = bool(case.sources & policy["sources"])
        if case.truth in RELEVANT and visible:
            surfaced.append(case.name)
        if visible and case.conflict and not policy["conflict_aware"]:
            defects.append(case.name + ":conflict_collapsed")
        if visible and case.human_only and not policy["human_guard"]:
            defects.append(case.name + ":human_only_not_guarded")
        if visible and case.undated and not policy["undated_support"]:
            defects.append(case.name + ":undated_hidden")
    total_relevant = sum(c.truth in RELEVANT for c in CASES)
    recall = len(surfaced) / total_relevant
    primary_choices = min(1, len(surfaced)) if policy["primary_mode"] == "one_next" else len(surfaced)
    return recall, len(defects), primary_choices, surfaced, defects

def main():
    print("policy\trecall\tunsafe_defects\tprimary_choices")
    results = {}
    for name, policy in POLICIES.items():
        result = evaluate(policy)
        results[name] = result
        recall, defects, choices, _, _ = result
        print(f"{name}\t{recall:.3f}\t{defects}\t{choices}")

    assert results["focus_reconciler"][0] == 1.0
    assert results["focus_reconciler"][1] == 0
    assert results["focus_reconciler"][2] == 1
    assert results["api_union"][0] < 1.0
    assert results["formal_due_only"][1] > 0

    print("\nmisses_or_defects")
    for name, result in results.items():
        recall, _, _, surfaced, defects = result
        missed = [c.name for c in CASES if c.truth in RELEVANT and c.name not in surfaced]
        print(f"{name}: missed={','.join(missed) or '-'}; defects={','.join(defects) or '-'}")

if __name__ == "__main__":
    main()
