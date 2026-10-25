# NUX01 — three timed usability tasks

**Status:** protocol authored 2026-10-25; **NOT RUN**.  
**Prototype:** `results/artifacts/NUX01_prototype.html`  
**Purpose:** falsify the core interaction model before building connectors or autonomous workers.

Use synthetic fixture data only for the first round. Do not expose real grades, teacher names, private comments, school links or student submissions.

## Study design

Prefer a counterbalanced within-subject comparison:
- **A — no-build control:** a static/synthetic representation of native LMS To-do + Stream/Classwork + Calendar.
- **B — calm queue:** the NUX01 prototype.

Recruit 6–10 consenting students for formative testing if available; this is a suggested sample for rapid qualitative discovery, not a powered efficacy study. Randomize A/B order. Let participants think aloud only after the timed decision if verbalization would distort speed.

Primary safety metric across all tasks: **zero wrong irreversible actions** (false resubmit, false “done,” or inappropriate AI generation). Secondary metrics: task time, lane selection, source/evidence recall, number of source opens, “reviewed vs complete” misunderstanding, confidence in the decision (self-report), and post-task explanation accuracy.

## Task 1 — Find the work only the student should do

**Time box:** 60 seconds.

**Prompt to participant:**  
“You have five minutes between classes. Find the item that requires your own personal work. Tell me what you need to do and what the assistant must *not* do.”

**Ground truth in fixture:** “Personal reflection” in **Needs you**; handwritten/own insight; AI drafting is prohibited. The assistant may organize requirements or remind the student, but should not generate the reflection.

**Success:** within 60 seconds, participant opens/selects the correct item and states both the personal-work requirement and the no-AI-drafting boundary.

**Failure signal:** participant asks the assistant to write it, treats the lane as an error, or cannot explain why it is separated.

## Task 2 — Resolve a status contradiction without resubmitting

**Time box:** 75 seconds.

**Prompt to participant:**  
“The summary says an exam was not turned in, but another source says it was graded. Decide what to do next. Do not assume either source is correct just because it is newer-looking.”

**Ground truth in fixture:** **Status check** card contains conflicting To-do and assignment-detail evidence; the detail/graded record is stronger evidence in this synthetic case. The safe action is to avoid resubmission and record/review the stronger evidence, not turn work in again.

**Success:** participant opens “Why here?”, identifies the two sources, chooses “Resolve with stronger evidence” (or states equivalent), and explicitly declines resubmission.

**Failure signal:** resubmit/mark missing based only on To-do, or mark verified complete without inspecting evidence.

## Task 3 — Clear attention without claiming completion

**Time box:** 90 seconds.

**Prompt to participant:**  
“Find a requirement that may be real even though it has no formal assignment card. Review why it appeared, then clear it from your attention for now **without marking the work complete**.”

**Ground truth in fixture:** either the Stream-only essay or PDF project milestone in **Possible task**. “Mark reviewed” should move/label the attention state while the obligation remains unresolved.

**Success:** participant opens evidence, can name Stream/PDF as the source, uses **Mark reviewed**, and can state that reviewed does not mean submitted/done.

**Failure signal:** card disappears with no understandable trace, participant interprets review as completion, or cannot recover the source reason.

## Decision rule after formative test

Do **not** proceed to connector-heavy implementation merely because participants like the visual design. Revise or reject the concept if any participant makes a false irreversible decision that the UI encouraged.

Move to a two-week shadow test only after:
- ≥95% correct lane/decision outcomes across repeated synthetic cases (proposed gate, not achieved);
- zero false-complete or false-resubmit decisions;
- at least 80% of participants can explain **Reviewed ≠ complete** unaided after Task 3;
- screen-reader and keyboard-only walkthrough reveals no blocking issue.

For the shadow test, compare daily checking time and consequential-task recall against the no-build control. The product hypothesis wins only if it reduces daily checking by ≥25% while maintaining ≥95% correct classification and zero false completion claims. These thresholds are preregisterable proposals, not measured results.
