"""R50E Attention Lease synthetic falsification probe.

Synthetic, de-identified fixture inspired by the private Classroom reconnaissance.
This does NOT measure human cognitive load. It tests one safety invariant:

    No hidden active task may cross its latest safe start during a promised quiet lease.

Run:
    python artifacts/R50E_attention_lease_probe.py

Expected summary (2026-10-25 Asia/Manila fixture):
    baseline lease: 2026-10-25T14:24:00+08:00
    baseline violations: 0
    fixed-180m policy after revision: 1 violation
    event-driven lease break: 2026-10-25T13:05:00+08:00
    recomputed expiry: 2026-10-25T13:10:00+08:00
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from typing import Optional

TZ = ZoneInfo("Asia/Manila")
NOW = datetime(2026, 10, 25, 12, 54, tzinfo=TZ)
REVIEW_MIN = 90

@dataclass
class Task:
    name: str
    due: Optional[datetime]
    effort_min: int
    buffer_min: int
    state: str = "active"
    uncertainty: bool = False
    human_only: bool = False

    def latest_start(self):
        if self.state != "active" or self.due is None:
            return None
        return self.due - timedelta(minutes=self.effort_min + self.buffer_min)

def dt(day, hour=23, minute=59, month=10):
    return datetime(2026, month, day, hour, minute, tzinfo=TZ)

def fixture():
    return [
        Task("weekly evidence task", dt(26), 30, 60, human_only=True),
        Task("stream-only essay", dt(30), 120, 120),
        Task("handwritten reflection", dt(30), 60, 120, human_only=True),
        Task("midterm group project", datetime(2026, 11, 3, 23, 59, tzinfo=TZ), 480, 1440),
        Task("undated external-form quiz", None, 30, 60, uncertainty=True),
        Task("old closed missing item", dt(12), 30, 30, state="closed"),
        Task("completed item with stale preview", dt(10), 60, 60, state="complete"),
    ]

def attention_lease(now, tasks, review_min=REVIEW_MIN):
    next_review = now + timedelta(minutes=review_min)
    boundaries = [("scheduled review", next_review)]
    for task in tasks:
        if task.state != "active":
            continue
        latest = task.latest_start()
        if latest is not None:
            boundaries.append((task.name, latest))
        elif task.uncertainty:
            # An unknown deadline is not permission for a long quiet period.
            boundaries.append((task.name + " (unknown deadline)", next_review))
    expiry = min(moment for _, moment in boundaries)
    binding = [name for name, moment in boundaries if moment == expiry]
    return expiry, binding

def hidden_crossings(start, end, tasks):
    return [
        (task.name, task.latest_start())
        for task in tasks
        if task.state == "active"
        and task.latest_start() is not None
        and start <= task.latest_start() < end
    ]

def main():
    tasks = fixture()
    expiry, binding = attention_lease(NOW, tasks)
    baseline_violations = hidden_crossings(NOW, expiry, tasks)

    revision_time = datetime(2026, 10, 25, 13, 5, tzinfo=TZ)
    for task in tasks:
        if task.name == "stream-only essay":
            # Synthetic teacher/source revision: due suddenly moves to 13:30.
            task.due = datetime(2026, 10, 25, 13, 30, tzinfo=TZ)
            task.effort_min = 10
            task.buffer_min = 10

    fixed_end = NOW + timedelta(minutes=180)
    fixed_violations = hidden_crossings(revision_time, fixed_end, tasks)

    # Event-driven policy breaks the lease as soon as the source-change detector sees the revision.
    break_at = revision_time
    recomputed_expiry, recomputed_binding = attention_lease(break_at, tasks)

    print("baseline lease:", expiry.isoformat())
    print("baseline binding:", ", ".join(binding))
    print("baseline violations:", len(baseline_violations))
    print("fixed-180m policy after revision:", len(fixed_violations), "violation")
    if fixed_violations:
        print("  hidden option-loss:", fixed_violations[0][0], fixed_violations[0][1].isoformat())
    print("event-driven lease break:", break_at.isoformat())
    print("recomputed expiry:", recomputed_expiry.isoformat())
    print("recomputed binding:", ", ".join(recomputed_binding))

    assert expiry == datetime(2026, 10, 25, 14, 24, tzinfo=TZ)
    assert baseline_violations == []
    assert len(fixed_violations) == 1
    assert recomputed_expiry == datetime(2026, 10, 25, 13, 10, tzinfo=TZ)

if __name__ == "__main__":
    main()
