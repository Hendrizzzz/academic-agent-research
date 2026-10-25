"""R42D synthetic unit regression; stdlib only, no account or network.
Based on Mattlo0546/classroom-mcp `announcements()` inspected 2026-10-25.
Run: python3 R42D_pagination_regression.py
"""
import json

posts = [{"id": f"p{i}", "text": "Submit report" if i == 31 else "FYI"}
         for i in range(1, 36)]
calls = []


def get(url, params):
    assert url.endswith("/courses/demo/announcements")
    start = int(params.get("pageToken", 0))
    size = min(params.get("pageSize", 100), 12)  # synthetic server page cap
    calls.append(start)
    page = posts[start:start + size]
    after = start + len(page)
    return {"announcements": page,
            **({"nextPageToken": str(after)} if after < len(posts) else {})}


def existing(cid, limit=10):
    # Exact substantive logic of the public MCP's announcements() function.
    d = get(f"https://classroom.googleapis.com/v1/courses/{cid}/announcements",
            {"pageSize": max(1, min(limit, 100)), "orderBy": "updateTime desc"})
    return d.get("announcements", [])[:limit]


def complete(cid):
    output, token = [], None
    while True:
        params = {"pageSize": 100, "orderBy": "updateTime desc"}
        if token:
            params["pageToken"] = token
        page = get(f"https://classroom.googleapis.com/v1/courses/{cid}/announcements", params)
        output.extend(page.get("announcements", []))
        token = page.get("nextPageToken")
        if not token:
            return output


def check(func, expected, found):
    calls.clear()
    rows = func("demo")
    assert len(rows) == expected
    assert any(row["id"] == "p31" for row in rows) is found
    return {"returned": len(rows), "calls": len(calls), "detected_p31": found}


log = {"default": check(existing, 10, False),
       "limit100": check(lambda c: existing(c, 100), 12, False),
       "paged": check(complete, 35, True),
       "note": "Mock API only; not a live Google Classroom test or a semantic task extraction test."}
print(json.dumps(log, sort_keys=True, indent=2))
