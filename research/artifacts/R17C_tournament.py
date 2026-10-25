#!/usr/bin/env python3
"""
R17C orchestration tournament.

This is a transparent engineering decision aid, not a user-study result.
Scores are ordinal hypotheses (0..3) chosen from the R17C evidence and can be
edited. The router encodes the proposed escalation rule so it can be regression
tested against academic task shapes.

Run:
    python R17C_tournament.py
    python R17C_tournament.py --json
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict

CRITERIA_WEIGHTS = {
    "coverage": 5,
    "truthfulness": 5,
    "maintenance": 4,
    "zero_cost": 4,
    "portability": 3,
    "artifact_power": 3,
    "autonomy": 2,
}

DESIGNS = {
    "zero_build": {
        "label": "Zero-build: native LMS + manual ChatGPT/Antigravity",
        "coverage": 1, "truthfulness": 1, "maintenance": 3, "zero_cost": 3,
        "portability": 3, "artifact_power": 2, "autonomy": 0,
    },
    "oss_reuse": {
        "label": "OSS reuse: LMS MCP adapters + OpenCode/Codex",
        "coverage": 2, "truthfulness": 2, "maintenance": 2, "zero_cost": 3,
        "portability": 3, "artifact_power": 3, "autonomy": 2,
    },
    "small_local": {
        "label": "Small local: deterministic ingest + SQLite + one strong model",
        "coverage": 3, "truthfulness": 3, "maintenance": 3, "zero_cost": 3,
        "portability": 3, "artifact_power": 3, "autonomy": 2,
    },
    "adaptive": {
        "label": "Adaptive escalation: small local core + bounded parallel workers",
        "coverage": 3, "truthfulness": 3, "maintenance": 2, "zero_cost": 2,
        "portability": 2, "artifact_power": 3, "autonomy": 3,
    },
    "swarm": {
        "label": "Always-on multi-agent swarm",
        "coverage": 2, "truthfulness": 1, "maintenance": 0, "zero_cost": 1,
        "portability": 1, "artifact_power": 3, "autonomy": 3,
    },
    "clipper": {
        "label": "Radical: browser evidence clipper + source-coverage ledger",
        "coverage": 2, "truthfulness": 3, "maintenance": 3, "zero_cost": 3,
        "portability": 2, "artifact_power": 1, "autonomy": 1,
    },
}

@dataclass(frozen=True)
class Task:
    name: str
    parallelizable: bool
    shared_context: str      # low | medium | high
    tool_count: int
    irreversible: bool = False
    deterministic_possible: bool = False
    breadth_research: bool = False

TASKS = [
    Task("scan LMS channels for changed work", True, "low", 4,
         deterministic_possible=True),
    Task("interpret one assignment + amendments", False, "high", 3),
    Task("research a broad unfamiliar topic", True, "low", 5,
         breadth_research=True),
    Task("build a rubric-constrained deliverable", False, "high", 6),
    Task("maintain long-term project dependencies", False, "high", 2,
         deterministic_possible=True),
    Task("submit/turn in final work", False, "high", 2, irreversible=True),
]

def score_design(d: dict) -> int:
    return sum(d[k] * CRITERIA_WEIGHTS[k] for k in CRITERIA_WEIGHTS)

def route(task: Task) -> str:
    # Safety/correctness gates dominate autonomy.
    if task.irreversible:
        return "deterministic_action_with_explicit_approval_and_readback"
    if task.deterministic_possible:
        return "deterministic_pipeline_then_single_model_if_needed"

    # Escalate only when work decomposes into genuinely independent searches.
    if (task.parallelizable and task.breadth_research
            and task.shared_context == "low" and task.tool_count <= 8):
        return "bounded_parallel_workers_then_single_synthesizer"

    # Shared-context or sequential tasks stay within one reasoning stream.
    return "single_strong_model_with_durable_state_and_verifiers"

def validate() -> None:
    expected = {
        "scan LMS channels for changed work":
            "deterministic_pipeline_then_single_model_if_needed",
        "interpret one assignment + amendments":
            "single_strong_model_with_durable_state_and_verifiers",
        "research a broad unfamiliar topic":
            "bounded_parallel_workers_then_single_synthesizer",
        "build a rubric-constrained deliverable":
            "single_strong_model_with_durable_state_and_verifiers",
        "maintain long-term project dependencies":
            "deterministic_pipeline_then_single_model_if_needed",
        "submit/turn in final work":
            "deterministic_action_with_explicit_approval_and_readback",
    }
    got = {t.name: route(t) for t in TASKS}
    assert got == expected, (got, expected)

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    validate()

    ranking = sorted(
        (
            {"id": key, "label": d["label"], "score": score_design(d)}
            for key, d in DESIGNS.items()
        ),
        key=lambda x: (-x["score"], x["id"]),
    )
    routes = [
        {"task": t.name, "route": route(t), "features": asdict(t)}
        for t in TASKS
    ]
    out = {"weights": CRITERIA_WEIGHTS, "ranking": ranking, "routes": routes}

    if args.json:
        print(json.dumps(out, indent=2))
        return

    print("R17C design ranking (ordinal assumptions, not measured outcomes)")
    for i, row in enumerate(ranking, 1):
        print(f"{i}. {row['score']:>3}  {row['label']}")
    print("\nEscalation-gate regression cases")
    for row in routes:
        print(f"- {row['task']}: {row['route']}")
    print("\nPASS: routing assertions")

if __name__ == "__main__":
    main()
