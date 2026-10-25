---
id: NUX05
status: done
investigated_at: 2026-10-25
---

# NUX05 — Long project continuity

## Bottom line

**Do not make a semester project a larger to-do list.** Use a **gate-aware project path** as the main surface, topped by a verified **Continue from here** card; put requirement/version forensics behind a **Changes & versions** drill-down. The private Classroom reconnaissance makes this concrete: a project guide exposed future milestones before matching formal cards, approval was required before proceeding, instructions could change or conflict, group submission could be asymmetric, and final readiness included a live defense. Continuity therefore means preserving *what is allowed next, why, against which requirement/version, and from which source*.

The restart card has a stricter rule than an ordinary AI summary: if source coverage is stale or blocked, it must downgrade to **“next action uncertain — recheck sources”**. A 2025 CHI study found reliable external cues improved task resumption and also reported reliance costs when expected cues were unavailable; academic transfer is unproven, but it makes stale “resume here” advice a falsifiable safety concern (https://doi.org/10.1145/3706598.3713685).

## Three UI directions

**1 — Path.** A student-softened dependency roadmap: Proposal → Approval → Paper → Model/prototype → Final package → Defense. Nodes can be provisional, blocked, active, needs recheck, returned, submitted or verified. A later formal LMS card *promotes* a guide-derived milestone instead of duplicating it. Best default.

**2 — Chronicle.** A restart-first card shows the next safe action, last verified checkpoint, changes since then, conflicts and source freshness, followed by a semantic event history. Best for fresh AI sessions and interruptions; dangerous if freshness is not enforced.

**3 — Version/impact.** Requirement set R1/R2, approved proposal version, artifact snapshots and a targeted “blast radius” for teacher changes. Best for answering “why is this stale?” but too technical as the primary student view.

`prototypes/NUX05-project-continuity.html` implements all three across the same F0–F7 fixture; `research/NUX05_FIXTURES.md` contains flows, evidence and the test protocol.

## Strongest competing hypothesis

**No custom app may be needed.** Self-hosted Leantime is the strongest zero-license-cost contender I found: current OSS releases provide milestones, dependencies/docs and task-history work, with API/MCP surfaces (https://github.com/Leantime/leantime; https://github.com/Leantime/leantime/releases; https://docs.leantime.io/installation/leantime-mcp). Vikunja is a simpler OSS alternative; GitHub Projects/Issues is credible for code-heavy teams. Canvas prerequisites, Moodle restrictions, Teams “returned for revision,” and Docs version history show that the component interaction patterns are already familiar, even though no one surface unifies cross-source academic provenance.

## Consequence and next falsifiable experiment

Counterbalance Leantime, Path, Chronicle and the recommended hybrid on the eight synthetic/de-identified fixture events. Measure wrong-first-action, gate violations, stale-cue errors, duplicate milestones, change explanation, provenance lookup and fresh-session recovery. **Do not build the hybrid** if Leantime or plain local files + existing AI achieves zero critical errors with equivalent resumption/change accuracy and no greater maintenance.

## What we didn't ask

Mobile/offline recovery, screen-reader and keyboard quality, how long students tolerate “needs recheck,” or whether teacher-approved scope changes should expire older approvals automatically.

## Overlooked opportunities

Treat group continuity as a receipt/ownership graph, and make requirement-change blast radius a first-class student concept rather than a hidden agent computation.

## What would change my recommendation

A real usability study showing the roadmap adds planning overhead without reducing critical mistakes; successful low-maintenance Leantime ingestion; or reliable LMS-native project/gate/version support that makes the continuity layer redundant.
