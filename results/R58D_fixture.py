#!/usr/bin/env python3
"""R58D synthetic integration/coverage regression; Python 3.10+, stdlib only.
No network, school credentials, uploads, or real coursework. Run: python R58D_fixture.py
"""
import hashlib
import json


def fixture():
    cards = []
    for i in range(48):
        cards.append({"id": f"fake-cw-{i:02d}", "course": f"fake-course-{i // 6 + 1}",
                      "kind": "formal", "display_state": "MISSING" if i < 14 else "ASSIGNED"})
    cards[20]["display_state"] = "MISSING"     # contradictory source status
    cards[20]["submission_state"] = "TURNED_IN"
    cards[21]["display_state"] = "TURNED_IN"  # group mate uploaded; no own attachment
    cards[21]["group_submission"] = {"own_attachment": False, "peer_uploaded": True,
                                      "confirmation": "unverified"}
    extra = [
        {"id": "fake-stream-essay", "course": "fake-course-7", "kind": "announcement",
         "text": "One-page essay required next week", "due": "2026-10-30"},
        {"id": "fake-pdf-stage", "course": "fake-course-4", "kind": "pdf_milestone",
         "text": "Stage-2 team prototype due next month", "due": "2026-11-12"},
    ]
    return cards, extra


def scan(cards, extra, *, fetch_next=True, drive_permitted=True):
    # Simulate API pagination, distinct endpoints, and a separately extracted PDF.
    sources = {"courseWork": "complete" if fetch_next else "partial",
               "announcements": "complete", "materials": "complete",
               "linked_PDF": "complete" if drive_permitted else "denied"}
    visible_cards = cards if fetch_next else cards[:24]
    items = {x["id"]: x for x in visible_cards}
    items[extra[0]["id"]] = extra[0]
    if drive_permitted:
        items[extra[1]["id"]] = extra[1]
    conflicts = [x["id"] for x in items.values()
                 if x.get("display_state") == "MISSING" and x.get("submission_state") == "TURNED_IN"]
    groups = [x["id"] for x in items.values() if x.get("group_submission")]
    return {"found": len(items), "completeness": "complete" if all(v == "complete" for v in sources.values()) else "incomplete",
            "sources": sources, "conflicts": conflicts, "group_requires_receipt": groups,
            "safe_to_assert_no_more_work": all(v == "complete" for v in sources.values())}


def simulate_change_events():
    # Comparison of naive periodic upsert timestamps vs change-of-content hashes.
    objects = [{"id":"fake-stream-essay","text":"essay due Friday"},
               {"id":"fake-stream-essay","text":"essay due Friday"},
               {"id":"fake-stream-essay","text":"essay due Thursday"}]
    naive_alerts, hashed_alerts, previous = 0, 0, {}
    for o in objects:
        naive_alerts += 1 # baseline emitting on every upsert
        digest = hashlib.sha256(json.dumps(o, sort_keys=True).encode()).hexdigest()
        if previous.get(o["id"]) != digest:
            hashed_alerts += 1
        previous[o["id"]] = digest
    return {"naive_upsert_alerts": naive_alerts, "content_change_alerts": hashed_alerts}


def may_api_turn_in(*, developer_associated, user_approved, scope_granted):
    return developer_associated and user_approved and scope_granted


def run():
    cards, extra = fixture()
    assert len(cards) == 48 and len({x["course"] for x in cards}) == 8
    assert sum(x["display_state"] == "MISSING" for x in cards[:14]) == 14
    # Coursework-only idealized read; its source inventory inherently excludes 2 synthetic tasks.
    naive = {"found": len(cards), "gold_tasks": len(cards) + len(extra)}
    full = scan(cards, extra)
    assert full["found"] == 50 and full["completeness"] == "complete"
    assert full["conflicts"] == ["fake-cw-20"]
    assert full["group_requires_receipt"] == ["fake-cw-21"]
    no_page2 = scan(cards, extra, fetch_next=False)
    assert no_page2["found"] == 26 and no_page2["completeness"] == "incomplete"
    denied = scan(cards, extra, drive_permitted=False)
    assert denied["found"] == 49 and denied["completeness"] == "incomplete"
    assert not denied["safe_to_assert_no_more_work"]
    dedup = simulate_change_events()
    assert dedup == {"naive_upsert_alerts": 3, "content_change_alerts": 2}
    # Teacher-created coursework can't be assumed writable through third-party Classroom API.
    assert not may_api_turn_in(developer_associated=False, user_approved=True, scope_granted=True)
    assert may_api_turn_in(developer_associated=True, user_approved=True, scope_granted=True)
    assert not may_api_turn_in(developer_associated=True, user_approved=False, scope_granted=True)
    return {"scope": "synthetic; no LMS/API/network/OSS install executed",
            "cases_passed": 6,
            "work_only": naive,
            "cross_channel": full,
            "pagination_failure": no_page2,
            "drive_denied": denied,
            "dedup": dedup,
            "submission_gate": "blocked: no associated developer project",
            "missing_under_work_only": sorted(x["id"] for x in extra)}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
