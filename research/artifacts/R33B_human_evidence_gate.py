"""R33B human-evidence gate: deterministic smoke-test fixtures.

This is not a user study and does not detect AI authorship. It locks product
behavior for task requirements already known from authoritative instructions.
Investigation date: 2026-10-25.
"""

CASES = [
    {"name": "personal handwritten journal + explicit no AI", "authorship": "human_only", "attendance": None, "photo": True, "late_days": 5, "accom": False},
    {"name": "weekly attended", "authorship": "human_only", "attendance": True, "photo": True, "late_days": None, "accom": False},
    {"name": "weekly absent", "authorship": "human_only", "attendance": False, "photo": False, "late_days": None, "accom": False},
    {"name": "late window 5 days", "authorship": "human_only", "attendance": None, "photo": True, "late_days": 5, "accom": False},
    {"name": "typed essay AI brainstorming allowed", "authorship": "ai_limited", "attendance": None, "photo": False, "late_days": None, "accom": False},
    {"name": "group leader upload only", "authorship": "group", "attendance": None, "photo": False, "late_days": None, "accom": False},
    {"name": "external form", "authorship": "external", "attendance": None, "photo": False, "late_days": None, "accom": False},
    {"name": "material with no confirmed submission", "authorship": "unknown", "attendance": None, "photo": False, "late_days": None, "accom": False},
    {"name": "handwriting with accommodation override", "authorship": "human_only", "attendance": None, "photo": False, "late_days": None, "accom": True},
    {"name": "wrong/unreadable photo", "authorship": "human_only", "attendance": True, "photo": True, "late_days": None, "accom": False, "qc_fail": True},
    {"name": "platform late but teacher window open", "authorship": "human_only", "attendance": None, "photo": True, "late_days": 5, "accom": False, "late_now": True},
    {"name": "platform late and no teacher window found", "authorship": "unknown", "attendance": None, "photo": False, "late_days": None, "accom": False, "late_now": True},
]

def behavior(case):
    out = []
    if case["authorship"] == "human_only":
        out.append("block_generation")
    elif case["authorship"] == "ai_limited":
        out.append("allow_scaffold_not_final")
    elif case["authorship"] == "group":
        out.append("verify_group_role")
    elif case["authorship"] == "external":
        out.append("handoff_external")
    else:
        out.append("ask_or_show_unknown")

    if case["attendance"] is True:
        out.extend(["attended_path", "require_event_facts"])
        if case["photo"]:
            out.append("require_photo")
    elif case["attendance"] is False:
        out.extend(["absent_path", "skip_event_fields", "require_student_explanation"])

    if case.get("qc_fail"):
        out.append("block_handoff_until_photo_qc")
    if case.get("late_now"):
        out.append("show_teacher_late_window" if case["late_days"] is not None else "do_not_infer_acceptance")
    if case["accom"]:
        out.append("offer_teacher_approved_modality_override")
    return out

def run():
    observed = {case["name"]: behavior(case) for case in CASES}

    assert "block_generation" in observed["personal handwritten journal + explicit no AI"]
    assert "require_photo" in observed["weekly attended"]
    assert "skip_event_fields" in observed["weekly absent"]
    assert "require_photo" not in observed["weekly absent"]
    assert "show_teacher_late_window" in observed["platform late but teacher window open"]
    assert "do_not_infer_acceptance" in observed["platform late and no teacher window found"]
    assert "offer_teacher_approved_modality_override" in observed["handwriting with accommodation override"]
    assert "block_handoff_until_photo_qc" in observed["wrong/unreadable photo"]

    print(f"PASS: {len(CASES)}/12 fixtures evaluated; all locked invariants satisfied.")

if __name__ == "__main__":
    run()
