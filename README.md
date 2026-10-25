# Academic Agent — Windows-First Autonomous Coursework Preparation

**Project stage:** **Research finished as 316 written work units; implementation specification ready; app development next.** This is a **private** research and implementation workspace. Do not mistake the existing numerous research prototypes for a working, connected academic-agent application.

## What we're building

A student-controlled, low-maintenance desktop application that reads authorized Google Classroom sources, discovers coursework and changing requirements, uses **currently available OpenCode free models** to autonomously plan/research/create/verify deliverables, preserves multi-month projects and resumes after restarts, then saves editable outputs in local folders for review. Optional Codex CLI may assist. Polished Marginalia-inspired student UI: **Today, Folio, Needs you, Upcoming**, with actual work/preview and simple controls rather than agent supervision. Sourced, editable student/course/project memory improves work using genuine feedback.

**Local preparation ONLY:** no automatic Classroom attachment, Turn In, submissions, emailing, posting or other external school writes. Student handles final submission. **Zero additional spending:** no paid inference/hosting or hidden paid fallback. If no verified free AI model is available, preserve work and wait rather than charge the student.

## Implementation — start here

- **[Decisions: locked behavior vs engineering freedom](docs/DECISIONS.md)**
- **[Implementation handoff: first useful vertical slice](docs/IMPLEMENTATION_HANDOFF.md)**
- **[PRD — product requirements](docs/PRD.md)**
- **[SDD — implementation contracts and preferred architecture](docs/SDD.md)**
- **[TDD — practical acceptance checks](docs/TDD.md)**
- [Sanitized eight-course Classroom findings](docs/RECONNAISSANCE_FINDINGS.md)

**Intelligence and usage:** Reuse OpenCode's native agents, subagents, tools and context handling; don't create a second planning framework by default. Protect the entire free-model call graph, including internal helpers. Agent-led, quality-first adaptive effort. OpenCode free-first; choose adequate context, workers and reviews for each task. Routine unchanged-source checks shouldn't waste tokens; complex work is allowed longer context, extra specialists and deeper verification. Codex is optional, user-enabled and used thoughtfully. No rigid one-worker/short-prompt ceilings; no required OmniRoute/9Router. See [Decision §6](docs/DECISIONS.md#6-agent-led-quality-and-usage-balance--locked-2026-10-25).

**Preferred starting stack (revisable):** Electron desktop shell; React/TypeScript UI; separately managed Node/TypeScript agent process; SQLite and local folders; OpenCode CLI dynamic/free-model adapter (required); optional Codex CLI; read-only Classroom API/authorized browser inspection; existing document/code tools. Engineers may choose better internal details and document meaningful deviations. Build a real end-to-end OpenCode-free-only assignment-to-file workflow rather than overengineering ahead of it.

## Research archive (preserved)

The previous research program contained **250 independent reports + 50 syntheses + 16 final audits**. The original `manifest.csv` and `research/ACTIVE_MANIFEST.csv` remain historical research inventories. They are **not** implementation TODO lists and their old status metadata should not be used to claim current development progress.

Useful evidence: [Post-research audit](docs/POST_RESEARCH_AUDIT_2026-10-25.md), [cross-system conclusion](results/X16.md), [prototype synthesis](results/S15.md), [OpenCode/CLI feasibility report](results/R66D.md), [UX concept challenge](results/NUX10.md), [emergent questions archive](research/EMERGENT_QUESTIONS.md).

The exact 359-line original user-provided Classroom reconnaissance is preserved in this PRIVATE repository at `context/CLASSROOM_RECONNAISSANCE.md`. It contains confidential student/teacher/account links: do not publish it, copy it to a public app repo, or inject it wholesale into unrelated services. Use sanitized scenarios in development/testing.

The former research-only orchestrator instructions in `LUNA_HANDOFF.md` are retained as history. **Coding agents start at [AGENTS.md](AGENTS.md) and their actual implementation task, reading the relevant design sections when needed; do not restart research.**
