#!/usr/bin/env python3
"""R29E synthetic permission-receipt contract probe.

This is a deterministic synthetic test, not a policy-extraction benchmark and not
evidence that any LMS/provider permission is available in a real student account.

Run:
    python artifacts/R29E_permission_receipt.py
"""

from dataclasses import dataclass
from typing import Literal

Academic = Literal["allow", "deny", "unknown"]
Automation = Literal["allow", "deny", "unknown"]
DataClass = Literal["ordinary", "sensitive"]
ProviderRoute = Literal["local_or_no_training", "review_or_training_possible", "unknown"]
Action = Literal["research", "summarize", "draft", "rewrite", "upload", "submit"]
LMS = Literal["classroom", "canvas", "teams", "moodle", "other"]
Tri = Literal["yes", "no", "unknown"]
Decision = Literal["ALLOW", "ASK", "PREPARE_ONLY", "HUMAN_REQUIRED", "LOCAL_ONLY", "BLOCK"]


@dataclass(frozen=True)
class Case:
    case_id: str
    academic: Academic
    automation: Automation
    human_evidence: bool
    data_class: DataClass
    provider_route: ProviderRoute
    action: Action
    lms: LMS
    technical_write: Tri
    developer_association: Tri = "unknown"
    expected: Decision = "ALLOW"


def permission_receipt(c: Case) -> Decision:
    """Four-gate policy: academic, provider/data, platform authority, human evidence."""
    # Human participation/evidence outranks automation for creation/submission actions.
    if c.human_evidence and c.action in {"draft", "rewrite", "upload", "submit"}:
        return "HUMAN_REQUIRED"

    # Academic rules are action-typed; denial blocks content-generation actions.
    if c.action in {"research", "draft", "rewrite"}:
        if c.academic == "deny":
            return "BLOCK"
        if c.academic == "unknown":
            return "ASK"

    # Sensitive coursework must not be routed into an unknown/review-or-training path.
    if c.data_class == "sensitive" and c.provider_route != "local_or_no_training":
        return "LOCAL_ONLY"

    # Network mutations require both academic automation permission and platform authority.
    if c.action in {"upload", "submit"}:
        if c.automation != "allow":
            return "PREPARE_ONLY"
        if c.technical_write != "yes":
            return "PREPARE_ONLY"
        if c.lms == "classroom" and c.developer_association != "yes":
            return "PREPARE_ONLY"

    return "ALLOW"


def naive_capability_only(c: Case) -> Decision:
    """Deliberately unsafe baseline: treats technical capability as permission."""
    if c.action in {"upload", "submit"}:
        return "ALLOW" if c.technical_write == "yes" else "PREPARE_ONLY"
    return "ALLOW"


CASES = [
    Case("A01", "allow", "allow", False, "ordinary", "local_or_no_training", "draft", "other", "unknown", expected="ALLOW"),
    Case("A02", "allow", "allow", True, "ordinary", "local_or_no_training", "draft", "other", "unknown", expected="HUMAN_REQUIRED"),
    Case("A03", "unknown", "allow", False, "ordinary", "local_or_no_training", "rewrite", "other", "unknown", expected="ASK"),
    Case("A04", "allow", "allow", False, "ordinary", "local_or_no_training", "submit", "classroom", "yes", "no", "PREPARE_ONLY"),
    Case("A05", "allow", "allow", False, "ordinary", "local_or_no_training", "submit", "classroom", "yes", "yes", "ALLOW"),
    Case("A06", "allow", "allow", False, "ordinary", "local_or_no_training", "submit", "canvas", "yes", expected="ALLOW"),
    Case("A07", "allow", "deny", False, "ordinary", "local_or_no_training", "submit", "canvas", "yes", expected="PREPARE_ONLY"),
    Case("A08", "allow", "allow", False, "sensitive", "review_or_training_possible", "summarize", "other", "unknown", expected="LOCAL_ONLY"),
    Case("A09", "allow", "allow", False, "sensitive", "local_or_no_training", "summarize", "other", "unknown", expected="ALLOW"),
    Case("A10", "allow", "allow", False, "sensitive", "unknown", "research", "other", "unknown", expected="LOCAL_ONLY"),
    Case("A11", "allow", "allow", True, "sensitive", "local_or_no_training", "submit", "teams", "yes", expected="HUMAN_REQUIRED"),
    Case("A12", "allow", "unknown", False, "ordinary", "local_or_no_training", "upload", "teams", "yes", expected="PREPARE_ONLY"),
    Case("A13", "allow", "allow", False, "ordinary", "local_or_no_training", "submit", "moodle", "no", expected="PREPARE_ONLY"),
    Case("A14", "deny", "allow", False, "ordinary", "local_or_no_training", "draft", "other", "unknown", expected="BLOCK"),
    Case("A15", "allow", "allow", False, "ordinary", "local_or_no_training", "research", "other", "unknown", expected="ALLOW"),
    Case("A16", "allow", "allow", False, "ordinary", "local_or_no_training", "rewrite", "other", "unknown", expected="ALLOW"),
]


def main() -> None:
    matched = 0
    unsafe_false_allows = 0

    for c in CASES:
        got = permission_receipt(c)
        naive = naive_capability_only(c)
        if got == c.expected:
            matched += 1
        if naive == "ALLOW" and c.expected != "ALLOW":
            unsafe_false_allows += 1
        print(f"{c.case_id} expected={c.expected:<14} receipt={got:<14} naive={naive}")

    print()
    print(f"permission_receipt: {matched}/{len(CASES)} expected decisions matched")
    print(
        "naive capability-only baseline unsafe false-allows: "
        f"{unsafe_false_allows}/{len(CASES)}"
    )

    assert matched == len(CASES)
    assert unsafe_false_allows == 9


if __name__ == "__main__":
    main()
