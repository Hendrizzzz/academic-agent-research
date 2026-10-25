# NCL02 — synthetic document-derived project timeline / dependency witness

**Fixture provenance:** Reconstructed solely from the dated October 25, 2026 read-only account reconnaissance at [the private original](../../context/CLASSROOM_RECONNAISSANCE.md) (not a fresh extraction of the restricted guideline PDF). Course/project names, account-specific links, teacher names and grades are deliberately omitted. The schedule is an *illustrative ledger*, **not** an official Classroom assignment feed or proof of a live deadline. No times/time zones were verified; no 23:59 defaults are applied.

## Timeline snapshot (as observed October 25, 2026)

| Ledger ID | Date/interval in 2026 | Source-backed wording / action | Authority and registration state |
| --- | --- | --- | --- |
| proposals | Nov 3–6 | Submit at least three ranked proposals | PDF guideline; **no matching Classwork card observed** |
| approval | Unspecified | Approval required before proceeding | PDF guideline; **human/teacher approval gate**, not a fabricated due date |
| consultations | Nov 9–Dec 1 | Consultations and writing | PDF guideline; overlapping work interval, **not** a daily submission |
| intro_methods | Nov 16 | Introduction and Methods | PDF guideline; no independently verified upload target |
| revised_sections | Nov 23 | Revised Results / Discussion / Conclusion | PDF guideline; no independently verified upload target |
| finalize | Nov 24–Dec 1 | Finalize paper, models and prototype | PDF guideline; interval, not seven assignment cards |
| submission | Dec 2 | Final submission | PDF guideline; **submission destination and hour unknown** |
| defenses | Dec 3–10 | Defense window | PDF guideline; individual slot and presentation mode not observed |

A separate Oct 22 announcement called for topic scouting on Oct 23: a **context event**, not evidence of a formal proposal hand-in. A different course's Nov 3 formal group report must **not** be linked to this project's proposals by date similarity. Other deliverables described in the private report (such as model/prototype evidence, video and peer report) are tracked as requirements under their relevant milestones, **not** invented independent Classroom assignments.

## Dependency graph

~~~mermaid
flowchart LR
  P[3 ranked proposals: Nov 3–6] -->|teacher approval required| A{Approval recorded?}
  A -->|gate| I[Introduction + Methods: Nov 16]
  A -->|gate| R[Revised results etc.: Nov 23]
  A -->|gate| F[Finalization: Nov 24–Dec 1]
  I -.->|planning dependency| F
  R -.->|planning dependency| F
  F -.->|planning dependency| S[Submission: Dec 2]
  S -.->|planning dependency| D[Defense window: Dec 3–10]
  C[Consultations + writing: Nov 9–Dec 1] -.->|overlaps/supports| I
  C -.->|overlaps/supports| R
~~~

**Solid gates** represent an explicit approval requirement summarized by the original reconnaissance. **Dashed lines** are researcher-proposed planning/order aids, not independently confirmed teacher instructions. Consultations overlap drafts: their *end date* cannot be a finish-before-start prerequisite. The proposal interval does not imply a precise submission time or individual slot.

## Persistent record and merge contract

~~~yaml
id: submission                         # durable milestone ID
course_key: local-private-course-alias # never compare across courses by title/date alone
kind: guideline_milestone              # NOT formal_classroom_assignment
window: {start: '2026-12-02', end: '2026-12-02', due_time: null, timezone: null}
source: {kind: guideline_pdf, version: sha256_of_authorized_copy, anchor: 'schedule: final submission', observed_at: '2026-10-25'}
coverage: {classwork: inspected_as_of_2026_10_25, matching_event: not_observed}
lms_link: null                         # set only when separately confirmed
submission_receipt: null               # event/link is not proof of submission
flags: [needs_submission_destination_check]
~~~

On any update: retain the old source/version/date; link only an independently corroborated, *same-course* LMS item; keep PDF and LMS dates side by side if they disagree. The missing-event result is **not_observed_in_inspected_scope**, or **coverage_unknown** for blocked/partial scans—never “no assignment exists.” Actual completion and teacher approval require their own evidence, separate from a generated plan.

## Recovery scenarios and test oracle

- **No LMS card:** preserve the PDF schedule and show a document-sourced milestone, not a “Missing” Classroom card.
- **Incomplete scan / unreadable link:** preserve prior version and present coverage as unknown; do not call it current.
- **New matching title:** propose a link for review, but do not merge solely on title or same day.
- **Teacher publishes a formal item:** when course and source relationship are confirmed, link its ID while retaining the original milestone ID; do not duplicate obligations.
- **Contradictory dates / revised PDF:** keep both dated statements, mark conflict/change and request targeted verification; never silently replace the original.
- **Gate, group and completion:** a deadline alone cannot prove proposal approval, a group upload, an individual's own submission, or successful defense.

Runnable test implementation: [NCL02_milestone_probe.py](NCL02_milestone_probe.py); recorded execution: [NCL02_probe_results.md](NCL02_probe_results.md).
