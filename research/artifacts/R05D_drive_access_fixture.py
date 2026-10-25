#!/usr/bin/env python3
"""R05D synthetic drive-access decision fixture.

No network access. It tests product classification rules for Classroom-linked
Drive attachments without storing student data or real file IDs.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Probe:
    name: str
    api_status: int
    api_reason: str = ""
    browser_status: str = "unknown"  # readable | denied | missing | unknown
    resource_key: bool = False
    supports_all_drives: bool = True
    same_principal_verified: bool = False
    text_chars: Optional[int] = None
    image_pages: Optional[int] = None


def classify(p: Probe):
    """Return (access_state, next_step, needs_ocr, safe_to_claim_clear)."""
    if p.api_status == 200:
        access = "api-readable"
        next_step = "extract"
    elif p.api_status == 401:
        access = "connector-auth-failed"
        next_step = "reauth"
    elif p.api_status == 403 and p.api_reason == "domainPolicy":
        access = "api-blocked-by-admin"
        next_step = (
            "browser-fallback"
            if p.browser_status == "readable"
            else "admin-or-owner-resolution"
        )
    elif p.api_status == 404:
        # Google Drive documents 404/notFound as ambiguous between
        # inaccessible and nonexistent. Never label it deleted from API alone.
        if not p.supports_all_drives:
            access = "retryable-config-gap"
            next_step = "retry-supportsAllDrives"
        elif p.resource_key:
            access = "retryable-resource-key-gap"
            next_step = "retry-with-resource-key"
        elif p.browser_status == "readable":
            access = "browser-only-visible"
            next_step = "browser-fallback"
        elif p.browser_status == "denied":
            access = "access-denied-or-principal-mismatch"
            next_step = "verify-principal-then-request-access"
        elif p.browser_status == "missing":
            access = "likely-missing"
            next_step = "record-unavailable"
        else:
            access = "unresolved-404"
            next_step = "verify-principal-and-browser"
    else:
        access = "other-error"
        next_step = "diagnose"

    needs_ocr = (
        access in {"api-readable", "browser-only-visible"}
        and p.text_chars == 0
        and (p.image_pages or 0) > 0
    )

    # "All clear" is deliberately stricter than "file readable".
    safe_to_claim_clear = (
        access == "api-readable"
        and p.same_principal_verified
        and not needs_ocr
    )
    return access, next_step, needs_ocr, safe_to_claim_clear


FIXTURES = [
    Probe(
        "normal-api",
        200,
        browser_status="readable",
        same_principal_verified=True,
        text_chars=1200,
        image_pages=0,
    ),
    Probe(
        "observed-browser-api-split",
        404,
        "notFound",
        "readable",
        same_principal_verified=False,
        text_chars=900,
        image_pages=0,
    ),
    Probe(
        "wrong-principal-or-acl",
        404,
        "notFound",
        "denied",
        same_principal_verified=False,
    ),
    Probe(
        "resource-key-needed",
        404,
        "notFound",
        "unknown",
        resource_key=True,
        same_principal_verified=True,
    ),
    Probe(
        "shared-drive-flag-off",
        404,
        "notFound",
        "unknown",
        supports_all_drives=False,
        same_principal_verified=True,
    ),
    Probe(
        "admin-api-block",
        403,
        "domainPolicy",
        "readable",
        same_principal_verified=True,
    ),
    Probe(
        "expired-token",
        401,
        "authError",
        "unknown",
        same_principal_verified=False,
    ),
    Probe(
        "scan-needs-ocr",
        200,
        browser_status="readable",
        same_principal_verified=True,
        text_chars=0,
        image_pages=6,
    ),
]

EXPECTED = {
    "normal-api": ("api-readable", "extract", False, True),
    "observed-browser-api-split": (
        "browser-only-visible",
        "browser-fallback",
        False,
        False,
    ),
    "wrong-principal-or-acl": (
        "access-denied-or-principal-mismatch",
        "verify-principal-then-request-access",
        False,
        False,
    ),
    "resource-key-needed": (
        "retryable-resource-key-gap",
        "retry-with-resource-key",
        False,
        False,
    ),
    "shared-drive-flag-off": (
        "retryable-config-gap",
        "retry-supportsAllDrives",
        False,
        False,
    ),
    "admin-api-block": (
        "api-blocked-by-admin",
        "browser-fallback",
        False,
        False,
    ),
    "expired-token": ("connector-auth-failed", "reauth", False, False),
    "scan-needs-ocr": ("api-readable", "extract", True, False),
}


def main():
    for fixture in FIXTURES:
        got = classify(fixture)
        assert got == EXPECTED[fixture.name], (
            fixture.name,
            got,
            EXPECTED[fixture.name],
        )
        print(f"{fixture.name}: {got}")
    print(f"PASS {len(FIXTURES)} fixtures")


if __name__ == "__main__":
    main()
