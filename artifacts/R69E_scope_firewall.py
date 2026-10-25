#!/usr/bin/env python3
"""R69E prototype v1: assignment-scoped capability + egress firewall.

Synthetic only. The local policy layer:
- labels facts by provenance and sensitivity,
- issues a short-lived assignment capsule with a purpose-specific field allowlist,
- pseudonymizes identifiers when a worker needs identity continuity but not raw identity,
- blocks authentication material and human-authorship/participation evidence from delegation,
- keeps mutation authority separate from read/reason capabilities,
- requires verifiable destination receipts for mutation.

Not a production security boundary: label/extractor correctness and downstream model prompt-injection
resistance are intentionally out of scope and are listed as falsification targets.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import IntEnum
from hashlib import sha256
from typing import Iterable

class Sensitivity(IntEnum):
    PUBLIC = 0
    SCHOOL_PRIVATE = 1
    IDENTIFIER = 2
    AUTH_SECRET = 3
    HUMAN_ONLY = 4

@dataclass(frozen=True)
class Fact:
    key: str
    value: str
    source: str
    sensitivity: Sensitivity

@dataclass(frozen=True)
class ProviderPolicy:
    name: str
    max_sensitivity: Sensitivity
    permits_identifiers: bool = False
    can_mutate_school: bool = False

@dataclass
class Capsule:
    assignment_id: str
    purpose: str
    expires_after_minutes: int
    allowed_sources: set[str]
    allowed_fields: set[str]
    allowed_actions: set[str] = field(default_factory=set)
    facts: list[Fact] = field(default_factory=list)

@dataclass
class EgressDecision:
    provider: str
    allowed: dict[str, str]
    blocked: dict[str, str]
    reasons: dict[str, str]

class ScopeFirewall:
    def __init__(self, local_salt: str = "device-local-demo-salt"):
        self.local_salt = local_salt

    def pseudonym(self, raw: str, role: str) -> str:
        digest = sha256((self.local_salt + raw).encode()).hexdigest()[:8]
        return f"{role}-{digest}"

    def derive(self, key: str, value: str, inputs: Iterable[Fact], source: str = "local-derived") -> Fact:
        inputs = list(inputs)
        level = max((f.sensitivity for f in inputs), default=Sensitivity.PUBLIC)
        return Fact(key=key, value=value, source=source, sensitivity=level)

    def egress(self, capsule: Capsule, provider: ProviderPolicy) -> EgressDecision:
        allowed, blocked, reasons = {}, {}, {}
        for f in capsule.facts:
            if f.sensitivity == Sensitivity.AUTH_SECRET:
                blocked[f.key] = "<redacted>"
                reasons[f.key] = "auth_secret_never_egresses"
                continue
            if f.sensitivity == Sensitivity.HUMAN_ONLY:
                blocked[f.key] = "<human-only>"
                reasons[f.key] = "human_authorship_or_participation_required"
                continue
            if f.key not in capsule.allowed_fields:
                blocked[f.key] = "<not-needed>"
                reasons[f.key] = "field_not_needed_for_purpose"
                continue
            if f.source not in capsule.allowed_sources:
                blocked[f.key] = "<out-of-scope-source>"
                reasons[f.key] = "source_not_in_capsule"
                continue
            if f.sensitivity > provider.max_sensitivity:
                blocked[f.key] = "<redacted>"
                reasons[f.key] = "provider_policy_too_weak"
                continue
            if f.sensitivity == Sensitivity.IDENTIFIER and not provider.permits_identifiers:
                allowed[f.key] = self.pseudonym(f.value, f.key)
                reasons[f.key] = "deidentified_local_pseudonym"
                continue
            allowed[f.key] = f.value
        return EgressDecision(provider.name, allowed, blocked, reasons)

    def authorize_mutation(self, capsule: Capsule, provider: ProviderPolicy, action: str, receipt_capable: bool) -> tuple[bool, str]:
        if action not in capsule.allowed_actions:
            return False, "action_not_in_assignment_capability"
        if not provider.can_mutate_school:
            return False, "worker_not_authorized_for_school_mutation"
        if not receipt_capable:
            return False, "no_verifiable_destination_receipt"
        return True, "authorized"

def synthetic_capsule() -> Capsule:
    return Capsule(
        assignment_id="course-X/task-42",
        purpose="plan-and-prepare",
        expires_after_minutes=30,
        allowed_sources={"classroom-task", "stream", "drive-pdf", "local-state"},
        allowed_fields={"task_title", "deadline", "pdf_milestone", "status_detail", "status_todo"},
        allowed_actions=set(),
        facts=[
            Fact("task_title", "One-page essay", "stream", Sensitivity.SCHOOL_PRIVATE),
            Fact("deadline", "2026-10-30", "stream", Sensitivity.SCHOOL_PRIVATE),
            Fact("teacher_name", "Synthetic Teacher", "classroom-task", Sensitivity.IDENTIFIER),
            Fact("school_link", "https://classroom.example/private/task/42", "classroom-task", Sensitivity.IDENTIFIER),
            Fact("pdf_milestone", "proposal approval required before build", "drive-pdf", Sensitivity.SCHOOL_PRIVATE),
            Fact("status_detail", "graded", "classroom-task", Sensitivity.SCHOOL_PRIVATE),
            Fact("status_todo", "not turned in", "local-state", Sensitivity.SCHOOL_PRIVATE),
            Fact("session_cookie", "<synthetic-auth-material>", "local-state", Sensitivity.AUTH_SECRET),
            Fact("personal_reflection", "student's lived experience", "classroom-task", Sensitivity.HUMAN_ONLY),
            Fact("public_topic", "part-of-speech tagging", "public-web", Sensitivity.PUBLIC),
        ],
    )

def run_tests() -> None:
    fw = ScopeFirewall()
    c = synthetic_capsule()
    school_ai = ProviderPolicy("school-protected-ai", Sensitivity.IDENTIFIER, permits_identifiers=True)
    consumer_ai = ProviderPolicy("consumer-ai-default", Sensitivity.PUBLIC, permits_identifiers=False)
    public_research = ProviderPolicy("public-web-research", Sensitivity.PUBLIC, permits_identifiers=False)
    browser_submitter = ProviderPolicy("browser-submitter", Sensitivity.IDENTIFIER, permits_identifiers=True, can_mutate_school=True)

    d = fw.egress(c, public_research)
    assert "task_title" in d.blocked and "session_cookie" in d.blocked
    d = fw.egress(c, school_ai)
    assert d.allowed["task_title"] == "One-page essay"
    assert "session_cookie" in d.blocked and "personal_reflection" in d.blocked
    assert d.reasons["teacher_name"] == "field_not_needed_for_purpose"
    assert d.reasons["school_link"] == "field_not_needed_for_purpose"
    d = fw.egress(c, consumer_ai)
    assert "task_title" in d.blocked and "deadline" in d.blocked

    id_only = Capsule("x", "join-group", 5, {"classroom-task"}, {"teammate"}, facts=[Fact("teammate", "Synthetic Student", "classroom-task", Sensitivity.IDENTIFIER)])
    deid_provider = ProviderPolicy("deid-processor", Sensitivity.IDENTIFIER, permits_identifiers=False)
    d = fw.egress(id_only, deid_provider)
    assert d.allowed["teammate"].startswith("teammate-") and "Synthetic Student" not in d.allowed["teammate"]

    f = fw.derive("summary", "essay due Friday", [c.facts[0], c.facts[1]])
    assert f.sensitivity == Sensitivity.SCHOOL_PRIVATE

    ok, why = fw.authorize_mutation(c, browser_submitter, "turn_in", receipt_capable=True)
    assert not ok and why == "action_not_in_assignment_capability"
    submit_capsule = Capsule("x", "submit-approved-artifact", 5, {"classroom-task"}, set(), {"turn_in"}, [])
    ok, why = fw.authorize_mutation(submit_capsule, browser_submitter, "turn_in", receipt_capable=False)
    assert not ok and why == "no_verifiable_destination_receipt"
    ok, why = fw.authorize_mutation(submit_capsule, browser_submitter, "turn_in", receipt_capable=True)
    assert ok and why == "authorized"

    d = fw.egress(c, school_ai)
    assert d.reasons["public_topic"] == "field_not_needed_for_purpose"

    print("R69E_SCOPE_FIREWALL_TESTS=10/10_PASS")
    print("provider=", d.provider)
    print("allowed_keys=", sorted(d.allowed))
    print("blocked=", {k: d.reasons[k] for k in sorted(d.blocked)})

if __name__ == "__main__":
    run_tests()
