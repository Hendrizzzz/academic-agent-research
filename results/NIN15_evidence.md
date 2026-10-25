# NIN15 blind evidence log and process experiment

Investigation date: 2026-10-25

This artifact records the public evidence and the desk experiment used for the repo-blind first-pass concept. No PRD, architecture, prior worker report, original Classroom report, or private school account was read before the concept was locked. No interviews or live school-account mutations were performed.

## 1. Public evidence sampled across adjacent fields

| Evidence family | Verified observation | Design implication |
|---|---|---|
| Student deadline finding | Lopez et al. (2024), survey of 324 students and 14 faculty: students ranked assignment deadlines as the most important syllabus information, yet most students referred to **four distinct LMS locations** to find deadlines. [PubMed](https://pubmed.ncbi.nlm.nih.gov/38841751/) | The problem is source reconciliation, not merely showing another calendar. |
| Current LMS surface limits | Google Classroom Help says the homepage “Due soon” module shows **up to 5** upcoming assignments across classes; the full To-do uses Assigned/Missing/Done states. [Google Classroom Help](https://support.google.com/edu/classroom/answer/6020284) | A small default surface is not a completeness guarantee. |
| Date semantics | Canvas’ official Assignments API distinguishes `due_at`, `lock_at`, `unlock_at`, assignment overrides and per-user applicable dates. [Instructure developer docs](https://developerdocs.instructure.com/services/canvas/resources/assignments) | A single `deadline` field destroys important semantics; dates need roles and provenance. |
| Current student reports | A September 2026 r/canvas post reports assignments split across syllabus, grades, modules, announcements and email, with the standard to-do/calendar not showing everything. [Reddit](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/) | Use as anecdotal corroboration, not prevalence evidence; benchmark hidden-channel failures explicitly. |
| Hidden / undated work | A February 2025 r/college report describes a high-stakes assignment with no Canvas due-date field; the deadline existed only in assignment text and did not appear on the dashboard. [Reddit](https://www.reddit.com/r/college/comments/1ilswjl/) | Extract requirements from evidence, not only structured date fields. |
| Multi-stage / conflicting dates | September 2026 r/CollegeRant discussion documents confusion around initial-post vs reply deadlines and Canvas date affordances. [Reddit](https://www.reddit.com/r/CollegeRant/comments/1wdo2hs/false_duedates/) | One school “task” may compile to several obligations with distinct deadlines. |
| Prospective-memory offloading | A 2026 experiment (N=152) found on-time initiation of **84% with reminders, 92% with scheduled email, 37% without external support**. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13296345/) | External cues can materially improve execution; discovery alone is insufficient. |
| Reminder dependence | Dupre & Ball (2026), student sample N=320: after reliable reminders, participants reduced intention-related thoughts and performed worse when reminders were unexpectedly removed. [Springer](https://link.springer.com/article/10.3758/s13423-026-02985-6) | Avoid opaque “oracle” automation; preserve source visibility and test no-reminder resilience. |
| Action formation | Gollwitzer & Sheeran meta-analysis of 94 tests reported implementation intentions improved goal attainment, d=.65. [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0065260106380021) | Compile a responsibility into a concrete first action / if-then cue, not just a due date. |
| Bounded work | A case study across >8,000 Kanban work items found lower WIP correlated with shorter lead time, while productivity effects were more nuanced. [SINTEF](https://www.sintef.no/en/publications/publication/1637884/) | A bounded focus queue is worth testing; do not assume smaller WIP always raises throughput. |
| Research-process design | Dow et al. (2010) experimentally found parallel prototyping produced more diverse and stronger final designs than serial prototyping, measured by click-through data and expert ratings. [ACM](https://doi.org/10.1145/1879831.1879836) | Competing concepts should be generated and tested in parallel before convergence. |

## 2. Research-process experiment

### Broad-diversity pass

I intentionally sampled seven distinct evidence families before selecting a product form: LMS/product behavior, student reports, prospective-memory psychology, goal implementation, Kanban/flow, human-factors/checklist thinking, and parallel-prototyping research. From those I generated six rival mechanisms without consulting the repository’s existing plans:

1. Native LMS-only workflow
2. Calendar-first aggregator
3. Chat-only copilot
4. Procedural checklist/runbook
5. No-build weekly cross-source review
6. Responsibility Compiler: source evidence -> versioned obligations -> bounded action queue

### Experimentation pass: adversarial fixture tournament

A “pass” means the mechanism can represent and surface the failure **by design without depending on the student remembering to notice the discrepancy**. This is a design-level desk test, not user-outcome evidence.

Fixtures:

- F1: deadline exists only in free text / no structured due date
- F2: due date and final lock date differ
- F3: a date changes after the student already planned
- F4: one activity has initial-post and reply deadlines
- F5: obligation appears outside the default to-do surface
- F6: individual/section override changes the applicable date
- F7: syllabus/email/LMS sources conflict
- F8: legitimate responsibility has no deadline but still needs progress

| Candidate | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | Passes | Recurring student burden |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Native LMS-only | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 2/8 | Low |
| Calendar-first | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 2/8 | Low-medium |
| Chat-only | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 1 | 5/8 | Medium; repeated querying |
| Checklist/runbook | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 4/8 | Medium-high |
| Manual weekly review | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 8/8 | High |
| Responsibility Compiler | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 8/8 | Low-medium if ingestion works |

The important outcome is not that the compiler “wins” a subjective score. It is that the tournament exposed the true opponent: **a diligent manual audit already has excellent conceptual coverage**. Therefore the app must beat the no-build audit on correction burden and trust, not merely task recall.

### Convergence pass

The converged design keeps the manual audit’s source coverage but automates repetitive reconciliation:

- **Evidence receipt:** source, capture time, version/hash when available, and explicit unreadable/unscanned state.
- **Typed obligation:** what must be done, for whom, source span, completion proof expected.
- **Typed time:** due / lock / unlock / response / personal-start rather than one “deadline”.
- **Conflict ledger:** changed or contradictory evidence remains visible until resolved.
- **Bounded action queue:** Now / Soon / Verify; every item includes a concrete next action.
- **No-oracle rule:** “all clear” is forbidden when source coverage is incomplete.
- **Manual fallback:** one-tap capture or weekly review can repair unsupported channels.

## 3. Proposed benchmark replacing “number of investigations”

Every future concept should be forced through the same held-out fixture set and then a read-only shadow study. Prefer a smaller number of competing prototypes over hundreds of prose investigations.

Primary metrics:
- responsibility recall before the consequential deadline/lock;
- false obligations;
- unresolved date/requirement conflicts;
- false “all clear” judgments;
- student correction actions per week;
- time-to-trust / time-to-valid-next-action;
- no-reminder-day performance.

## 4. Evidence boundaries

- Reddit posts are anecdotal and useful for discovering failure modes, not estimating incidence.
- The fixture tournament is a transparent architecture/design test, not proof of student benefit.
- No student interviews, school-account edits, submissions, or paid services were used.
- Public evidence sampled mostly Canvas/Classroom and may not transfer cleanly to Moodle, Schoology, Teams or institution-specific systems.
