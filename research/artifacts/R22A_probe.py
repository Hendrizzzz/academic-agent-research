"""R22A offline provenance contract probe, 2026-10-25.
Fictional fixtures only; NO network, school login, APIs or model execution.
Run: python3 research/artifacts/R22A_probe.py
"""
from __future__ import annotations
import hashlib
import json

STAMP = "2026-10-25T08:42:00+08:00"  # Fixed fixture clock, NOT actual execution time.


def witness(source: str, key: str, text: str, *, status="observed") -> dict:
    return {
        "source": source, "key": key, "seen_at": STAMP, "status": status,
        "content_sha256": hashlib.sha256(text.encode()).hexdigest(),
    }


def paginate(fetch):
    records, token, visited = [], None, set()
    while True:
        page = fetch(token)
        if page.get("error"):
            raise RuntimeError(f"source unavailable: {page['error']}")
        records.extend(page.get("courseWork", []))
        token = page.get("nextPageToken")
        if not token:
            return records
        if token in visited:
            raise RuntimeError("repeated page token")
        visited.add(token)


def receipt(mode: str, request_id: str, acknowledgment=None, readback=None):
    """Never infer remote delivery from a prepared artifact or POST attempt."""
    if mode == "prepared":
        return {"id": request_id, "state": "prepared; NOT submitted"}
    if mode == "sent" and acknowledgment is None:
        return {"id": request_id, "state": "delivery UNKNOWN; check LMS"}
    if mode == "sent" and acknowledgment is not None and readback is None:
        return {"id": request_id, "state": "acknowledged; not rechecked"}
    if mode == "sent" and acknowledgment is not None and readback == acknowledgment:
        return {"id": request_id, "state": "remote state verified"}
    return {"id": request_id, "state": "CONFLICT; check LMS"}


def run_probe():
    # Eight fictional courses, 48 fictional formal cards, 14 'Missing' labels.
    # Other obligations are inspired by but NOT copied from private source.
    cards = [
        {"id": f"F{i:02d}", "course": i % 8,
         "display_status": "Missing" if i < 14 else "Assigned"}
        for i in range(48)
    ]
    pages = {None: {"courseWork": cards[:40], "nextPageToken": "p2"},
             "p2": {"courseWork": cards[40:]}}
    naive = pages[None]["courseWork"]
    all_cards = paginate(lambda token: pages[token])
    extra = [
        {"id": "S-essay", "kind": "Stream-only task",
         "witness": witness("announcement", "S", "fictional essay")},
        {"id": "P-stage", "kind": "PDF milestone",
         "witness": witness("file revision", "P", "fictional proposal stage")},
    ]
    checked = {a["id"]: a for a in all_cards}
    for item in extra:
        checked[item["id"]] = item
    assert len(naive) == 40
    assert len(all_cards) == 48
    assert len(checked) == 50
    assert sum(c["display_status"] == "Missing" for c in all_cards) == 14
    assert "S-essay" not in {x["id"] for x in all_cards}
    assert "P-stage" not in {x["id"] for x in all_cards}
    # Contradictions remain first-class, not last-write-wins.
    detail_status = "Turned in"
    assert detail_status != cards[3]["display_status"]
    try:
        paginate(lambda _: {"error": "403"})
        raise AssertionError("403 incorrectly became empty/success")
    except RuntimeError as e:
        assert "403" in str(e)
    assert witness("pdf", "P", "old rubric")["content_sha256"] != witness("pdf", "P", "new rubric")["content_sha256"]
    assert receipt("prepared", "F03")["state"] == "prepared; NOT submitted"
    assert "UNKNOWN" in receipt("sent", "F03")["state"]
    assert receipt("sent", "F03", "TURNED_IN", "TURNED_IN")["state"] == "remote state verified"
    assert "CONFLICT" in receipt("sent", "F03", "TURNED_IN", "CREATED")["state"]
    summary = {
        "scope": "synthetic only; not an LMS accuracy measurement",
        "formal_cards": len(all_cards),
        "missing_labels": 14,
        "naive_first_page_cards": len(naive),
        "naive_page_omissions": len(all_cards) - len(naive),
        "cross_surface_obligations": len(checked),
        "additional_obligations": len(checked) - len(all_cards),
        "status_conflict_detected": True,
        "blocked_403_yields_unknown": True,
        "artifact_content_change_detected": True,
        "submission_receipt_states_checked": 4,
    }
    print(json.dumps(summary, indent=2))
    print("PASS: 13 deterministic assertions (offline)")


if __name__ == "__main__":
    run_probe()
