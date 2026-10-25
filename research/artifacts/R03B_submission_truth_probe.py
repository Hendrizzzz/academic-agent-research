"""R03B submission-truth probe.

Synthetic logic probe only. It does not call an LMS and does not measure real
failure prevalence. Cases are derived from de-identified private observations
and public documented/community failure modes checked 2026-10-25.
"""
from dataclasses import dataclass
from typing import Optional

@dataclass
class Case:
    name: str
    detail: Optional[str]
    summary: Optional[str] = None
    history_turn_in: bool = False
    attachment_present: bool = False
    external_receipt: bool = False
    group_contract: str = "individual"
    teammate_receipt: bool = False
    self_is_uploader: Optional[bool] = None
    expected: str = ""

def classify(c: Case) -> str:
    if c.detail == "RECLAIMED":
        return "NOT_CURRENTLY_SUBMITTED"
    if c.detail == "GRADED":
        return "VERIFIED_GRADED"
    if (
        c.group_contract == "one_uploader"
        and c.teammate_receipt
        and c.detail in {"TURNED_IN", "RETURNED"}
    ):
        return "GROUP_SUBMISSION_ACKNOWLEDGED"
    if c.detail == "TURNED_IN":
        if c.attachment_present or c.external_receipt or c.history_turn_in:
            return "VERIFIED_SUBMITTED"
        return "SUBMISSION_ACKNOWLEDGED_NO_ARTIFACT_RECEIPT"
    if c.detail in {"MISSING", "ASSIGNED", None}:
        if c.external_receipt:
            return "CONFLICT_EXTERNAL_RECEIPT"
        if c.attachment_present:
            return "WORK_PRESENT_NOT_SUBMITTED"
        return "NOT_VERIFIED"
    if c.detail == "RETURNED":
        return "RETURNED_BY_TEACHER"
    return "NEEDS_REVIEW"

CASES = [
    Case("detail graded vs stale To-do missing", "GRADED", "MISSING",
         expected="VERIFIED_GRADED"),
    Case("external Form acknowledged; no Classroom attachment", "TURNED_IN",
         expected="SUBMISSION_ACKNOWLEDGED_NO_ARTIFACT_RECEIPT"),
    Case("Form response exists but Classroom says missing", "MISSING",
         external_receipt=True, expected="CONFLICT_EXTERNAL_RECEIPT"),
    Case("one uploader; teammate receipt + own Turned in", "TURNED_IN",
         group_contract="one_uploader", teammate_receipt=True,
         self_is_uploader=False, expected="GROUP_SUBMISSION_ACKNOWLEDGED"),
    Case("file attached but student never turned in", "MISSING",
         attachment_present=True, expected="WORK_PRESENT_NOT_SUBMITTED"),
    Case("generic Turned in with no attachment/receipt", "TURNED_IN",
         expected="SUBMISSION_ACKNOWLEDGED_NO_ARTIFACT_RECEIPT"),
    Case("student reclaimed after turn-in", "RECLAIMED",
         history_turn_in=True, expected="NOT_CURRENTLY_SUBMITTED"),
    Case("normal upload with LMS state + attachment", "TURNED_IN",
         attachment_present=True, expected="VERIFIED_SUBMITTED"),
]

if __name__ == "__main__":
    passed = 0
    for case in CASES:
        got = classify(case)
        ok = got == case.expected
        passed += int(ok)
        print(("PASS" if ok else "FAIL") + " | " + case.name + " | " + got)
    print(f"{passed}/{len(CASES)} cases matched expected classifications")
    raise SystemExit(0 if passed == len(CASES) else 1)
