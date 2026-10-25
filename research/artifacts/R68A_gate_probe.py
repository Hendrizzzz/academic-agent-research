"""R68A synthetic governance/coverage gate (no Google connection, credentials or PII).

Run: python3 R68A_gate_probe.py
Models an *application's* honest state label, not Google's server-side decisions.
"""
from dataclasses import dataclass

REQUIRED = frozenset({"courses", "coursework", "submissions", "announcements", "materials", "attachments"})

@dataclass(frozen=True)
class Evidence:
    consent: str  # approved, unconfigured, blocked, expired
    identity_matches: bool = True
    verified: frozenset[str] = REQUIRED
    pages_complete: bool = True
    student_visible_attachment: bool = True
    browser_only_comments_reviewed: bool = True
    source_conflict: bool = False


def classify(e: Evidence) -> str:
    if e.consent in {"unconfigured", "blocked"}:
        return "ADMIN_REVIEW_OR_NATIVE_FALLBACK"
    if e.consent != "approved":
        return "RECONNECT_OR_NATIVE_FALLBACK"
    if not e.identity_matches:
        return "WRONG_IDENTITY_STOP"
    if not REQUIRED.issubset(e.verified) or not e.pages_complete or not e.student_visible_attachment:
        return "PARTIAL_COVERAGE"
    if not e.browser_only_comments_reviewed:
        return "COMMENTS_UNCHECKED"
    if e.source_conflict:
        return "CONFLICT_REVIEW"
    return "COMPLETE_FOR_DECLARED_CHANNELS_ONLY"


def api_submission_action_allowed(associated_with_developer: bool, student_owns_submission: bool,
                                  write_scope_granted: bool, approval: bool) -> bool:
    """Conservative local gate; even True is not proof server would authorize it."""
    return all((associated_with_developer, student_owns_submission,
                write_scope_granted, approval))


def run_tests() -> None:
    scenarios = {
        "consented_and_all_declared_channels": (Evidence("approved"), "COMPLETE_FOR_DECLARED_CHANNELS_ONLY"),
        "school_unconfigured": (Evidence("unconfigured"), "ADMIN_REVIEW_OR_NATIVE_FALLBACK"),
        "school_blocked": (Evidence("blocked"), "ADMIN_REVIEW_OR_NATIVE_FALLBACK"),
        "token_expired": (Evidence("expired"), "RECONNECT_OR_NATIVE_FALLBACK"),
        "wrong_google_profile": (Evidence("approved", identity_matches=False), "WRONG_IDENTITY_STOP"),
        "missing_last_page": (Evidence("approved", pages_complete=False), "PARTIAL_COVERAGE"),
        "drive_view_browser_only": (Evidence("approved", student_visible_attachment=False), "PARTIAL_COVERAGE"),
        "comments_not_checked": (Evidence("approved", browser_only_comments_reviewed=False), "COMMENTS_UNCHECKED"),
        "conflicting_submission_states": (Evidence("approved", source_conflict=True), "CONFLICT_REVIEW"),
        "announcements_scope_missing": (Evidence("approved", verified=REQUIRED - {"announcements"}), "PARTIAL_COVERAGE"),
    }
    for name, (case, expected) in scenarios.items():
        observed = classify(case)
        assert observed == expected, (name, observed, expected)
        print(f"PASS {name}: {observed}")
    # Teacher-created item / unrelated developer project: never promise API submission.
    for associated, owner, scope, approval in ((False, True, True, True),
                                               (True, False, True, True),
                                               (True, True, False, True),
                                               (True, True, True, False)):
        assert not api_submission_action_allowed(associated, owner, scope, approval)
    assert api_submission_action_allowed(True, True, True, True)
    print("PASS 5 local submission gate checks; server success NOT tested")
    print(f"SUMMARY {len(scenarios)} coverage fixtures + 5 action-gate checks passed (synthetic)")

if __name__ == "__main__":
    run_tests()
