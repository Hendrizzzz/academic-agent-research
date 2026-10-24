---
id: NXP01
status: done
investigated_at: 2026-10-25
---

# NXP01 — Classroom workload ethnography

## Bottom line

**Build a truthful discovery-and-handoff layer only if it beats a no-build routine; do not start with an autonomous homework finisher.** Across platforms, the failure is often an *unrecorded or misclassified obligation*, not inability to generate a document. A student can diligently check To-do and still miss a syllabus instruction, changed announcement, external activity or proof-of-submission step. Public first-person [Canvas accounts from September 2026](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/) describe exactly that; the [original private Classroom reconnaissance](../context/CLASSROOM_RECONNAISSANCE.md) offers a concrete, de-identified test seed, **not** a population estimate.

## Three evidence-grounded one-day journeys

These are **reconstructed composites, not actual observed diaries or interviewed participants**; clock sequence is illustrative.

**1. App-first, low-maintenance student:** Morning: opens Classroom/Canvas Upcoming or mobile To-do and plans around visible due dates. During class: a teacher announces work, or an external tool contains a requirement not mirrored in To-do. Evening: finishes visible cards, sees little pending, but later discovers an omitted or undated activity. First-person [Classroom](https://www.reddit.com/r/GoogleClassroom/comments/ksnhke/) and [Canvas mobile](https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/) reports support the visibility failure, not its frequency. **Need:** honest source coverage and an exception, not more alerts.

**2. Meticulous, manual-planning student:** At the week's first work session, scans syllabus PDF, modules, announcements, calendar, undated tasks and grades; enters the coming week in a spreadsheet. A later change forces rechecking or re-entry. Evening: uses source instructions—not just a due-date tile—to finish. A [September 2026 commenter described that Monday spreadsheet ritual](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/). **Need:** source-linked *changes since last check*, preserving student control.

**3. Team/offline-evidence student:** Before working, reads a project PDF and updated Stream directions. During work, one teammate owns the shared upload; another student must acknowledge it. A handwritten reflection, class participation or external Form may require personal evidence. At night, “file exists,” “I clicked Turn in,” and “teacher received it” are different statements. The private reconnaissance observed these *formats*; a [Teams student's upload-versus-Turn-in confusion](https://www.reddit.com/r/MicrosoftTeams/comments/mnhxd4/) independently illustrates the distinction. **Need:** owner, evidence and verified receipt fields; no fabricated personal work.

## Competing solutions and consequences

**Serious no-build baseline:** native LMS Classwork/Assignments + Stream/Modules + Canvas undated list/iCal where available + a weekly source-linked sheet; no new expenditure. **Potential no-build upgrade:** Gemini `@Classroom` can summarize assignments *and announcements*, but requires an eligible 18+ **school account**, admin access and supported settings—not a personal Gemini subscription ([Google](https://support.google.com/gemini/answer/16865250)). **Small-build alternative:** pilot an existing [read-only Classroom MCP](https://github.com/Mattlo0546/classroom-mcp) or local clip-and-diff inbox, rather than an all-LMS executor; installation and completeness remain untested. A **radically upstream** alternative is a teacher-published “what/when/where/proof/changed” contract per task, eliminating student-side guessing where adopted. Google's [official Classroom MCP is still Developer Preview](https://developers.google.com/workspace/classroom/guides/mcp/configure-mcp-server).

## Selection bias, what we didn't ask, and decision test

Reddit is self-selected, complaint-heavy and English-language; some accounts are years old. One private student and disparate commenters cannot establish prevalence, causal effects or representative time budgets. No interviews, user tests, installations or submission trials were performed.

**What we didn't ask:** Is a “Missing” label an instructor reminder rather than unfinished work? Who owns group submission proof? How much time is spent *finding* work versus *doing* it? Are relative-to-lab deadlines and accessibility/offline needs more consequential than dashboard polish? [Schoology explicitly cannot automatically detect external-tool submissions](https://uc.powerschool-docs.com/en/schoology/latest/overdue-notifications-for-students-and-parents).

**What would change my recommendation:** If eligible Gemini/native views plus a weekly sheet recover all seeded obligations with lower upkeep, **don't build**. Otherwise, test no-build versus local exception ledger versus eligible Gemini on blinded, authorized/de-identified cards, prose-only tasks, changed PDF milestones, external tools and status contradictions. Measure **missed obligations, false “all clear,” correction time, verified receipts and weekly maintenance** across all three usage strata before adding autonomous generation or submission.

**Evidence, source-by-source caveats, and ethical optional interview/diary protocol:** [NXP01_EVIDENCE_AND_PROTOCOL.md](../research/NXP01_EVIDENCE_AND_PROTOCOL.md). **New questions:** [EMERGENT_QUESTIONS.md](../research/EMERGENT_QUESTIONS.md).
