"""R28E synthetic-only $0 cash dispatch and source-coverage receipt prototype.

No network, credentials, LMS calls, payments, file mutations or submissions.
Run: python R28E_budget_brake.py
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Lane:
    name: str
    mode: str  # stdlib | subscribed_cli | free_in_app | metered_api
    ready: bool = False
    quota_available: bool = False
    authorized: bool = False
    billing_disabled: bool = True  # user has disabled paid overage/recharge
    supported_client: bool = True


def zero_cash_eligible(lane):
    if not lane.ready or not lane.authorized or not lane.billing_disabled:
        return False
    if lane.mode == 'stdlib':
        return True
    if lane.mode in ('subscribed_cli', 'free_in_app'):
        return lane.quota_available and lane.supported_client
    return False  # never route to an API billed by request, even if it has trial credits


def choose_lane(needs_reasoning, lanes):
    if not needs_reasoning:
        for lane in lanes:
            if lane.mode == 'stdlib' and zero_cash_eligible(lane):
                return lane.name
    if needs_reasoning:
        for lane in lanes:
            if lane.mode in ('subscribed_cli', 'free_in_app') and zero_cash_eligible(lane):
                return lane.name
    return 'manual_review'  # no paid fallback; must not silently call another API


def coverage_receipt(formal_count, stream_found, source_states, status_conflict):
    """Only confirms audit of the explicitly configured channels, not all possible work."""
    valid = {'checked', 'unscanned', 'stale', 'blocked'}
    assert source_states and set(source_states.values()) <= valid
    gaps = [f'{name}: {state}' for name, state in source_states.items()
            if state != 'checked']
    if status_conflict:
        gaps.append('Submission state conflicts: verify original LMS')
    return {'known_candidates': formal_count + int(stream_found),
            'configured_channels': len(source_states),
            'coverage_claim': 'all CONFIGURED channels checked' if not gaps else 'INCOMPLETE',
            'gaps': gaps,
            'verified_submissions': 0}  # no remote submission verification performed


def test():
    local = Lane('local_rules', 'stdlib', True, True, True)
    codex = Lane('codex_cli', 'subscribed_cli', True, True, True)
    antigravity = Lane('agy_cli', 'subscribed_cli', True, True, True)
    free = Lane('opencode_in_app', 'free_in_app', True, True, True)
    blocked_api = Lane('paid_api', 'metered_api', True, True, True)
    expired_gemini = Lane('legacy_gemini_cli', 'subscribed_cli', True, True, True,
                          supported_client=False)
    assert choose_lane(False, [local]) == 'local_rules'
    assert choose_lane(True, [codex]) == 'codex_cli'
    assert choose_lane(True, [antigravity]) == 'agy_cli'
    assert choose_lane(True, [free]) == 'opencode_in_app'
    assert choose_lane(True, [blocked_api, expired_gemini]) == 'manual_review'
    assert choose_lane(True, [Lane('free_429', 'free_in_app', True, False, True)]) == 'manual_review'
    assert choose_lane(True, [Lane('recharge_on', 'free_in_app', True, True, True, False)]) == 'manual_review'
    initial = dict(formal='checked', stream='unscanned', comments='unscanned',
                   pdf='unscanned', drive='blocked', notifications='stale')
    a = coverage_receipt(48, False, initial, True)
    assert a['known_candidates'] == 48 and a['coverage_claim'] == 'INCOMPLETE'
    b = coverage_receipt(48, True, {**initial, 'stream': 'checked', 'pdf': 'checked'}, False)
    assert b['known_candidates'] == 49 and b['coverage_claim'] == 'INCOMPLETE'
    complete = coverage_receipt(48, True, dict.fromkeys(initial, 'checked'), False)
    assert complete['coverage_claim'] == 'all CONFIGURED channels checked'
    assert complete['verified_submissions'] == 0
    # Falsification: scanning Stream alone must NOT produce an all-clear.
    assert b['coverage_claim'] != complete['coverage_claim']
    return a, b


if __name__ == '__main__':
    before, after = test()
    print('PASS: 12 synthetic assertions; no network or student records')
    print('Before multi-source audit:', before)
    print('After Stream + PDF audit, other channels still unknown:', after)
    print('Falsification: checking two channels must not imply full coverage; unknown unlisted channels still exist.')
