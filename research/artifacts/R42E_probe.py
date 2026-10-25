#!/usr/bin/env python3
"""R42E: local, synthetic instruction-change/impact prototype; no LMS access.
Run: python3 R42E_probe.py   or   python3 R42E_probe.py --test
Inputs are *human-verified structured claims*, not automatically extracted facts.
"""
from collections import defaultdict
import hashlib
import json
import sys

def key(e):
    return (e["task"], e["field"], e["source"], e["value"])

def inspect(events, source_health, drafted_before="2026-10-24T00:00:00"):
    """Produce conservative notices; no inference from missing sources or status."""
    unique = list({key(e): e for e in events}.values())  # duplicate polls are silent
    grouped = defaultdict(list)
    for e in unique:
        grouped[(e["task"], e["field"])].append(e)
    cards = []
    tasks_with_card = {e["task"] for e in unique if e["channel"] == "coursework"}
    for (task, field), claims in sorted(grouped.items()):
        if field == "FYI":
            continue
        ordered = sorted(claims, key=lambda e: e["at"])
        obsolete = {ref for e in ordered for ref in e.get("supersedes", [])}
        active = [e for e in ordered if e["source"] not in obsolete]
        if len({e["value"] for e in active}) > 1:
            cards.append((task, "CONFLICT", field, [e["source"] for e in active]))
        if any(e.get("supersedes") and e["at"] > drafted_before
               and any(old["value"] != e["value"] and
                       old["source"] in e["supersedes"] for old in ordered)
               for e in ordered):
            cards.append((task, "RECHECK_DRAFT", field, [e["source"] for e in ordered]))
        if field == "requirement" and task not in tasks_with_card:
            cards.append((task, "UNINDEXED_TASK", field, [e["source"] for e in ordered]))
        if field == "human_evidence":
            cards.append((task, "STUDENT_ONLY", field, [e["source"] for e in ordered]))
        if field == "team_upload" and any(e["value"] == "claimed" for e in ordered):
            cards.append((task, "VERIFY_REMOTE_RECEIPT", field, [e["source"] for e in ordered]))
    for channel, state in sorted(source_health.items()):
        if state != "checked":
            cards.append((channel, "COVERAGE_GAP", state, []))
    return cards

def fixture():
    e = [
        dict(task="essay", field="requirement", value="One-page original essay",
             channel="stream", source="post:11", at="2026-10-22T10:00:00"),
        dict(task="project", field="video_minutes", value="10",
             channel="material", source="pdf:section1", at="2026-10-20T10:00:00"),
        dict(task="project", field="video_minutes", value="15",
             channel="material", source="pdf:section4", at="2026-10-20T10:00:00"),
        dict(task="case", field="slot_minutes", value="20",
             channel="coursework", source="card:9", at="2026-10-21T10:00:00"),
        dict(task="case", field="slot_minutes", value="25",
             channel="stream", source="post:22", at="2026-10-25T09:00:00",
             supersedes=["card:9"]),
        dict(task="team", field="team_upload", value="claimed",
             channel="comment", source="comment:5", at="2026-10-23T09:00:00"),
        dict(task="journal", field="human_evidence", value="handwritten personal reflection",
             channel="coursework", source="card:12", at="2026-10-20T09:00:00"),
        dict(task="course", field="FYI", value="Welcome to class",
             channel="stream", source="post:3", at="2026-10-25T08:00:00"),
    ]
    health = {"coursework": "checked", "stream": "checked",
              "comment": "browser_required", "drive_pdf": "inaccessible"}
    return e, health

def tests():
    e, h = fixture()
    cards = inspect(e, h)
    flags = {(c[0], c[1]) for c in cards}
    expected = {("essay", "UNINDEXED_TASK"), ("project", "CONFLICT"),
                ("case", "RECHECK_DRAFT"), ("team", "VERIFY_REMOTE_RECEIPT"),
                ("journal", "STUDENT_ONLY"), ("comment", "COVERAGE_GAP"),
                ("drive_pdf", "COVERAGE_GAP")}
    assert flags == expected, (flags, expected)
    assert inspect(e + e, h) == cards, "re-polling should be idempotent"
    assert not any(c[0] == "course" for c in cards), "FYI should be silent"
    assert not any(c[1] == "SUBMITTED" for c in cards), "no inferred submission"
    assert any(c[0] == "project" and len(c[3]) == 2 for c in cards)
    # Intentional falsification: keyword-only alarm misses the non-card essay.
    keyword_baseline = [x for x in e if "deadline" in x["value"].lower()]
    assert not keyword_baseline, "keyword baseline expected to miss hidden requirement"
    # Model-independent limitation: unobserved comment changes cannot be detected.
    mutated = e + [dict(task="quiz", field="date", value="2026-10-27",
                        channel="comment", source="comment:unseen", at="2026-10-25T12:00:00")]
    assert ("quiz", "CONFLICT") not in {(c[0], c[1]) for c in inspect(e, h)}
    assert inspect(mutated, h) == inspect(mutated + mutated, h)
    print("PASS: 7 expected synthetic notices; 5 invariants and 2 baseline/coverage probes")
    return cards

if __name__ == "__main__":
    cards = tests()
    if "--test" not in sys.argv:
        print("\nPOST-TO-PLAN · synthetic change desk (NOT a Classroom connection)")
        for task, flag, field, sources in cards:
            print(f"[{flag:21}] {task}: {field} | {'; '.join(sources) or 'no source'}")
