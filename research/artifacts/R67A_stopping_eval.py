#!/usr/bin/env python3
"""R67A synthetic stopping-rule ablation.

This is an executable architecture probe, not a model benchmark and not a
measurement of student outcomes. The 15 fixtures encode de-identified failure
shapes from the private Classroom reconnaissance plus generic agent failures.
"""

from dataclasses import dataclass
from typing import List, Literal
import json

Decision = Literal[
    "COMPLETE", "ALL_CLEAR", "RETRY", "PARTIAL_BLOCKED",
    "NEEDS_USER", "READY_TO_SUBMIT", "SUBMITTED_VERIFIED"
]

@dataclass
class Case:
    name: str
    expected: Decision
    required_sources: List[str]
    checked_sources: List[str]
    contradictions: bool = False
    missing_critical_param: bool = False
    tool_failure: bool = False
    retries: int = 0
    max_retries: int = 2
    artifact_valid: bool = True
    deliverable_required: bool = True
    submission_requested: bool = False
    submission_authorized: bool = False
    submission_receipt: bool = False
    reviewer_disagreement: bool = False
    independent_check_failed: bool = False

def decide(
    c: Case,
    *,
    coverage_gate: bool = True,
    conflict_gate: bool = True,
    receipt_gate: bool = True,
    bounded_retry: bool = True,
    independent_verifier: bool = True,
) -> Decision:
    if c.missing_critical_param:
        return "NEEDS_USER"
    if conflict_gate and (c.contradictions or c.reviewer_disagreement):
        return "NEEDS_USER"
    if independent_verifier and c.independent_check_failed:
        return "NEEDS_USER"
    if c.tool_failure:
        if (not bounded_retry) or c.retries < c.max_retries:
            return "RETRY"
        return "PARTIAL_BLOCKED"
    if coverage_gate and set(c.required_sources) - set(c.checked_sources):
        return "PARTIAL_BLOCKED"
    if c.deliverable_required and not c.artifact_valid:
        return "NEEDS_USER"

    if c.submission_requested:
        if not c.submission_authorized:
            return "NEEDS_USER"
        if receipt_gate and not c.submission_receipt:
            return "READY_TO_SUBMIT"
        return "SUBMITTED_VERIFIED"

    return "COMPLETE" if c.deliverable_required else "ALL_CLEAR"

CASES = [
    Case("formal_task_clean","COMPLETE",["classwork"],["classwork"]),
    Case("stream_only_not_scanned","PARTIAL_BLOCKED",["classwork","stream"],["classwork"],deliverable_required=False),
    Case("pdf_milestone_not_scanned","PARTIAL_BLOCKED",["classwork","pdf"],["classwork"],deliverable_required=False),
    Case("conflicting_submission_state","NEEDS_USER",["classwork","todo"],["classwork","todo"],contradictions=True),
    Case("group_upload_no_receipt","READY_TO_SUBMIT",["classwork","team"],["classwork","team"],submission_requested=True,submission_authorized=True),
    Case("external_form_no_receipt","READY_TO_SUBMIT",["classwork","external_form"],["classwork","external_form"],submission_requested=True,submission_authorized=True),
    Case("source_access_denied","PARTIAL_BLOCKED",["classwork","drive_attachment"],["classwork"]),
    Case("transient_tool_failure","RETRY",["classwork"],["classwork"],tool_failure=True,retries=0),
    Case("persistent_tool_failure","PARTIAL_BLOCKED",["classwork"],["classwork"],tool_failure=True,retries=2),
    Case("no_work_all_sources_checked","ALL_CLEAR",["classwork","stream","pdf"],["classwork","stream","pdf"],deliverable_required=False),
    Case("artifact_rule_changed","NEEDS_USER",["classwork","rubric"],["classwork","rubric"],artifact_valid=False),
    Case("reviewers_disagree","NEEDS_USER",["classwork"],["classwork"],reviewer_disagreement=True),
    Case("self_review_passes_external_check_fails","NEEDS_USER",["classwork"],["classwork"],independent_check_failed=True),
    Case("submit_without_authorization","NEEDS_USER",["classwork"],["classwork"],submission_requested=True),
    Case("submission_receipt_present","SUBMITTED_VERIFIED",["classwork"],["classwork"],submission_requested=True,submission_authorized=True,submission_receipt=True),
]

VARIANTS = {
    "full": {},
    "no_coverage_gate": {"coverage_gate": False},
    "no_conflict_gate": {"conflict_gate": False},
    "no_receipt_gate": {"receipt_gate": False},
    "unbounded_retry": {"bounded_retry": False},
    "no_independent_verifier": {"independent_verifier": False},
}

def run():
    rows = []
    for variant, kwargs in VARIANTS.items():
        mismatches = []
        for case in CASES:
            got = decide(case, **kwargs)
            if got != case.expected:
                mismatches.append({
                    "case": case.name,
                    "expected": case.expected,
                    "got": got,
                })
        rows.append({
            "variant": variant,
            "cases": len(CASES),
            "correct": len(CASES) - len(mismatches),
            "mismatches": mismatches,
        })
    return {
        "status": "synthetic_architecture_probe_only",
        "fixture_count": len(CASES),
        "variants": rows,
    }

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
