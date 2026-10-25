---
id: NUX01
status: done
investigated_at: 2026-10-25
---

# NUX01 — Calm academic inbox

## Decision-ready synthesis

**Bottom line:** Prototype a **thin calm evidence queue**, not another semester calendar and not a self-submitting agent yet. The student should see four semantically different lanes: **Do next** (evidenced action), **Possible task** (requirement-like evidence not yet formalized), **Status check** (conflicting/insufficient completion evidence), and **Needs you** (personal facts, participation, team ownership, approval, or work the course requires the student to do personally). The key interaction is **Reviewed ≠ complete**: a student may clear attention without converting uncertainty into a false “done.”

The private 2026-10-25 Classroom reconnaissance is unusually diagnostic: formal cards coexisted with a Stream-only essay, project milestones inside a PDF, an undated external-form quiz, a To-do/detail status conflict, a group submission where another member held the upload evidence, and explicitly human-only reflection work. These are one student's observations, not prevalence estimates. Public LMS documentation shows the same *class* of incompleteness through different rules: Google Classroom calendars only show due-dated items; Canvas' sidebar shows up to seven To-do items; Moodle Timeline shows five per course and can hide restricted activities; Schoology's overdue surface excludes some LTI/external-tool completions; Blackboard lets students permanently dismiss an Activity notification without deleting the underlying content; Teams group assignments can be turned in by one member.

**Design consequence:** do not rank everything into one urgent list. Each card should state **why it is here, source(s), last checked, and what evidence is missing**. “No work” becomes “no evidenced action; sources still unchecked/stale” when coverage is incomplete. Use batched, non-focus-stealing updates; reserve interruption for a material requirement change, imminent deadline, or blocked human decision. Avoid an AI confidence percentage as the primary trust signal: source state and contradiction are inspectable.

**Strongest competing solution:** before building ingestion, test a zero-new-spend no-build workflow: native Classroom Classwork/Stream/To-do + Classroom in Gemini (when the school enables it) + Calendar + a short twice-daily source review. Gemini officially retrieves recent assignments, due dates/details and announcements, but that does not establish complete extraction from attachments or hidden prose. A manual planner is simpler but duplicates entry; CanvasBuddy demonstrates the dashboard/AI pattern for Canvas but needs Canvas credentials plus separate hosted/API infrastructure and is not a drop-in zero-spend universal solution.

**Impact on real student work:** the queue should reduce repeated checking without falsely automating personal reflection, group ownership, external handoffs, or contradictory completion state. It is a coordination surface first; generation can happen behind a card only after the card's evidence and policy permit it.

**What we didn't ask:** Does evidence labeling calm students or add cognitive load? Which source labels are actually understood on mobile and by screen-reader users? How many “possible” items become genuine obligations? Does a “Needs you” lane feel protective or patronizing? What review cadence avoids both alert fatigue and late discovery?

**Overlooked opportunity:** manage **attention debt** separately from deadline debt. A possible task can age because its source is stale or unreviewed even when no due date exists.

**What would change my recommendation:** Build nothing if a two-week consented/no-build shadow test matches consequential-task recall with ≤5 minutes/day of review. Proceed only if the calm queue beats that control with **≥95% correct lane classification, zero false-complete/resubmit decisions, and ≥25% less daily checking time**. These are proposed thresholds, not achieved results.

**Next falsifiable experiment:** run the three counterbalanced timed tasks in [NUX01_usability_tasks.md](artifacts/NUX01_usability_tasks.md), then a two-week shadow trial with read-only/synthetic or teacher-owned data.

## Artifacts

- [Interactive low/high-fidelity prototype](artifacts/NUX01_prototype.html) — standalone HTML; synthetic data; no LMS writes.
- [Timed usability protocol](artifacts/NUX01_usability_tasks.md) — three tasks, success criteria and comparison plan; **not run**.
- [Evidence register](artifacts/NUX01_evidence.md) — source-by-source claims, public links, private-evidence boundary, alternatives and limitations.
