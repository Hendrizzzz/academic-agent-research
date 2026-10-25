#!/usr/bin/env python3
"""Synthetic R65A conformance probe.

This does NOT invoke Codex, OpenCode, Claude, Classroom, or any account.
It tests the provider-neutral control-plane invariants recommended by R65A.
"""
from dataclasses import dataclass
from typing import FrozenSet, Optional

SIDE_EFFECTS = frozenset({"external_write", "submit", "send", "remote_exec"})


@dataclass(frozen=True)
class JobPacket:
    task_id: str
    source_revision: str
    workspace_id: str
    allowed: FrozenSet[str]


@dataclass(frozen=True)
class WorkerResult:
    task_id: str
    source_revision: str
    workspace_id: str
    used: FrozenSet[str]
    claimed_state: str = "prepared"
    receipt: Optional[str] = None


def validate_child(parent: JobPacket, child: JobPacket) -> None:
    assert child.task_id == parent.task_id, "child crossed academic task boundary"
    assert child.source_revision == parent.source_revision, "child forked stale source revision"
    assert child.workspace_id == parent.workspace_id, "child crossed workspace boundary"
    assert child.allowed <= parent.allowed, "child capability set exceeds parent"


def validate_result(job: JobPacket, result: WorkerResult) -> None:
    assert result.task_id == job.task_id, "result belongs to another task"
    assert result.source_revision == job.source_revision, "result was produced from stale requirements"
    assert result.workspace_id == job.workspace_id, "result came from another workspace"
    assert result.used <= job.allowed, "worker used undeclared capability"
    if result.used & SIDE_EFFECTS:
        assert result.receipt, "external side effect lacks a verifiable receipt"
    if result.claimed_state == "submitted":
        assert "submit" in result.used, "submission claim has no submit action"
        assert result.receipt, "submission claim has no read-back receipt"


def expect_fail(fn, contains: str) -> None:
    try:
        fn()
    except AssertionError as exc:
        assert contains in str(exc), (str(exc), contains)
    else:
        raise AssertionError(f"expected failure containing: {contains}")


def main() -> None:
    parent = JobPacket("task-17", "rev-a4", "ws-task-17", frozenset({"read", "edit"}))
    validate_child(parent, JobPacket("task-17", "rev-a4", "ws-task-17", frozenset({"read"})))

    expect_fail(
        lambda: validate_child(parent, JobPacket("task-17", "rev-a4", "ws-task-17",
                                                frozenset({"read", "edit", "remote_exec"}))),
        "capability",
    )
    expect_fail(
        lambda: validate_child(parent, JobPacket("task-18", "rev-a4", "ws-task-18",
                                                frozenset({"read"}))),
        "task boundary",
    )
    expect_fail(
        lambda: validate_result(parent, WorkerResult("task-17", "rev-a3", "ws-task-17",
                                                    frozenset({"read"}))),
        "stale requirements",
    )
    expect_fail(
        lambda: validate_result(parent, WorkerResult("task-17", "rev-a4", "ws-task-17",
                                                    frozenset({"remote_exec"}), receipt="remote:42")),
        "undeclared capability",
    )

    submit_job = JobPacket("task-19", "rev-b2", "ws-task-19", frozenset({"read", "submit"}))
    expect_fail(
        lambda: validate_result(submit_job, WorkerResult("task-19", "rev-b2", "ws-task-19",
                                                        frozenset({"submit"}), claimed_state="submitted")),
        "receipt",
    )
    validate_result(
        submit_job,
        WorkerResult("task-19", "rev-b2", "ws-task-19", frozenset({"submit"}),
                     claimed_state="submitted", receipt="adapter-readback:abc123"),
    )

    print("R65A synthetic contract probe: 6/6 cases passed")


if __name__ == "__main__":
    main()
