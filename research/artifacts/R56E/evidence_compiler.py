"""R56E evidence compiler — synthetic-only, read-only proof-of-concept.
No LMS login, AI model, submissions, network, or personally identifying data.
Usage: python evidence_compiler.py [--html FILE]
"""
from __future__ import annotations
import argparse, hashlib, html, json
from collections import defaultdict

REQUIRED = ("coursework", "announcements", "materials", "submissions")
STATUS_RANK = {"detail": 3, "submission_api": 3, "todo": 1}

# Fixtures are deliberately invented and are NOT a copy of the private account.
FACTS = [
    dict(task="Lab report", channel="coursework", view="todo", kind="status", value="not_submitted", ref="mock://todo/a"),
    dict(task="Lab report", channel="submissions", view="detail", kind="status", value="graded", ref="mock://detail/a"),
    dict(task="One-page essay", channel="announcements", view="stream", kind="action", value="draft one-page essay by Friday", ref="mock://stream/b"),
    dict(task="Final build", channel="materials", view="pdf", kind="milestone", value="proposal approval precedes implementation", ref="mock://pdf/c"),
    dict(task="Final build", channel="materials", view="pdf", kind="policy", value="approval_required", ref="mock://pdf/c"),
    dict(task="Team presentation", channel="coursework", view="assignment", kind="upload_rule", value="single_team_uploader", ref="mock://card/d"),
    dict(task="Team presentation", channel="submissions", view="detail", kind="status", value="turned_in", ref="mock://detail/d"),
    dict(task="Reflective journal", channel="coursework", view="assignment", kind="policy", value="human_only", ref="mock://card/e"),
    dict(task="External form", channel="coursework", view="assignment", kind="deadline", value="unknown", ref="mock://card/f"),
]
COVERAGE = {"coursework":"complete", "announcements":"complete", "materials":"denied", "submissions":"complete"}


def fingerprint(facts):
    """Snapshot comparison ignores transport timestamps; content changes matter."""
    stable = [{k: v for k, v in f.items() if k not in ("fetched_at", "updated_ts")} for f in facts]
    return hashlib.sha256(json.dumps(sorted(stable, key=lambda x: json.dumps(x, sort_keys=True)), sort_keys=True).encode()).hexdigest()


def compile_case(facts, coverage):
    by_task = defaultdict(list)
    for f in facts:
        by_task[f["task"]].append(f)
    items = []
    for task, records in sorted(by_task.items()):
        reasons, actions = [], []
        statuses = [r for r in records if r["kind"] == "status"]
        if statuses:
            values = {r["value"] for r in statuses}
            if len(values) > 1:
                reasons.append("Conflicting remote status views; compare sources before trusting To-do")
                actions.append("Open detailed submission record")
            status = sorted(statuses, key=lambda r: STATUS_RANK.get(r["view"], 0), reverse=True)[0]["value"]
        else:
            status = "unknown"
        if any(r["kind"] == "action" and r["channel"] == "announcements" for r in records):
            reasons.append("Actionable Stream instruction without a formal assignment card")
            actions.append("Confirm teacher intent and due date")
        if any(r["kind"] == "milestone" for r in records):
            reasons.append("Future milestone found inside attached guidance")
        if any(r.get("value") == "approval_required" for r in records):
            reasons.append("Cannot proceed until actual proposal approval")
            actions.append("Confirm approval with student/team")
        if any(r.get("value") == "single_team_uploader" for r in records):
            reasons.append("Turned-in state does not prove this student's upload or team handoff")
            actions.append("Verify team owner / acknowledgement")
        if any(r.get("value") == "human_only" for r in records):
            reasons.append("Human-only policy; no automated personal writing")
            actions.append("Student creates original evidence")
        if any(r["kind"] == "deadline" and r["value"] == "unknown" for r in records):
            reasons.append("No verified due date; do not invent one")
        items.append(dict(task=task, status=status, reasons=reasons, next_actions=actions, sources=sorted({r["ref"] for r in records})))
    coverage_debt = {c: coverage.get(c, "not_scanned") for c in REQUIRED if coverage.get(c) != "complete"}
    # Scan coverage, due-date completeness and submission evidence are separate notions.
    all_clear = bool(items) and not coverage_debt and all(i["status"] in ("graded", "turned_in") and not i["reasons"] for i in items)
    return {"all_clear": all_clear, "coverage_debt": coverage_debt, "items": items}


def render_html(result):
    def esc(x): return html.escape(str(x))
    issues = []
    for item in result["items"]:
        if not item["reasons"]: continue
        src = " ".join(f'<code>{esc(x)}</code>' for x in item["sources"])
        why = "".join(f"<li>{esc(x)}</li>" for x in item["reasons"])
        acts = "".join(f"<li>{esc(x)}</li>" for x in item["next_actions"])
        issues.append(f'<article><h2>{esc(item["task"])}</h2><p>Observed remote state: <b>{esc(item["status"])}</b></p><ul>{why}</ul><h3>Repair action</h3><ul>{acts or "<li>Review before trusting</li>"}</ul><p class="sources">{src}</p></article>')
    debt = ", ".join(f"{esc(k)}: {esc(v)}" for k,v in result["coverage_debt"].items()) or "None in this fixture"
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>R56E — Repair Desk (synthetic)</title>
<style>body{{background:#f8f7f4;color:#222;font:16px system-ui,sans-serif;max-width:980px;margin:3rem auto;padding:0 1rem}}h1{{letter-spacing:-.04em;font-size:2.5rem}}.lede{{max-width:60ch}}.meta{{background:#eee9e0;padding:1rem;border-radius:12px}}.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1rem;margin-top:1.5rem}}article{{background:white;border:1px solid #ddd;border-radius:14px;padding:1.2rem;box-shadow:0 3px 12px #00000006}}article h2{{margin-top:0}}h3{{font-size:1rem}}.sources{{overflow-wrap:anywhere;font-size:.75rem;color:#555}}.tag{{font-weight:700}}:focus-visible{{outline:3px solid #1346bb}}@media (prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}</style>
<main><p class="tag">SYNTHETIC DATA • NO LMS CONNECTION</p><h1>Repair Desk</h1><p class="lede">Instead of predicting a completion score, show what is contradictory, blocked, or human-owned. Each item includes traceable fictional source IDs.</p><section class="meta" aria-label="Source coverage"><b>Not safe to declare all clear.</b> Source debt: {debt}. Source coverage is not a substitute for verifying assignment submission.</section><div class="cols">{''.join(issues)}</div></main></html>'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--html", help="write inspectable prototype HTML")
    args = p.parse_args()
    result = compile_case(FACTS, COVERAGE)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f: f.write(render_html(result))

if __name__ == "__main__": main()
