#!/usr/bin/env python3
"""R36D synthetic project-state probe. Standard library only.

This is an information-model test, not a live Google Classroom/GitHub API test.
It compares:
1) a common coursework-only flat planner,
2) a manually curated GitHub Projects-like board capability simulation, and
3) a source-aware project evidence ledger.
"""
import json, hashlib, sys
from pathlib import Path

EXPECTED_KEYS = [
    "hidden_non_coursework_obligations",
    "approval_gate_block",
    "requirement_conflict",
    "edited_schedule_detected",
    "status_conflict_detected",
    "team_submission_not_false_missing",
    "artifact_version_mismatch",
]

def baseline(records):
    visible = [r for r in records if r["source"] == "coursework"]
    return {
        "visible_items": [r["id"] for r in visible],
        "hidden_non_coursework_obligations": 0,
        "approval_gate_block": False,
        "requirement_conflict": False,
        "edited_schedule_detected": False,
        "status_conflict_detected": False,
        "team_submission_not_false_missing": False,
        "artifact_version_mismatch": False,
    }

def manual_github_project(records):
    obligations = [
        r for r in records
        if r["kind"] in {"instruction", "milestone", "gate"} and r["source"] != "coursework"
    ]
    return {
        "hidden_non_coursework_obligations": len(obligations),
        "approval_gate_block": True,
        "requirement_conflict": False,
        "edited_schedule_detected": False,
        "status_conflict_detected": False,
        "team_submission_not_false_missing": False,
        "artifact_version_mismatch": False,
    }

def candidate(records):
    obligations = [
        r for r in records
        if r["kind"] in {"instruction", "milestone", "gate"} and r["source"] != "coursework"
    ]

    gates = {r["id"]: r for r in records if r["kind"] == "gate"}
    approval_block = any(
        r.get("requires") in gates and gates[r["requires"]]["status"] != "approved"
        for r in records if r["kind"] == "milestone"
    )

    reqs = {}
    for r in records:
        if r["kind"] == "requirement":
            reqs.setdefault(r["field"], set()).add(json.dumps(r["value"], sort_keys=True))
    req_conflict = any(len(values) > 1 for values in reqs.values())

    revisions = {}
    for r in records:
        if r.get("revision_group"):
            revisions.setdefault(r["revision_group"], []).append(r)
    edited = any(
        len(v) > 1
        and len({x.get("value") for x in v}) > 1
        and len({x.get("update_time") for x in v}) > 1
        for v in revisions.values()
    )

    submissions = {}
    for r in records:
        if r["kind"] == "submission_state":
            submissions.setdefault(r["submission"], []).append(r)
    status_conflict = any(len({x["value"] for x in v}) > 1 for v in submissions.values())

    team_ok = any(
        r["kind"] == "team_submission"
        and r.get("value") == "turned_in"
        and r.get("team_receipt") is True
        for r in records
    )

    artifacts = {}
    for r in records:
        if r["kind"] == "artifact":
            digest = hashlib.sha256(r["bytes"].encode()).hexdigest()
            artifacts.setdefault(r["artifact_id"], {})[r["role"]] = digest
    mismatch = any(
        "approved" in roles
        and "submitted" in roles
        and roles["approved"] != roles["submitted"]
        for roles in artifacts.values()
    )

    return {
        "hidden_non_coursework_obligations": len(obligations),
        "approval_gate_block": approval_block,
        "requirement_conflict": req_conflict,
        "edited_schedule_detected": edited,
        "status_conflict_detected": status_conflict,
        "team_submission_not_false_missing": team_ok,
        "artifact_version_mismatch": mismatch,
    }

def score(result, expected):
    matches = {k: result.get(k) == expected[k] for k in EXPECTED_KEYS}
    return sum(matches.values()), len(matches), matches

def main(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    records = data["records"]
    expected = data["expected_findings"]
    systems = {
        "coursework_only_flat": baseline(records),
        "manual_github_board_simulation": manual_github_project(records),
        "source_aware_project_ledger": candidate(records),
    }
    print("R36D synthetic project-state probe")
    print(f"fixture={data['metadata']['id']} records={len(records)} not_live_test={data['metadata']['not_live_test']}")
    for name, result in systems.items():
        got, total, matches = score(result, expected)
        print(f"\n{name}: {got}/{total}")
        for key in EXPECTED_KEYS:
            print(f"  {'PASS' if matches[key] else 'FAIL'} {key}: got={result.get(key)!r} expected={expected[key]!r}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "R36D_fixture.json"))
