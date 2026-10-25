# NUX01 evidence register

**Investigation date:** 2026-10-25 (Asia/Manila)  
**Scope:** independent UX/product research for a calm student academic inbox. Public documentation, public GitHub code/README inspection, peer-reviewed/HCI guidance where accessible, and direct read of the private original Classroom reconnaissance. No authenticated LMS was modified; no social interaction or school submission occurred. No interviews or usability sessions were run.

## Private challenge fixture — direct read, de-identified

Source: `context/CLASSROOM_RECONNAISSANCE.md`, private repository, observed 2026-10-25. The report was read directly; the shorter sanitized index was not substituted.

Relevant *patterns only*:
- formal Classwork cards did not cover every actionable requirement;
- one actionable essay appeared only in a Stream announcement;
- future project milestones were specified inside a linked PDF before matching formal cards existed;
- one To-do preview contradicted stronger assignment-detail completion evidence;
- a group task could be legitimately turned in with no file attached by this student because another member uploaded the shared artifact;
- an external form could count as completion without a Classroom attachment;
- some work explicitly required personal, handwritten, non-AI reflection;
- external Forms/Turnitin-style handoffs and undated work make “missing,” “actionable,” “submitted,” and “needs human” different concepts.

These are observations from one account on one date, not universal rates. This artifact omits teacher identities, grades, school-only links, private comments, and account identifiers.

## Public product evidence

| Source | Verified observation | UX implication |
|---|---|---|
| Google Classroom Help — [Find your Classwork](https://support.google.com/edu/classroom/answer/6020284) | Classroom exposes upcoming work, announcements, late/missing views and points students toward Gemini for “what’s due” and assignment/announcement summaries. | Native UI is a serious baseline; a new product must beat it on cross-source reconciliation, not merely list assignments. |
| Google Classroom Help — [View due dates and events in a calendar](https://support.google.com/edu/classroom/answer/6272985) | Only items with due dates appear in Classroom/Google Calendar. | Calendar presence is positive evidence; calendar absence is not task absence. |
| Gemini Apps Help — [Google Classroom connected app](https://support.google.com/gemini/answer/16865250) | Eligible 18+ school-account users can retrieve recent assignments, due dates/details, announcements and create study plans; admin settings govern access. | **No-build control:** Classroom + Gemini can cover much of the obvious query experience. It should be benchmarked before custom ingestion. Documentation does not promise exhaustive attachment/prose task discovery. |
| Instructure — [Canvas student To Do/sidebar](https://community.instructure.com/en/kb/articles/662818-how-do-i-use-the-to-do-list-and-sidebar-in-the-dashboard-as-a-student) | Sidebar shows up to seven items; some non-online/no-submission assignments show only until due date; removed items stay removed; Canvas submissions disappear automatically. | A calm inbox should preserve source lineage and distinguish “hidden from native feed” from complete. |
| Moodle 5.2 — [Timeline block](https://docs.moodle.org/502/en/Timeline_block) | Dashboard shows max two weeks of overdue history and five activities per course before “Show more”; restricted activities are absent until accessible. | Feed eligibility and truncation must be visible as coverage state, not converted to “all clear.” |
| PowerSchool — [Schoology overdue notifications](https://uc.powerschool-docs.com/en/schoology/latest/overdue-notifications-for-students-and-parents) | Overdue requires visibility/submission/category conditions; LTI/external-tool materials do not automatically generate overdue submissions because Schoology does not detect those submissions. | External completion needs its own receipt state. |
| Anthology — [Blackboard Activity](https://help.anthology.com/blackboard/student/en/getting-started/navigate-outside-a-course/activity-page.html) | Upcoming shows top five next-seven-day events; dismissing an Important stream item removes the notification even though original content remains. | “Notification reviewed/dismissed” must not equal “obligation complete.” |
| Microsoft — [Turn in an assignment in Teams](https://support.microsoft.com/en-us/education/assignments/turn-in-an-assignment-in-microsoft-teams) | For group assignments, one member can turn in for the group; status also distinguishes late, not turned in and undo. | Team uploader evidence and each student's responsibility/status must remain separate. |

## Human attention and accessibility

- **Notification batching:** Fitz et al., *Computers in Human Behavior* (2019), “Batching smartphone notifications can improve well-being.” A field experiment (reported N=237) found scheduled batches reduced interruptions and improved some well-being outcomes relative to usual notifications; fully disabling notifications was not uniformly better. DOI: https://doi.org/10.1016/j.chb.2019.07.016. This supports testing digest-first delivery, not claiming one cadence works for every student.
- **Interruption reduction:** Storch et al., *Journal of Occupational Health* (2023), open article: https://pmc.ncbi.nlm.nih.gov/articles/PMC10244611/ . Experimental reduction of notification-caused interruptions improved performance/strain measures in the studied work setting. Transfer to student academic work is plausible but unproven.
- **Accessibility:** W3C WCAG 2.2 Understanding SC 4.1.3: https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html . Important status changes can be announced to assistive technology without moving focus. Prototype uses a polite live region and keeps focus on the student's current action.
- **Uncertainty caution:** 2026 research on visual uncertainty cues in LLM-assisted decisions reports that confidence-style cues can sometimes increase reliance, including on wrong outputs. DOI: https://doi.org/10.1016/j.chbah.2026.100307. Therefore the prototype emphasizes inspectable evidence state rather than a synthetic “82% confident” badge. The full publisher page was not accessible in this research environment; this is a cautious design hypothesis to test, not a settled rule.

## Public student/community signal — anecdotal only

Recent public r/canvas discussions describe students hunting across modules, announcements, syllabus, grades or external tools when To-do/calendar did not match their mental model. These are self-selected anecdotes, useful for failure-mode discovery but not prevalence:
- https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/
- https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/

No private/student-identifying data from the repository was posted to external services.

## Competing products / no-build

### Native + Gemini + Calendar — strongest zero-new-spend control

For a Google Classroom student whose admin permits the Classroom connected app, the lowest-maintenance baseline is: native Classwork/Stream/To-do, query Classroom through Gemini for recent assignments/announcements, use Calendar for due-dated work, and perform a brief deliberate Stream/attachment review twice daily. This is not claimed to be complete; it is the control a custom inbox must beat.

### CanvasBuddy — useful concept, not a universal answer

Public repository inspected 2026-10-25: https://github.com/philipnisevich/CanvasBuddy

Its README describes a Canvas dashboard with grades, upcoming, missing work and a Claude-powered course assistant. Setup uses Canvas credentials plus Supabase/Brevo and an Anthropic API key for AI features. Repository metadata showed active 2026 development but no license field in the inspected metadata. It demonstrates the dashboard/assistant pattern, not a proven zero-spend, cross-LMS, low-maintenance replacement for this case. It was inspected, not installed or executed.

### Manual planners

A conventional manual planner can be calmer and more trustworthy than scraping because the student chooses each entry, but it creates duplicate-entry maintenance and does not solve source discovery. Treat it as a baseline, not an inferior straw man.

## Prototype design rules derived from evidence

1. **Four lanes, not one priority score:** Do next / Possible task / Status check / Needs you.
2. **Reviewed ≠ complete:** clearing attention is a local state only.
3. **No false all-clear:** if a source is blocked, stale or uninspected, say so.
4. **Explain placement:** every card has “Why here?”, source type, last checked and missing evidence.
5. **Completion requires authoritative evidence:** never infer completion from disappearance, notification dismissal, teammate ownership, or a calendar gap.
6. **Human-only work is not “blocked automation”:** present the smallest useful scaffold (requirements/checklist/source retrieval) without drafting prohibited/personal content.
7. **Quiet by default:** batch ordinary discoveries; interrupt only for material requirement changes, near-term deadlines, or decisions that block the next safe action.
8. **Accessible status:** no color-only semantics; logical focus order; polite non-focus-stealing updates.

## Limitations

- One private Classroom case is a challenge fixture, not a representative sample.
- Public vendor documentation describes product rules, not actual school configuration or reliability.
- Community posts are anecdotal.
- CanvasBuddy and other OSS alternatives were source-inspected only; no install/runtime/security benchmark was run here.
- The HTML prototype is synthetic and inspectable but **not usability-tested**.
- No claim is made that “three notifications per day” is optimal for this student; batching is a hypothesis to test.
