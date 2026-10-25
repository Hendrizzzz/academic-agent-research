#!/usr/bin/env python3
import json, re
from pathlib import Path

DATA = Path(__file__).with_name("R38D_fixture.json")
records = json.loads(DATA.read_text(encoding="utf-8"))

ACTION_TERMS = [
    r"\\bwrite\\b", r"\\bsubmit\\b", r"\\bstate\\b", r"\\bupload",
    r"\\bcollect\\b", r"\\bpreprocess", r"\\bannotat", r"\\bdevelop\\b",
    r"\\bdeploy\\b", r"\\bpresentation", r"\\bmark\\b", r"\\bcomplete\\b",
    r"\\brevise\\b", r"\\bbring\\b"
]
NEG_TERMS = [
    r"\\bno replacement activity is required\\b",
    r"\\breference material\\b",
    r"\\bexamples of\\b"
]

def classify(text):
    low = text.lower()
    if any(re.search(p, low) for p in NEG_TERMS):
        return False
    return any(re.search(p, low) for p in ACTION_TERMS)

strategies = {
    "formal_only": {"coursework"},
    "api_sweep": {"coursework", "announcement", "material"},
    "full_surface": {"coursework", "announcement", "material", "comment"},
}
total_gold = sum(r["gold_action"] for r in records)

print(f"records={len(records)} gold_actions={total_gold}")
for name, sources in strategies.items():
    visible_gold = sum(r["gold_action"] for r in records if r["source"] in sources)
    preds = [(r, classify(r["text"])) for r in records if r["source"] in sources]
    tp = sum(1 for r,p in preds if r["gold_action"] and p)
    fp = sum(1 for r,p in preds if (not r["gold_action"]) and p)
    precision = tp / (tp + fp) if tp + fp else 0.0
    print(
        f"{name}: coverage={visible_gold}/{total_gold} "
        f"heuristic_tp={tp} fp={fp} precision={precision:.3f} "
        f"recall={tp/total_gold:.3f}"
    )
