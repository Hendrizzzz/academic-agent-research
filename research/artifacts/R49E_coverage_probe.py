#!/usr/bin/env python3
"""R49E synthetic falsification probe: coverage-state semantics for onboarding.
Authored fixture only; it does not contact Google or a live LMS.
"""
CRITICAL = ("formal", "stream", "comments", "linked_body")

def verdict(case):
    if case.get("account_match") is False:
        return "ACCOUNT_MISMATCH"
    if case.get("discrepancy"):
        return "RECONCILE"
    states = case["sources"]
    if all(states.get(k) == "seen" for k in CRITICAL):
        return "VERIFIED_FOR_CHECKED_SOURCES"
    return "NEEDS_REVIEW"

CASES = [
    ("activeTab_partial", {"account_match": True, "sources": {"formal":"seen","stream":"seen","comments":"unknown","linked_body":"unknown"}}, "NEEDS_REVIEW"),
    ("api_only", {"account_match": True, "sources": {"formal":"seen","stream":"seen","comments":"unknown","linked_body":"unknown"}}, "NEEDS_REVIEW"),
    ("hybrid_blocked_attachment", {"account_match": True, "sources": {"formal":"seen","stream":"seen","comments":"seen","linked_body":"blocked"}}, "NEEDS_REVIEW"),
    ("fully_checked_synthetic", {"account_match": True, "sources": {"formal":"seen","stream":"seen","comments":"seen","linked_body":"seen"}}, "VERIFIED_FOR_CHECKED_SOURCES"),
    ("wrong_brave_profile", {"account_match": False, "sources": {"formal":"seen","stream":"seen","comments":"seen","linked_body":"seen"}}, "ACCOUNT_MISMATCH"),
    ("admin_blocks_oauth", {"account_match": True, "sources": {"formal":"seen","stream":"seen","comments":"blocked","linked_body":"unknown"}}, "NEEDS_REVIEW"),
    ("stale_token", {"account_match": True, "sources": {"formal":"seen","stream":"unknown","comments":"unknown","linked_body":"unknown"}}, "NEEDS_REVIEW"),
    ("todo_detail_conflict", {"account_match": True, "discrepancy": True, "sources": {"formal":"seen","stream":"seen","comments":"seen","linked_body":"seen"}}, "RECONCILE"),
]

passed = 0
for name, case, expected in CASES:
    got = verdict(case)
    ok = got == expected and got != "ALL_CLEAR"
    passed += ok
    print(f"{name}: {got} -> {'PASS' if ok else 'FAIL'}")
print(f"RESULT {passed}/{len(CASES)} invariants passed")
raise SystemExit(0 if passed == len(CASES) else 1)
