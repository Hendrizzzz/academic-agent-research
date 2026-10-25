#!/usr/bin/env python3
"""R57D zero-network synthetic capability audit. No LMS credentials or student data."""
from collections import Counter
from copy import deepcopy
import json

# Anonymous course sizes; synthetic content/IDs, not private coursework.
COUNTS = [20, 3, 2, 9, 5, 9, 0, 0]
formal = []
for course, count in enumerate(COUNTS, 1):
    for _ in range(count):
        n = len(formal) + 1
        formal.append({
            "id": f"F{n:02}", "course": f"C{course:02}", "channel": "classwork",
            "due": None if n == 48 else ("2026-11-03" if n >= 45 else "2026-10-01"),
            "card_status": "missing" if n <= 14 else ("completed" if n <= 44 else "assigned"),
        })

extras = [{"id": "S01", "channel": "stream", "kind": "one-off action"}]
extras += [{"id": f"P{n:02}", "channel": "pdf", "kind": "project milestone"}
           for n in range(1, 6)]
updates = {"F47": {"source": "later_stream_post", "due": "2026-11-04"}}
conflicts = {"F12": {"todo": "not_turned_in", "detail": "graded"}}
blocked = {"F15": "linked_attachment_access_denied"}
context = {"F13": "team_member_uploaded", "F14": "human_only_evidence",
           "F48": "undated_external_form"}

truth = {x["id"] for x in formal + extras}
calendar_only = {x["id"] for x in formal if x["due"] is not None}
formal_only = {x["id"] for x in formal}
# Idealized manual cross-channel reading, not measured human/product performance.
manual_cross_source = formal_only | {x["id"] for x in extras}

assert len(formal) == 48 and len(truth) == 54
assert Counter(x["card_status"] for x in formal) == {
    "missing": 14, "completed": 30, "assigned": 4}
assert len(calendar_only) == 47 and len(formal_only) == 48
assert len(manual_cross_source) == 54
assert not (calendar_only & {"F48", "S01", "P01"})
assert set(conflicts) == {"F12"} and set(updates) == {"F47"}
assert set(blocked) == {"F15"}
assert len(manual_cross_source | manual_cross_source) == 54

# Re-polling unchanged content is not an update; a changed value is.
snapshot = {x["id"]: deepcopy(x) for x in formal + extras}
repolled = deepcopy(snapshot)
assert [k for k in snapshot if snapshot[k] != repolled[k]] == []
mutated = deepcopy(snapshot)
mutated["F47"]["due"] = updates["F47"]["due"]
assert [k for k in snapshot if snapshot[k] != mutated[k]] == ["F47"]

out = {
    "kind": "SYNTHETIC capability audit, not product or user trial",
    "formal": len(formal), "displayed_missing": 14,
    "truth_actionable_units": len(truth),
    "calendar_only": {"found": len(calendar_only), "missed": len(truth-calendar_only)},
    "formal_only": {"found": len(formal_only), "missed": len(truth-formal_only)},
    "idealized_manual_cross_source": {"found": len(manual_cross_source),
                                     "missed": len(truth-manual_cross_source)},
    "must_reconcile": sorted(conflicts), "later_update": sorted(updates),
    "permission_blocked": sorted(blocked), "human_or_team_or_external": sorted(context),
    "idempotent_repoll": True, "semantic_change_detected": ["F47"],
    "all_assertions_passed": True,
}
print(json.dumps(out, indent=2, sort_keys=True))
