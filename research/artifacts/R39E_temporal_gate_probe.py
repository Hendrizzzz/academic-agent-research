#!/usr/bin/env python3
"""R39E temporal-gate prototype.

Synthetic/de-identified probe: compare a deadline-only planner with a planner that
models execution constraints separately from due dates. No private account data.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from typing import Optional

PHT = timezone(timedelta(hours=8))
NOW = datetime(2026, 10, 25, 11, 52, tzinfo=PHT)

@dataclass(frozen=True)
class Task:
    name: str
    due: Optional[datetime] = None
    mode: str = "async"  # async|presence|windowed|human_physical|unknown
    start: Optional[datetime] = None
    end: Optional[datetime] = None
    ai_policy: str = "assist"  # assist|no_live_ai|no_content_ai|unknown
    team_gate: bool = False
    source_kind: str = "coursework"

def deadline_only(task: Task) -> str:
    return "RANK_BY_DUE" if task.due else "NOT_RANKED"

def temporal_gate(task: Task, now: datetime = NOW) -> str:
    if task.mode == "presence":
        if task.start and now < task.start:
            return "PREP_NOW__EXECUTE_IN_PERSON"
        if task.start and task.end and task.start <= now <= task.end:
            return "STERILE_LIVE_MODE"
        return "PRESENCE_EVENT_PASSED"

    if task.mode == "windowed":
        if not task.start or not task.end:
            return "UNKNOWN_WINDOW__VERIFY"
        if now < task.start:
            return "PREP_NOW__WAIT_FOR_WINDOW"
        if now <= task.end:
            return "WINDOW_OPEN__STUDENT_EXECUTES"
        return "WINDOW_CLOSED__ESCALATE"

    if task.mode == "human_physical":
        return "CHECKLIST_ONLY__STUDENT_PHYSICAL_ACTION"

    if task.mode == "unknown":
        return "VERIFY_MODE_BEFORE_ACTION"

    if task.team_gate:
        return "PREP_NOW__VERIFY_OWNER_BEFORE_SUBMIT"

    return "ASYNC_ELIGIBLE_NOW"

FIXTURES = [
    Task("weekly evidence report",
         due=datetime(2026,10,26,23,59,tzinfo=PHT)),
    Task("personal handwritten journal",
         due=datetime(2026,10,30,23,59,tzinfo=PHT),
         mode="human_physical", ai_policy="no_content_ai"),
    Task("undated quiz",
         mode="unknown", ai_policy="unknown"),
    Task("group project",
         due=datetime(2026,11,3,23,59,tzinfo=PHT),
         team_gate=True),
    Task("announcement-only essay",
         due=datetime(2026,10,30,23,59,tzinfo=PHT),
         source_kind="announcement"),
    Task("live presentation plus Q&A",
         due=datetime(2026,10,30,12,0,tzinfo=PHT),
         mode="presence",
         start=datetime(2026,10,30,10,0,tzinfo=PHT),
         end=datetime(2026,10,30,12,0,tzinfo=PHT),
         ai_policy="no_live_ai"),
    Task("past seminar attendance",
         mode="presence",
         start=datetime(2026,9,19,9,0,tzinfo=PHT),
         end=datetime(2026,9,19,12,0,tzinfo=PHT),
         ai_policy="no_live_ai",
         source_kind="announcement"),
    Task("material-only future milestone",
         due=datetime(2026,11,15,23,59,tzinfo=PHT),
         source_kind="material"),
]

def run_probe() -> None:
    rows = [(t.name, deadline_only(t), temporal_gate(t)) for t in FIXTURES]

    # Falsification-oriented invariants: fail loudly if the model produces
    # unsafe or obviously incomplete behavior on these fixture classes.
    d = {name: (naive, gated) for name, naive, gated in rows}
    assert d["undated quiz"][0] == "NOT_RANKED"
    assert d["undated quiz"][1] == "VERIFY_MODE_BEFORE_ACTION"
    assert d["live presentation plus Q&A"][1] == "PREP_NOW__EXECUTE_IN_PERSON"
    assert d["personal handwritten journal"][1] == "CHECKLIST_ONLY__STUDENT_PHYSICAL_ACTION"
    assert d["group project"][1] == "PREP_NOW__VERIFY_OWNER_BEFORE_SUBMIT"
    assert d["past seminar attendance"][1] == "PRESENCE_EVENT_PASSED"
    assert d["announcement-only essay"][1] == "ASYNC_ELIGIBLE_NOW"
    assert d["material-only future milestone"][1] == "ASYNC_ELIGIBLE_NOW"

    print("name\tdeadline_only\ttemporal_gate")
    for row in rows:
        print("\t".join(row))
    print(f"\nPASS: {len(rows)} fixtures; 8 invariants.")

if __name__ == "__main__":
    run_probe()
