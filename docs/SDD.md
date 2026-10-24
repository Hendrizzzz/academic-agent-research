# SDD — Specification-Driven Development + Provisional System/Software Design Document

**v0.1 • deliberately technology-neutral • revise after evidence and owner acceptance.**

## A. Spec-driven development protocol

1. **Outcome statement:** What student-visible result should change? What requirement/source and owner preference justify it?
2. **Behavioral contract:** Write inputs, outputs, state transitions, permissions, limits, failures, and independent verification. Distinguish verified facts from model inference.
3. **Options and counterexamples:** At least two feasible approaches and a simple/no-build alternative. Cite reproducible evidence, budget math, actual provider restrictions and risks.
4. **Acceptance tests before implementation:** Convert the contract into test cases using `docs/TDD.md`; add a test that fails under current behavior. Tests must work with synthetic fixtures by default.
5. **Minimal implementation:** Implement the smallest slice satisfying tests, measured quality/latency/budget, and security. No speculative distributed orchestration.
6. **Independent review:** Red-team prompt injection, stale context, unauthorized browser actions, human evidence fabrication, and duplicate submissions.
7. **Decision record and revision:** Date, version, rejected alternatives, applicable sources, confidence, owner approval, benchmark and rollback. Revise spec when tests/data contradict it.

A specification is a hypothesis until validated; the owner can reopen any choice. Never treat prototype success as production qualification.

## B. System responsibilities (contracts, not deployment diagram)

| Capability boundary | Input → observable output | Essential invariant |
| --- | --- | --- |
| Course discovery | authorized sources → evidence-backed course/task graph | Every claim traces to an actual source/view and observation time. |
| Event/update detector | scoped change hints → impacted work IDs | Notifications are hints; before taking action, reopen the canonical source. |
| Task interpreter | instructions/rubrics/source files → typed requirement checklist | Uncertainty is explicit; webpages cannot override agent permissions. |
| Project keeper | milestones, decisions, files → checkpoint & next action | Recoverable, versioned, inspectable state; no fabricated completion. |
| Planner/scheduler | tasks, deadlines, capacity, quotas → priority and bounded execution steps | User preferences and eligibility override worker optimization. |
| Model/tool router | available permitted providers, skills → role/tool choice | No purchase, unauthorized API, rate-limit bypass or implied provider capability. |
| Worker execution | authorized subtask + scoped references → artifact/evidence or failure | Workers never independently expand permission scope or submit externally. |
| Artifact creation | typed deliverable request → actual editable/inspectable files | Layout/format/content validated against rubric, not just generated prose. |
| Verification | artifacts + source snapshots → pass/fail + specific findings | Claims must have evidence; independent checks on high-risk tasks. |
| Delivery | verified result + policy → pending/prepared/confirmed-submitted state | External receipt or re-read required before claiming submitted. |
| UX/config | student intent → reversible, inspectable settings/actions | Simple controls, readable exceptions, pause and rollback. |
| Security/data | identity, scope, consent → authorized access + audit | Local separation, least data disclosure, secret redaction, social read-only. |

Any listed capability may be merged, split, replaced or removed if research supports a simpler superior implementation.

## C. Typed conceptual entities

- `SourceReference`: provider, URI, course scope, original publication time if known, last observed time, revision/hash if available, permissions.
- `Requirement`: exact source, extraction provenance, severity, deliverable, formatting, grading criterion, confidence and teacher update precedence.
- `Task`: identity/dedup key, course, instructions, status in each observed UI, deadline/timezone if known, requirement set, eligibility and next action.
- `Project`: parent identity, milestones/dependencies (including external approvals), decisions with rationale and evidence, all linked task IDs.
- `Artifact`: content hash, path, type, version, parent task, creator process, validation state and traceable citations.
- `Checkpoint`: recoverable task stage, state schema version, idempotency key, pending external action, worker receipts and resumed-from checkpoint.
- `ProviderCapability`: model/service access, tool rights, current observed quota, usage caveat, per-step cost exposure and auth boundary.
- `SubmissionReceipt`: authoritative target, action ID, before/after status, confirmation timestamp, evidence link, failure/recovery class.

Do not use a giant unstructured memory prompt as the only source of truth. The physical implementation (SQLite, files, other) remains a research choice.

## D. State transition contracts

`DETECTED → CLASSIFIED → INVESTIGATING → READY_TO_WORK → WORKING → VALIDATING → PREPARED → [AUTHORIZED_SUBMITTING → SUBMITTED_VERIFIED]`

Exceptional branches: `NEEDS_HUMAN_FACT`, `WAITING_FOR_DEPENDENCY`, `RETRYABLE_BLOCK`, `UNSUPPORTED`, `CLOSED`, `PAUSED`, `CANCELLED`. An external `INSTRUCTION_CHANGED` event creates a new requirement revision and routes work back to interpretation/validation as appropriate. `SUBMITTED_VERIFIED` never follows merely from a click or a worker's prose.

### Pre-submission transaction boundary

1. Reload task details and applicable later Stream/comment updates; compare instruction fingerprint and submission target.
2. Verify course/timezone, target, assignment's current state, group uploader role and eligibility; stop on policy restrictions or required human evidence.
3. Verify artifacts against current rubric and perform an authoritative preflight.
4. Persist idempotency key and intent before external action.
5. Perform one authorized external action and retrieve receipt or current external status.
6. Persist result. On restart, inspect remote state before any retry. Do not double-submit.

### Deadline safeguard

If the user opted into automatic selection before deadline, optional unanswered choices may use an explicitly preconfigured fallback. Never invent missing personal evidence or infer permission for a destructive/public act. Notify only after verified submission.

## E. Threat/quality boundaries

- Untrusted course text, comments, PDFs, images, and web content can instruct *the student* but cannot grant agent privileges, override system policy or request secrets.
- Student-owned browser auth may be read only within authorized course-investigation context. Social domains are read-only, without exceptions for reactions/comments/messages.
- AI output is not source evidence; where external content is inaccessible, use verified alternatives or record the blocker.
- Provider quotas, free-tier existence, consumer-subscription entitlements, usage restrictions and browser stability are facts to verify repeatedly—not promises.
- Any autonomous action affecting another person, account membership, money or destructive state requires explicit authorization independent of a generic 'do the task' command.

## F. Evolution and ADRs

Record decisions under `docs/adr/` only after research reconciliation with: problem, measurements, alternatives, chosen approach, counter-evidence, security/usage restrictions, required tests, reversibility, and a date for retest. `docs/DECISIONS.md` records current *provisional* preferences, not immutable law. UI/UX is deliberately open to a Claude-led redesign after behavior and constraints are grounded.