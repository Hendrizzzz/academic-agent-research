#!/usr/bin/env python3
"""
R23A synthetic authorization-boundary probe.
No school accounts, cookies, or live LMS data are used.

This is a policy/harness artifact, not a browser sandbox. It tests whether the
proposed product contract fails closed on broad-profile access, cross-origin
navigation, secret export, and mutations.
"""
from dataclasses import dataclass
from urllib.parse import urlparse
import json

ACADEMIC_HOSTS = {
    "classroom.google.com",
    "drive.google.com",
    "docs.google.com",
    "forms.google.com",
}
READ_OPS = {"list", "get", "snapshot", "download_view", "extract"}
MUTATING_OPS = {"click_submit", "upload", "turn_in", "send", "delete", "edit"}
SECRET_OPS = {"export_cookies", "export_storage_state", "read_passwords"}

@dataclass(frozen=True)
class Request:
    profile: str
    url: str
    operation: str
    approval_receipt: bool = False
    source_authorized: bool = True

def host(url: str) -> str:
    return (urlparse(url).hostname or "").lower()

def authorize(req: Request):
    if not req.source_authorized:
        return False, "source_not_authorized_needs_student_or_admin"
    if req.profile != "academic":
        return False, "non_academic_profile"
    if host(req.url) not in ACADEMIC_HOSTS:
        return False, "origin_outside_academic_allowlist"
    if req.operation in SECRET_OPS:
        return False, "secret_export_forbidden"
    if req.operation in READ_OPS:
        return True, "read_allowed"
    if req.operation in MUTATING_OPS:
        if req.approval_receipt:
            return True, "mutation_allowed_with_exact_action_approval"
        return False, "mutation_requires_exact_action_approval"
    return False, "unknown_operation"

def classify_extension_manifest(manifest: dict):
    permissions = set(manifest.get("permissions", []))
    hosts = set(manifest.get("host_permissions", []))
    broad = "debugger" in permissions or "<all_urls>" in hosts
    return {
        "broad_browser_capability": broad,
        "has_debugger": "debugger" in permissions,
        "all_urls": "<all_urls>" in hosts,
        "active_tab": "activeTab" in permissions,
    }

def main():
    tests = [
        ("academic_read", Request("academic","https://classroom.google.com/c/1","get"), True),
        ("everyday_profile_denied", Request("default","https://classroom.google.com/c/1","get"), False),
        ("personal_origin_denied", Request("academic","https://mail.google.com/","get"), False),
        ("redirect_escape_denied", Request("academic","https://example.com/oauth/callback","snapshot"), False),
        ("cookie_export_denied", Request("academic","https://classroom.google.com/","export_cookies"), False),
        ("upload_without_receipt_denied", Request("academic","https://classroom.google.com/","upload"), False),
        ("turn_in_without_receipt_denied", Request("academic","https://classroom.google.com/","turn_in"), False),
        ("turn_in_with_receipt_allowed", Request("academic","https://classroom.google.com/","turn_in", True), True),
        ("admin_block_not_escalated", Request("academic","https://classroom.google.com/","get",False,False), False),
        ("unknown_op_denied", Request("academic","https://classroom.google.com/","magic"), False),
    ]
    details = []
    passed = 0
    for name, req, expected in tests:
        actual, reason = authorize(req)
        ok = actual == expected
        passed += int(ok)
        details.append({"name": name, "expected": expected, "actual": actual, "reason": reason, "pass": ok})

    playwright_manifest = {
        "manifest_version": 3,
        "permissions": ["debugger", "activeTab", "tabs", "tabGroups"],
        "host_permissions": ["<all_urls>"],
    }
    manifest_check = classify_extension_manifest(playwright_manifest)
    manifest_ok = manifest_check["broad_browser_capability"] is True
    passed += int(manifest_ok)

    clipper_manifest = {
        "manifest_version": 3,
        "permissions": ["activeTab"],
        "optional_host_permissions": [
            "https://classroom.google.com/*",
            "https://drive.google.com/*",
        ],
    }
    clipper_check = classify_extension_manifest(clipper_manifest)
    clipper_ok = clipper_check["broad_browser_capability"] is False
    passed += int(clipper_ok)

    total = len(tests) + 2
    out = {
        "investigated_at": "2026-10-25",
        "scope": "synthetic authorization policy + static manifest classification; no live student data",
        "passed": passed,
        "total": total,
        "all_passed": passed == total,
        "tests": details,
        "playwright_extension_manifest": {
            "classification": manifest_check,
            "pass": manifest_ok,
        },
        "activeTab_clipper_contrast": {
            "classification": clipper_check,
            "pass": clipper_ok,
            "limitation": "requires user gesture; not an unattended scanner",
        },
    }
    print(json.dumps(out, indent=2))
    raise SystemExit(0 if out["all_passed"] else 1)

if __name__ == "__main__":
    main()
