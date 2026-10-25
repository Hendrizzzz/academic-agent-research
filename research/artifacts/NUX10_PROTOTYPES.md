# NUX10 design tournament — four structurally different prototypes

**Investigation date:** 2026-10-25  
**Status:** researched low-fidelity concepts; not user-tested  
**Private seed:** [full Classroom reconnaissance](../../context/CLASSROOM_RECONNAISSANCE.md), de-identified here.

## Design premise

The product should not treat a normalized task row as ground truth. The private seed contains formal coursework, a Stream-only obligation, future milestones embedded in a PDF, contradictory visible states, group ownership ambiguity, external Forms/Turnitin steps, and human-only participation. The primary object should therefore be a **source claim with provenance**, from which a task view is derived.

Common invariants across concepts:

1. Never say “all clear” unless required sources were checked; show blocked/stale channels.
2. Preserve source, observed time, extracted claim, and later revisions.
3. Separate **read → research → draft → prepare → submit** permissions. “Submit” is never implied by “prepare.”
4. A submission is complete only after a verifiable post-action receipt; model intent is not proof.
5. Human-only evidence, attendance, personal reflection, team ownership, and ambiguous authority are escalation cases, not automation failures.
6. Batch routine information; interrupt only for a consequential change, unresolved contradiction, deadline, or explicit approval.

---

## Prototype A — **Witness Sidecar** (recommended)

**Form:** contextual browser side panel + local durable ledger. It appears beside Classroom/Canvas/Moodle/etc., not as a replacement home page.

~~~text
┌ LMS page ─────────────────────────┐┌ Witness ─────────────────────┐
│ Assignment / Stream / PDF         ││ CHANGED SINCE LAST CHECK  3 │
│                                   ││                              │
│ teacher source content            ││ Essay due Fri       [source] │
│ ...                               ││ ↳ found in Stream only       │
│                                   ││ ↳ conflicts: none            │
│                                   ││                              │
│                                   ││ Project milestone   [source] │
│                                   ││ ↳ PDF p.4, no LMS due date   │
│                                   ││                              │
│                                   ││ COVERAGE                      │
│                                   ││ ✓ Classwork 12:08             │
│                                   ││ ✓ Stream 12:09                │
│                                   ││ ! Comments not observable     │
└───────────────────────────────────┘└──────────────────────────────┘
~~~

### Core interaction

Selecting an evidence slip jumps to the original source and shows: **claim**, **why it matters**, source type, observation time, exact excerpt/locator, previous value, conflict state, and agent confidence. A compact action row offers only policy-valid verbs: **Explain**, **Research**, **Draft**, **Prepare handoff**, or **Ask me**.

A requirement change renders as a diff instead of silently replacing the old interpretation. “Missing” is never copied as a universal truth; the UI can say **LMS says Missing**, **external submission unresolved**, or **group submission needs reconciliation**.

### Why it fits the seed

It catches the seed’s Stream-only essay and PDF milestones without forcing students to maintain a second complete dashboard. Contradictory status becomes a visible evidence conflict. Group-only upload can carry an ownership note rather than turning every member red.

### Implementation shape

Manifest V3 side panel for authenticated in-context capture; a local daemon + SQLite for durable state, scheduling, checkpoints, and worker queues. Chrome side panels can remain open across tabs, while extension service workers are intentionally ephemeral, so durability should not live only in the extension worker. Native messaging can bridge the extension to a local process. This is a design proposal, not an implementation test.

---

## Prototype B — **Quiet Dispatch** (ambient postcard)

**Form:** no persistent dashboard. A local process emits one compact briefing at a chosen cadence and a second one only when a consequential change occurs.

~~~text
GOOD MORNING — 3 things changed

1  DO TODAY     Weekly evidence item — due 23:59
2  VERIFY       Project date changed in a newer announcement
3  NEEDS YOU    Group upload owner is unclear

Coverage: 6/7 expected sources checked
Blocked: private comments
[Open evidence]   [Snooze routine items]
~~~

The briefing is deliberately **change-first**, not “all tasks.” Tapping a line opens a local evidence page with the same provenance model as Witness. There is no infinite feed and no streak/gamification.

### Strength

Lowest daily attention cost and easiest “computer may need to be on” operation. It matches a student who wants intervention only for meaningful issues.

### Failure mode

Compression can hide nuance. If the extractor is wrong, a polished digest can create more overconfidence than an ugly LMS. The design must expose coverage and a one-tap source path on every consequential claim.

---

## Prototype C — **Academic Command Palette** (pull-first)

**Form:** keyboard launcher / Spotlight-style search over the local evidence ledger.

~~~text
Ctrl+Space
> what changed in CSE since Friday?

3 evidence-backed changes
• presentation date revised — newer Stream post
• milestone 2 — PDF p.4, 4 days away
• assignment status differs between To-do and detail view

Actions:
[open source] [compare versions] [prepare next safe step]
~~~

It is optimized for questions rather than browsing: “What can I safely work on for 45 minutes?”, “Show every requirement for project X”, “Which deadlines are inferred rather than explicit?”, “What is waiting on another teammate?”

### Strength

Very low visual footprint, strong provenance, excellent for keyboard-first users and fresh AI sessions because the ledger—not conversation history—is the memory.

### Failure mode

Pull-first interaction does not solve unnoticed obligations by itself. It requires a background scanner or a minimal escalation channel, making it less independently complete than Witness.

---

## Prototype D — **Mission Control Dashboard** (**explicit non-winner**)

**Form:** conventional all-courses dashboard with cards, calendar, progress bars, risk scores, agent queue, and completion charts.

~~~text
8 COURSES | 14 MISSING | 4 UPCOMING | 72% COMPLETE
[calendar] [risk heatmap] [course cards] [agent jobs] [grades]
~~~

### Why preserve it

It is easy to sell, easy to demo, and useful as an **optional weekly audit view** on a large screen. A dashboard can summarize an already trustworthy ledger.

### Why it loses as the default

It flattens source authority, rewards “single state” thinking, duplicates LMS navigation, and risks a false all-clear when an undated or non-formal obligation is absent. A 2026 meta-analysis of 21 controlled learning-analytics-dashboard studies found only a small student-facing effect (g≈0.29) and a prediction interval spanning zero, so dashboard presence itself is not a strong reason to build one.

---

## Provisional comparison rubric

Scores are **design-judgment hypotheses (1–5), not measured usability results**. Weights reflect the observed failure modes rather than visual taste.

| Criterion | Weight | Witness | Dispatch | Palette | Mission Control |
|---|---:|---:|---:|---:|---:|
| Hidden-source / cross-surface recall | 30% | 5 | 4 | 3 | 4 |
| Provenance + contradiction handling | 20% | 5 | 4 | 5 | 3 |
| Daily attention cost | 15% | 4 | 5 | 5 | 2 |
| Action safety + submission verifiability | 15% | 5 | 4 | 5 | 4 |
| Restart/provider/LMS resilience | 10% | 4 | 4 | 4 | 4 |
| Zero-cash/install feasibility | 5% | 4 | 5 | 4 | 3 |
| Accessibility / keyboard / fallback | 5% | 4 | 4 | 5 | 3 |
| **Weighted heuristic** | **100%** | **4.65** | **4.20** | **4.20** | **3.45** |

**Decision:** prototype Witness first, but share one evidence ledger with Dispatch and Palette so the interface can change without rebuilding ingestion. Keep Mission Control only as an optional audit lens until testing proves it earns attention.

---

## Agent-control model

The UI should show capability as a small transaction contract, not a generic “autonomy” slider.

| Capability | Default | Example |
|---|---|---|
| Read authorized source | allow | inspect visible Classwork / permitted files |
| Extract / reconcile | allow | create evidence claims, detect revisions |
| Public research | allow within source policy | gather citations |
| Draft local artifact | allow | DOCX/slides/code in working folder |
| Modify school-connected artifact | ask / policy-specific | edit a shared group file |
| Submit / turn in / send | deny unless explicitly configured | school submission or external form |
| Human evidence / personal facts | human | attendance photo, reflection, team ownership |

For OpenCode, explicit permission rules are necessary: current defaults are permissive for many operations, while its permission system supports allow/ask/deny. Codex/OpenCode workers should receive bounded folders and typed jobs; the ledger owns state. Free OpenCode models are presently advertised as limited-time, so the system must not silently make a transient free model a reliability dependency.

---

## Falsifiable test protocol

### Fixture classes

Use de-identified/synthetic replicas of at least these eight seed failures:

1. formal assignment with due date;
2. formal assignment with no due date;
3. Stream-only obligation;
4. future milestone hidden in PDF;
5. newer announcement contradicts older schedule;
6. To-do/detail status disagreement;
7. group upload where ownership differs from individual status;
8. external form/Turnitin or human-only participation.

Add Canvas/Moodle/Schoology/Teams equivalents where their native semantics differ.

### Tournament

Run **shadow mode only**: no school edits or submissions. Compare:

- native LMS + serious no-build routine;
- Witness;
- Quiet Dispatch;
- Palette (with the same background scanner).

Primary measures: consequential-obligation recall, false “all clear,” false compulsory alerts, time to verify source, corrections, ignored alerts, and minutes of intervention per day. Secondary: keyboard/accessibility failures and restart recovery.

**Prespecified kill criterion:** if the no-build routine matches Witness on consequential recall and false-clear rate while requiring equal or less attention, stop the custom UI build.

### No-build control

For an eligible 18+ school account where the administrator permits it: Gemini @Classroom for recent assignment details and announcements + native Classroom To-do/Calendar + a short weekly source sweep, with ChatGPT/Codex only for artifact work. This is a real competitor, not a straw man.

---

## Sources used for this prototype

- Private seed: [CLASSROOM_RECONNAISSANCE.md](../../context/CLASSROOM_RECONNAISSANCE.md)
- Google Classroom calendar limitation: https://support.google.com/edu/classroom/answer/6272985
- Gemini + Classroom student capability: https://support.google.com/gemini/answer/16865250
- Classroom turn-in restriction: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn
- Classroom push feeds: https://developers.google.com/workspace/classroom/best-practices/push-notifications
- Classroom assignment workflow / comments gap: https://developers.google.com/workspace/classroom/tutorials/assignment-workflows
- Chrome side panel: https://developer.chrome.com/docs/extensions/reference/api/sidePanel
- Extension service-worker lifecycle: https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle
- Chrome native messaging: https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging
- OpenCode CLI: https://opencode.ai/v2/docs/cli
- OpenCode permissions: https://docs.opencode.ai/docs/permissions/
- OpenCode current free-model note: https://opencode.ai/v2/docs/console/models/
- Dashboard meta-analysis: https://doi.org/10.1016/j.iheduc.2026.101119
