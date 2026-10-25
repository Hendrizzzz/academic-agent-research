---
id: NCL05
status: done
investigated_at: 2026-10-25
---

# NCL05 — Human versus machine task boundaries

## Bottom line

Do **not** use “AI prepares; human submits.” Use a typed **proof-and-authority contract**. The machine can own discovery, requirement extraction, permitted research/drafting, formatting, file conversion, validation, reminders and receipts. A human must own steps whose assessed value is the student's real-world act, personal authorship, live performance, limited-attempt assessment, or authority to bind a group. Submission depends on rollback/attempt semantics and course policy.

The private Classroom seed contains every boundary: attendance/photo evidence; handwritten first-person work explicitly barring AI-generated content; a project allowing limited AI support but requiring human live Q&A; one-uploader group work; an undated Forms quiz; and a Turnitin essay with a no-AI rule. These patterns generalize: Blackboard has offline assessments; Canvas distinguishes on_paper, quizzes, external tools and online uploads; Moodle can require every group member to submit; Teams collaboration groups need only one member to turn in.

### Scenario decision table

| Scenario | Machine may do | Human checkpoint | Prototype timing |
|---|---|---|---|
| Attendance / original photo | Extract rules; schedule; package files without semantic alteration | Attend and capture authentic evidence | T−24h + one T−15m cue if scheduled |
| Handwriting / personal reflection | Prompt/rubric extraction; blank template; scan/PDF/legibility checks | Write assessed response; confirm captured pages | One request T−24h; immediate if <24h |
| Timed/limited quiz | Check link/window/prerequisites; open landing page | Start, answer, submit unless explicitly permitted otherwise | T−10m readiness cue; no interruptions after timer starts |
| Group deliverable | Assemble draft; rubric checks | Uploader/student confirms team approval | When artifact is ready; one T−2h reminder; silence ≠ consent |
| Ordinary digital file | Generate/format only within AI-use rule; verify type/name | Depends on rollback/attempt risk | Auto-submit only with standing opt-in **and** reversible/unlimited semantics; else preview + confirm |
| Live presentation/Q&A | Research, slides, rehearsal | Student presents/answers | Prep only; no prohibited live answer generation |

**Feasibility discovery:** Google Classroom's documented turnIn and attachment-write APIs can modify only coursework created by the same developer project (or corresponding add-on), so they are **not** a generic write path for ordinary teacher-created work. Canvas does expose student submissions. Two current Canvas MCP projects independently make submission opt-in and/or preview-confirm because attempts may be irreversible. UI automation can bridge gaps, but should not erase that risk boundary.

### Student experience flow

**Detect → classify proof/authority → machine exhausts safe work → one just-in-time human request → resume → submit under the risk rule → verify server receipt/state.** Keep **Ready—awaiting student** distinct from **Done**. C2PA provenance can record media history but cannot prove that an image depicts truth, so it cannot prove attendance.

### Genuine alternatives

**No-build:** native LMS + calendar/reminders + ChatGPT/Gemini for permitted preparation. **Better custom form:** a thin local proof-gate/receipt layer over existing LMS/browser UIs, not a monolithic autonomous submitter.

### What we didn't ask

Accommodation/alternate-evidence rules; proxy authority; whether attempt/resubmission metadata is always machine-readable; preferred reminder burden.

### What would change my recommendation

A supported generic student write API with reliable preview/dry-run, rollback/attempt metadata, and machine-readable per-subtask AI-use rules would justify more automation. Evidence that confirmations create more missed deadlines than prevented mistakes would justify standing per-course authorization.

### Next falsifiable experiment

Replay 12 synthetic cases across Classroom, Canvas, Moodle and Teams and compare no-build vs proof-gate agent on false submissions, missed human actions, false “done,” interruptions, and time-to-valid receipt.

**Evidence:** research/artifacts/NCL05_EVIDENCE.md; private seed: context/CLASSROOM_RECONNAISSANCE.md.
