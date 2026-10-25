# R65E evidence ledger and prototype notes

**Investigation date:** 2026-10-25  
**Scope:** public documentation, public GitHub source/issues, de-identified private Classroom baseline, and a local deterministic prototype. No schoolwork was modified or submitted. No paid credits were purchased. No live Codex/OpenCode/Claude CLI was authenticated in this research environment, so harness behavior below is documentation/source evidence unless explicitly marked prototype.

## Method

I did not open sibling `results/*` reports. I read the task's private Classroom reconnaissance because the mission explicitly requires the real baseline; only de-identified properties are used here. I searched for current first-party invocation/auth/permission/session behavior, then looked for recent failure reports that could falsify “the harness knows when it succeeded.” I also borrowed design ideas from durable workflow engines and hermetic build systems.

The private baseline is unusually useful as an adversarial fixture: eight current courses contained 48 formal task/question cards, 14 displayed Missing, one actionable task existed only in the Stream, future work was embedded in a PDF, one task had contradictory status across Classroom surfaces, and a group workflow showed completion without a personal upload. These are observations from one student account on 2026-10-25, not population prevalence. Source: [private reconnaissance](../../context/CLASSROOM_RECONNAISSANCE.md).

## Harness matrix

| Surface | Supported automation / session surface | Zero-new-spend route relevant here | Permission / isolation evidence | Product conclusion |
|---|---|---|---|---|
| **OpenAI Codex** | `codex exec` for scripts/CI; JSONL event stream; ephemeral mode; SDK for threads/turns; app-server for product embedding. | ChatGPT plans include Codex; CLI can sign in with ChatGPT. OpenAI's 2026 Sign in with ChatGPT plan-sharing also lets eligible open-source/local apps use a user's plan for supported Responses calls without an API key. | `exec` defaults to read-only and supports workspace-write; user config/rules can be ignored. Required MCP failure can fail the run. | **Preferred private-work worker** for this user's existing Plus entitlement, but its session/telemetry must not be the academic truth store. |
| **OpenCode** | `opencode run`; local server/OpenAPI; SDK and embedded host; session continue/fork/export; MCP auth. | Current provider docs explicitly support **Sign in with ChatGPT** using Plus/Pro instead of an OpenAI API key. Its own free models exist but are described as limited-time and provider data terms differ. | Global and per-agent allow/ask/deny rules exist, but public issues show subagent/ACP permission propagation defects. | **Best fallback/experimentation harness**, especially because it can sit behind a localhost service. Free models should be restricted to public/de-identified inputs unless policy evidence says otherwise. |
| **Claude Code / Agent SDK** | `claude -p` query-and-exit, resume, allowed tools/agents; Agent SDK exposes sessions/tools/hooks. | Claude Code is included with Anthropic Pro/Max, not the Free plan. With no separate Anthropic paid plan, it violates this project's zero-new-spending constraint. | Headless mode can deny unresolved permission prompts and continue. A 2026 issue reports required tool denial followed by exit 0 / success metadata. | **Keep an adapter, not a default dependency** for this user. It is valuable as a comparison target or if an existing paid Claude entitlement appears later. |
| **MCP** | Standard tool/resource protocol with OAuth guidance; useful for LMS/Drive/browser/tool adapters. | Protocol itself has no inference cost; servers may. | Current Roots are deprecated and explicitly informational rather than an access-control mechanism. | **Connector transport, not security perimeter.** Credentials and write authority should remain in a local broker outside model/harness state. |

## Claim / source / timestamp ledger

| Claim | Source type and source | Checked |
|---|---|---|
| Codex supports non-interactive `codex exec`, read-only default sandbox, workspace-write, ephemeral execution, JSONL events, and config/rule isolation switches. | Primary: [OpenAI Codex non-interactive mode](https://developers.openai.com/codex/non-interactive-mode) | 2026-10-25 |
| For product embedding, OpenAI distinguishes one-off `exec`, SDK thread/turn control, and app-server integration. | Primary: [Codex as a platform](https://developers.openai.com/blog/codex-as-a-platform) | 2026-10-25 |
| Codex is available through ChatGPT plans and can authenticate via ChatGPT rather than a separately billed API key. | Primary: [Using Codex with your ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) and [Codex README](https://github.com/openai/codex/blob/main/README.md) | 2026-10-25 |
| Open-source/local apps can request permission to use an eligible user's ChatGPT plan; supported Responses calls require `store:false`, streaming, and should treat only `response.completed` as success. Preview limitations include no background or multi-agent support in that plan-sharing surface. | Primary: [Sign in with ChatGPT token sharing](https://developers.openai.com/siwc/token-sharing-open-source), [models/inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference), [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) | 2026-10-25 |
| OpenCode supports ChatGPT Plus/Pro sign-in instead of an API key. | Primary: [OpenCode providers](https://opencode.ai/v2/docs/providers) | 2026-10-25 |
| OpenCode can be controlled through a local server/OpenAPI or SDK and has programmatic session/permission surfaces. | Primary: [OpenCode CLI](https://docs.opencode.ai/docs/cli/), [server](https://docs.opencode.ai/docs/server/), [SDK](https://docs.opencode.ai/docs/sdk/), [permissions](https://opencode.ai/docs/permissions/) | 2026-10-25 |
| OpenCode's “free” model catalog is not a stable entitlement contract: current docs describe several models as free for a limited time and provider retention/training statements differ. | Primary: [OpenCode model catalog](https://opencode.ai/v2/docs/console/models/) | 2026-10-25 |
| Claude Code supports headless `-p`, resume, allowed-tool and agent controls; Agent SDK exposes agent primitives. | Primary: [Claude Code headless](https://code.claude.com/docs/en/headless), [CLI reference](https://code.claude.com/docs/en/cli-reference), [Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | 2026-10-25 |
| Claude Code is included with Pro/Max, while the Free plan does not include Claude Code. | Primary: [Claude Code with Pro/Max](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-or-max-plan), [Claude pricing](https://claude.com/pricing) | 2026-10-25 |
| MCP Roots must not be treated as filesystem access control; current spec labels Roots deprecated and informational. | Primary: [MCP Roots](https://modelcontextprotocol.io/specification/draft/client/roots), [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) | 2026-10-25 |
| Codex JSONL can omit a command-execution event for an early sandbox denial, weakening “agent event log = complete execution proof.” | Public implementation issue / negative evidence: [openai/codex #47433](https://github.com/openai/codex/issues/47433) | 2026-10-25 |
| OpenCode has had a reproducible report where subagent permissions were ignored, allowing a denied path to be read. | Public implementation issue / negative evidence: [anomalyco/opencode #33223](https://github.com/anomalyco/opencode/issues/33223) | 2026-10-25 |
| Claude Code has a 2026 report where a required denied tool yielded exit 0 and success metadata in headless mode. | Public implementation issue / negative evidence: [anthropics/claude-code #76867](https://github.com/anthropics/claude-code/issues/76867) | 2026-10-25 |
| Durable event histories and hermetic sandboxes are useful adjacent models for crash recovery and declared-input isolation. | Primary/project docs: [Temporal event history](https://docs.temporal.io/encyclopedia/event-history), [Bazel sandboxing](https://github.com/bazelbuild/bazel/blob/master/docs/docs/sandboxing.mdx) | 2026-10-25 |

**Interpretation boundary:** GitHub issues are strong counterexamples to assuming perfect semantics, but they are not prevalence estimates and may be version-specific. They justify independent receipts; they do not establish that every current run fails.

## Three deliberately different concepts

### 1. Evidence OS / harnessless academic broker — recommended

The product owns an append-only local task/evidence log, source digests, artifact versions, permission leases, and platform receipts. Codex/OpenCode/Claude are stateless-ish workers that receive a bounded work packet and return candidate artifacts plus the evidence digests they used. A separate local actor owns credentials and irreversible actions. The student sees **Open → Draft ready → Needs reconcile / Needs student evidence → Verified submitted**, not “agent finished.”

Why this is new relative to a normal multi-agent wrapper: **the harness is not the coordinator or memory layer**. It can crash, change models, lose session continuity, or be replaced without changing academic truth.

### 2. Assignment Work Capsules

Borrow hermeticity from build systems. Every obligation gets a capsule: declared source snapshots/digests, rubric/policy, an output directory, and a narrow capability manifest. Workers cannot browse arbitrary course/account state from inside the capsule; discovery is a separate collector job. A capsule can be replayed through Codex or OpenCode to expose hidden dependencies and compare results.

Potential win: reproducibility and privacy. Potential failure: some assignments genuinely require cross-course or evolving context, causing too many “missing input” escalations.

### 3. Shadow Jury with asymmetric privacy

A primary Plus-backed worker handles private coursework. One or more no-cost workers see only public/de-identified rubric/source fragments and act as critics: citation checker, requirement diff, format validator. Deterministic checks combine their objections; none gets credentials or submission authority.

Potential win: useful extra scrutiny without buying inference. Potential failure: safe de-identification may remove exactly the teacher-specific context needed for meaningful review; routing complexity may exceed the quality gain.

## Prototype / falsification

Artifact: [`R65E_broker_probe.py`](./R65E_broker_probe.py)

Executed locally on 2026-10-25 with Python. Result: **PASS 11/11**. The probe covers the seven Classroom-derived state hazards plus four zero-cost routing cases:

- formal Missing stays open;
- Stream-only and PDF milestones become discovered-but-untracked rather than invisible;
- contradictory authoritative LMS states force reconciliation;
- a group receipt is not treated as an individual receipt;
- a student-bound authoritative receipt can close the task;
- a worker result tied to stale evidence is rejected;
- private work prefers Plus-backed Codex, falls back to OpenCode+ChatGPT, allows a free OpenCode model only for public/de-identified work, and refuses a private task when only that free route remains.

This is an **executable logic prototype, not a live integration test**. It proves only that the proposed truth boundary can represent the observed failure classes without asking an LLM to resolve them by prose.

## Serious no-build control

Use Codex CLI/SDK with ChatGPT Plus plus a local folder convention such as `inbox/`, `tasks/`, `artifacts/`, `receipts/`; feed it manually exported/authorized source material and use OS scheduling only for noninteractive local work. This is likely the lowest-maintenance way to improve artifact creation immediately.

It is **not** a full solution to the private baseline: manual ingestion can still miss Stream-only obligations or PDF milestones, and a harness alone should not arbitrate contradictory submission state. Treat this as the phase-0 control against which a broker must earn its complexity.

## Reproducible next test

Build 50 teacher-owned/synthetic cases across the seven baseline failure classes and run them through pinned Codex and OpenCode adapters plus the no-build control. Inject process death, tool denial, MCP 401/timeouts, stale source updates, and session restart. Measure:

1. obligation recall,
2. false “verified complete” count (**gate: zero**),
3. time to recover after a worker swap,
4. unexplained permission/tool drift,
5. manual interventions per task.

Then repeat a small subset with Claude Code only if a legitimately available existing Anthropic entitlement exists.

## What would falsify the recommendation

The harness-independent broker is unnecessary if a pinned single harness can, under zero-new-spend access, (a) recover all relevant source classes, (b) preserve exact authority/source state through restart/update, and (c) expose independently verifiable read/write outcomes with **zero false-complete results** across the fault suite. If that happens, a direct harness integration is simpler and should win.

## Uncertainty

No live authenticated Codex/OpenCode/Claude execution was available in this investigation, so model quality, actual Plus rate limits under this workload, Windows/macOS background reliability, and real LMS connector latency remain unmeasured. Current plan/provider/model entitlements can change; runtime capability discovery should replace hard-coded assumptions.
