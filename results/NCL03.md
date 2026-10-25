---
id: NCL03
status: done
investigated_at: 2026-10-25
---

# NCL03 — State contradictions and authoritative receipt

## Decision-ready synthesis (investigated 2026-10-25)

**Bottom line.** Do **not** resolve a Classroom task by assigning a single global label such as “missing”, “graded”, or “done”. Keep separate, source-linked lanes for **student submission state, grade/return status, whether another action is required, whether the submission window is open, group ownership, and external destination receipt**. Start with an exception/receipt layer over native Classroom.

**Evidence.** The directly read [private original reconnaissance](../context/CLASSROOM_RECONNAISSANCE.md) records a graded assignment whose To-do preview says not turned in, a closed/missing item, and a group task where a peer uploaded the file while the student's own record had no attachment. These are **2026-10-25 observations in one account**, not live checks or general incidence estimates. Google documents `StudentSubmission.state`, `late`, `assignedGrade`, `draftGrade`, `submissionHistory`, and `updateTime` as distinct fields; it also allows missing work to receive an automatic **draft** zero. Consequently **grade ≠ proof of turn-in**, and **no individual file ≠ proof of failure**. A teacher publicly complained in January 2026 that Classroom To-do concealed graded zeros and undated work, supporting the concern without estimating prevalence. [S1–S4, S7]

**Critical blind spot.** Google explicitly allows teachers to stop accepting submissions, including when there is no due date. The published `CourseWork` schema inspected here does **not expose an obvious read-only “accepting submissions” field**; `submissionModificationMode` describes editability, not closure. Thus a past due date cannot establish “closed”, nor can an API-only planner safely promise late submission. Record a fresh authorized UI observation, or report **acceptance unknown**. Never test by making a real submission. [S5–S6]

**Precedence, not infallibility.** Prefer correctly scoped, fresh, directly retrieved student-submission state and history for **remote platform state**; prefer a refreshed assignment detail over To-do as a **UI interpretation**, while retaining their disagreement. Recheck after apparent submission or status change; preserve the former state when work is reclaimed or reassigned. A grade or a `RETURNED` state without turn-in history confirms assessment/return, **not necessarily a student upload**. An external Form/Turnitin receipt proves only that destination, and a teammate’s upload proves neither the student's own record nor participation. [S1–S3, S8–S10]

**Alternatives.** **No-build control:** use Classroom Classwork/Your work plus assignment detail/history and a small dated, source-linked manual exception log; ask the teacher about closed work. **Selective reuse:** read-only Classroom MCP tools exist; one public MCP implementation openly documents that turning in teacher-created work via its server fails with project-permission errors. Canvas-MCP has separately shipped guarded student submission with preview/confirmation, suggesting a reusable UX pattern but not proving Classroom compatibility. Neither project was installed or authenticated here. [S11–S12]

**Test performed.** An isolated, standard-library-only Python probe ran **16/16 synthetic tests passing**, covering state transitions, reclaim/resubmit, stale-preview disagreement **active → resolved → reopened**, graded-without-upload, closed/reopened, group-only and external receipts, uploaded-but-not-turned-in, cross-student isolation and old history replay. These validate **prototype invariants only**. See [`research/artifacts/NCL03_state_probe.py`](../research/artifacts/NCL03_state_probe.py).

**Next falsifiable experiment.** Shadow-read 12 *consented* or synthetic tasks; compare native Classroom against the ledger. Count **false “submitted”**, **false “all clear”**, mismatched student/assignment IDs, unresolved closures, and extra minutes of user checking. Fail the proposed integration if it creates even one confident but unverified remote receipt.

**What we didn't ask.** Can any student-visible permitted endpoint expose the exact acceptance toggle? Does an instructor regard a peer upload as satisfying *every* teammate, or require separate acknowledgments? Can school OAuth policy permit read-only student submissions and source-history? Does a fresh UI detail supersede an older API cache, or merely differ in terminology?

**What would change my recommendation.** A documented student-readable closure flag, robust native no-build coverage across hidden channels, or a repeatable zero-false-receipt integration test would reduce or eliminate the case for a custom exception layer. Conversely, repeated undetected conflicts would justify a limited local audit/receipt service before investing in academic generation.

## Field-by-field precedence and reversible resolution policy

| Question / lane | Prefer (in order) | Cannot infer; action on conflict |
|---|---|---|
| **Identity and assignment** | Exact course ID + coursework ID + student ID + destination; explicit user/account scope | Never merge same-titled tasks, teammates, or mirrored course copies. |
| **Submission now** | Fresh `studentSubmissions.get`/complete `list` result + `state`/`updateTime` → fresh assignment-detail status → To-do badge | `TURNED_IN`, `RETURNED`, `RECLAIMED_BY_STUDENT`, `CREATED`/`NEW` are distinct. Preserve stale UI disagreement; account for API failure/pagination. |
| **Turn-in event/receipt** | Typed `submissionHistory.stateHistory` with event timestamp and actor; or matching fresh remote post-action readback → explicit current detail confirmation | A status preview, attachment, send-button click or grade alone does **not** prove a turn-in event. Prior event remains historic after reclaim. |
| **Grade** | `assignedGrade`/`gradeHistory` → graded detail; store `draftGrade` separately | Missing-policy draft zero, returned grade, and grade-before-return do not establish an upload. |
| **Acceptance/closure** | Newly refreshed authorized UI says accepts/closed; teacher instruction if UI inaccessible (flag as reported, not tested) | Published `CourseWork` fields lack a clear toggle; past due, `late`, and `submissionModificationMode` are **not** confirmation. |
| **Required revision** | Explicit teacher reassignment/comment or student-visible returned-for-revision instruction | `RETURNED` may include graded completion or feedback; do not declare “no action required” from state alone. |
| **Group work** | Exact own submission + own history, peer-uploader receipt, teacher-specific rule, per-member acknowledgment as **separate** fields | Never copy teammate's receipt into another student's submission identity. |
| **External Forms/Turnitin/offline** | Native destination acknowledgment (timestamp/ID if supplied), teacher confirmation where relevant | Does not convert Classroom state or prove personal attendance/authorship. |
| **Local artifact** | Local final bytes and hash, locally saved/approved status | “Prepared”/“uploaded” is not “turned in”; no remote receipt exists until verified. |

**Disagreement record (synthetic; immutable observations, reversible interpretation):**

```json
{
  "key": ["C1", "W1", "S1", "ui_detail_vs_todo"],
  "facts": [
    {"ref": "synthetic:todo-v1", "label": "MISSING", "at": 1},
    {"ref": "synthetic:detail-v1", "label": "GRADED", "at": 2},
    {"ref": "synthetic:todo-v2", "label": "GRADED", "at": 3},
    {"ref": "synthetic:todo-v3", "label": "MISSING", "at": 4}
  ],
  "transitions": [["active", 2], ["resolved", 3], ["reopened", 4]],
  "selected_lane": "detail-graded, remote-turn-in-UNVERIFIED",
  "next_check": "refresh exact student submission + assignment detail"
}
```

Production receipts should include source/provider, exact object/student identity, source timestamp, observation timestamp, actor if exposed, source/deep link, remote response identity or safe digest, destination, and capability/coverage errors. Protect private tokens, comments, grades and names. A screenshot is corroborating evidence, not a receipt-equivalent server response.

## Test coverage and limits

Run from the artifact directory: `python -m unittest -v NCL03_state_probe.py`. **Observed on 2026-10-25: 16 tests, 0 failures, 0 errors** (Python standard library; synthetic only). Cases: NEW → TURNED_IN → RECLAIMED → TURNED_IN; MISSING vs GRADED → agreement → conflict; assigned grade without turn-in; draft-zero; returned without history; grade/preview disagreement; closure and re-opening; old due date; peer upload; attachment-free turn-in; external receipt; upload without turn-in; late turn-in; two users' isolation; detail-only graded; replayed old history after reclaim. The toy policy does **not** implement OAuth, server event replay normalization, browser reliability, persistent storage, audit security, or real LMS interactions; do not deploy it as an autonomous submitter.

## Public evidence / competing implementations (read 2026-10-25)

- **S1** Google Classroom API, [`StudentSubmission` fields, states and histories](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions).
- **S2** Google, [list/get a student's submissions; roles and pagination](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/list).
- **S3** Google Classroom Help, [graded/turned-in/returned/assigned teacher-facing meanings](https://support.google.com/edu/classroom/answer/16643267).
- **S4** Google Workspace Updates, [manual missing/complete and automatic draft score](https://workspaceupdates.googleblog.com/2024/07/adding-missing-grade-state-to-gradebook-google-classroom.html) (2024-07-02).
- **S5** Google Workspace Updates, [stop accepting submissions with or without strict due date](https://workspaceupdates.googleblog.com/2023/07/disable-submissions-after-due-date-in-google-classroom.html) (2023-07-27).
- **S6** Google Classroom API, [published `CourseWork` fields](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork).
- **S7** Google Classroom Community, [teacher's first-person To-do omissions](https://support.google.com/edu/classroom/thread/403750398/to-do-list-confusing-for-students) (2026-01-21; anecdote).
- **S8** Moodle Docs, [a saved file may remain draft/not submitted](https://docs.moodle.org/503/en/Assignment_submissions).
- **S9** Canvas, [missing policies can assign grades without submissions](https://community.instructure.com/en/kb/articles/660857-how-do-i-apply-a-missing-submission-policy-in-the-gradebook) (updated 2026-08-17).
- **S10** Microsoft, [Teams group assignments and individual grades](https://support.microsoft.com/en-us/education/assignments/grade-return-and-reassign-assignments).
- **S11** GitHub, [zainf2327/mcp-classroom advertised student tools and own-project submit restriction](https://github.com/zainf2327/mcp-classroom); compare [Google's primary source permission limits](https://developers.google.com/workspace/classroom/guides/manage-coursework). Public README claim only, not an install test.
- **S12** GitHub, [vishalsachdev/canvas-mcp issue #170 owner comment](https://github.com/vishalsachdev/canvas-mcp/issues/170) (2026-08-19; guarded student write surface), not Classroom functionality.