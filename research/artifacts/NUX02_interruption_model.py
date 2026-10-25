#!/usr/bin/env python3
"""NUX02 deterministic interruption-count model.

Synthetic policy test only: not a user study and not a measurement of the
private student's actual notification history. Event shapes are de-identified
fixtures inspired by the reconnaissance.
"""

from dataclasses import dataclass
from typing import Literal

Severity = Literal["silent", "digest", "jit"]


@dataclass(frozen=True)
class Event:
    time: str
    kind: str
    severity: Severity
    needs_full_context: bool = False


EVENTS = [
    Event("D1 07:50", "sync_ok", "silent"),
    Event("D1 08:10", "assignment_posted_7d", "digest"),
    Event("D1 08:20", "grade_returned", "digest"),
    Event("D1 09:05", "minor_wording_edit", "silent"),
    Event("D1 10:40", "stream_only_task_5d", "digest"),
    Event("D1 11:15", "pdf_milestone_9d", "digest"),
    Event("D1 13:00", "duplicate_lms_event", "silent"),
    Event("D1 14:20", "due_date_moved_6d_to_4d", "digest"),
    Event("D1 16:10", "comment_clarifies_required_format", "digest"),
    Event("D1 17:30", "status_conflict", "jit", True),
    Event("D1 20:10", "sync_ok", "silent"),
    Event("D2 07:45", "drive_source_unreadable", "jit", True),
    Event("D2 09:30", "group_partner_upload_receipt", "digest"),
    Event("D2 11:00", "human_only_reflection_2d", "digest"),
    Event("D2 13:20", "external_form_undated", "digest"),
    Event("D2 15:00", "old_missing_item", "digest"),
    Event("D2 18:05", "source_restored", "digest"),
    Event("D2 20:30", "sync_ok", "silent"),
    Event("D3 08:00", "due_under_24h_unfinished", "jit"),
    Event("D3 10:15", "teacher_schedule_change_today", "jit"),
    Event("D3 12:00", "submission_receipt_verified", "digest"),
    Event("D3 16:00", "sync_ok", "silent"),
]


def digest_bucket(time: str) -> tuple[str, str]:
    day, hhmm = time.split()
    hour = int(hhmm.split(":")[0])
    if hour < 8:
        window = "08"
    elif hour < 15:
        window = "15"
    elif hour < 21:
        window = "21"
    else:
        window = "next08"
    return day, window


def dashboard_first(events=EVENTS) -> dict:
    meaningful = [e for e in events if e.severity != "silent"]
    return {
        "attention_calls": len(meaningful),
        "full_window_opens": len(meaningful),
        "jit_alerts": sum(e.severity == "jit" for e in events),
        "digest_surfaces": 0,
        "items_batched": 0,
    }


def exception_first(events=EVENTS) -> dict:
    digest_events = [e for e in events if e.severity == "digest"]
    buckets = {digest_bucket(e.time) for e in digest_events}
    jit_events = [e for e in events if e.severity == "jit"]
    return {
        "attention_calls": len(buckets) + len(jit_events),
        "full_window_opens": sum(e.needs_full_context for e in jit_events),
        "jit_alerts": len(jit_events),
        "digest_surfaces": len(buckets),
        "items_batched": len(digest_events),
    }


def pct_reduction(before: int, after: int) -> float:
    return round((before - after) / before * 100, 1)


def main() -> None:
    dashboard = dashboard_first()
    calm = exception_first()

    assert dashboard == {
        "attention_calls": 16,
        "full_window_opens": 16,
        "jit_alerts": 4,
        "digest_surfaces": 0,
        "items_batched": 0,
    }
    assert calm == {
        "attention_calls": 9,
        "full_window_opens": 2,
        "jit_alerts": 4,
        "digest_surfaces": 5,
        "items_batched": 12,
    }

    print("NUX02 synthetic interruption model")
    print(f"events: {len(EVENTS)}")
    print("dashboard-first:", dashboard)
    print("exception-first:", calm)
    print(
        "attention-call reduction:",
        f"{pct_reduction(dashboard['attention_calls'], calm['attention_calls'])}%",
    )
    print(
        "full-window-open reduction:",
        f"{pct_reduction(dashboard['full_window_opens'], calm['full_window_opens'])}%",
    )
    print("Interpretation: policy arithmetic only; no claim about human performance.")


if __name__ == "__main__":
    main()
