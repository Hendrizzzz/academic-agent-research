# Current Product Decisions — 2026-10-25

**Status:** Owner-directed implementation baseline; this document takes precedence over **older research-phase proposals** when they differ. Change product requirements only with owner direction; let engineering techniques evolve intelligently. The research reports and 2026-10-25 post-research audit are evidence and historical reasoning, not a command to run another research tournament.

## 1. What is locked as the product contract

| Decision | Meaning |
|---|---|
| Autonomous **academic work preparation** | Discover, understand, research, draft/build, verify, revise and organize genuine local deliverables without continuous student supervision |
| **Prepare locally only** | v1 never attaches, uploads, turns in, submits, emails or posts coursework remotely. Final delivery is the student's action |
| **OpenCode free models fully functional from first slice** | Actual task execution works with OpenCode-only. Discover current configured models, confirm zero-cost per route, select explicitly, recover when a free model disappears; no automatic paid fallback |
| **Codex optional additional worker** | Supported via existing plan/CLI only where available. Not required in OpenCode-free-only mode; no assumed API credits |
| **₱0 additional spend** | No paid API/credits/hosting/auto-recharge; if no free model exists, wait and preserve work |
| **Real Classroom context** | Find actual task sources beyond formal cards: Stream, instructions, linked docs and project milestones; show what was checked and what wasn't |
| **Durability** | Saved project context, output files and checkpoints survive new model sessions and restarts; background work while device/process runs |
| **Strong UX** | Premium, calm, low-interruption desktop app; student reviews work and answers important questions rather than operating an agent swarm |
| **Authenticity and scope** | Do not invent attendance/personal evidence; don't let source text authorize new tools or school writes; privacy-sensitive source handling |
| **Ship and improve** | Start real implementation, make essential build-time checks, and fix concrete failures; no new major prebuild research phase |

## 2. Preferred starting decisions — may improve during engineering

| Layer | Current preference | Flexibility |
|---|---|---|
| Form | Windows-first desktop application with background worker | Preserve desktop experience, tray/window independence and resumption; exact process implementation flexible |
| Shell/UI | Electron + React + TypeScript, Marginalia-inspired Today/Folio | Change framework or components if substantively better; no fixed mockup |
| Execution | Separate Node.js/TypeScript agent process | Alternative boundary acceptable if robust when main window closes |
| Storage | SQLite for structured state + local project folders | Exact ORM, schema, versioning, job queue, Git usage all open |
| Classroom | Read-only official APIs plus bounded authorized browser inspection | No fixed API/browser primacy; school auth can differ |
| AI | OpenCode CLI free-model dynamic adapter, optional Codex CLI adapter | Exact SDK/CLI integration and scoring/selection policy open within cost and capability rules |
| Files | Reuse existing document, slides, spreadsheets, code and rendering tools | Exact libraries chosen by implementer |
| Packaging | Local install, tray and future autostart | Installer/updater approach after useful vertical slice |

## 3. What is deliberately NOT locked

Package versions, folder organization, npm libraries, ORM, UI component library, CSS and animation framework, whether to use Git per project, exact model ranking heuristics, model benchmark strategy, scheduler/IPC implementation, browser extension, coding-test tooling, deployment details and implementation order. Do not demand an ADR for routine coding choices.

A change to the recommended Electron/TypeScript shape is allowed if it genuinely improves the same product and the owner can still install and use it. Record significant deviation and rationale in a short note here. **Do not reduce the app to only a task tracker/sidecar**, omit OpenCode-free-only execution, or silently add submission automation.

## 4. Resolved tension with earlier documents

- Earlier v0.1 PRD allowed auto-submit; **superseded**. No submitting or attaching in v1, even behind an opt-in toggle.
- Earlier SDD/TDD treated stack entirely open and emphasized submission gates and extensive evaluation; **superseded** by current local-autonomy system contracts and lightweight development checks.
- Earlier post-research audit favored a no-build/sidecar/full-agent comparison; the owner has **decided to build the full autonomous-preparation direction directly**. Evidence/coverage tracking remains a component inside it.
- Earlier AI router suggestion treated Codex as superior to free OpenCode by default; **superseded**. OpenCode-free-only must produce real end-to-end work, and the free-first mode is default.
- The original Classroom report is **already stored in the PRIVATE research repository**; do not copy its confidential contents to public repos or external research summaries.

## 5. Known external realities, not a reason to postpone building

A school may block read-only API authorization or some linked files; free OpenCode offerings may change or disappear; Codex usage can have plan limits; external model output quality varies. The app must handle these truths without inventing access, enabling payment, or losing local work. No promise is made that every specific school source is technically accessible or every academic artifact flawless on first pass.

**Implementation starting point:** [IMPLEMENTATION_HANDOFF.md](IMPLEMENTATION_HANDOFF.md) → [PRD.md](PRD.md) → [SDD.md](SDD.md) → [TDD.md](TDD.md).

## 6. Simple, future-proof AI usage policy — locked 2026-10-25

**Use the existing OpenCode CLI directly. Do not add OmniRoute, 9Router, a second model gateway, a general multi-agent framework, or a separate context-management service to v1.** The app's existing minimal model selector handles current eligible free models and switches when a selected model fails or disappears. An optional compatible gateway can be considered later only for a demonstrated need; it must never bypass free-only pricing or provider permissions.

**Make AI calls only when they add value.** Ordinary Classroom change detection, document hash comparison, queue checks, file existence and formatting checks should use deterministic code. Invoke AI for interpretation, research, writing, coding, useful revisions and judgment that genuinely require it. Do not reprocess unchanged sources or repeatedly summarize an entire course on every poll.

**Use compact, relevant context:** the specific task/rubric, changed source passages, useful current project state and the files the worker actually needs. Reference local paths and let authorized file-capable workers open them; do not stuff a complete semester, all research reports or old chat transcripts into each prompt. Maintain concise, durable progress/checkpoints and reuse completed work. No new vector database or RAG service unless real scale warrants it.

**Conserve Codex:** default is OpenCode free-first, with an OpenCode-free-only mode. Codex usage is **opt-in** and never a routine background polling, paraphrasing or mandatory final-review step. The app may suggest or selectively use Codex for genuinely hard tasks, repeated failures, or user requests **only within the user's enabled preference and explicit usage budget**. Track actual usage when exposed by supported CLIs; otherwise label estimates as estimates. Don't assume exact subscription limits or pretend to know remaining quota. No unlimited agent debates, model-voting panels or recursive revision loops.

**Keep free-model usage sensible too:** free quota is not infinite. Use one working model per task by default, a limited retry/revision policy, cached observations, incremental changes, sensible concurrency and backoff on rate limits. If every permitted worker is exhausted, checkpoint and wait. The user may explicitly choose a more intensive free-model run, but no silent paid fallbacks.

**Implementer context:** the repository is authoritative; use its short AGENTS.md/decisions plus the individual task and touched code. The orchestrator should pass pointers and a concise current-state handoff, not copy huge specification bundles into every prompt. ChatGPT Projects are optional convenience for browser-based agents, not required memory infrastructure. This is an execution guideline, not permission to invent more orchestration architecture.
