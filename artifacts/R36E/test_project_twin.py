from project_twin import ProjectTwin

p = ProjectTwin()

p.ingest_due("proposal", "Ranked proposals", "2026-11-03..06", "guide", "guide#timeline", "2026-10-16T10:00")
assert p.nodes["proposal"].due == "2026-11-03..06"

p.ingest_due("proposal", "Ranked proposals", "2026-11-04", "announcement", "stream#42", "2026-10-30T09:00")
assert len(p.nodes) == 1 and p.nodes["proposal"].due == "2026-11-04"
assert p.changelog

p.ingest_due("proposal", "Ranked proposals", "2026-11-05", "formal_card", "cw#900", "2026-11-01T08:00")
assert len(p.nodes) == 1 and p.nodes["proposal"].due == "2026-11-05"

p.set_version("proposal", "v1", gate="teacher_approval")
p.approve("proposal", "v1")
assert not p.nodes["proposal"].blocked
p.set_version("proposal", "v2", gate="teacher_approval")
assert p.nodes["proposal"].blocked

p.ingest_status("prelim_exam", "Prelim exam", "not_turnedin", "announcement", "todo#preview", "2026-10-25T08:00")
p.ingest_status("prelim_exam", "Prelim exam", "graded", "submission_detail", "submission#detail", "2026-10-25T08:05")
assert p.nodes["prelim_exam"].status == "graded"
assert p.nodes["prelim_exam"].conflicts == ["graded", "not_turnedin"]

p.receipt("group_slides", "teammate_uploader")
p.receipt("group_slides", "student_acknowledged")
assert p.nodes["group_slides"].shared_receipts == {"teammate_uploader", "student_acknowledged"}

print("PASS 6/6 adversarial fixtures")
print(p.snapshot())
