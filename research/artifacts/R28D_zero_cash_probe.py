#!/usr/bin/env python3
"""R28D synthetic, offline cost/coverage fault injection. No network, credentials or LMS writes.
Run: python3 R28D_zero_cash_probe.py
"""
import json
from dataclasses import dataclass

@dataclass(frozen=True)
class Worker:
    label: str
    mode: str                 # local | plan | provider_free | api
    input_usd: float | None
    output_usd: float | None
    entitlement_checked: bool
    available: bool = True
    quota_ok: bool = True
    paid_credentials: bool = False
    auto_recharge: bool = False
    approved_for_school_data: bool = False


def admit(w: Worker) -> tuple[bool, str]:
    if w.paid_credentials or w.auto_recharge:
        return False, "monetary_exposure"
    if not w.available or not w.quota_ok:
        return False, "unavailable_or_429"
    if not w.entitlement_checked:
        return False, "unverified_entitlement"
    if w.mode == "local":
        return (True, "local_verified")
    if w.mode == "plan":
        return (True, "included_plan_verified")
    if w.mode in {"provider_free", "api"}:
        if w.input_usd != 0 or w.output_usd != 0:
            return False, "not_proven_zero_price"
        if not w.approved_for_school_data:
            return False, "data_policy_not_approved"
        return True, "verified_zero_price_and_data_policy"
    return False, "unknown_mode"


def synthetic_workload():
    """Fabricated fixture: no student identifiers or copied school content."""
    formal = [{"id": f"course-{c}/work-{i}", "surface": "classwork",
               "status": "missing" if ((c * 6 + i) < 14) else "assigned"}
              for c in range(8) for i in range(6)]
    formal[20]["status"] = "conflicted_submitted_vs_todo"
    extra = [{"id": "course-6/stream-essay", "surface": "stream", "status": "unknown"},
             {"id": "course-3/pdf-milestone", "surface": "attachment", "status": "unknown"}]
    return formal + extra


def digest(items, watched):
    found = [x for x in items if x["surface"] in watched]
    uncertain = [x["id"] for x in found if x["status"].startswith("conflicted") or x["status"] == "unknown"]
    return {"found": len(found), "missing_labels": sum(x["status"] == "missing" for x in found),
            "uncertain": uncertain, "claim_all_submitted": False}


def run():
    cases = [
      ("plan_verified", Worker("Codex-ChatGPT sign-in", "plan", None, None, True), True),
      ("plan_limit", Worker("Codex exhausted", "plan", None, None, True, quota_ok=False), False),
      ("temporary_free_model", Worker("OpenCode free, verified", "provider_free", 0, 0, True, approved_for_school_data=True), True),
      ("free_quota_429", Worker("OpenCode shared IP", "provider_free", 0, 0, True, quota_ok=False, approved_for_school_data=True), False),
      ("model_disappeared", Worker("withdrawn model", "provider_free", 0, 0, True, available=False, approved_for_school_data=True), False),
      ("unknown_output_price", Worker("misleading free label", "provider_free", 0, None, True, approved_for_school_data=True), False),
      ("paid_fallback", Worker("paid model", "api", 0.2, 0.8, True, paid_credentials=True), False),
      ("autorecharge", Worker("credit auto topup", "provider_free", 0, 0, True, auto_recharge=True, approved_for_school_data=True), False),
      ("unsafe_data_policy", Worker("free API privacy unchecked", "api", 0, 0, True), False),
      ("api_free_verified", Worker("free API opt-in data", "api", 0, 0, True, approved_for_school_data=True), True),
      ("api_billing_key", Worker("free priced tier but linked billing", "api", 0, 0, True, paid_credentials=True, approved_for_school_data=True), False),
      ("unverified_login", Worker("subscription assumed", "plan", None, None, False), False),
      ("local_verified", Worker("installed local CPU model", "local", 0, 0, True), True),
      ("local_not_installed", Worker("model missing", "local", 0, 0, True, available=False), False),
    ]
    assert all(admit(w)[0] == expect for _, w, expect in cases)
    items = synthetic_workload()
    assert len(items) == 50 and len({x['id'] for x in items}) == 50
    basic = digest(items, {'classwork'})
    broad = digest(items, {'classwork', 'stream', 'attachment'})
    assert basic['found'] == 48 and broad['found'] == 50
    assert basic['missing_labels'] == broad['missing_labels'] == 14
    assert len(broad['uncertain']) == 3 and not broad['claim_all_submitted']
    # Network call is intentionally impossible; simulate admitted worker and fallback only.
    outputs = []
    billed_calls = 0
    for name, worker, expected in cases:
        admitted, reason = admit(worker)
        result = 'optional_model_assist' if admitted else 'local_deterministic_digest'
        assert result == 'optional_model_assist' or broad['found'] == 50
        outputs.append({"case": name, "allowed": admitted, "reason": reason, "fallback": result})
    # Sensitivity, not a live quota or electricity measurement.
    workload = {"one_scan_estimated_api_reads": 8*3 + 48,
                "hourly_24h_estimated_reads": (8*3 + 48)*24,
                "15min_24h_estimated_reads": (8*3 + 48)*96,
                "incremental_energy_kwh_month_at_15w_8h_daily": round(15*8*30/1000, 2)}
    return {"date": "2026-10-25", "execution": "offline synthetic Python 3, no model/API calls",
            "asserted_router_cases": len(cases), "passed": len(cases),
            "billed_calls_made": billed_calls, "lms_network_calls_made": 0,
            "formal_only": basic, "multi_surface": broad, "stress": workload, "cases": outputs}

if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
