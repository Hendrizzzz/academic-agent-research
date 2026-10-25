#!/usr/bin/env python3
"""NIN08 prototype A: local coursework disruption recovery planner.

No network calls or third-party dependencies. The planner does not submit work;
it only turns deadlines, effort estimates, confidence and importance into a
recovery order inspired by airline IROPS and SRE reliability budgets.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import argparse, json, math


@dataclass(frozen=True)
class WorkItem:
    id: str
    title: str
    due_at: str
    effort_min: int
    importance: int = 3
    confidence: float = 0.8
    optional: bool = False


def _parse(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def classify(item: WorkItem, now: datetime) -> dict:
    due = _parse(item.due_at)
    uncertainty = math.ceil(item.effort_min * (1.0 - item.confidence))
    safe_effort = item.effort_min + uncertainty + 15
    minutes_left = math.floor((due - now).total_seconds() / 60)
    slack = minutes_left - safe_effort

    if slack < 0:
        state = "INCIDENT"
    elif slack < 120:
        state = "PROTECT"
    else:
        state = "NORMAL"

    priority = slack - (item.importance * 20)
    return {
        **asdict(item),
        "safe_effort_min": safe_effort,
        "minutes_left": minutes_left,
        "slack_min": slack,
        "state": state,
        "priority_score": priority,
    }


def plan(items: list[WorkItem], now: datetime, error_budget_min: int = 120) -> dict:
    rows = [classify(x, now) for x in items]
    rows.sort(key=lambda r: (r["priority_score"], r["due_at"]))

    exposure = sum(max(0, -r["slack_min"]) for r in rows if not r["optional"])
    freeze_optional = exposure >= error_budget_min or any(
        r["state"] == "INCIDENT" for r in rows if not r["optional"]
    )

    actions = []
    for r in rows:
        if freeze_optional and r["optional"]:
            action = "DEFER_OPTIONAL"
        elif r["state"] == "INCIDENT":
            action = "START_NOW_AND_REPLAN_DOWNSTREAM"
        elif r["state"] == "PROTECT":
            action = "PROTECT_NEXT_BLOCK"
        else:
            action = "SCHEDULE"
        actions.append({"id": r["id"], "title": r["title"], "action": action,
                        "slack_min": r["slack_min"], "state": r["state"]})

    return {
        "generated_at": now.isoformat(),
        "error_budget_min": error_budget_min,
        "deadline_exposure_min": exposure,
        "freeze_optional": freeze_optional,
        "actions": actions,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("json_file", help="JSON array of work items")
    ap.add_argument("--now", help="ISO timestamp; default is current time")
    ap.add_argument("--error-budget-min", type=int, default=120)
    args = ap.parse_args()

    with open(args.json_file, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    items = [WorkItem(**x) for x in raw]
    now = _parse(args.now) if args.now else datetime.now(timezone.utc)
    print(json.dumps(plan(items, now, args.error_budget_min), indent=2))


if __name__ == "__main__":
    main()
