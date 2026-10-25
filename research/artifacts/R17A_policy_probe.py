from dataclasses import dataclass
from typing import Literal
import json

Mode = Literal["deterministic", "single_agent", "specialist", "parallel_workers"]

@dataclass(frozen=True)
class Case:
    name: str
    source_reconciliation: bool = False
    parallelizable: bool = False
    context_separable: bool = False
    capability_required: str | None = None
    provider_state: str = "available"  # available | quota | unavailable
    external_action: bool = False


def route(c: Case) -> dict:
    # Acquisition/state reconciliation is deterministic by default.
    if c.source_reconciliation:
        mode: Mode = "deterministic"
    elif c.capability_required:
        mode = "specialist"
    elif c.parallelizable and c.context_separable:
        mode = "parallel_workers"
    else:
        mode = "single_agent"

    # Provider failover is reactive to an observed state, never speculative.
    provider = "primary" if c.provider_state == "available" else "approved_zero_cost_fallback"
    return {
        "mode": mode,
        "provider": provider,
        "require_receipt": c.external_action,
        "requires_shared_state": True,
    }


CASES = [
    (Case("formal_card_reconcile", source_reconciliation=True), "deterministic"),
    (Case("stream_only_obligation", source_reconciliation=True), "deterministic"),
    (Case("pdf_future_milestone", source_reconciliation=True), "deterministic"),
    (Case("conflicting_status", source_reconciliation=True), "deterministic"),
    (Case("sequential_assignment_reasoning"), "single_agent"),
    (Case("independent_web_research", parallelizable=True, context_separable=True), "parallel_workers"),
    (Case("research_with_shared_dependency", parallelizable=True, context_separable=False), "single_agent"),
    (Case("spreadsheet_renderer_check", capability_required="spreadsheet"), "specialist"),
    (Case("image_deliverable", capability_required="image"), "specialist"),
    (Case("quota_failure", provider_state="quota"), "single_agent"),
    (Case("source_403", source_reconciliation=True), "deterministic"),
    (Case("authorized_submission", external_action=True), "single_agent"),
]

checks = []
for case, expected_mode in CASES:
    decision = route(case)
    checks.append({
        "case": case.name,
        "expected_mode": expected_mode,
        "actual_mode": decision["mode"],
        "pass": decision["mode"] == expected_mode,
    })

checks.append({
    "case": "quota_triggers_zero_cost_fallback",
    "expected_provider": "approved_zero_cost_fallback",
    "actual_provider": route(Case("quota", provider_state="quota"))["provider"],
    "pass": route(Case("quota", provider_state="quota"))["provider"] == "approved_zero_cost_fallback",
})
checks.append({
    "case": "available_does_not_route_away",
    "expected_provider": "primary",
    "actual_provider": route(Case("ok"))["provider"],
    "pass": route(Case("ok"))["provider"] == "primary",
})
checks.append({
    "case": "external_action_requires_receipt",
    "expected_receipt": True,
    "actual_receipt": route(Case("submit", external_action=True))["require_receipt"],
    "pass": route(Case("submit", external_action=True))["require_receipt"] is True,
})

result = {
    "probe": "R17A adaptive-orchestration policy probe",
    "date": "2026-10-25",
    "scope": "Deterministic policy implementation only; not a model-quality or user-study benchmark.",
    "passed": sum(1 for x in checks if x["pass"]),
    "total": len(checks),
    "checks": checks,
}
print(json.dumps(result, indent=2))
assert result["passed"] == result["total"]
