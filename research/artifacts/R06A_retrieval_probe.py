#!/usr/bin/env python3
"""R06A offline source-logic probe.

This is a distilled fixture for the cache policy observed in
Mattlo0546/classroom-mcp at commit fcd714f26d34248b392018ffd736c4b45b85ff65.
It does NOT call Google or execute the upstream project.

Goal: prove the decision difference between "file ID exists locally" and
"same ID but upstream modifiedTime changed".
"""

def upstream_cache_decision(known, local_exists):
    # Mirrors the audited upstream condition:
    # if known and Path(known["path"]).exists(): skip
    return "skip" if known and local_exists else "fetch"

def freshness_aware_decision(known, local_exists, remote_modified):
    if not known or not local_exists:
        return "fetch"
    return "skip" if known.get("modified") == remote_modified else "refetch"

CASES = [
    {
        "name": "first_seen",
        "known": None,
        "local_exists": False,
        "remote_modified": "2026-10-25T01:00:00Z",
        "expected_upstream": "fetch",
        "expected_fresh": "fetch",
    },
    {
        "name": "unchanged_same_id",
        "known": {"path": "/tmp/guide.pdf", "modified": "2026-10-25T01:00:00Z"},
        "local_exists": True,
        "remote_modified": "2026-10-25T01:00:00Z",
        "expected_upstream": "skip",
        "expected_fresh": "skip",
    },
    {
        "name": "edited_in_place_same_id",
        "known": {"path": "/tmp/guide.pdf", "modified": "2026-10-25T01:00:00Z"},
        "local_exists": True,
        "remote_modified": "2026-10-25T02:00:00Z",
        "expected_upstream": "skip",
        "expected_fresh": "refetch",
    },
]

if __name__ == "__main__":
    failures = []
    for c in CASES:
        u = upstream_cache_decision(c["known"], c["local_exists"])
        f = freshness_aware_decision(c["known"], c["local_exists"], c["remote_modified"])
        print(f'{c["name"]}: upstream={u}, freshness-aware={f}')
        if u != c["expected_upstream"] or f != c["expected_fresh"]:
            failures.append(c["name"])
    assert not failures, failures
    print("PASS: 3/3 fixture decisions matched the audited and proposed policies.")
