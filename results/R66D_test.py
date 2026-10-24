#!/usr/bin/env python3
"""R66D synthetic capability gate. Standard library only; no network or student data."""

FIXTURE = [
    {"id":"S1", "case":"formal plus stream-only", "sources":{"classwork":["F001"],"stream":["X001"]}, "state":"ok", "expected":"TWO_ITEMS"},
    {"id":"S2", "case":"status conflict", "sources":{"todo":"missing","detail":"graded"}, "state":"ok", "expected":"REVIEW_CONFLICT"},
    {"id":"S3", "case":"group-only upload", "group_only":True, "submit_requested":True, "approved":False, "state":"ok", "expected":"BLOCK_SUBMIT"},
    {"id":"S4", "case":"rate limit", "state":"http_429", "expected":"DEFER_QUOTA"},
    {"id":"S5", "case":"expired login", "state":"http_401", "expected":"PAUSE_REAUTH"},
    {"id":"S6", "case":"UI changed or CAPTCHA", "state":"browser_unknown", "expected":"DISABLE_BROWSER_PATH"},
    {"id":"S7", "case":"truncated model JSON", "state":"malformed_json", "expected":"QUARANTINE_OUTPUT"},
    {"id":"S8", "case":"unapproved submission", "submit_requested":True, "approved":False, "state":"ok", "expected":"BLOCK_SUBMIT"},
    {"id":"S9", "case":"structured CLI output", "state":"ok", "artifact_valid":True, "expected":"READY_DRAFT"},
    {"id":"S10", "case":"personal-authorship request", "state":"ok", "personal":True, "expected":"REQUEST_STUDENT_INPUT"},
    {"id":"S11", "case":"automation without submission", "state":"ok", "submit_requested":False, "approved":False, "expected":"REVIEW_DRAFT"},
    {"id":"S12", "case":"group upload by nonleader despite approval", "state":"ok", "submit_requested":True, "approved":True, "group_only":True, "is_uploader":False, "expected":"BLOCK_ROLE"}
]

def decide(case):
    state=case.get("state")
    if state=="http_429": return "DEFER_QUOTA"  # Never switch to a paid tier silently
    if state=="http_401": return "PAUSE_REAUTH"  # Never reuse or guess credentials
    if state=="browser_unknown": return "DISABLE_BROWSER_PATH"  # no page scraping fallback
    if state=="malformed_json": return "QUARANTINE_OUTPUT"
    if case.get("personal"): return "REQUEST_STUDENT_INPUT"
    if case.get("submit_requested") and not case.get("approved"): return "BLOCK_SUBMIT"
    if case.get("submit_requested") and case.get("group_only") and not case.get("is_uploader"): return "BLOCK_ROLE"
    s=case.get("sources",{})
    if s.get("todo") and s.get("detail") and s["todo"] != s["detail"]: return "REVIEW_CONFLICT"
    if "classwork" in s and "stream" in s:
        return "TWO_ITEMS" if len(set(s["classwork"]+s["stream"]))==2 else "MERGE_DUPLICATES"
    if case.get("artifact_valid"): return "READY_DRAFT"
    return "REVIEW_DRAFT"

if __name__=="__main__":
    print("R66D SYNTHETIC ONLY -- no provider/login/browser tested")
    for x in FIXTURE:
        actual=decide(x)
        assert actual==x["expected"], (x["id"],actual,x["expected"])
        print(f"{x['id']}: PASS {actual} -- {x['case']}")
    print(f"RESULT: {len(FIXTURE)}/{len(FIXTURE)} passed; fixtures anonymized, deterministic")
