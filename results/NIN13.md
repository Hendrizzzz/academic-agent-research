---
id: NIN13
status: done
investigated_at: 2026-10-25
---

# NIN13 — Invert the architecture

## Bottom line

Do **not** begin with an academic agent, cloud backend, or new planner. Build a **student-owned responsibility compiler**: a local layer that notices obligations in existing systems, preserves their provenance, and helps the student resume work **in the original source**. Its durable object is not a “task” but a small evidence record: source URI, observed-at time, candidate deadline(s), confidence/conflict, next physical action, resumption bookmark, and verification state. Missing data must mean “unchecked/unknown,” never “nothing due.”

The interaction should be closer to a global launcher or share action than a dashboard: invoke “school,” see the next few responsibilities, resume at the source, then verify there. A dashboard can be derived later; it should not own truth.

## Verified evidence

This inversion is supported by public failure modes. Canvas exposes a free iCal feed, but officially excludes To Do items and limits/export-windows its feed; Canvas→Google Calendar may lag up to 24 hours. Google Classroom likewise exposes due work through existing calendars, making calendar subscription a strong no-build baseline—not a complete source. A September 2026 student report describes Canvas responsibilities scattered across modules, announcements, grades, syllabus and email, with views disagreeing. Chrome Manifest V3 background workers are intentionally ephemeral, while Native Messaging can bridge a thin extension to a durable local process. Task-resumption research also suggests preserving contextual cues can matter more than adding another reminder, although student-specific evidence is still weak. Full source ledger: [research/NIN13_EVIDENCE.md](../research/NIN13_EVIDENCE.md).

## Strongest competing solutions

**0 — No build:** existing LMS calendar + current calendar/task app + manual exception capture. This may win outright when instructors use due dates consistently.

**1 — Small script:** local scheduled ICS/authorized-export parser → SQLite/Markdown → “next three” list with source links and freshness.

**2 — Recommended PoC:** thin browser “capture/resume” extension plus local ledger. Browser code is disposable; durable state stays local. No paid service, no new account, no LMS write permission.

**3 — Ambient OS service:** global shortcut/share target/notification action that appears only at capture or resumption moments.

**4 — Institutional integration:** OneRoster/LTI/provider APIs only when the school supplies credentials and maintenance; these standards solve platform integration, not necessarily student-side zero-friction discovery.

## Impact on real student work

This architecture optimizes three failures separately: **discover** obligations without claiming completeness, **resume** interrupted work with context, and **finish** by returning to the authoritative system for proof. It avoids duplicating school state and makes stale/conflicting evidence visible.

## Limitations / what we didn't ask

No live school account, interview, submission, or longitudinal measurement was performed. Public student reports are qualitative signals, not prevalence estimates. We did not establish whether school-managed devices permit native hosts/extensions, whether offline/physical work dominates some courses, or whether upstream teacher practice could eliminate most student-side tooling.

## What would change the recommendation

If a calendar-plus-manual-capture workflow achieves near-complete recall with negligible daily maintenance, stop there. If authorized LMS APIs provide demonstrably complete, fresh, low-friction coverage across the target schools, the local compiler can shrink to a launcher. If students do not resume faster from contextual bookmarks, remove that state.

## Next falsifiable experiment

Run a 14-day read-only shadow study comparing: A) native LMS + calendar, B) calendar + one-click manual capture, C) local responsibility compiler. Build a human-reviewed reference set from every authorized course channel. Measure recall by source type, false “all clear,” stale/wrong deadlines, daily maintenance time, ignored captures, and time-to-meaningful-work after resumption. Predeclare a stop rule: do not build beyond B if it reaches ≥98% reference-set recall, zero high-stakes misses, and ≤1 minute/day maintenance.
