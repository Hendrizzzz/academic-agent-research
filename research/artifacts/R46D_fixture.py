"""R46D deterministic representation fixture.

Purpose: compare three information-architecture policies on anonymized source patterns.
This is NOT an extraction/classification benchmark: binding/action labels are fixture truth.
Run: python research/artifacts/R46D_fixture.py
"""
CASES = [
    ("formal_due", "action", [("coursework", True, True, "assigned", None, 1)]),
    ("stream_only_essay", "action", [("announcement", True, True, "assigned", None, 1)]),
    ("pdf_future_milestone", "action", [("attachment", True, True, "assigned", None, 1)]),
    ("deadline_extension_conflict", "review", [
        ("coursework", True, True, None, "2026-10-28", 1),
        ("announcement", True, True, None, "2026-10-30", 2)]),
    ("submission_state_conflict", "review", [
        ("coursework", True, True, "missing", None, 1),
        ("detail", True, False, "turned_in", None, 2)]),
    ("optional_reading", "ignore", [("announcement", False, True, "optional", None, 1)]),
    ("group_teammate_upload", "review", [
        ("coursework", True, True, "assigned", None, 1),
        ("group_comment", True, False, "teammate_uploaded", None, 2)]),
    ("external_form_no_receipt", "review", [
        ("coursework", True, True, "assigned", None, 1),
        ("external_form", True, False, "claimed_done", None, 2)]),
    ("no_due_date_formal", "action", [("coursework", True, True, "assigned", None, 1)]),
    ("private_comment_correction", "review", [
        ("coursework", True, True, None, "2026-10-26", 1),
        ("comment", True, True, None, "2026-10-27", 2)]),
    ("withdrawn_announcement", "ignore", [
        ("announcement", True, True, "assigned", None, 1),
        ("announcement", False, False, "withdrawn", None, 2)]),
    ("material_reference_only", "ignore", [("material", False, False, "reference", None, 1)]),
    ("revised_pdf_replaces_old", "review", [
        ("attachment", True, True, None, "2026-11-02", 1),
        ("attachment", True, True, None, "2026-11-05", 2)]),
    ("announcement_reminder_matches_formal", "action", [
        ("coursework", True, True, "assigned", "2026-10-29", 1),
        ("announcement", True, True, "assigned", "2026-10-29", 2)]),
    ("completed_with_receipt", "ignore", [
        ("coursework", True, True, "assigned", None, 1),
        ("detail", True, False, "turned_in_receipt", None, 2)]),
    ("recurring_same_title_distinct_ids", "action", [
        ("coursework", True, True, "assigned", None, 1),
        ("coursework", True, True, "assigned", None, 1)]),
]

def formal_dashboard(records):
    formal=[r for r in records if r[0]=="coursework"]
    if not formal:
        return "ignore"
    return "action"

def union_inbox(records):
    return "action" if any(r[2] for r in records) else "ignore"

def discrepancy_inbox(records):
    # Preserve material changes in a source's own revision history.
    for source in {r[0] for r in records}:
        hist=[r for r in records if r[0]==source and r[1]]
        dues={r[4] for r in hist if r[4]}
        if len(dues)>1:
            return "review"

    latest={}
    for r in records:
        source, binding, candidate, status, due, rev = r
        if source not in latest or rev > latest[source][5]:
            latest[source]=r
    active=list(latest.values())

    if all(r[0]=="announcement" for r in records) and any(r[3]=="withdrawn" for r in active):
        return "ignore"
    if any(r[3]=="turned_in_receipt" for r in active):
        return "ignore"

    binding=[r for r in active if r[1]]
    dues={r[4] for r in binding if r[4]}
    statuses={r[3] for r in binding if r[3]}
    if len(dues)>1:
        return "review"
    if ({"missing","turned_in"} <= statuses or
        "teammate_uploaded" in statuses or
        "claimed_done" in statuses):
        return "review"
    if any(r[1] and r[2] for r in active):
        return "action"
    return "ignore"

POLICIES = {
    "formal_dashboard": formal_dashboard,
    "union_inbox": union_inbox,
    "discrepancy_inbox": discrepancy_inbox,
}

def score(name, fn):
    rows=[]
    for case_id, truth, records in CASES:
        rows.append((case_id, truth, fn(records)))
    n=len(rows)
    exact=sum(t==p for _,t,p in rows)/n
    actionable=[r for r in rows if r[1] in ("action","review")]
    reviews=[r for r in rows if r[1]=="review"]
    ignores=[r for r in rows if r[1]=="ignore"]
    return {
        "exact_state_accuracy": exact,
        "actionable_surface_recall": sum(p!="ignore" for _,_,p in actionable)/len(actionable),
        "conflict_review_recall": sum(p=="review" for _,_,p in reviews)/len(reviews),
        "false_alert_rate": sum(p!="ignore" for _,_,p in ignores)/len(ignores),
        "surfaced": sum(p!="ignore" for _,_,p in rows),
    }, rows

if __name__ == "__main__":
    for name, fn in POLICIES.items():
        metrics, _ = score(name, fn)
        print(name, metrics)
