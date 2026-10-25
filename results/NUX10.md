---
id: NUX10
status: done
investigated_at: 2026-10-25
---

# NUX10 — Independent design challenge

## Bottom line

**Do not build another all-courses dashboard first.** Prototype **Witness Sidecar**: a contextual browser side panel backed by a local, durable **source-claim ledger**. It should surface only consequential changes, contradictions and coverage gaps; every obligation stays attached to its source, observation time and revision history. The same ledger can power a **Quiet Dispatch** (change-only briefing) and **Academic Command Palette** (pull-first search). I preserved **Mission Control**, the conventional cards/calendar/risk dashboard, as the explicit non-winner: useful later as an optional audit view, but dangerous as the default because it collapses uncertain source states into confident-looking rows. See [prototype tournament](../research/artifacts/NUX10_PROTOTYPES.md) and [interactive prototype](../research/artifacts/NUX10_prototype.html).

## Verified evidence and consequence

The private eight-course seed was read directly. It includes a Stream-only obligation, PDF-hidden future milestones, conflicting visible status, a later schedule update, group-only upload behavior, external handoffs and human-only work. That makes **“what evidence was checked?” more important than “what does the dashboard say?”**

Official platform behavior reinforces this. Classroom calendars include only due-dated items; its push feed covers coursework/submission changes, not a universal comment/Stream event bus; student-submission comments are not exposed through the API; and generic API turn-in/modification is restricted to coursework created by the calling developer project or its add-on attachment. Across other LMSs, Schoology can show external-tool work overdue because it cannot detect the external submission, Moodle Timeline depends on due/reminder/access configuration, and Teams group work may require only one member to turn in. Detailed sources: [NUX10 evidence ledger](../research/artifacts/NUX10_EVIDENCE.md).

## Strongest competitor

The serious **no-build** control is: eligible **Gemini @Classroom** for recent assignments/details and announcements + native Classroom To-do/Calendar + a short weekly source sweep, with ChatGPT/Codex for artifact work. Test this before maintaining custom software. Existing million-user LMS augmentation extensions also make an in-place sidecar more plausible than a separate “academic OS.”

## Agent controls / overlooked opportunity

Model **read → research → draft → prepare → submit** as separate permissions; submission needs a post-action receipt, never model intent. Keep long-term state in local SQLite, not an AI conversation. A Chrome side panel + local daemon is plausible; OpenCode supports non-interactive jobs and permissions, but current free models are explicitly limited-time, so provider failover must not silently change privacy or reliability assumptions.

## What we didn't ask

We did not test school extension policy, mobile-first use, Gemini eligibility/admin settings, accessibility needs, course-specific AI rules, or how instructors intend precedence when rubric, announcement and comments conflict.

## What would change my recommendation

Stop building if the no-build control matches Witness on consequential recall and false-clear rate with equal/lower attention. Favor API-first if LMSs expose the missing source/change/submission semantics. Favor Dispatch/PWA over a sidecar if extensions are blocked or mobile dominates.

## Next falsifiable experiment

Run a 7–14 day **shadow-mode tournament**—no submissions—using the eight de-identified failure classes plus Canvas/Moodle/Schoology/Teams variants. Measure consequential recall, false “all clear,” false compulsory alerts, source-verification time, corrections, ignored alerts and intervention minutes/day. Prespecify the no-build kill threshold before collecting results.
