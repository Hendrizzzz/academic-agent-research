---
id: NIN14
status: done
investigated_at: 2026-10-25
---

# NIN14 — Find unknown unsolved user needs

## Bottom line

Blind-first public research found a gap more specific than deadline discovery: **an LMS affordance is not the same thing as academic permission**. A student may see `New Attempt`, `Unsubmit`, `Mark as done`, or editable returned work even when the instructor's actual policy forbids a regrade, requires a discussion first, or treats a malformed replacement as late. Current student tools mostly synchronize, prioritize, plan, or explain work; LMSs expose actions. Neither reliably answers: **“May I legitimately do what this button lets me do?”**

## Source-backed undiscovered-jobs inventory

| Job | Evidence |
|---|---|
| Before resubmitting, know whether a technically available retry is academically allowed and whether permission is required first. | A student explicitly asked why Canvas offered resubmission when the professor would not regrade; professors report repeated unsolicited resubmissions despite written “discussion first” policies. [Reddit, 2023-06-17](https://www.reddit.com/r/college/comments/14bdi1i/) · [Reddit, 2026-07-19](https://www.reddit.com/r/Professors/comments/1v0ekl0/students_resubmitting/) |
| Distinguish platform state from course meaning. “Returned” can reopen editing; “Mark as done” becomes “Turned in”; due date and final availability can differ. | Google documents returned work as editable/resubmittable and “Mark as done” as a turned-in state; Canvas separately models due and availability/attempt limits. [Google Classroom Help](https://support.google.com/edu/classroom/answer/6020285) · [Google grading help](https://support.google.com/edu/classroom/answer/6020294) · [Canvas guide](https://community.canvaslms.com/html/assets/Canvas_for_Elementary_Student_Guide.pdf) |
| Recover from a wrong/corrupt upload without creating a second problem. | LSE warns that submitting to the wrong Turnitin-enabled activity can make the correct submission appear as a 100% self-match until the first is removed; students publicly describe grade loss and ad-hoc screenshot/version-history proof. [LSE, 2025-08-22](https://lse.atlassian.net/wiki/spaces/TUR/pages/1981054977/) · [CSULB Reddit, 2024-10-22](https://www.reddit.com/r/CSULB/comments/1g9p2dv/) |
| Teachers need fewer policy disputes caused by UI that implies permission. | A July 2026 professor reported weekly resubmissions despite a clear discussion prerequisite; peers recommended mechanically limiting attempts, showing configuration is the current workaround. [Reddit, 2026-07-19](https://www.reddit.com/r/Professors/comments/1v0ekl0/students_resubmitting/) |

## Novel service concept — Academic Action Firewall

A local/read-only browser layer labels high-stakes LMS actions **permitted / forbidden / permission-required / unknown** before the student acts. It cites the controlling syllabus, assignment, announcement, rubric, or instructor comment and keeps technical capability separate from policy. Example: “Canvas offers New Attempt, but the syllabus says one graded attempt and no revision exception is present → ask first.” It never submits work.

This is materially different from Cubbie, Uluru, StudentVision, Heartily, and similar current planners I spot-checked: they sync assignments, plan work, or clarify instructions, but I found no first-class mapping from platform affordances to instructor policy. The strongest competing solution is better instructor configuration (attempt limits, lock dates); if consistently used, that is preferable and needs no new product.

**Impact on real student work:** fewer accidental policy violations, late-state changes, self-plagiarism confusion, and teacher regrade churn.

**Limitations:** public self-reports do not establish frequency; product review was a spot-check, not exhaustive; some schools configure LMS controls correctly. After the blind concept was locked, the repo's emergent-question log showed submission-receipt ideas were already present, so the second-pass concept was deliberately narrowed to affordance-policy mismatch rather than claiming receipts as novel.

**What we didn't ask:** how often this causes actual grade loss versus anxiety; whether warnings help accessibility or add friction; whether students trust a policy interpretation layer.

**What would change the recommendation:** if ≥90% of high-stakes actions in a real-course sample are already enforced correctly by LMS settings, or if false warnings exceed 5%.

**Next falsifiable experiment:** 30 synthetic or consented tasks across Canvas/Classroom/Moodle, including 10 deliberate policy-affordance mismatches. Compare native UI vs a static firewall overlay on wrong-action rate, time-to-correct-action, teacher clarification messages, and false warnings. Stop if the overlay does not materially reduce wrong actions.
