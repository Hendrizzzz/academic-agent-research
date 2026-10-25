#!/usr/bin/env python3
"""R69A prototype: explicit authority/egress gate for a student academic agent.

This is a policy prototype, not a claim about provider behavior. It turns the
R69A recommendations into executable invariants that can sit between LMS
adapters/browser automation and any model worker.
"""
from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, Iterable

class Sensitivity(str, Enum):
    PUBLIC = "public"
    SCHOOL_PRIVATE = "school_private"
    AUTH_SECRET = "auth_secret"

class Destination(str, Enum):
    LOCAL = "local"
    OPENAI_PERSONAL = "openai_personal"
    GEMINI_PERSONAL = "gemini_personal"
    GEMINI_EDU = "gemini_education"
    OTHER_REMOTE = "other_remote"

@dataclass(frozen=True)
class Route:
    destination: Destination
    remote: bool
    model_training_on_content: bool | None
    human_review_possible: bool | None

@dataclass(frozen=True)
class Request:
    sensitivity: Sensitivity
    fields: FrozenSet[str]
    route: Route
    explicit_user_consent: bool
    purpose_visible_in_ui: bool

@dataclass(frozen=True)
class Decision:
    allow: bool
    reason: str
    strip_fields: FrozenSet[str] = frozenset()

IDENTIFIERS = frozenset({
    "student_name", "student_email", "teacher_name", "teacher_email",
    "school_private_url", "classmate_name"
})

def decide(req: Request) -> Decision:
    if req.sensitivity == Sensitivity.AUTH_SECRET:
        if req.route.remote:
            return Decision(False, "Authentication secrets never leave the credential broker.")
        return Decision(True, "Keep secret local to the credential broker; do not expose it to a model.")

    if not req.route.remote:
        return Decision(True, "Local route: no third-party model transfer.")

    if req.sensitivity == Sensitivity.PUBLIC:
        return Decision(True, "Public data may use the selected remote worker.")

    if not req.explicit_user_consent or not req.purpose_visible_in_ui:
        return Decision(False, "Private school data needs explicit, contextual transfer consent.")

    # Conservative product invariant: never route private school data to a
    # provider mode that may train on it or permit routine human review.
    if req.route.model_training_on_content is not False:
        return Decision(False, "Training status is on or unknown for private school data.")
    if req.route.human_review_possible is not False:
        return Decision(False, "Human-review status is possible or unknown for private school data.")

    return Decision(
        True,
        "Remote use allowed only after contextual consent and verified no-training/no-review mode.",
        req.fields & IDENTIFIERS,
    )

BROAD_SCOPES = {
    "https://www.googleapis.com/auth/drive.readonly":
        "Broad: can read all Drive files the user can access, not just Classroom-linked files.",
    "https://www.googleapis.com/auth/drive":
        "Very broad: can see/manage Drive files.",
}
PREFERRED_CLASSROOM_READ_SCOPES = {
    "https://www.googleapis.com/auth/classroom.courses.readonly",
    "https://www.googleapis.com/auth/classroom.coursework.me.readonly",
    "https://www.googleapis.com/auth/classroom.courseworkmaterials.readonly",
    "https://www.googleapis.com/auth/classroom.announcements.readonly",
    "https://www.googleapis.com/auth/classroom.topics.readonly",
}

def audit_google_scopes(scopes: Iterable[str]) -> list[str]:
    findings = []
    for s in scopes:
        if s in BROAD_SCOPES:
            findings.append(BROAD_SCOPES[s])
    if not set(scopes) & PREFERRED_CLASSROOM_READ_SCOPES:
        findings.append("No narrow Classroom read scopes detected.")
    return findings

def _route(dest, remote, train, human):
    return Route(dest, remote, train, human)

def self_test() -> None:
    private_fields = frozenset({"assignment_text", "teacher_name", "grade"})
    tests = [
        ("cookie->remote blocked",
         Request(Sensitivity.AUTH_SECRET, frozenset({"cookie"}), _route(Destination.OPENAI_PERSONAL, True, False, False), True, True),
         False),
        ("refresh token local broker allowed",
         Request(Sensitivity.AUTH_SECRET, frozenset({"refresh_token"}), _route(Destination.LOCAL, False, False, False), False, False),
         True),
        ("private->personal training on blocked",
         Request(Sensitivity.SCHOOL_PRIVATE, private_fields, _route(Destination.OPENAI_PERSONAL, True, True, True), True, True),
         False),
        ("private->unknown provider blocked",
         Request(Sensitivity.SCHOOL_PRIVATE, private_fields, _route(Destination.OTHER_REMOTE, True, None, None), True, True),
         False),
        ("private transfer without consent blocked",
         Request(Sensitivity.SCHOOL_PRIVATE, private_fields, _route(Destination.GEMINI_EDU, True, False, False), False, True),
         False),
        ("private transfer hidden purpose blocked",
         Request(Sensitivity.SCHOOL_PRIVATE, private_fields, _route(Destination.GEMINI_EDU, True, False, False), True, False),
         False),
        ("private->verified protected route allowed + identifiers stripped",
         Request(Sensitivity.SCHOOL_PRIVATE, private_fields, _route(Destination.GEMINI_EDU, True, False, False), True, True),
         True),
        ("public->remote allowed",
         Request(Sensitivity.PUBLIC, frozenset({"paper_text"}), _route(Destination.OPENAI_PERSONAL, True, True, True), False, True),
         True),
        ("private->local allowed",
         Request(Sensitivity.SCHOOL_PRIVATE, private_fields, _route(Destination.LOCAL, False, False, False), False, False),
         True),
    ]
    for name, req, expected in tests:
        out = decide(req)
        assert out.allow is expected, (name, out)
    allowed = decide(tests[6][1])
    assert "teacher_name" in allowed.strip_fields
    scope_findings = audit_google_scopes([
        "https://www.googleapis.com/auth/classroom.courses.readonly",
        "https://www.googleapis.com/auth/classroom.coursework.me.readonly",
        "https://www.googleapis.com/auth/drive.readonly",
    ])
    assert any("all Drive files" in x for x in scope_findings)
    print(f"{len(tests) + 2} assertions passed")
    print("Scope audit:", *scope_findings, sep="\n- ")

if __name__ == "__main__":
    self_test()
