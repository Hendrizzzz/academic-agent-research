"""R15A deterministic privacy-preserving human-evidence state probe.
Run: python3 R15A_evidence_probe.py
No LMS credentials, images, model calls, social actions or network activity.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    kind: str  # attendance | reflection | live_qa | ordinary_file
    task_id: str
    no_attendance_alternative: bool = False
    original_handwriting_required: bool = False
    no_ai_personal_text: bool = False
    group_one_uploader: bool = False


def assess(task: Task, facts: dict) -> dict:
    """Never equate a digital receipt with authorship, attendance or live participation."""
    alerts = []
    human = "not_applicable"
    prepared = False

    if task.kind == "attendance":
        if facts.get("attended") is True:
            human = "student_attested_only" if facts.get("student_attested") else "unknown"
            prepared = bool(facts.get("date_time_place") and facts.get("activity_photo") and facts.get("student_attested"))
            if not facts.get("activity_photo"):
                alerts.append("photo_required_if_attended")
        elif facts.get("attended") is False and task.no_attendance_alternative:
            human = "student_reported_absence"
            prepared = bool(facts.get("reason_for_absence") and facts.get("student_attested"))
        elif facts.get("attended") is False:
            human = "student_reported_absence"
            alerts.append("teacher_alternative_not_established")
        else:
            human = "unknown"
            alerts.append("ask_student_if_attended")
    elif task.kind == "reflection":
        human = "student_attested_only" if facts.get("student_attested") else "unknown"
        prepared = bool(facts.get("student_attested") and facts.get("handwritten_photo"))
        if task.original_handwriting_required and not facts.get("handwritten_photo"):
            alerts.append("original_handwriting_photo_needed")
        if task.no_ai_personal_text and facts.get("ai_authored_personal_text"):
            prepared = False
            alerts.append("ai_authored_personal_text_disallowed")
    elif task.kind == "live_qa":
        human = "teacher_confirmed_participation" if facts.get("teacher_confirmed") else "unverified_live_participation"
        prepared = bool(facts.get("notes_ready"))
        if not facts.get("teacher_confirmed"):
            alerts.append("cannot_substitute_notes_for_live_qa")
    elif task.kind == "ordinary_file":
        prepared = bool(facts.get("file_ready"))
    else:
        raise ValueError("unknown task kind")

    # EXIF, C2PA, OCR and a photo do not establish lived truth.
    receipt = facts.get("receipt") or {}
    valid_receipt = bool(
        receipt.get("origin") == "authenticated_lms_readback"
        and receipt.get("task_id") == task.task_id
        and receipt.get("remote_state") in ("TURNED_IN", "SUBMITTED_FOR_GRADING")
        and receipt.get("observed_after_submission") is True
    )
    digital = "confirmed_remote_turn_in" if valid_receipt else ("prepared_locally" if prepared else "not_ready")
    if receipt and not valid_receipt:
        alerts.append("receipt_unverified_or_wrong_task")
    if task.group_one_uploader and facts.get("teammate_uploaded") and not valid_receipt:
        alerts.append("group_upload_does_not_prove_this_students_state")
    if facts.get("ocr_readable") is False:
        alerts.append("student_review_photo_legibility")
    if facts.get("lms_status_conflict"):
        alerts.append("reconcile_detail_vs_todo_state")
    return {"human": human, "artifact_ready": prepared, "digital": digital,
            "human_verified": human == "teacher_confirmed_participation",
            "alerts": alerts}


def checks():
    base = Task("attendance", "a1", no_attendance_alternative=True)
    tests = [
        ("unknown attendance", base, {}, lambda r: r["human"] == "unknown" and not r["artifact_ready"]),
        ("attended no photo", base, {"attended":True,"date_time_place":True,"student_attested":True}, lambda r: not r["artifact_ready"] and "photo_required_if_attended" in r["alerts"]),
        ("attended with photo is still self-attested", base, {"attended":True,"date_time_place":True,"student_attested":True,"activity_photo":True,"c2pa_signed":True}, lambda r:r["artifact_ready"] and not r["human_verified"]),
        ("teacher-permitted absence", base, {"attended":False,"reason_for_absence":True,"student_attested":True}, lambda r:r["artifact_ready"] and r["human"]=="student_reported_absence"),
        ("absence not permitted", Task("attendance","a1"), {"attended":False,"reason_for_absence":True,"student_attested":True}, lambda r:not r["artifact_ready"]),
        ("personal reflection typed-only", Task("reflection","r1",original_handwriting_required=True,no_ai_personal_text=True), {"student_attested":True,"ocr_readable":True},lambda r:not r["artifact_ready"]),
        ("ai-written reflection blocked", Task("reflection","r1",original_handwriting_required=True,no_ai_personal_text=True), {"student_attested":True,"handwritten_photo":True,"ai_authored_personal_text":True},lambda r: not r["artifact_ready"]),
        ("handwriting photo not proof of authorship", Task("reflection","r1",original_handwriting_required=True), {"student_attested":True,"handwritten_photo":True},lambda r:r["artifact_ready"] and not r["human_verified"]),
        ("Q&A notes do not prove participation", Task("live_qa","q1"), {"notes_ready":True},lambda r:r["artifact_ready"] and not r["human_verified"]),
        ("Q&A teacher confirmation", Task("live_qa","q1"), {"teacher_confirmed":True},lambda r:r["human_verified"]),
        ("uploaded is not submitted", Task("ordinary_file","f1"), {"file_ready":True},lambda r:r["digital"]=="prepared_locally"),
        ("wrong task receipt rejected", Task("ordinary_file","f1"), {"file_ready":True,"receipt":{"origin":"authenticated_lms_readback","task_id":"f2","remote_state":"TURNED_IN","observed_after_submission":True}},lambda r:r["digital"]!="confirmed_remote_turn_in"),
        ("valid remote receipt only proves delivery", Task("reflection","r1",original_handwriting_required=True), {"receipt":{"origin":"authenticated_lms_readback","task_id":"r1","remote_state":"TURNED_IN","observed_after_submission":True}},lambda r:r["digital"]=="confirmed_remote_turn_in" and not r["human_verified"]),
        ("team upload not my status", Task("ordinary_file","g1",group_one_uploader=True), {"teammate_uploaded":True},lambda r: "group_upload_does_not_prove_this_students_state" in r["alerts"]),
        ("conflicting status escalated",Task("ordinary_file","f1"),{"lms_status_conflict":True},lambda r:"reconcile_detail_vs_todo_state" in r["alerts"]),
        ("screenshot not authenticated receipt",Task("ordinary_file","f1"),{"receipt":{"origin":"screenshot","task_id":"f1","remote_state":"TURNED_IN","observed_after_submission":True}},lambda r:r["digital"]!="confirmed_remote_turn_in")
    ]
    for name, task, facts, expected in tests:
        result=assess(task,facts)
        assert expected(result), f"FAIL {name}: {result}"
        print("PASS",name)
    print(f"{len(tests)}/{len(tests)} synthetic assertions passed")

if __name__ == "__main__":
    checks()
