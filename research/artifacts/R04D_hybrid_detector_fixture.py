#!/usr/bin/env python3
"""R04D synthetic fixture: event loss, cross-channel coverage, dedup, freshness leases.

This is intentionally synthetic. It does not measure real Google Classroom delivery rates.
Run: python research/artifacts/R04D_hybrid_detector_fixture.py
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Change:
    id: str
    kind: str
    api_poll: bool
    push_capable: bool
    push_delivered: bool
    email: bool
    browser: bool

changes = (
    Change("c1", "coursework_update", True, True, True, False, True),
    Change("c2", "actionable_announcement", True, False, False, False, True),
    Change("c3", "coursework_create_dropped_push", True, True, False, False, True),
    Change("c4", "class_comment_amendment", False, False, False, False, True),
)

# Pub/Sub is at-least-once, so model one duplicate delivery.
# c3 is push-capable but intentionally dropped to test reconciliation.
raw_push = ("c1", "c1")
dedup_push = tuple(dict.fromkeys(raw_push))

def ids(field):
    return tuple(c.id for c in changes if getattr(c, field))

strategies = {
    "email_only": ids("email"),
    "classroom_push_only": tuple(
        event_id for event_id in dedup_push
        if any(c.id == event_id and c.push_capable for c in changes)
    ),
    "api_poll_only": ids("api_poll"),
    "hybrid_push_poll_browser": tuple(
        c.id for c in changes if c.api_poll or c.browser or c.id in dedup_push
    ),
}

freshness = {
    "coursework_push": {"age_min": 3, "max_age_min": 10},
    "api_reconcile": {"age_min": 8, "max_age_min": 15},
    "browser_comments": {"age_min": 420, "max_age_min": 360},
}
stale_sources = tuple(
    source for source, lease in freshness.items()
    if lease["age_min"] > lease["max_age_min"]
)
safe_all_clear = len(stale_sources) == 0

checks = [
    strategies["email_only"] == (),
    strategies["classroom_push_only"] == ("c1",),
    strategies["api_poll_only"] == ("c1", "c2", "c3"),
    strategies["hybrid_push_poll_browser"] == ("c1", "c2", "c3", "c4"),
    len(raw_push) - len(dedup_push) == 1,
    stale_sources == ("browser_comments",) and safe_all_clear is False,
]
assert all(checks)

print("SYNTHETIC R04D FIXTURE")
for name, detected in strategies.items():
    print(f"{name}: {len(detected)}/{len(changes)} -> {list(detected)}")
print(f"duplicate_pushes_ignored: {len(raw_push) - len(dedup_push)}")
print(f"stale_sources: {list(stale_sources)}")
print(f"safe_all_clear: {safe_all_clear}")
print(f"ASSERTIONS: {sum(checks)}/{len(checks)} passed")
