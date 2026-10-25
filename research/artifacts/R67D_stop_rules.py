#!/usr/bin/env python3
"""R67D synthetic stopping-rule benchmark.

This fixture is deliberately adversarial and prevalence-free. It tests logical
safety properties of terminal decisions, not real-world model accuracy.
"""
from itertools import product
import json

SOURCES = ("formal_open", "stream_open", "attachment_open", "external_open")
BLOCKERS = (
    "pagination_incomplete",
    "attachment_denied",
    "status_conflict",
    "receipt_missing",
)

def oracle(state):
    if any(state[k] for k in SOURCES):
        return "ACTION"
    if any(state[k] for k in BLOCKERS):
        return "REVIEW"
    return "CLEAR"

def todo_only(state):
    return "ACTION" if state["formal_open"] else "CLEAR"

def all_sources_no_gates(state):
    return "ACTION" if any(state[k] for k in SOURCES) else "CLEAR"

def full_gate(state):
    return oracle(state)

def ablated_gate(blocker):
    def policy(state):
        if any(state[k] for k in SOURCES):
            return "ACTION"
        remaining = [k for k in BLOCKERS if k != blocker]
        return "REVIEW" if any(state[k] for k in remaining) else "CLEAR"
    return policy

def summarize(policy, states):
    exact = false_clear = missed_action = 0
    for s in states:
        truth = oracle(s)
        pred = policy(s)
        exact += pred == truth
        false_clear += pred == "CLEAR" and truth != "CLEAR"
        missed_action += truth == "ACTION" and pred != "ACTION"
    return {
        "n": len(states),
        "accuracy_pct": round(100 * exact / len(states), 2),
        "false_clear": false_clear,
        "missed_action": missed_action,
    }

def invariant_experiment():
    keys = SOURCES + BLOCKERS
    states = [dict(zip(keys, bits)) for bits in product((False, True), repeat=len(keys))]
    policies = {
        "todo_only": todo_only,
        "all_sources_no_gates": all_sources_no_gates,
        "full_gate": full_gate,
    }
    for blocker in BLOCKERS:
        policies[f"ablate_{blocker}"] = ablated_gate(blocker)
    out = {name: summarize(fn, states) for name, fn in policies.items()}
    assert out["full_gate"]["false_clear"] == 0
    assert all(out[f"ablate_{b}"]["false_clear"] >= 1 for b in BLOCKERS)
    return out

def classify_sources(bits):
    return "ACTION" if any(bits) else "CLEAR"

def noise_experiment():
    """Single-reader vs two-reader policies under one-bit extraction noise.

    For each of the 16 possible source-truth vectors, test:
      - clean A/B
      - one bit flipped in A (4 cases)
      - one bit flipped in B (4 cases)
    = 16 * 9 = 144 cases.
    """
    cases = []
    for truth in product((False, True), repeat=len(SOURCES)):
        cases.append((truth, truth, truth, "clean"))
        for i in range(len(SOURCES)):
            a = list(truth); a[i] = not a[i]
            cases.append((truth, tuple(a), truth, f"A_flip_{i}"))
        for i in range(len(SOURCES)):
            b = list(truth); b[i] = not b[i]
            cases.append((truth, truth, tuple(b), f"B_flip_{i}"))

    stats = {
        "single_A": {"exact": 0, "false_clear": 0, "false_action": 0, "review": 0},
        "dual_disagreement_review": {"exact": 0, "false_clear": 0, "false_action": 0, "review": 0},
        "verify_only_all_clear": {"exact": 0, "false_clear": 0, "false_action": 0, "review": 0},
    }
    verifier_calls = 0

    for truth_bits, a_bits, b_bits, _ in cases:
        truth = classify_sources(truth_bits)
        a = classify_sources(a_bits)
        b = classify_sources(b_bits)

        preds = {}
        preds["single_A"] = a
        preds["dual_disagreement_review"] = a if a == b else "REVIEW"

        if a == "ACTION":
            preds["verify_only_all_clear"] = "ACTION"
        else:
            verifier_calls += 1
            preds["verify_only_all_clear"] = "CLEAR" if b == "CLEAR" else "REVIEW"

        for name, pred in preds.items():
            stats[name]["exact"] += pred == truth
            stats[name]["false_clear"] += pred == "CLEAR" and truth == "ACTION"
            stats[name]["false_action"] += pred == "ACTION" and truth == "CLEAR"
            stats[name]["review"] += pred == "REVIEW"

    for v in stats.values():
        v["n"] = len(cases)

    # Common-mode miss: both readers miss the same one active source.
    common_mode_false_clear = 0
    common_mode_n = 0
    for i in range(len(SOURCES)):
        truth = [False] * len(SOURCES); truth[i] = True
        a = list(truth); a[i] = False
        b = list(truth); b[i] = False
        common_mode_n += 1
        a_class = classify_sources(a)
        pred = "ACTION" if a_class == "ACTION" else (
            "CLEAR" if classify_sources(b) == "CLEAR" else "REVIEW"
        )
        common_mode_false_clear += pred == "CLEAR"

    assert stats["single_A"]["false_clear"] == 4
    assert stats["verify_only_all_clear"]["false_clear"] == 0
    assert common_mode_false_clear == 4

    return {
        "single_bit_noise": stats,
        "verify_only_all_clear_verifier_calls": verifier_calls,
        "verify_only_all_clear_verifier_call_pct_fixture": round(100 * verifier_calls / len(cases), 2),
        "common_mode": {
            "n": common_mode_n,
            "false_clear": common_mode_false_clear,
        },
    }

if __name__ == "__main__":
    results = {
        "fixture": {
            "sources": list(SOURCES),
            "blockers": list(BLOCKERS),
            "note": "Synthetic exhaustive/adversarial fixture; not prevalence-weighted and not model performance."
        },
        "invariant_experiment": invariant_experiment(),
        "noise_experiment": noise_experiment(),
    }
    print(json.dumps(results, indent=2))
