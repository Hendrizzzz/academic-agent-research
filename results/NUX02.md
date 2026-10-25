---
id: NUX02
status: done
investigated_at: 2026-10-25
---

# NUX02 — Almost-invisible background assistant

## Bottom line

Make the default product **a quiet tray/menu-bar companion, not a dashboard**. It should keep a local source/coverage ledger, batch ordinary changes into predictable reviews, interrupt only when a change alters the student's near-term action, and open a full dashboard only for planning or reconciliation. The original private Classroom reconnaissance was read directly; it shows why “silent = safe” is false: actionable work appeared outside formal cards, linked PDFs held future milestones, status views conflicted, and group/human-only work required different evidence. No identifying details are reproduced here.

Public evidence supports fewer, predictable interruptions. Phone notifications alone can impair attention; a two-week randomized field experiment (n=237) found three notification batches/day improved reported attention/control and reduced stress versus normal delivery, while suppressing alerts entirely increased anxiety/FoMO. Windows and Apple guidance independently says notifications should be useful, non-noisy and actionable. Canvas already supports immediate/daily/weekly delivery and coalesces some rapid instructor edits. See the [evidence notebook](../research/artifacts/NUX02_evidence.md).

## Alternative experience flow

1. Background collectors scan authorized sources and hash changes; unchanged polls are invisible.
2. Ordinary new work, grades, future PDF milestones and non-urgent edits enter the next 08:00/15:00/21:00 digest.
3. Only exceptions interrupt: unfinished work under 24h, same-day requirement/schedule changes, action-changing status conflicts, or coverage failures that invalidate confidence.
4. Clicking the tray opens a compact “next action + evidence + coverage” panel; sensitive task details stay out of lock-screen notifications.
5. The dashboard is secondary: weekly planning, multi-source conflicts, project dependencies, history and settings.

The [interactive prototype](../research/prototypes/NUX02_tray_prototype.html) includes Quiet, Digest, Urgent and **Coverage incomplete** states. Stale/offline/auth-failed scans never look “all clear,” and “upload seen” never becomes “submitted” without authoritative receipt.

## Interruption-count test

I executed a de-identified 22-event synthetic trace, not a user study. Dashboard-first produced **16 attention calls / 16 full-window opens**; exception-first produced **9 / 2**, batching 12 ordinary items into five digests while preserving four immediate exceptions: **43.8% fewer attention calls and 87.5% fewer full-window opens**. See the executable [model](../research/artifacts/NUX02_interruption_model.py) and [test protocol](../research/artifacts/NUX02_test_protocol.md). These numbers validate routing arithmetic only.

## Alternatives, limits, decision trigger

**Best no-build alternative:** native LMS notifications + OS Focus/scheduled summaries + one deliberate daily/weekly source audit. It costs nothing and may suffice where instructors consistently encode due dates and requirements, but it is weaker for hidden Stream/PDF/conflict cases.

A browser-only extension is useful for overlays but should not own durable scheduling because Chrome Manifest V3 workers are non-persistent. A small Tauri companion is technically plausible; Classroom Pub/Sub push is optional rather than baseline because Google requires Cloud Pub/Sub setup with billing enabled.

**What we didn't ask:** actual interruption tolerance, OS/accessibility stack, preferred digest times, battery/CPU cost, real polling latency, or how many false escalations destroy trust.

**Overlooked opportunity:** make “quiet” a verifiable freshness state, not an absence of messages.

**What would change my recommendation:** if cross-LMS testing shows more critical misses or false “all clear” judgments, default back to dashboard/daily audit. If native LMS + calendar catches representative hidden-source fixtures reliably, do not build the companion.

**Next test:** counterbalanced 8–12 consented students across at least two LMSs on hidden-prose, attachment-milestone, contradiction and team/human-only scenarios; require non-inferior critical-change detection plus at least 40% fewer full-window opens.
