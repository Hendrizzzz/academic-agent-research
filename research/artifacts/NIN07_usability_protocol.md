# NIN07 usability protocol — Responsibility Inbox vs no-build controls

Status: **proposed; not executed**  
Designed: 2026-10-25

## Purpose

Falsify the claim that a privacy-preserving, zero-LMS capture layer can reduce student bookkeeping without increasing missed or wrong responsibilities.

## Conditions

Use a within-subject, counterbalanced comparison:

1. **Current method** — participant uses their normal planner/calendar/paper workflow.
2. **No-build native control** — Google Calendar + Tasks or Apple Reminders, whichever is already available to the participant.
3. **Responsibility Inbox prototype** — student-initiated paste/upload/share only; no LMS credentials, no school-account crawl, no paid API.

Do not compare against a polished full planner; the research question is capture/review value.

## Fixture set

Prepare 40–60 responsibilities from public or explicitly consented materials, balanced across:

- normal text PDF;
- scanned/photo page;
- email-like prose;
- screenshot/announcement;
- date-only requirement;
- explicit time deadline;
- recurring reading/problem set;
- ambiguous language that should remain unconfirmed;
- revised source where one deadline changes;
- distractor dates that are not responsibilities.

Keep a human-authored gold table with responsibility, course, due date, due time (or unknown), source span, and ambiguity flag. A second reviewer should adjudicate disagreements before scoring. Do not use private school materials without consent.

## Tasks

**Single capture:** While viewing a source, add one responsibility with title/course/date and preserve enough provenance to find the source again.

**Batch capture:** Import a syllabus-sized fixture containing 20 real responsibilities plus distractors, verify candidates, and export to the participant’s existing calendar/task destination.

**Change reconciliation:** Re-import a revised source and identify what changed without duplicating unchanged work.

**Weekly review:** Given a mixed inbox with 15 unchanged items, 2 new items, 1 changed deadline and 1 ambiguous item, reach a trustworthy “review complete” state.

## Measures

Capture timing starts when the participant decides “I need to remember this” and stops when the task is confirmed in their chosen system. Record interaction count, corrections, wrong dates, missed responsibilities, duplicates, provenance lookup success, and self-rated confidence (1–5). For batch extraction also compute precision/recall against the gold table before and after human confirmation.

Privacy measure: count raw documents retained, third-party network destinations contacted, and any school credentials requested. The target design should request zero school credentials and send raw source content to zero third-party services.

## Acceptance gates

The prototype proceeds only if it meets all of these:

- median single-item capture + confirmation ≤10 seconds **and** at least 2× faster than each participant’s own baseline;
- 20-item batch review ≤3 minutes median;
- ≥95% responsibility recall before confirmation on the blinded fixture set;
- zero silently accepted low-confidence hard deadlines;
- zero invented due times when the source supplies only a date;
- change reconciliation catches ≥95% of changed hard facts with no silent overwrite;
- weekly review ≤2 minutes median;
- no increase in final missed/wrong responsibilities versus the participant’s current method.

A result that is merely “faster” but creates more wrong deadlines fails.

## Sample and sequence

Start with a fixture-only engineering bench. If it passes, recruit 8–12 volunteer students across at least two study levels; ask them to bring only materials they are permitted to use and redact unrelated personal data. Counterbalance condition order to reduce learning effects. No school submissions, edits, or social actions are part of the study.

After the measured tasks, ask three short questions: Which sources do you actually learn about work from? What did the prototype fail to capture? What would make you distrust it?

## Decision rules

- If the native/no-build control is within 20% of prototype time and miss rate, stop product work and publish the setup recipe.
- If syllabus batch capture dominates value and ongoing clips add little, narrow to a one-shot local syllabus→ICS tool.
- If missed responsibilities predominantly originate in inaccessible/unshareable sources, zero-LMS cannot meet the mission; reopen integration research.
- If local OCR/parser recall stays below 95%, keep extraction assistive only: highlight candidate spans, never auto-create deadlines.
