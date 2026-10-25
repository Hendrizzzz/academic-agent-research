#!/usr/bin/env python3
"""R05C: diagnostic probe for Classroom-linked Google Drive attachments.

This is intentionally read-only and dependency-free. It does not acquire OAuth
credentials. Supply an already-authorized bearer token via GOOGLE_ACCESS_TOKEN.
The probe distinguishes *inaccessible-or-absent* from *missing*, verifies the
OAuth principal, supports shared drives and Drive resource keys, and reports
whether local OCR tooling is available.

Examples:
  GOOGLE_ACCESS_TOKEN=... python R05C_access_probe.py --file-id FILE_ID --expected-email school@example.edu
  python R05C_access_probe.py --self-test
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request

DRIVE = "https://www.googleapis.com/drive/v3"


def request_json(url: str, token: str, resource_key: str | None = None):
    headers = {"Authorization": f"Bearer {token}"}
    if resource_key:
        file_id = url.split("/files/", 1)[1].split("?", 1)[0]
        headers["X-Goog-Drive-Resource-Keys"] = f"{file_id}/{resource_key}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"raw": body[:500]}
        return exc.code, parsed


def classify(status: int, account_matches: bool | None):
    if account_matches is False:
        return "ACCOUNT_MISMATCH"
    if status == 200:
        return "CONTENT_ROUTE_AVAILABLE"
    if status == 401:
        return "AUTH_EXPIRED_OR_INVALID"
    if status == 403:
        return "SCOPE_POLICY_OR_FILE_PERMISSION_DENIED"
    if status == 404:
        # Google documents 404 as either inaccessible OR nonexistent.
        return "INACCESSIBLE_OR_ABSENT"
    if status == 429:
        return "RATE_LIMITED"
    if status >= 500:
        return "TRANSIENT_PROVIDER_ERROR"
    return "UNCLASSIFIED_ERROR"


def probe(file_id: str, token: str, expected_email: str | None, resource_key: str | None):
    about_url = DRIVE + "/about?" + urllib.parse.urlencode({"fields": "user(emailAddress)"})
    about_status, about = request_json(about_url, token)
    email = ((about.get("user") or {}).get("emailAddress") if isinstance(about, dict) else None)
    account_matches = None if not expected_email or not email else email.casefold() == expected_email.casefold()

    params = {
        "fields": "id,name,mimeType,modifiedTime,resourceKey,capabilities(canDownload),webViewLink",
        "supportsAllDrives": "true",
    }
    file_url = f"{DRIVE}/files/{urllib.parse.quote(file_id)}?{urllib.parse.urlencode(params)}"
    status, payload = request_json(file_url, token, resource_key)
    state = classify(status, account_matches)

    result = {
        "state": state,
        "http_status": status,
        "oauth_principal": email,
        "expected_principal_matches": account_matches,
        "supports_all_drives": True,
        "resource_key_supplied": bool(resource_key),
        "ocr": {
            "ocrmypdf": shutil.which("ocrmypdf") is not None,
            "tesseract": shutil.which("tesseract") is not None,
        },
    }
    if status == 200 and isinstance(payload, dict):
        result["mime_type"] = payload.get("mimeType")
        result["can_download"] = (payload.get("capabilities") or {}).get("canDownload")
        result["resource_key_returned"] = bool(payload.get("resourceKey"))
    elif status == 404:
        result["interpretation"] = "Do not label this file missing: Drive 404 conflates nonexistent and unreadable-by-this-principal."
    elif status == 403:
        result["interpretation"] = "Check OAuth scopes, school admin API controls, and file-level permissions."
    return result


def self_test():
    cases = [
        (200, True, "CONTENT_ROUTE_AVAILABLE"),
        (404, True, "INACCESSIBLE_OR_ABSENT"),
        (403, True, "SCOPE_POLICY_OR_FILE_PERMISSION_DENIED"),
        (401, True, "AUTH_EXPIRED_OR_INVALID"),
        (429, True, "RATE_LIMITED"),
        (200, False, "ACCOUNT_MISMATCH"),
        (503, True, "TRANSIENT_PROVIDER_ERROR"),
    ]
    failures = []
    for status, match, want in cases:
        got = classify(status, match)
        if got != want:
            failures.append({"status": status, "account_matches": match, "want": want, "got": got})
    # Critical invariant for R05C: a Drive 404 must never become "MISSING".
    if classify(404, True) == "MISSING":
        failures.append({"invariant": "404_must_not_mean_missing"})
    out = {"tests": len(cases) + 1, "passed": len(failures) == 0, "failures": failures}
    print(json.dumps(out, indent=2))
    return 0 if not failures else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file-id")
    parser.add_argument("--expected-email")
    parser.add_argument("--resource-key")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if not args.file_id:
        parser.error("--file-id is required unless --self-test is used")
    token = os.environ.get("GOOGLE_ACCESS_TOKEN")
    if not token:
        print(json.dumps({"state": "NO_TOKEN", "message": "Set GOOGLE_ACCESS_TOKEN to an authorized read-only token."}, indent=2))
        return 2
    print(json.dumps(probe(args.file_id, token, args.expected_email, args.resource_key), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
