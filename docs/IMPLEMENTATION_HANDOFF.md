# Implementation Handoff — Start Building the Academic Agent

**State:** Research completed as reports; product requirements reconciled; **application implementation has not been performed in this repository by this document change**. This is the **coding-agent entry point**, not a prompt to resume the 316-task research operation.

## Read just enough

1. `docs/DECISIONS.md` — decisions and what remains flexible.
2. `docs/PRD.md` — binding capabilities and v1 exclusions.
3. `docs/SDD.md` — recommended structure and functional/data contracts.
4. `docs/TDD.md` — small, development-time acceptance checks.
5. `docs/RECONNAISSANCE_FINDINGS.md` — sanitized real-student failure cases.

Read `docs/POST_RESEARCH_AUDIT_2026-10-25.md`, specific `results/*.md` and relevant source/prototype artifacts **only when solving a concrete implementation issue**. Do NOT read all 1,500+ research files or launch new research agents. Original `context/CLASSROOM_RECONNAISSANCE.md` is sensitive and unnecessary for routine initial code; keep private.

## Mission

**Build an actual, beautiful Windows-first personal autonomous academic agent, using the best practical implementation choices.** It discovers assignment requirements; selects *currently available OpenCode free models*; independently prepares, verifies and saves editable academic work locally; persists project memory so a fresh worker can resume; and provides simple review/revision/control in a premium desktop UI. Codex can be added as a second optional worker. Classroom sources are READ-ONLY; the app has **no auto-attach/turn-in/submit path**. Never spend additional money.

**Do not build only a prototype dashboard, another chat UI or an elaborate generic agent framework.** Use the preferred Electron/React/TypeScript + separately running local Node agent + SQLite/local-folder approach as a starting point, but you may improve engineering details and even key technology choices with a short documented rationale when genuinely advantageous.

## First end-to-end implementation assignment

Deliver **one honest working vertical slice** before adding dozens of peripheral features:

1. Initialize the actual app with a usable desktop window, controllable background execution and a local work/project directory.
2. Connect to the installed OpenCode CLI; refresh/discover configured models; verify the route is free for both input/output and applicable usage dimensions; select an eligible actual model **explicitly**. Provide a visible model/provider-status surface. Never use paid default/fallback.
3. Let the student select/import an authorized/sanitized coursework instruction packet, or ingest one real read-only accessible Classroom item if the school account works. Extract source-linked requirements and create a job.
4. Have OpenCode **actually perform the substantive task**, e.g. research and write a report/DOCX from the requirements using an approved free model. Use real file-generation tools, not mocked completed outputs; verify the produced file at least structurally and render it where reasonable.
5. Show the actual document/project result in a polished Today/Folio experience. Make "open file," "request revision," and "pause/resume" usable, not decorative. Keep status truthful (LOCAL READY, not submitted).
6. Kill and restart the worker, then demonstrate persisted state and continued progress. Simulate model unavailable/missing and prove alternate eligible free model or WAITING_MODEL without erasing work.
7. Show that Classroom remains unchanged: no mutation scopes, submit controls, or worker school-browser access. Verify no paid inference path was selected.

This is the **first useful milestone, not the ceiling**. Then expand source coverage to Stream/PDF/linked documents across all authorized courses, changes, multi-month projects, PPTX/XLSX/code/image handling, more polished previews and optional Codex worker routing.

## Engineer's discretion

Choose library versions, exact process arrangement, schema, CSS framework, persistence and retry details, code organization, model catalog integration, generator toolchain, and efficient implementation sequence based on the current project environment. Favor simplicity, runtime correctness and clean UX. No requirement for a blanket no-build comparison or research process.

Do not replace OpenCode-free-only with Codex-dependent execution. Don't hardcode today's OpenCode model IDs. Don't treat the word "Free" as billing verification. If free models are unavailable in the actual environment, **implement and test the admission/fallback path** and document the precise blocker rather than claim an end-to-end live model test passed.

## Completion report when the first slice exists

State: what actually runs, how to launch it, what source access/AI accounts were verified, an example real saved artifact, which checks actually passed, any blockers and the next small working improvement. No future-tense claims about unimplemented features or fake screenshots. Keep the student experience central.

## Historic research ownership

Old `manifest.csv` and `research/ACTIVE_MANIFEST.csv` list archived research tasks; they are NOT app implementation backlogs. `LUNA_HANDOFF.md` explains the former two-browser research operation and must NOT be used as the coding agent's implementation loop.

## Low-overhead implementation guidance (owner-approved)

Prefer **direct OpenCode CLI → explicit verified-free model**. Do not install OmniRoute/9Router or build a gateway as an upfront prerequisite. The few necessary parts are a cached model catalog/free-cost gate, one subprocess worker adapter, saved job/checkpoint state and an optional Codex adapter. Make free-model disappearance recoverable without adding a distributed scheduler or elaborate scoring engine.

**Token/usage efficiency:** do not send the entire repo, semester, prior chats or 316 research reports to each worker. Give the task, current requirements, changed source passages, short project checkpoint and relevant file paths. Do not use LLM calls for unchanged-source polling, simple deduplication, hashes, file checks or routine scheduling. Cache and reuse completed work. Bound retries and review iterations; one primary worker per task by default. OpenCode free usage can be more generous at the student's direction but is still subject to availability and rate limits.

**Codex:** optional and off by default for automated escalation. When the owner enables it, use selectively for tasks whose expected benefit justifies consuming plan allowance (e.g. difficult coding or a genuinely unresolved verification issue), respecting a configurable user budget. Track returned usage if available; otherwise avoid claiming an exact balance. OpenCode-only must continue to work independently.

**Context for coding implementers:** AGENTS.md + current decisions + task-specific files/code + a short handoff. No extra ChatGPT Project or context-proxy system is required. A brief build-status note is acceptable if it actually helps agents resume; avoid a new orchestrator product.
