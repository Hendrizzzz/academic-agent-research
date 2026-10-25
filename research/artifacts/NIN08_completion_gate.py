#!/usr/bin/env python3
"""NIN08 prototype B: local closed-loop coursework completion gate.

Models coursework as a three-way reconciliation:
1) obligation evidence (what was assigned),
2) artifact evidence (what the student prepared),
3) receipt evidence (what the school system acknowledged).
It never uploads, submits, edits, or grades schoolwork.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import argparse, json


@dataclass(frozen=True)
class Evidence:
    assignment_id: str
    obligation_present: bool
    artifact_present: bool
    receipt_present: bool
    required_checks: dict[str, bool]
    source_confidence: float = 1.0
    manual_override_reason: str | None = None


def evaluate(e: Evidence) -> dict:
    failures = []
    if not e.obligation_present:
        failures.append("missing_obligation_evidence")
    if not e.artifact_present:
        failures.append("missing_artifact")
    if not e.receipt_present:
        failures.append("missing_submission_receipt")
    failures.extend(
        f"check_failed:{name}" for name, passed in e.required_checks.items() if not passed
    )
    if e.source_confidence < 0.6:
        failures.append("low_source_confidence")

    if not e.obligation_present:
        state = "UNVERIFIED"
    elif e.artifact_present and not e.receipt_present:
        state = "SUBMITTED_UNCONFIRMED"
    elif not failures:
        state = "CLOSED"
    elif e.manual_override_reason:
        state = "CLOSED_WITH_OVERRIDE"
    else:
        state = "EXCEPTION"

    return {
        **asdict(e),
        "state": state,
        "failures": failures,
        "can_close": state in {"CLOSED", "CLOSED_WITH_OVERRIDE"},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("json_file", help="JSON object describing one assignment's evidence")
    args = ap.parse_args()
    with open(args.json_file, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    print(json.dumps(evaluate(Evidence(**raw)), indent=2))


if __name__ == "__main__":
    main()
