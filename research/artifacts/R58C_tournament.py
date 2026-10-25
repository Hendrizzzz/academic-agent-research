#!/usr/bin/env python3
"""R58C reproducible, offline adapter *contract* tournament, Python >=3.9.
No live LMS, accounts, third-party packages, or private student data.
Upstream classroom-mcp behavior modeled from version 0.2.0 source (2026-10-25).
"""
import json
from dataclasses import dataclass

@dataclass(frozen=True)
class Record:
    id: str
    channel: str
    dated: bool = True
    state: str = "assigned"

# De-identified test shape inspired by a single observed eight-course case.
# ALL generated tasks are synthetic, not imported from the student's account.
formal = [Record(f"card-{i:02d}", "coursework", i > 4,
                 "missing" if i <= 14 else "assigned") for i in range(1, 49)]
stream = Record("stream-essay", "announcement")
project = Record("pdf-milestone", "attachment", False)
oracle = {r.id for r in formal + [stream, project]}
announcements = [Record(f"fyi-{i:02d}", "announcement") for i in range(10)] + [stream]
pages = [formal[:25], formal[25:]]

# Distinct acquisition paradigms (not head-to-head live product performance).
def calendar_only():
    return {r.id for r in formal if r.dated}

def oss_mcp_020():
    # paged() for coursework; announcements(limit=10) is one REST call; file
    # sync only sees accessible items and cannot detect requirements in a PDF.
    cards = [r for page in pages for r in page]
    first_announcement_page = announcements[:10]
    return {r.id for r in cards + first_announcement_page if r.id in oracle}

def contract_hybrid(attachment_allowed=True):
    cards = [r for page in pages for r in page]
    posts = announcements  # must follow nextPageToken until exhausted
    found = {r.id for r in cards + posts if r.id in oracle}
    if attachment_allowed:
        found.add(project.id)  # requires authorized/verified file bytes
    return found, attachment_allowed

def safe_all_clear(open_obligations, sources_complete):
    return not open_obligations and sources_complete

def revision_changed(cached_modified, remote_modified):
    return cached_modified != remote_modified

def status_conflict(list_state, detail_state):
    return {"candidates": [list_state, detail_state],
            "needs_review": list_state != detail_state}

def run():
    assert len(formal) == 48 and sum(r.state == "missing" for r in formal) == 14
    results = {}
    for name, found in [
        ("calendar_only", calendar_only()),
        ("classroom_mcp_0_2_0_source_behavior", oss_mcp_020()),
        ("hybrid_contract", contract_hybrid()[0]),
    ]:
        results[name] = {"found": len(found), "expected": len(oracle),
                         "missing_ids": sorted(oracle-found),
                         "oracle_recall": f"{len(found)}/{len(oracle)}"}
    assert results["calendar_only"]["found"] == 44
    assert results["classroom_mcp_0_2_0_source_behavior"]["found"] == 48
    assert results["hybrid_contract"]["found"] == 50
    assert not contract_hybrid(attachment_allowed=False)[1]
    assert not safe_all_clear([], contract_hybrid(False)[1])
    assert not safe_all_clear(["card-01"], True)
    assert safe_all_clear([], True)
    assert revision_changed("2026-10-01", "2026-10-24")
    assert status_conflict("MISSING", "TURNED_IN")["needs_review"]
    results["negative_controls"] = {
        "denied_attachment_prevents_all_clear": True,
        "outstanding_item_prevents_all_clear": True,
        "modified_same_id_file_triggers_refresh": True,
        "contradictory_states_preserved": True,
    }
    print(json.dumps(results, indent=2, sort_keys=True))
    print("PASS: 10 deterministic assertions; no live LMS tested")

if __name__ == "__main__":
    run()
