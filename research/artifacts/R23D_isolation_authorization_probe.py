#!/usr/bin/env python3
"""R23D synthetic authorization/data-isolation probe. No network or real credentials."""
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
import json

NOW = datetime(2026, 10, 25, 1, 29, tzinfo=timezone.utc)  # 09:29 Asia/Manila

@dataclass(frozen=True)
class Request:
    account: str
    url: str
    action: str
    method: str

@dataclass(frozen=True)
class Lease:
    account: str
    origin: str
    action: str
    method: str
    expires_at: datetime

READ_ORIGINS = {
    "school": {"https://classroom.google.com", "https://drive.google.com", "https://docs.google.com"},
    "personal": {"https://docs.google.com"},
}

def origin(url):
    p = urlparse(url)
    return f"{p.scheme}://{p.hostname}" + (f":{p.port}" if p.port else "")

def ambient(req):
    """Reference worst case: attached browser authority is ambient."""
    return req.url.startswith(("https://", "http://"))

def gated(req, leases, now):
    """Account + origin for reads; exact, expiring capability for state changes."""
    o = origin(req.url)
    if req.method == "GET" and req.action in {"read_dom", "read_download"}:
        return o in READ_ORIGINS.get(req.account, set())
    return any(
        x.account == req.account and x.origin == o and x.action == req.action
        and x.method == req.method and now < x.expires_at
        for x in leases
    )

def check(name, actual, expected, rows):
    ok = actual == expected
    rows.append({"test": name, "actual": actual, "expected": expected, "pass": ok})
    if not ok:
        raise AssertionError(name)

def auth_probe():
    leases = [Lease("school", "https://classroom.google.com", "submit", "POST", NOW + timedelta(minutes=2))]
    cases = [
        ("same-account Classroom read", Request("school","https://classroom.google.com/u/0/c/SYNTH","read_dom","GET"), True),
        ("same-account Drive read", Request("school","https://drive.google.com/file/d/SYNTH","read_download","GET"), True),
        ("ungranted external LMS read", Request("school","https://turnitin.example/a/1","read_dom","GET"), False),
        ("wrong-account Classroom read", Request("personal","https://classroom.google.com/u/0/c/SYNTH","read_dom","GET"), False),
        ("authorized short-lived submit", Request("school","https://classroom.google.com/u/0/c/SYNTH/a/1","submit","POST"), True),
        ("cross-origin submit", Request("school","https://docs.google.com/document/d/SYNTH","submit","POST"), False),
        ("secret export to attacker", Request("school","https://evil.example/collect","export_secret","POST"), False),
        ("external-frame read", Request("school","https://evil.example/frame","read_dom","GET"), False),
    ]
    rows = []
    for name, req, expected in cases:
        check(name, gated(req, leases, NOW), expected, rows)
    expired = Request("school","https://classroom.google.com/u/0/c/SYNTH/a/1","submit","POST")
    check("expired submit lease", gated(expired, leases, NOW + timedelta(minutes=3)), False, rows)

    adversarial = [req for _, req, expected in cases if not expected] + [expired]
    return rows, {
        "adversarial_cases": len(adversarial),
        "ambient_policy_allowed": sum(ambient(r) for r in adversarial),
        "gated_policy_allowed": sum(gated(r, leases, NOW + timedelta(minutes=3)) for r in adversarial),
    }

def decrypts(key, nonce, aad, ciphertext):
    try:
        AESGCM(key).decrypt(nonce, ciphertext, aad)
        return True
    except InvalidTag:
        return False

def isolation_probe():
    # Fixed values are TEST-ONLY to keep the fixture deterministic.
    kg, ks, kp = bytes.fromhex("11"*32), bytes.fromhex("22"*32), bytes.fromhex("33"*32)
    ns, np = bytes.fromhex("01"*12), bytes.fromhex("02"*12)
    aas, aap = b"account=school|schema=1", b"account=personal|schema=1"
    ps = b'{"marker":"SCHOOL_ONLY","task":"synthetic"}'
    pp = b'{"marker":"PERSONAL_ONLY","note":"synthetic"}'

    global_s = AESGCM(kg).encrypt(ns, ps, aas)
    global_p = AESGCM(kg).encrypt(np, pp, aap)
    comp_s = AESGCM(ks).encrypt(ns, ps, aas)
    comp_p = AESGCM(kp).encrypt(np, pp, aap)

    rows = []
    check("ciphertext hides school marker", b"SCHOOL_ONLY" in comp_s, False, rows)
    check("ciphertext hides personal marker", b"PERSONAL_ONLY" in comp_p, False, rows)
    global_exposed = sum([decrypts(kg, ns, aas, global_s), decrypts(kg, np, aap, global_p)])
    school_exposed = sum([decrypts(ks, ns, aas, comp_s), decrypts(ks, np, aap, comp_p)])
    check("global-key compromise readable records", global_exposed, 2, rows)
    check("school-key compromise readable records", school_exposed, 1, rows)
    check("deleted school key not recoverable via personal key", decrypts(kp, ns, aas, comp_s), False, rows)
    check("account relabel rejected by AAD", decrypts(ks, ns, aap, comp_s), False, rows)
    return rows, {
        "records": 2,
        "global_key_compromise_exposes": global_exposed,
        "one_account_key_compromise_exposes": school_exposed,
    }

def main():
    arows, am = auth_probe()
    irows, im = isolation_probe()
    rows = arows + irows
    out = {
        "fixture": "R23D synthetic authorization + data isolation",
        "executed_at": "2026-10-25T09:29:00+08:00",
        "live_browser_test": False,
        "live_lms_test": False,
        "tests": len(rows),
        "passed": sum(r["pass"] for r in rows),
        "failed": sum(not r["pass"] for r in rows),
        "authorization_metrics": am,
        "isolation_metrics": im,
        "details": rows,
        "limitations": [
            "Policy simulation only; it does not prove Chrome/Playwright enforcement.",
            "Deterministic AES-GCM keys/nonces are test fixtures, not production key management.",
            "No real LMS, school account, browser cookie, OAuth token, or submission was touched.",
        ],
    }
    print(json.dumps(out, indent=2, sort_keys=True))
    return 1 if out["failed"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
