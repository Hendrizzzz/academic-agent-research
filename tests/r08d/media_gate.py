#!/usr/bin/env python3
"""R08D zero-network synthetic media-evidence policy check (Python 3.9+).

NOT media extraction or model accuracy evaluation. Only tests whether a proposed
product makes false 'fully reviewed' claims from incomplete evidence metadata.
"""
import json
import pathlib

fixture = json.loads((pathlib.Path(__file__).parent / "media_cases.json").read_text(encoding="utf-8"))

def transcript_only(case):
    """Deliberately dangerous counterfactual: captions==whole video."""
    return bool(case["authorized"] and case["captions"])

def evidence_gate(case):
    """Proposed guardrail for a full-source-reviewed certification."""
    if not case["authorized"]:
        return "blocked"
    if not case["current"]:
        return "stale"
    if case["conflict"]:
        return "conflict"
    if not case["captions"]:
        return "unavailable"
    if not case["same_source"] or not case["timeline"]:
        return "unanchored"
    if not case["full_coverage"] or (case["visual_relevant"] and not case["visual_inspected"]):
        return "partial"
    return "reviewed"

cases = fixture["cases"]
assert len({case["id"] for case in cases}) == len(cases), "duplicate fixture IDs"
violations = 0
transcript_false = 0
full = 0
for c in cases:
    naive = transcript_only(c)
    verdict = evidence_gate(c)
    actual = verdict == "reviewed"
    gold = c["gold_full_review"]
    transcript_false += bool(naive and not gold)
    violations += bool(actual and not gold)
    full += actual
    assert actual == gold, f"guard diverged from manually labeled synthetic gold: {c['id']}"
    print(f"{c['id']:<29} naive={'FULL' if naive else 'NO':<4} gated={verdict:<11} gold={'FULL' if gold else 'NO'}")
print(f"TOTAL cases={len(cases)} naive_false_full={transcript_false} gate_false_full={violations} gate_full={full}")
assert violations == 0

# Evidence-removal metamorphic test: losing any necessary proof cannot retain
# the 'reviewed' label. These are logical policy tests, not perceptual tests.
weakening = {
    "authorized": False, "captions": False, "timeline": False,
    "full_coverage": False, "same_source": False, "current": False,
    "conflict": True,
}
checks = 0
for c in cases:
    for flag, weak_value in weakening.items():
        changed = dict(c, **{flag: weak_value})
        if c[flag] == weak_value:
            continue
        assert not (evidence_gate(changed) == "reviewed" and evidence_gate(c) != "reviewed"), (c["id"],flag)
        if evidence_gate(c) == "reviewed":
            assert evidence_gate(changed) != "reviewed", (c["id"],flag)
        checks += 1
    if c["visual_relevant"] and c["visual_inspected"]:
        changed = dict(c, visual_inspected=False)
        assert evidence_gate(changed) != "reviewed"
        checks += 1
print(f"METAMORPHIC weakening_checks={checks} failures=0")
