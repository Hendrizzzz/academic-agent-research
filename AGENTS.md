# Academic Agent — Instructions for Coding Implementers

**Build the actual app now.** This private repository contains completed research, but the old `LUNA_HANDOFF.md`, research manifests and operator logs are not an implementation queue.

## Context

Read `docs/DECISIONS.md` and your assigned task/current source code first. For the **first architectural/vertical-slice task**, inspect the relevant `docs/IMPLEMENTATION_HANDOFF.md`, PRD, SDD, TDD and sanitized `docs/RECONNAISSANCE_FINDINGS.md`. For later focused fixes, load the **relevant sections only**. Do not routinely load 316 research reports, raw private Classroom data or old chat logs. Provide adequate context for quality; don't arbitrarily truncate task-relevant rubrics.

## Locked outcomes

- Premium, autonomous academic **preparation**, not a task tracker or chatbot only: read authorized Classroom Classwork/Stream/PDF requirements, create and verify real locally saved artifacts, handle updates, and resume semester-long projects.
- **Actual OpenCode-free-only full execution** from the first vertical slice, with dynamic free-model discovery and fallback. Default intelligently uses eligible free models; Codex optional only when the user enables it and useful. **Every actual OpenCode model call** (primary, child/subagent, helper/small, maintenance/compaction, provider fallback) must be verified zero-charge. No new paid services.
- Read-only school access and **no automatic attach, stage, upload, Turn In, submit, post or send**. Student reviews/submits local work. Never fabricate human attendance, first-person experiences, personal photos/handwriting or teammate actions.
- Durable project state and evidence, authentic source coverage, real academic quality checks, local output and restart recovery. UI should provide Today/Folio/Needs you/**Upcoming**, real previews, revision and take-over.

## Engineering approach

Reuse **OpenCode's native agent/subagent/tool/permission/context capabilities** as the starting AI reasoning engine; don't build a second general agent framework. The app handles source evidence, durable job state, permitted providers, project files, document/visual/code verification and a low-interruption desktop UI.

Prefer Windows-first Electron/React/TypeScript + independently managed Node local agent + SQLite/folders + direct OpenCode CLI + optional Codex + authorized read-only APIs/browser. These are **selected defaults, not immutable code design**. Exact OpenCode config version, libraries, IPC, job model, model ranking, UI composition and agent strategy are the implementer's responsibility. No mandatory OmniRoute/9Router, standing swarm or context service.

Be intelligent with usage: deterministic checks for unchanged/mechanical work, but rich relevant context, additional capable agents and deeper review for difficult projects when beneficial. Don't enforce one-worker, tiny prompts, or a universal retry count. Use the student's Codex allowance thoughtfully, not indiscriminately.

**First complete milestone:** genuine eligible OpenCode-free-only task → real editable local artifact → substantive/format verification → usable desktop review and revision → saved checkpoint/restart → no charged model route or school-account write. If school auth is blocked, use clearly labeled authorized/sanitized input, not pretend live connectivity.

**Change policy:** product promises and **observable** SDD contracts are locked as the present specification; ordinary bugs, architecture choices and internal designs should evolve as implementation exposes reality. Record meaningful deviations and update relevant checks. Ask the owner only to change product guarantees, enable school writes or allow spending. Never claim simulated tests prove actual account access.
