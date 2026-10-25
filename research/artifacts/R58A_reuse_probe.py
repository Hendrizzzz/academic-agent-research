#!/usr/bin/env python3
"""R58A offline synthetic source-logic probes (not live LMS/API tests).
Upstream: Mattlo0546/classroom-mcp/classroom_mcp.py
blob fcd714f26d34248b392018ffd736c4b45b85ff65 (inspected 2026-10-25).
Functions below reproduce inspected decision logic; the full upstream server was NOT executed.
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile

def announcements(get, cid, limit=10):
    d = get(f"https://classroom.googleapis.com/v1/courses/{cid}/announcements",
            {"pageSize": max(1, min(limit, 100)), "orderBy": "updateTime desc"})
    return d.get("announcements", [])[:limit]

def paged(get, url, key, params=None):
    params = dict(params or {})
    out = []
    while True:
        d = get(url, params)
        out += d.get(key, [])
        if not d.get("nextPageToken"):
            return out
        params["pageToken"] = d["nextPageToken"]

def _due(cw):
    d = cw.get("dueDate")
    if not d:
        return None
    t = cw.get("dueTime") or {}
    return datetime(d["year"], d["month"], d["day"],
                    t.get("hours", 23), t.get("minutes", 59), tzinfo=timezone.utc)

def upcoming_filter(work, now, days=14):
    out = []
    for cw in work:
        d = _due(cw)
        if not d or not (now - timedelta(days=1) <= d <= now + timedelta(days=days)):
            continue
        out.append(cw["id"])
    return out

def skip_known(state, file_id):
    known = state["files"].get(file_id)
    return bool(known and Path(known["path"]).exists())

def test_announcements_one_page():
    calls = []
    def get(url, params):
        calls.append(dict(params))
        if "pageToken" not in params:
            return {"announcements": [{"id": "post-first"}], "nextPageToken": "page-2"}
        return {"announcements": [{"id": "stream-hidden-essay"}]}
    assert [a["id"] for a in announcements(get, "course", 10)] == ["post-first"]
    assert len(calls) == 1
    assert len(paged(get, "same", "announcements", {"pageSize": 10})) == 2
    print("PASS 1: announcements misses next page; paged recovers it")

def test_file_cache_same_id():
    with tempfile.TemporaryDirectory() as d:
        file = Path(d) / "rubric.pdf"
        file.write_bytes(b"old rubric")
        state = {"files": {"file-1": {"path": str(file), "modified": "2026-10-01T00:00:00Z"}}}
        remote = {"id": "file-1", "modifiedTime": "2026-10-25T00:00:00Z"}
        assert skip_known(state, remote["id"]) is True
        assert state["files"][remote["id"]]["modified"] != remote["modifiedTime"]
    print("PASS 2: same-ID changed file skipped when local path exists")

def test_upcoming_excludes_undated_and_old_missing():
    now = datetime(2026, 10, 25, tzinfo=timezone.utc)
    work = [
        {"id": "undated"},
        {"id": "old-missing", "dueDate": {"year": 2026, "month": 10, "day": 1}},
        {"id": "due-tomorrow", "dueDate": {"year": 2026, "month": 10, "day": 26}},
    ]
    assert upcoming_filter(work, now) == ["due-tomorrow"]
    print("PASS 3: upcoming excludes undated and older obligations")

def test_proposed_coverage_gate():
    # Proposed logic; no equivalent upstream guarantee.
    allowed_clear = lambda channels: all(v == "checked_complete" for v in channels.values())
    assert not allowed_clear({"classwork": "checked_complete", "stream": "partial_page"})
    assert not allowed_clear({"classwork": "checked_complete", "drive": "denied"})
    assert allowed_clear({"classwork": "checked_complete", "stream": "checked_complete"})
    print("PASS 4: proposed all-clear gate blocks partial/denied sources")

if __name__ == "__main__":
    test_announcements_one_page()
    test_file_cache_same_id()
    test_upcoming_excludes_undated_and_old_missing()
    test_proposed_coverage_gate()
    print("4/4 synthetic probes passed; live Google auth and API NOT tested")
