#!/usr/bin/env python3
"""R43B offline synthetic source/status coverage probe; NOT a live LMS test.
Run: python3 research/artifacts/R43B_source_coverage_probe.py
All cases are synthetic abstracts, no student data, credentials or network.
"""
from dataclasses import dataclass
from collections import Counter

@dataclass(frozen=True)
class Case:
    id: str
    lms: str
    channel: str
    on_native_deadline_feed: bool
    readable: bool
    state: str
    receipt: bool = False

CASES = (
    Case("C1", "Canvas", "dated assignment", True, True, "open"),
    Case("C2", "Canvas", "undated syllabus requirement", False, True, "open"),
    Case("C3", "Canvas", "module/announcement task", False, True, "open"),
    Case("M1", "Moodle", "dated activity", True, True, "open"),
    Case("M2", "Moodle", "restricted lesson task", False, False, "open"),
    Case("M3", "Moodle", "manually ticked activity", False, True, "manual_tick"),
    Case("T1", "Teams", "published assignment", True, True, "open"),
    Case("T2", "Teams", "returned for revision", False, True, "revision"),
    Case("T3", "Teams", "channel announcement", False, True, "open"),
    Case("B1", "Blackboard", "dated assessment", True, True, "open"),
    Case("B2", "Blackboard", "saved attempt, not submitted", False, True, "draft"),
    Case("B3", "Blackboard", "submitted attempt with receipt", False, True, "submitted", True),
    Case("S1", "Schoology", "dated assignment", True, True, "open"),
    Case("S2", "Schoology", "course update obligation", False, True, "open"),
    Case("S3", "Schoology", "unfinished response draft", False, True, "draft"),
    Case("G1", "Classroom baseline", "Stream-only instruction", False, True, "open"),
    Case("G2", "Classroom baseline", "PDF milestone", False, True, "open"),
)

def native_feed(case: Case) -> str:
    # Deliberately simplified due-date-only baseline, not actual LMS behavior.
    return "visible" if case.readable and case.on_native_deadline_feed else "unseen"

def evidence_desk(case: Case) -> str:
    if not case.readable:
        return "blocked"
    if case.state == "submitted" and case.receipt:
        return "done"
    if case.state in ("manual_tick", "draft"):
        return "verify"
    if case.state in ("open", "revision"):
        return "act"
    return "verify"

def can_claim_all_clear(results: list[str]) -> bool:
    return all(r == "done" for r in results)

if __name__ == "__main__":
    native = Counter(native_feed(c) for c in CASES)
    audited = Counter(evidence_desk(c) for c in CASES)
    assert len(CASES) == 17
    assert native == {"visible": 5, "unseen": 12}, native
    assert audited == {"act": 12, "verify": 3, "done": 1, "blocked": 1}, audited
    assert evidence_desk(CASES[4]) == "blocked"
    assert evidence_desk(CASES[5]) == "verify"
    assert evidence_desk(CASES[7]) == "act"
    assert evidence_desk(CASES[10]) == "verify"
    assert evidence_desk(CASES[11]) == "done"
    assert not can_claim_all_clear([evidence_desk(c) for c in CASES])
    assert can_claim_all_clear(["done", "done"])
    print(f"synthetic_cases={len(CASES)} native_feed={dict(native)} evidence_desk={dict(audited)}")
    print("PASS: all assertions; no real LMS coverage or usability measured")
