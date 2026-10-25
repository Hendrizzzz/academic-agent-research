#!/usr/bin/env python3
"""
R49C first-run onboarding technology tournament.

This is a deterministic capability/permission comparison, not a live LMS benchmark.
It encodes only claims checked on 2026-10-25 from the evidence appendix and flags
architectures that violate first-run constraints.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Design:
    name: str
    setup: str
    background: bool
    school_admin_dependency: str
    first_run_write_scope: bool
    automates_default_browser_profile: bool
    ai_extra_cash_required: bool
    hidden_channel_coverage: str
    portability: str
    maintenance: str

DESIGNS = [
    Design("Native Gemini @Classroom", "very low", False, "possible/required", False, False, False,
           "documented: recent assignments + announcements; attachments/comments not documented exhaustive",
           "Google Classroom only", "vendor"),
    Design("Classroom API local desktop", "medium-high", True, "possible", False, False, False,
           "coursework/announcements/material metadata; attachment bodies and comments need more paths",
           "low", "medium"),
    Design("Fork existing OSS DOM extension", "low-medium", False, "none for browser-visible pages", False, False, False,
           "whatever is rendered/implemented; current OSS examples are narrow and DOM-fragile",
           "medium", "high"),
    Design("Minimal activeTab sidecar + local SQLite", "low", False, "none for user-opened pages", False, False, False,
           "rendered page on explicit capture; incomplete until visited",
           "high", "medium"),
    Design("Persistent browser automation on dedicated profile", "high", True, "none for browser-visible pages", False, False, False,
           "broad if navigation succeeds; UI changes/auth/profile locks are failure modes",
           "high", "high"),
    Design("API-first cross-LMS universal connector", "very high", True, "often", False, False, False,
           "varies by LMS; admin/app registration gates differ materially",
           "high in theory", "very high"),
]

def violations(d: Design):
    issues = []
    if d.first_run_write_scope:
        issues.append("requests write permission on first run")
    if d.automates_default_browser_profile:
        issues.append("automates the user's default browser profile")
    if d.ai_extra_cash_required:
        issues.append("requires new AI spend")
    return issues

def recommend():
    # R49C policy: lowest setup that remains truthful about incomplete coverage.
    for d in DESIGNS:
        if d.name.startswith("Minimal activeTab"):
            return d

def main():
    print("R49C technology tournament (checked 2026-10-25)")
    print("=" * 72)
    for d in DESIGNS:
        status = "PASS" if not violations(d) else "FAIL"
        print(f"\n{status}: {d.name}")
        print(f"  setup={d.setup}; background={d.background}; admin={d.school_admin_dependency}")
        print(f"  hidden-channel coverage={d.hidden_channel_coverage}")
        print(f"  portability={d.portability}; maintenance={d.maintenance}")
        for issue in violations(d):
            print(f"  violation: {issue}")
    r = recommend()
    print("\nRecommended first-run default:")
    print(f"  {r.name}")
    print("  Rationale: zero-write, no default-profile automation, no mandatory new AI spend,")
    print("  and it can degrade honestly to explicit per-source coverage receipts.")
    print("\nKill switch / disconfirmation test:")
    print("  Prefer API/native instead if a 14-day blinded comparison gets >=95% consequential")
    print("  obligation recall across formal cards, announcements, comments and attachment milestones,")
    print("  with <=3 minutes first-run setup, no new spend, and no admin/reauth failure; reject")
    print("  activeTab default if it misses >=10% of consequential obligations or needs >2 captures/day.")

if __name__ == "__main__":
    main()
