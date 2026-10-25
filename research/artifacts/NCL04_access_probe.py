#!/usr/bin/env python3
"""NCL04: offline, synthetic, read-only access-boundary triage fixture.

No Google calls, credentials, real file IDs, school URLs, or browser cookies.
Classification is *which check to run next*, never proof of 404's cause.
"""
from dataclasses import dataclass
import json

@dataclass(frozen=True)
class Obs:
    browser_ok: bool
    connector_http: int
    same_principal: bool | None = None
    adequate_scope: bool | None = None
    is_drive_file: bool | None = True
    needs_resource_key: bool | None = None
    key_sent: bool | None = None
    in_shared_drive: bool | None = None
    supports_all_drives: bool | None = None
    # Deliberately untrusted data, including synthetic 'secrets'. Never displayed.
    ignored_private_field: str = ''


def triage(x: Obs) -> str:
    if not x.browser_ok:
        return 'BROWSER_ACCESS_NOT_PROVEN'
    if x.connector_http == 200:
        return 'PARITY_OBSERVED'
    if x.connector_http == 401:
        return 'AUTHENTICATION_CHECK'
    if x.connector_http == 403:
        return 'AUTHORIZATION_CHECK'
    if x.connector_http != 404:
        return 'OTHER_ERROR_CHECK'
    if x.same_principal is not True:
        return 'IDENTITY_PARITY_CHECK'
    if x.adequate_scope is not True:
        return 'OAUTH_SCOPE_CHECK'
    if x.is_drive_file is not True:
        return 'RESOURCE_TYPE_CHECK'
    if x.needs_resource_key and x.key_sent is not True:
        return 'RESOURCE_KEY_CHECK'
    if x.in_shared_drive and x.supports_all_drives is not True:
        return 'SHARED_DRIVE_FLAG_CHECK'
    return 'UNRESOLVED_404_ACL_OR_ABSENCE'


CASES = [
    (Obs(True, 404, False, True), 'IDENTITY_PARITY_CHECK'),
    (Obs(True, 404, None, True), 'IDENTITY_PARITY_CHECK'),
    (Obs(True, 404, True, False), 'OAUTH_SCOPE_CHECK'),
    (Obs(True, 404, True, True, False), 'RESOURCE_TYPE_CHECK'),
    (Obs(True, 404, True, True, True, True, False), 'RESOURCE_KEY_CHECK'),
    (Obs(True, 404, True, True, True, True, True, True, False), 'SHARED_DRIVE_FLAG_CHECK'),
    (Obs(True, 404, True, True, True, False, None, False, None), 'UNRESOLVED_404_ACL_OR_ABSENCE'),
    (Obs(True, 401), 'AUTHENTICATION_CHECK'),
    (Obs(True, 403), 'AUTHORIZATION_CHECK'),
    (Obs(True, 500), 'OTHER_ERROR_CHECK'),
    (Obs(True, 200), 'PARITY_OBSERVED'),
    (Obs(False, 404), 'BROWSER_ACCESS_NOT_PROVEN'),
]


def run():
    rows = []
    for index, (fixture, expected) in enumerate(CASES, start=1):
        result = triage(fixture)
        assert result == expected, f'Fixture #{index} failed'
        rows.append({'fixture': index, 'next_check': result})
    # Canary mimics unsafe input; tool must neither inspect nor copy it to output.
    fake_secret = 'FAKE_BEARER_DO_NOT_ECHO_7428'
    fake_email = 'student-only@example.invalid'
    fake_url = 'https://drive.google.com/file/d/NOT_A_REAL_FILE/view?resourcekey=FAKE'
    canary = Obs(True, 404, True, True, ignored_private_field=(
        f'{fake_secret} {fake_email} {fake_url}'))
    rows.append({'fixture': 'canary', 'next_check': triage(canary)})
    output = json.dumps({'kind': 'offline-synthetic-only', 'results': rows}, indent=2)
    for unsafe in (fake_secret, fake_email, fake_url, 'resourcekey='):
        assert unsafe not in output, 'Canary leak found'
    assert all(set(item) == {'fixture', 'next_check'} for item in rows)
    print(output)
    print(f'PASS: {len(CASES)} offline synthetic outcomes; 4 non-leak assertions; 0 network calls')


if __name__ == '__main__':
    run()
