# SDD — System/Software Design and Implementation Contracts v1.0

**Date:** 2026-10-25. **Purpose:** make `PRD.md` implementable *without prescribing every internal algorithm*. **Status:** approved product behavior + preferred starting architecture, revisable engineering internals. The app is an autonomous **local-preparation** academic agent, not a submission bot or just a read-only tracker.

## 1. Architectural decision boundary

**Preferred starting product shape:** Windows-first Electron shell (tray/window/notifications) hosting a React + TypeScript interface; a **separate local Node.js/TypeScript background agent process**; SQLite and organized local project files; OpenCode CLI as the **required first-class, free-model executor**; optional Codex CLI adapter; authorized Classroom/Drive sources through official read APIs when available and constrained browser access when needed; specialist document/rendering tools. **This is a pragmatic default, not a permanent dependency list.**

Responsibilities and durable data boundaries matter more than the exact implementation. An equivalent better design may consolidate processes or use different frameworks if it still survives window closure, resumes after restart, delivers a premium UI, respects read-only external access, and supports dynamic OpenCode free models. Do not create separate services/microservices/agent frameworks only to match a diagram.

```text
 Student UI (Today / Folio / projects / settings)
          │ local authenticated IPC or loopback
          ▼
 Background engine (jobs, sources, orchestration, recovery)
     ├─ Classroom/source reader (READ ONLY)
     ├─ Model catalog + free-cost gate
     ├─ OpenCode CLI worker │ optional Codex CLI worker
     ├─ Specialized local tools + artifact validation
     └─ SQLite job/observation state + student project folders
                         │
                     Local outputs ONLY
```

## 2. Simple module responsibilities

| Boundary | Does | Must not assume |
|---|---|---|
| Source reader | Inspect authorized Classroom work, Stream, relevant comments, Drive links, PDFs and changes; capture source, account identity, timestamp, coverage/blocked state | No access to denied school resources; empty feed is not complete coverage |
| Requirement interpreter | Convert observations into versioned source-linked obligations, criteria, dates, teacher revisions and confidence | Generated inference is not an official Classroom assignment |
| Agent-led work coordinator | Let a reasoning lead choose plan, relevant context, suitable workers/tools and verification effort per task; schedule and checkpoint the decisions | Fixed backend task-to-model mapping, artificially short prompts, one worker forever |
| OpenCode catalog/free gate | Refresh enabled models, verify model/provider/account zero-charge route and usable capabilities, select explicitly | A free-sounding name or stale cache guarantees no bill |
| Worker runner | Invoke selected CLI in scoped project directory, consume events, record outputs/errors/retries, switch worker from checkpoint | Provider/model may mutate school account or silently invoke paid fallback |
| Artifact toolkit | Use established generators, format checks, rendering and task-specific verification; keep editable source | Successful file write proves rubric correctness |
| Project store | Persist jobs, source identities, requirement versions, decisions, checkpoints, generated files, review revisions and resumable next steps | Git must be visible to students or chat logs are sufficient memory |
| Desktop interface | Calm briefing, source proof, realistic previews, actionable asks, revision/takeover, pause and preferences | User wants agent consoles or separate apps for each worker |

Modules can be functions/packages inside one service. No requirement to use Drizzle, Hono, a specific cron package, event sourcing, or git-per-project.

## 3. Durable conceptual data contracts

These are **logical records**, not prescribed SQL tables:
- `AccountSource`: provider, student/account identity, authorization state, course, source URL/id, observed-at, revision/content hash, coverage/freshness/permission status.
- `Obligation`: stable course/task identity, formal vs inferred/Stream/PDF origin, deliverable, rubric and evidence links, due date/timezone or unknown, human-only/school-policy limitations.
- `Project`: linked obligations, milestone prerequisites, external approvals, versioned instructions/decisions and current next safe action.
- `WorkOrder`: requested output, chosen worker, stage, dependencies, retries, verification summary, local destination, pause/resume state, provenance.
- `WorkerCapability`: verified provider/model identifier, enabled/authenticated status, cost/entitlement evidence, features and current health, refresh timestamp.
- `Checkpoint`: persisted stage, source/requirement versions, usable artifacts, commit/snapshot/backup pointer, next command, pending errors/asks.
- `Artifact`: actual file path, hash, type, source requirement revision, rendering/test results, status "prepared locally" vs "ready for review".
- `HumanAsk`: missing personal fact/permission, why it matters, consequence of not answering, non-fabrication handling.

Avoid a giant chat prompt as authoritative memory. Keep machine-readable state plus short human-readable project instructions/summaries, e.g. `PROJECT.md` and `requirements.md`, where useful.

## 4. Execution contract: discover → prepare → verify → save

1. **Observe:** obtain permitted source view/API data, detect actual changes, retain evidence/partial coverage and verify correct Google account. Don't depend solely on notifications or Classroom To-do.
2. **Interpret:** make/update obligation and requirement snapshot. Resolve obvious latest authoritative edits; flag genuinely contradictory instructions with rationale. Do not automatically treat whichever instruction is "strictest" as authoritative.
3. **Plan:** choose eligible automatic preparation or an appropriate student/teacher participation handoff. Schedule useful work without needless chat interruptions.
4. **Reason and route:** a lead agent inspects task difficulty, authoritative evidence, available context, progress, urgency and permitted workers, and chooses an appropriate strategy. It may use a free OpenCode model for the entire task or delegate separable subtasks and verification to additional eligible workers where useful. Prefer deterministic operations where sufficient. Optional Codex is available only when the student enables it and its contribution justifies usage.
5. **Execute:** place worker in a task-scoped project directory with limited tools and clear required output paths. Worker writes actual artifacts and concise progress/checkpoint notes. Persist stable checkpoints before retrying.
6. **Verify:** confirm files exist, open/render, pass relevant structural checks (e.g. code tests, presentation readability, spreadsheet formula checks, task-specific evidence), and compare key rubric items to current source versions. Self-review is one signal, not conclusive independent proof.
7. **Save/recover:** persist actual local deliverables and review metadata, show "Ready to review" only for the prepared state. If requirements change, invalidate the affected readiness and enqueue scoped revision. A new worker must be able to resume from persisted state.
8. **Never submit:** There is no v1 external-write phase. No attachment staging, Turn In, form posting, social action or automated email sending.

Representative work states: `DISCOVERED → UNDERSTANDING → READY_TO_PREPARE → PREPARING → VERIFYING → READY_FOR_REVIEW`, with `NEEDS_YOU, WAITING_SOURCE, WAITING_MODEL, RETRYING, PAUSED, FAILED, STALE`. Student manually submitting work is outside v1 automation.

## 5. OpenCode dynamic free-model contract (required from first vertical slice)

### Supported discovery and selection
- Use **supported OpenCode interfaces**, such as `opencode models --refresh`, `opencode models --verbose`, and/or version-compatible structured SDK/server model data. Parse actual provider/model IDs, capabilities and price metadata rather than hardcode a list. Current official docs: https://docs.opencode.ai/docs/cli/ and https://opencode.ai/v2/docs/models.
- Refresh at startup, periodically as practical, and on model-not-found/permission/availability failures. Refresh must not erase the last safe project checkpoint.
- Validate the **specific provider account and route**: enabled, authenticated, allowed data handling, cost definitely zero for all relevant token/cache dimensions, no automatic paid fallback or auto-recharge. A model name containing "free" does not by itself pass. If metadata is missing or contradictory, treat as **UNKNOWN_COST** until verified.
- Match model features to the task: reliable tool use, input modalities, context limits and output format; don't overbuild a quantitative model tournament. A few lightweight success/failure observations can influence routing.
- Run with an **explicit** model selection, e.g. `opencode run --model <provider/model> --format json ...` if the installed CLI version supports those options. Never depend on OpenCode's implicit default (which may be paid or change). Use a non-shell subprocess with bounded working dir and collected stdout/stderr/exit state.
- On provider failure/rate limit/disappearance: classify the error; save/keep progress; mark that model temporarily unavailable; refresh catalog; select another eligible free model and resume from the saved checkpoint. Bound retries; wait if none eligible. **Do not use Codex when Free-only mode is selected**.
- If all free models vanish, the product honestly enters `WAITING_MODEL` with local outputs intact. Automatic adaptation improves resilience; it cannot guarantee perpetual free inference.
- Prefer a minimal adapter around OpenCode CLI's existing agent loop. Allow useful **dynamic delegation and parallel independent subtasks**, but do not require a permanent swarm, custom inference gateway or complicated orchestration framework for v1.

### Optional Codex path
A separate adapter may invoke legitimately available Codex CLI via supported user account authentication and current plan capacity. It is never a precondition for OpenCode-free-only mode. No assumption of OpenAI API credits from a ChatGPT Plus plan.

### Cost/egress rule
Any route with unverified nonzero price or unapproved school-data transmission is excluded before starting. Disabled paid fallbacks are enforced by the **app's model selection**, not solely a model-provider UI checkbox. Store the evidence and time of eligibility check without logging sensitive credentials.

## 5A. Intelligent context and compute strategy

The system must be **agentic rather than a rigid backend heuristic**. A lead agent can plan, gather the files that matter, inspect task/rubric complexity, choose whether to ask for more evidence, and decide when a helper agent or an additional review genuinely improves the output. A normal program executes those choices, saves intermediate work and enforces absolute permissions and no-new-charge constraints.

- **Right-sized context:** pass the full relevant instructions/rubric, current source revisions, project checkpoint, related artifacts and file paths. If a long project requires large context, provide it. Do not repeatedly send the entire semester or chat transcript when it adds no value.
- **Adaptive compute:** simple changes can skip AI or use a lightweight worker; substantial research/code/design may need several phases, specialist subagents or deep verification. Do not hardcode universal caps such as exactly one agent or two revisions. Avoid unbounded loops by assessing actual improvements and remaining budget.
- **Quality-aware routing:** current free OpenCode model capability matters; not all models have equal tools/modalities. When Codex has been approved, choose it if likely to improve difficult work or reduce wasted repeated free attempts, while protecting usage. The user can override worker preference; OpenCode-only must work on its own.
- **Optional Luna workers:** treat prior named Luna research operators as workflow references; no assumption they expose a stable API. Add as a supported worker only when executable through an authorized interface.
- **Observability:** record which worker was used, reason/phase, task result and usage data when actually available. Don't invent provider quotas or create a heavyweight scoring infrastructure first.

## 6. Source-access and output boundaries

- Prefer least-friction authorized Classroom reads; official API and scoped browser inspection are interchangeable **mechanisms**, not equal guarantees. Managed school OAuth may be restricted; a browser login may expose content a Drive connector cannot.
- The app's source-reading capability must stay READ-ONLY. Do not give AI workers the school's browser cookies, Google tokens or unrestricted browser tool control. Narrow, verifiable source reader methods; no DOM "submit/turn-in/upload" actions. The source reader may produce a local export file.
- Treat downloaded PDFs/docs, comments and internet results as untrusted content; no source may override user app permissions or direct secrets to a model.
- Separate account identity from "no results" and expose inaccessible/old source statuses in UI. Keep original reconnaissance in the private repo as research evidence, not a live sync source.
- No external write capabilities in v1, even when a model generates instructions to do so. Restrict remote tool/MCP permissions as needed; local workspace output is authorized.

## 7. UI/UX contract, with freedom to design

Start from the **Marginalia** interaction idea, but do not copy a rigid mockup. The main feeling is: **a brilliant assistant leaves finished work and a short brief; the student reviews, marks up, and answers when needed.**

- **Today:** concise briefing and genuine actionable groups (Needs you, Ready to review, Changed), with quiet agent activity.
- **Folio:** assignment/project view—source-linked requirements, actual rendered artifact/file, comments/revisions, verification/limitations, open/export to student's editor.
- **Projects and course horizon:** persistent multi-week work and dependencies, available progressively; not a mandatory giant dashboard.
- **Control:** pause/resume, scoped review requests, edit/take over/hand back, AI mode and account/model status; expandable diagnostics for failures.
- Keyboard/accessible semantics, readable typography, clear uncertain/blocked status, responsive compact and full window. Premium polish is important; specific CSS library, visual theme, animation stack and layout are design freedoms.
- The interface reports what the process actually did, not theatrical invented "thinking" or false submission confirmations.

## 8. Deployment, safety and recovery

Local machine/OS service/tray may run while window is closed and computer awake. Electron shell must not be the only container for long-running work if process death would terminate jobs; a separately managed process is the preferred starting answer. Auto-start is a product target, not magical execution while powered off. UI connects through secure local IPC/loopback (avoid exposing private data on public interfaces).

Use durable writes, bounded retries and a lightweight queue. Preserve a recoverable checkpoint at meaningful task stages and atomic transition states. Local folder version snapshots or Git are engineering options. Implement Windows first; do not add cloud service, complex job fabric, native installer work or multi-OS package before the core vertical slice.

## 9. Implementation agent freedom and change control

**Invariants:** OpenCode-free-only full vertical slice, zero unapproved charges, read-only source access/no automated school submissions, durable recovery, real local artifacts, low-interruption UI, authentic human obligations.

**Recommended architecture, not mandatory internal implementation:** Electron, React/TS, Node/TS agent, SQLite, Playwright/authorized APIs and local folders. The implementing AI may improve process boundaries, packages, DB interfaces, worker protocol, test methods and internal UI structure. Make the smallest useful coherent design; write a 3–10-line decision note in `docs/DECISIONS.md` if a significant preferred architecture choice changes. No approval meeting or new research batch for routine engineering decisions.

Build toward actual autonomous preparation, not an application shell with fake task data as the only deliverable.
