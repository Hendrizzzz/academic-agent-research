# NUX05 fixture and evidence pack — long project continuity

**Investigated:** 2026-10-25  
**Purpose:** de-identified UI/UX research for semester-long academic projects. This artifact does not describe a live submission and does not contain teacher identities, grades, school-only links, or private student content.

## Research question

What student-facing continuity surface best survives proposal approval, changing requirements, multiple draft versions, hidden milestones, group handoffs, fresh AI sessions, and interruptions without turning the experience into project-management overhead?

The private Classroom reconnaissance was read directly. Design-driving observations were reduced to non-identifying patterns: a multi-stage final project schedule existed in a linked guide before matching formal assignment cards; proceeding required proposal approval; the guide contained a conflicting duration requirement; announcements changed schedules; dashboard/detail status could disagree; group submission could be asymmetric; and final work included a live defense. These observations motivate the fixture but are not treated as universal student behavior.

## Evidence ledger

| Evidence | What it contributes | Limit |
|---|---|---|
| Google Classroom student help — https://support.google.com/edu/classroom/answer/6020284 | Classroom presents work through multiple student views; overview surfaces are partial projections rather than a semester-project state machine. | Product documentation, not a continuity study. |
| Google Classroom announcements — https://support.google.com/edu/classroom/answer/6020270 | Announcements/Stream are a separate source of teacher updates from assignments. | Does not prove how often important requirements are hidden there. |
| Canvas module prerequisites — https://community.instructure.com/en/kb/articles/660896-how-do-i-add-prerequisites-to-a-module | Mature LMS precedent for explicit “cannot proceed until X” gates. | Teacher-configured module semantics, not inferred cross-source project state. |
| Moodle restrict access — https://docs.moodle.org/502/en/Restrict_access | Activities can be gated by completion, date, grade, group, and nested conditions. | Same limitation: local LMS rules, not project-wide provenance. |
| Microsoft Teams student assignments — https://support.microsoft.com/en-us/education/assignments/view-and-navigate-your-assignments-student | “Returned for revision” and “Turn in again” make revision loops first-class rather than treating submission as terminal. | Teams-specific. |
| Google Docs version history — https://support.google.com/docs/answer/190843 | Named/restorable versions are a familiar model for artifact history. | Document versions alone do not bind approval to requirements. |
| CHI 2025, *Reliable Cues Improve Task Resumption in Augmented Reality* — https://doi.org/10.1145/3706598.3713685 | Reliable external cues reduce resumption cost; the study also warns that reliance on unreliable/missing cues can worsen no-cue resumption. This motivates a verified, freshness-aware “Continue here” cue rather than a confident stale summary. | Different task domain; transfer to academic projects must be tested. |
| Leantime releases — https://github.com/Leantime/leantime/releases | Active open-source project-management alternative; recent releases include task history and multi-milestone goal work. | Maintenance burden and student fit remain untested here. |
| Leantime repository — https://github.com/Leantime/leantime | Self-hostable AGPL project management with milestones, dependencies, docs/wikis, task views, and related planning features. | Generic project management, not evidence-aware academic continuity. |
| Leantime MCP documentation — https://docs.leantime.io/installation/leantime-mcp | Potential low-build AI bridge into existing project state. | Beta surface; exact zero-spend install/reliability was not executed. |
| Vikunja task relations — https://vikunja.io/help/task-relations/ | Simpler open-source precedent for blocking/blocked-by and parent/subtask relations. | Does not natively solve requirement-version provenance. |
| GitHub issue dependencies — https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies | Free, durable blocked-by relationships for technical teams. | Developer-shaped and manual transcription-heavy. |
| Reddit “No Due Date” anecdote — https://www.reddit.com/r/college/comments/1ilswjl/ | Public example of a student reporting a deadline buried in assignment text rather than a dashboard. | Anecdote only; no prevalence inference. |

## Sanitized fixture

The first event below is patterned on the real de-identified observation. Later events are **synthetic continuations** created solely to exercise the UI.

| Step | Date | Fixture event | Required continuity behavior |
|---|---:|---|---|
| F0 | Oct 25 | A linked project guide reveals proposal dates, an approval-before-proceeding gate, staged paper/model/prototype milestones, final submission and defense. Two clauses disagree on presentation-video duration. No matching formal cards exist yet for several milestones. | Create provisional milestones with source provenance; keep conflict unresolved; block downstream implementation on approval. |
| F1 | Nov 4 | Proposal v1 is prepared and sent for review. | Save an artifact/version checkpoint and bind the pending approval to exactly v1. |
| F2 | Nov 5 | Teacher approval evidence arrives for Proposal A v1. | Unlock only work downstream of that approved scope; record approval source/time. |
| F3 | Nov 12 | A newer teacher update changes the required evaluation method. Proposal title is unchanged. | Mark affected downstream artifacts “recheck”; do not silently invalidate unrelated work. |
| F4 | Nov 18 | A formal LMS card appears for a Nov 23 milestone already represented from the guide, with a slightly changed title. | Promote/merge the provisional milestone rather than create a duplicate; retain both source records. |
| F5 | Nov 23 | Draft paper is returned for revision with two concrete changes. | Reopen the milestone, preserve the submitted snapshot, and make the revision request the next action. |
| F6 | Dec 2 | Final package is uploaded by one teammate; this student has no duplicate attachment but has an authorized receipt/acknowledgement state. | Represent group submission evidence separately from personal attachment presence. |
| F7 | Dec 4 | Defense rehearsal reveals the student cannot yet explain one model choice. | Keep “files complete” separate from “defense ready”; route to a human learning checkpoint rather than auto-complete. |

## Three UI directions

### Direction A — Path: gate-aware roadmap

**Mental model:** “Where am I in the project, and what is allowed next?”

Primary surface is a compact project path rather than a flat to-do list:

`Proposal → Approval gate → Paper checkpoints → Model/prototype → Final package → Defense`

Each node can be **provisional, blocked, active, needs recheck, returned, ready, submitted, verified**. Source badges sit under milestones; a later formal card upgrades a provisional node rather than creating another row.

**Fixture flow**
1. F0 renders “Proposal window” as provisional and “Approval” as a hard gate; all implementation nodes are visibly blocked.
2. F2 changes Approval to verified and unlocks only approved-scope work.
3. F3 paints a narrow “2 downstream items need recheck” band rather than resetting the whole project.
4. F4 converts the existing Nov 23 node from guide-derived to formally confirmed while preserving the guide as earlier evidence.
5. F5 moves that node to “Returned — revise” and places it back in the active lane.
6. F6 shows “Team receipt verified” without inventing a personal upload.
7. F7 leaves final files complete but the Defense gate incomplete.

**Strength:** lowest cognitive overhead for the recurring “what next?” question and best expression of dependencies.  
**Risk:** timeline/path UIs can hide why state changed; must link every gate and status to evidence.

### Direction B — Chronicle: restart-first continuity card

**Mental model:** “I was away. Tell me exactly where to resume and what changed.”

Every fresh session opens on a single evidence-backed **Continue from here** card:

- next safe action,
- last verified checkpoint,
- what changed since that checkpoint,
- unresolved conflicts,
- source freshness/coverage,
- one-click “show why”.

Below it is a semantic event chronicle, not a tool-call transcript.

**Fixture flow**
1. After F1, reopening says “Waiting for proposal approval — do not start implementation.”
2. After F3, it says “Before continuing Methods: evaluation requirement changed Nov 12; recheck Methods draft.”
3. If the latest LMS/Stream source is stale or inaccessible, the card becomes “Next action uncertain — source recheck required” rather than guessing.
4. After F5, “Revise the returned paper” replaces the older “continue prototype” cue even if prototype work was previously active.
5. At F7, the next action is rehearsal/explain-back, not artifact generation.

**Strength:** directly targets interruption and fresh-session recovery; minimal dashboard burden.  
**Risk:** the cue becomes dangerous if stale. Cue reliability must be a product invariant, not just a confidence label.

### Direction C — Version/impact map

**Mental model:** “What changed, which version was approved, and what work is now stale?”

This is a student-softened version graph:

- Requirement set R1 → Proposal v1 → Approval receipt A1
- Requirement set R2 (method changed) → affected artifacts
- Paper v1 → returned comments → Paper v2
- Final package → submission receipt

The UI avoids Git terminology unless expanded; default labels are “Requirement change,” “Approved version,” “Needs recheck,” and “Current.”

**Fixture flow**
1. F2 binds Approval A1 to Proposal v1 + requirement set R1.
2. F3 creates R2 and computes a visible blast radius: Methods draft + evaluation script need recheck; title/rationale remain current.
3. F4 adds a new source to the same milestone rather than forking it.
4. F5 preserves Paper v1 as the submitted snapshot and creates a revision branch to Paper v2.
5. F6 binds team receipt to the final package hash/version.
6. A student can answer “Why is this stale?” in one click.

**Strength:** strongest auditability and change debugging.  
**Risk:** too technical as the main student surface; best as a drill-down from Path/Chronicle.

## Recommended interaction architecture

Use **Path as the main project surface**, place a **Chronicle-style Continue card at the top**, and expose **Version/impact only under “Changes & versions.”** This combination separates three jobs that generic project managers often collapse: navigation, resumption, and forensic change tracking.

Non-negotiables:

- Never call a milestone “done” solely because an artifact exists.
- Approval is evidence bound to a specific scope/version.
- Newer requirements create targeted recheck states, not silent rewrites.
- Formal-card arrival promotes/merges provisional milestones using provenance.
- “Continue here” is withheld or downgraded when source coverage is stale.
- Group submission receipt, personal attachment, and team ownership are separate facts.
- Human participation/defense readiness is not inferred from generated artifacts.

## Serious alternatives

| Option | Why it could win | What must be proven |
|---|---|---|
| **Leantime self-hosted** | Closest no-custom-app option: milestones, dependencies, docs, task history, multiple views, API/MCP surface; no license spend for OSS. | Can an ingestion agent represent source provenance, approval-version binding, provisional→formal merges, and targeted stale propagation without custom UI? How much Docker/database upkeep is acceptable? |
| **Vikunja** | Simpler OSS stack with task relations and familiar views. | Whether its simpler data model can carry enough evidence/version semantics without becoming a field/tag maze. |
| **GitHub Projects + Issues** | Excellent for code-heavy teams; durable history, sub-issues and dependencies. | Whether nontechnical academic tasks and teacher evidence remain comprehensible without manual translation. |
| **No project manager: local Markdown/JSON + ChatGPT Work** | Lowest new surface area and keeps state portable across agents. | Whether students can recover project position and changes faster than with a dedicated visual continuity layer. |

A custom academic shell is **not justified** merely because these tools lack LMS ingestion. First test whether a thin source-sync process can populate Leantime or plain local files well enough.

## Proposed falsifiable study — not executed

Use the same F0–F7 fixture under four counterbalanced conditions:

A. Leantime baseline configured with milestones/dependencies/history.  
B. Direction A (Path).  
C. Direction B (Chronicle).  
D. Recommended hybrid (Path + Chronicle + Version drill-down).

A fifth Version-only condition is useful in expert/power-user testing but is intentionally not the default student candidate.

**Participant tasks:** resume after a simulated 72-hour gap; identify next safe action; show its source; handle F3 requirement change; merge F4 without duplication; recover the correct returned draft at F5; interpret F6 team receipt; decide whether F7 is “done.”

**Primary measures:** wrong-first-action rate; approval-gate violations; stale-cue-follow errors; duplicate milestones; “what changed?” accuracy; provenance lookup time; successful latest-artifact selection; fresh-session recovery time.

**Secondary measures:** clicks to recover; manual maintenance operations; perceived workload; unnecessary alert opens; whether participants can explain why a node is blocked/stale.

**Predeclared decision rule:** do not build the custom hybrid if Leantime (or local files + existing AI) achieves zero critical gate/receipt errors and equivalent change/resumption accuracy with no more maintenance. Prefer the hybrid only if it materially reduces critical errors or restart time without increasing median task time by >20%.

## What this investigation did not test

No live LMS write, school submission, install benchmark, Leantime deployment, usability session, accessibility audit, or long-running background sync was executed. The public HCI evidence is adjacent rather than academic-project-specific, and the private reconnaissance is one account at one point in time.

## Source list

- Google Classroom student work: https://support.google.com/edu/classroom/answer/6020284
- Google Classroom announcements: https://support.google.com/edu/classroom/answer/6020270
- Canvas prerequisites: https://community.instructure.com/en/kb/articles/660896-how-do-i-add-prerequisites-to-a-module
- Moodle restrict access: https://docs.moodle.org/502/en/Restrict_access
- Microsoft Teams student assignments: https://support.microsoft.com/en-us/education/assignments/view-and-navigate-your-assignments-student
- Google Docs version history: https://support.google.com/docs/answer/190843
- CHI 2025 resumption cue study: https://doi.org/10.1145/3706598.3713685
- Leantime releases: https://github.com/Leantime/leantime/releases
- Leantime repository: https://github.com/Leantime/leantime
- Leantime MCP: https://docs.leantime.io/installation/leantime-mcp
- Vikunja relations: https://vikunja.io/help/task-relations/
- GitHub issue dependencies: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies
- Reddit anecdote: https://www.reddit.com/r/college/comments/1ilswjl/
