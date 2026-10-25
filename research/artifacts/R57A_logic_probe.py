#!/usr/bin/env python3
"""R57A synthetic workflow probe (not a live LMS test).
The filters mimic Mattlo0546/classroom-mcp, classroom_mcp.py lines
289-292 and 466-487, inspected on 2026-10-25. Fixture values invented.
"""
from datetime import datetime, timedelta, timezone
import json

NOW = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
cards = []
for i in range(48):
    kind = "missing" if i < 14 else ("assigned" if i < 18 else "done")
    due = NOW - timedelta(days=3) if kind == "missing" else (
        NOW + timedelta(days=5) if kind == "assigned" else NOW - timedelta(days=10))
    cards.append(dict(id=f"card-{i:02}", course=f"C{i % 8}",
                      due=due, status=kind, channel="Classwork"))
streams = [dict(id="stream-only", channel="Stream",
                due=NOW + timedelta(days=5))]
pdfs = [dict(id="pdf-milestone", channel="PDF",
             due=NOW + timedelta(days=14))]
upcoming = [c for c in cards if NOW - timedelta(days=1) <= c["due"] <= NOW + timedelta(days=14)]
assert len(cards) == 48
assert sum(c["status"] == "missing" for c in cards) == 14
assert len(upcoming) == 4 and not any(c["status"] == "missing" for c in upcoming)
assert not any(c["id"] == "stream-only" for c in upcoming)
pages = [dict(announcements=[f"post-{j}" for j in range(10)], nextPageToken="next"),
         dict(announcements=["older-critical"], nextPageToken=None)]
first_page_only = pages[0]["announcements"][:10]
assert "older-critical" not in first_page_only
assert pages[0]["nextPageToken"] == "next"
universe = {x["id"] for x in cards + streams + pdfs}
calendar = {x["id"] for x in cards}
manual_three_channel = calendar | {x["id"] for x in streams + pdfs}
assert (len(universe), len(calendar), len(manual_three_channel)) == (50, 48, 50)
states = {"card-01": {"to_do": "missing", "detail": "turned_in"}}
assert states["card-01"]["to_do"] != states["card-01"]["detail"]
print(json.dumps(dict(test_type="synthetic, not live LMS validation",
  asserted_checks=7, fixture_tasks=50, calendar_visible=48,
  three_channel_manual_visible=50, inspected_MCP_upcoming_visible=4,
  omitted_older_missing=14, second_page_omitted=True,
  status_conflict_flagged=True), indent=2))
