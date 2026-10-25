#!/usr/bin/env python3
"""R09C handoff/receipt state-machine probe.

Offline contract test only. It does NOT log into, scrape, or submit to any
school service. It demonstrates the minimum evidence semantics proposed by R09C.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Verdict(str, Enum):
    VERIFIED = "verified"
    PROVISIONAL = "provisional"
    ACTION_REQUIRED = "action_required"
    BLOCKED_WRONG_ACCOUNT = "blocked_wrong_account"


@dataclass(frozen=True)
class Evidence:
    method: str
    principal_match: bool = True
    host_state: str = "ASSIGNED"
    receipt_id: Optional[str] = None
    dashboard_submitted: bool = False
    confirmation_page_saved: bool = False
    receipt_email: bool = False
    direct_processed_email: bool = False
    team_upload_verified: bool = False
    member_ack_required: bool = False
    member_acknowledged: bool = False


def classify(e: Evidence) -> Verdict:
    """Return the strongest status justified by observed evidence."""
    if not e.principal_match:
        return Verdict.BLOCKED_WRONG_ACCOUNT

    host_done = e.host_state in {"TURNED_IN", "GRADED", "RETURNED"}

    if e.method == "native_lms":
        return Verdict.VERIFIED if host_done else Verdict.ACTION_REQUIRED

    if e.method == "turnitin_standard":
        # Turnitin documents the receipt/submission ID as proof; dashboard state
        # is an independent provider-side observable.
        return Verdict.VERIFIED if (e.receipt_id or e.dashboard_submitted) else Verdict.ACTION_REQUIRED

    if e.method == "turnitin_direct":
        # Turnitin says direct-submission upload is not confirmed immediately.
        if e.direct_processed_email:
            return Verdict.VERIFIED
        if e.confirmation_page_saved:
            return Verdict.PROVISIONAL
        return Verdict.ACTION_REQUIRED

    if e.method == "google_form_native_quiz":
        # Classroom can change the assignment to Turned in when the Form is the
        # only work. A saved Form confirmation without host state is provisional.
        if host_done:
            return Verdict.VERIFIED
        return Verdict.PROVISIONAL if e.confirmation_page_saved else Verdict.ACTION_REQUIRED

    if e.method == "google_form_link":
        # Generic linked Forms have no universal host-state coupling.
        if e.receipt_email:
            return Verdict.VERIFIED
        if e.confirmation_page_saved:
            return Verdict.PROVISIONAL
        return Verdict.ACTION_REQUIRED

    if e.method == "group_one_uploader":
        if not e.team_upload_verified:
            return Verdict.ACTION_REQUIRED
        if e.member_ack_required and not e.member_acknowledged:
            return Verdict.PROVISIONAL
        return Verdict.VERIFIED

    if e.method == "external_lti":
        # LTI can return submission/grade state when configured. Without host
        # confirmation, keep the result provisional rather than inventing truth.
        return Verdict.VERIFIED if host_done else Verdict.PROVISIONAL

    return Verdict.ACTION_REQUIRED


def self_test() -> None:
    cases = [
        ("native complete", Evidence("native_lms", host_state="TURNED_IN"), Verdict.VERIFIED),
        ("native assigned", Evidence("native_lms"), Verdict.ACTION_REQUIRED),
        ("turnitin receipt", Evidence("turnitin_standard", receipt_id="123"), Verdict.VERIFIED),
        ("turnitin dashboard", Evidence("turnitin_standard", dashboard_submitted=True), Verdict.VERIFIED),
        ("turnitin direct click only", Evidence("turnitin_direct", confirmation_page_saved=True), Verdict.PROVISIONAL),
        ("turnitin direct processed", Evidence("turnitin_direct", direct_processed_email=True), Verdict.VERIFIED),
        ("classroom native form turned in", Evidence("google_form_native_quiz", host_state="TURNED_IN"), Verdict.VERIFIED),
        ("generic form confirmation", Evidence("google_form_link", confirmation_page_saved=True), Verdict.PROVISIONAL),
        ("generic form receipt email", Evidence("google_form_link", receipt_email=True), Verdict.VERIFIED),
        (
            "group uploaded acknowledgement pending",
            Evidence("group_one_uploader", team_upload_verified=True, member_ack_required=True),
            Verdict.PROVISIONAL,
        ),
        (
            "group complete",
            Evidence(
                "group_one_uploader",
                team_upload_verified=True,
                member_ack_required=True,
                member_acknowledged=True,
            ),
            Verdict.VERIFIED,
        ),
        (
            "wrong account blocks apparent receipt",
            Evidence("turnitin_standard", principal_match=False, receipt_id="x"),
            Verdict.BLOCKED_WRONG_ACCOUNT,
        ),
        ("lti host passback", Evidence("external_lti", host_state="GRADED"), Verdict.VERIFIED),
        ("lti no passback", Evidence("external_lti"), Verdict.PROVISIONAL),
    ]
    for name, evidence, expected in cases:
        actual = classify(evidence)
        assert actual == expected, f"{name}: expected {expected.value}, got {actual.value}"
    print(f"PASS {len(cases)}/{len(cases)} synthetic handoff cases")


if __name__ == "__main__":
    self_test()
