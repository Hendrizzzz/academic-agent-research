#!/usr/bin/env python3
"""R40C synthetic probe for conservative coursework identity resolution.

Dependency-free Python 3.11+. It tests the proposed rule: preserve source-native
records and provenance; only bind across channels on explicit stable evidence;
never destructively merge on title/date similarity alone.
"""
from __future__ import annotations

from dataclasses import dataclass
from collections import defaultdict
import json
import re


@dataclass(frozen=True)
class Record:
    provider: str
    account: str
    course: str
    kind: str
    native_id: str
    title: str
    due: str | None = None
    status: str | None = None
    observed_at: str = "2026-10-25T12:00:00+08:00"
    explicit_task_ref: str | None = None
    relation: str | None = None
    external_id: str | None = None

    @property
    def source_key(self) -> str:
        return f"{self.provider}:{self.account}:{self.course}:{self.kind}:{self.native_id}"


def norm_title(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w]+", " ", value.lower())).strip()


class IdentityGraph:
    def __init__(self) -> None:
        self.observations = defaultdict(list)
        self.task_nodes: dict[str, Record] = {}
        self.edges: list[dict] = []
        self.claims = defaultdict(lambda: defaultdict(list))
        self.external_index: dict[tuple[str, str, str], str] = {}

    def ingest(self, r: Record) -> str:
        self.observations[r.source_key].append(r)

        if r.kind == "task":
            task_id = f"task::{r.source_key}"
            self.task_nodes.setdefault(task_id, r)
            self._claim(task_id, "due", r.due, r)
            self._claim(task_id, "status", r.status, r)
            if r.external_id:
                self.external_index[(r.provider, r.course, r.external_id)] = task_id
            return task_id

        target = None
        if r.explicit_task_ref:
            candidate = (
                f"task::{r.provider}:{r.account}:{r.course}:task:{r.explicit_task_ref}"
            )
            if candidate in self.task_nodes:
                target = candidate
        if target is None and r.external_id:
            target = self.external_index.get((r.provider, r.course, r.external_id))

        if target:
            rel = r.relation or {
                "announcement": "announces",
                "preview": "projects_status",
                "milestone": "milestone_of",
                "submission_evidence": "submission_evidence_for",
            }.get(r.kind, "related_to")
            self.edges.append({"from": r.source_key, "to": target, "type": rel})
            if r.kind == "preview":
                self._claim(target, "status", r.status, r)
            return target

        # Fuzzy similarity is review evidence, never an irreversible union.
        for task_id, task in self.task_nodes.items():
            if (
                task.provider == r.provider
                and task.course == r.course
                and norm_title(task.title) == norm_title(r.title)
                and (not r.due or not task.due or r.due == task.due)
            ):
                self.edges.append(
                    {"from": r.source_key, "to": task_id, "type": "candidate_same_as"}
                )
        return r.source_key

    def _claim(self, task_id: str, field: str, value: str | None, r: Record) -> None:
        if value is not None:
            self.claims[task_id][field].append(
                {"value": value, "source": r.source_key, "observed_at": r.observed_at}
            )

    def conflicts(self, task_id: str, field: str) -> list[str]:
        values = [x["value"] for x in self.claims[task_id][field]]
        return sorted(set(values)) if len(set(values)) > 1 else []

    def summary(self) -> dict:
        conflicts = {}
        for task_id, fields in self.claims.items():
            found = {
                field: self.conflicts(task_id, field)
                for field in fields
                if self.conflicts(task_id, field)
            }
            if found:
                conflicts[task_id] = found
        return {
            "source_objects": len(self.observations),
            "task_nodes": len(self.task_nodes),
            "edges": self.edges,
            "conflicts": conflicts,
        }


def fixture() -> list[Record]:
    return [
        Record("classroom", "student", "CS-A", "task", "cw-42", "Midterm Project",
               due="2026-11-03T23:59:00+08:00", status="ASSIGNED",
               external_id="classroom://course/CS-A/coursework/cw-42"),
        Record("classroom", "student", "CS-A", "task", "cw-42", "Midterm Project",
               due="2026-11-03T23:59:00+08:00", status="ASSIGNED",
               observed_at="2026-10-25T12:30:00+08:00",
               external_id="classroom://course/CS-A/coursework/cw-42"),
        Record("classroom", "student", "CS-A", "announcement", "ann-9",
               "Midterm Project update", explicit_task_ref="cw-42",
               relation="announces"),
        Record("classroom", "student", "CS-A", "milestone", "pdf-final#proposal",
               "Submit three ranked proposals", due="2026-11-06",
               explicit_task_ref="cw-42", relation="milestone_of"),
        Record("classroom", "student", "CS-B", "task", "exam-7",
               "Prelim Examination", status="RETURNED"),
        Record("classroom", "student", "CS-B", "preview", "todo-exam-7",
               "Prelim Examination", status="NOT_TURNED_IN",
               explicit_task_ref="exam-7", relation="projects_status"),
        Record("classroom", "student", "CS-C", "task", "group-slides",
               "Group Presentation", status="TURNED_IN"),
        Record("classroom", "student", "CS-C", "submission_evidence", "receipt-1",
               "Teammate uploaded shared PDF", explicit_task_ref="group-slides",
               relation="submission_evidence_for"),
        Record("classroom", "student", "CS-D", "task", "journal-10",
               "Journal #10", due="2026-10-30", status="ASSIGNED"),
        Record("classroom", "student", "CS-E", "task", "journal-10b",
               "Journal #10", due="2026-10-30", status="ASSIGNED"),
        Record("classroom", "student", "CS-A", "announcement", "ann-10",
               "Midterm Project", due="2026-11-03T23:59:00+08:00"),
    ]


def run_checks() -> dict:
    g = IdentityGraph()
    for item in fixture():
        g.ingest(item)

    assert len(g.observations["classroom:student:CS-A:task:cw-42"]) == 2
    assert len(g.task_nodes) == 5
    assert any(e["type"] == "milestone_of" for e in g.edges)
    exam = "task::classroom:student:CS-B:task:exam-7"
    assert g.conflicts(exam, "status") == ["NOT_TURNED_IN", "RETURNED"]
    assert any(e["type"] == "submission_evidence_for" for e in g.edges)
    assert len([k for k in g.task_nodes if "CS-D" in k or "CS-E" in k]) == 2
    assert any(
        e["type"] == "candidate_same_as" and "ann-10" in e["from"]
        for e in g.edges
    )

    result = g.summary()
    result.update({"checks": 7, "result": "PASS"})
    return result


if __name__ == "__main__":
    print(json.dumps(run_checks(), indent=2, sort_keys=True))
