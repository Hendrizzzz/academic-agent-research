#!/usr/bin/env python3
"""R28A synthetic cash/coverage gate; NO network, real authentication or LMS access.
Run: python3 R28A_zero_cash_gate.py
No claim of real provider availability is made by this fixture.
"""
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Provider:
    name: str
    auth: str  # official_cached_cli | third_party_oauth | api_key | local
    price: str  # included | free_revocable | metered | local | unknown
    remaining: Optional[int]
    billing_enabled: bool = False
    catalog_free_now: bool = False


def can_run(p: Provider) -> tuple[bool, str]:
    if p.billing_enabled:
        return False, "billing-active: paid fallback prohibited"
    if p.auth == "third_party_oauth":
        return False, "unsupported credential transport"
    if p.price in ("metered", "unknown"):
        return False, "billable or unknown price"
    if p.price == "local":
        return True, "local non-API operation"
    if p.auth not in ("official_cached_cli", "api_key"):
        return False, "authentication mode not approved"
    if p.price == "free_revocable" and not p.catalog_free_now:
        return False, "free catalog status not verified"
    if p.remaining is None or p.remaining <= 0:
        return False, "remaining allowance unknown or exhausted"
    return True, "eligible at snapshot; runtime quota/rate can still fail"


def all_clear(scans: dict[str, str], tasks: list[dict]) -> bool:
    """Only when all required feeds succeeded and no open/uncertain task exists."""
    return (bool(scans) and all(v == "checked" for v in scans.values())
            and all(t["state"] == "verified_done" for t in tasks))


def test():
    cases = [
        (Provider("Codex Plus CLI", "official_cached_cli", "included", 1), True),
        (Provider("Codex exhausted", "official_cached_cli", "included", 0), False),
        (Provider("Codex quota unmeasured", "official_cached_cli", "included", None), False),
        (Provider("Gemini CLI", "official_cached_cli", "included", 100), True),
        (Provider("Gemini bridged OAuth", "third_party_oauth", "included", 100), False),
        (Provider("OpenCode catalog-free", "api_key", "free_revocable", 5, catalog_free_now=True), True),
        (Provider("OpenCode free withdrawn", "api_key", "free_revocable", 5), False),
        (Provider("OpenCode auto-billing", "api_key", "free_revocable", 5, billing_enabled=True, catalog_free_now=True), False),
        (Provider("Unknown provider", "api_key", "unknown", 100), False),
        (Provider("Paid Gemini API", "api_key", "metered", 100), False),
        (Provider("Local text extraction", "local", "local", None), True),
    ]
    for p, expected in cases:
        actual, reason = can_run(p)
        assert actual == expected, (p.name, reason)
    complete = {"classwork": "checked", "stream": "checked", "attachments": "checked", "status": "checked"}
    assert all_clear(complete, [{"state": "verified_done"}])
    for altered in [{**complete, "stream": "not_checked"}, {**complete, "attachments": "denied"}, {**complete, "status": "stale"}]:
        assert not all_clear(altered, [{"state": "verified_done"}])
    assert not all_clear(complete, [{"state": "needs_review"}])
    assert not all_clear(complete, [{"state": "prepared_not_submitted"}])
    print("PASS 11 provider gates + 6 coverage/status gates = 17 synthetic assertions")
    print("No paid calls, student data, OAuth flow, or live LMS was exercised.")

if __name__ == "__main__":
    test()
