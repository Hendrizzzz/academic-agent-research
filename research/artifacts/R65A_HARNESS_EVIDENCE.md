# R65A harness evidence ledger

**Investigation date:** 2026-10-25  
**Evidence cutoff:** 2026-10-25 (Asia/Manila)  
**Scope:** Codex, OpenCode, Claude Code, MCP itself, and the Google Classroom MCP/API boundary relevant to a zero-new-spend student assistant.

## Method and executed checks

This investigation did **not** read sibling R65 reports. It read the private Classroom reconnaissance only for de-identified stress cases: 8 enrolled courses; 48 formal assignment/question cards; 14 displayed Missing; a Stream-only task; future work hidden in a PDF; conflicting status surfaces; group-only uploads; external human/Form/Turnitin evidence; and browser-visible Drive links not always available through a connector. Those are one account on 2026-10-25, not a population claim.

I checked current official product docs, current public source where available, release notes, and selected upstream issue reports. The execution environment has no `codex`, `opencode`, or `claude` executable, so **no live login, quota, resume, sandbox, or account result is claimed**. Source inspection is executed evidence; GitHub issues are issue reports, not universal measurements.

The separate [R65A_harness_contract_probe.py](R65A_harness_contract_probe.py) was executed locally before commit and passed **6/6 synthetic cases**. It validates the recommended provider-neutral task/workspace/capability/receipt contract; it does not test the real harnesses.

## Capability ledger

| Surface | Confirmed current capability | Zero-new-spend fit | Sessions, workers and isolation | Permission / authority consequence | Source / license | Decision |
|---|---|---|---|---|---|---|
| **Codex** | ChatGPT-plan OAuth can drive Codex app-server; app-server supports `thread/start` / `thread/resume`; local shell, MCP and child agents remain supported. | **Best primary path:** existing ChatGPT Plus/Codex, subject to actual entitlement/limits. | Current source rebuilds child config from the live turn, carrying model/provider plus approval policy, cwd and permission-profile state. Worktrees support file isolation. | Keep an outer capability ceiling: an open issue reports a locally denied operation succeeding through an already-approved remote MCP executor. | Public source, Apache-2.0. | Primary embedded worker, **not** academic system of record. |
| **OpenCode** | Current docs explicitly support **ChatGPT Plus/Pro sign-in** instead of an API key; `opencode run` supports JSON, continue/session/fork/model/agent; sessions export/import. Current source includes session/worktree and permission services. | **Strong second path:** same existing ChatGPT plan can legitimately back OpenCode. Probe entitlement at runtime and never fall through to a billable provider. | Primary agents + fresh child sessions; current V2 docs say child uses its **own** permissions, not automatically a subset of parent. Built-in worktree tools exist. | Generate explicit deny/ask worker profiles. Build is broad by default; `--auto` auto-approves anything not explicitly denied. | Public source, MIT. | Best portability/no-build alternative; do not trust defaults as student policy. |
| **Claude Code** | `claude -p` is programmatic; subagents have separate context/tools/permissions; worktrees, permissions and MCP are mature. | **Not baseline:** no Claude plan was supplied. Also deterministic `--bare` explicitly does not use subscription OAuth/keychain and needs provider credentials such as an API key. | Strong primitives, but current docs include a troubleshooting case for resume outside a worktree. | Important headless trade-off: normal `-p` loads project/user hooks and MCP; in a never-trusted folder it shows no trust dialog or per-server prompt. `--bare` avoids discovery but loses subscription login. | Public repo; core LICENSE is all-rights-reserved / Commercial Terms, not comparable OSS source. | Optional only if already entitled and wrapped by a safe-headless policy. |
| **MCP 2026-07-28** | Core is now **stateless**; tasks moved to an extension; roots are deprecated for new integrations; OAuth hardened. | Protocol is free; servers may not be. | Do not assume protocol-level durable academic sessions. | MCP is a tool transport, not a sandbox or workflow authority. External side effects need host policy and receipts. | Open specification/ecosystem. | Adapter layer only; never memory or system of record. |
| **Google Classroom MCP/API** | Official remote MCP reads courses/coursework/submissions/announcements/rubrics and can create/update some teacher content, but is **Developer Preview**. Coursework and announcements are separate tools. | Maybe later; preview membership, Cloud/OAuth and school policy remain unverified. | Remote tools, not workflow memory. | Current MCP tool list has no student `turnIn`. REST `turnIn` exists but is restricted to coursework/add-on attachments tied to the same Developer Console project. | Google service/API. | Useful collector candidate, not complete source/submission path today. |

## Primary evidence and code checks

### Codex

- **Official, checked 2026-10-25:** [Codex app-server — Sign in with ChatGPT](https://developers.openai.com/siwc/token-sharing-open-source/codex-app-server) documents plan OAuth, `thread/start`, saving `thread.id`, token renewal by app-server restart, and `thread/resume`.
- **Official:** [Preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) says local shell/MCP/child agents are supported while hosted MCP/connectors, native computer use and several hosted tools are not.
- **Source:** [`codex-rs/core/src/agent/child_config.rs`](https://github.com/openai/codex/blob/main/codex-rs/core/src/agent/child_config.rs), observed blob `3d56d7e646e275b6d66b0501d5f7021e1d300bdf`, explicitly applies the live approval policy, cwd and permission-profile snapshot to spawned/reloaded children.
- **Source:** [app-server-client README](https://github.com/openai/codex/blob/main/codex-rs/app-server-client/README.md), blob `c5c0d827ba32f0fde164eb619086461acd975b1e`, documents start/resume lifecycle and the shared app-server client.
- **Negative issue evidence:** [openai/codex#32919](https://github.com/openai/codex/issues/32919), opened 2026-07-14 and still open when checked, reports a sandbox-denied local operation being performed through an MCP-backed remote executor without fresh approval. This is a user report but a valid test seed.
- **Uncertain issue:** [openai/codex#52458](https://github.com/openai/codex/issues/52458), opened 2026-10-09, reports a `/permissions` change not becoming effective; the report itself says a managed/host policy was not ruled out.

### OpenCode

- **Official, checked 2026-10-25:** [Providers](https://opencode.ai/v2/docs/providers) says a ChatGPT Plus or Pro plan can be used instead of an OpenAI API key and usage counts against the plan.
- **Official:** [CLI](https://docs.opencode.ai/docs/cli/) documents `opencode run`, `--continue`, `--session`, `--fork`, JSON output and session export/import.
- **Official:** [Agents](https://opencode.ai/v2/docs/agents) says subagents use fresh child sessions and their own configured permissions; Build is broad by default.
- **Official:** [Permissions](https://dev.opencode.ai/v2/docs/permissions/) says agent rules append after global rules and a custom subagent's permissions are not automatically a subset of its parent's.
- **Source:** [`packages/core/src/permission.ts`](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/permission.ts), blob `37d58111af085e2e8dd2c87df678325a40ece58e`, implements permission evaluation and session/agent permission requests.
- **Source:** [`packages/core/src/tool/plugin/opencode.ts`](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/tool/plugin/opencode.ts), blob `3e4b65b3775a14f9898ce05f778be28f920c6121`, exposes session move and worktree create/list/remove; destructive removal requires edit permission.
- **Negative issue evidence:** [anomalyco/opencode#46372](https://github.com/anomalyco/opencode/issues/46372), 2026-08-31, reports no per-session/per-worktree scoping for `external_directory`; it was closed `not_planned`. Treat it as a concrete issue report, not a current-source theorem.
- **Gemini boundary:** current official provider docs expose Google through API/Vertex-style credentials, not consumer Gemini-web OAuth. Upstream requests such as [#8035](https://github.com/anomalyco/opencode/issues/8035) were closed not planned. Consumer Gemini web therefore remains manual/no-build unless a supported route is independently verified.

### Claude Code

- **Official, checked 2026-10-25:** [Run programmatically](https://code.claude.com/docs/en/headless) documents `claude -p`. It states that normal `-p` discovers project/user hooks, plugins and MCP and can load project configuration in an untrusted folder without a trust dialog; `--bare` skips that discovery but does not use subscription OAuth/keychain.
- [Subagents](https://code.claude.com/docs/en/sub-agents) says each subagent has its own context, tools and independent permissions. [Worktrees](https://code.claude.com/docs/en/worktrees) documents per-session worktrees and a resume-outside-worktree troubleshooting case. [Permissions](https://code.claude.com/docs/en/permissions) documents tiered permission rules.
- **Maintenance signal:** [releases](https://github.com/anthropics/claude-code/releases) shows v2.1.309 (2026-10-22) fixing sandbox startup-file execution, symlink denyWrite, MCP-config modification and permission/MCP reconnection cases; v2.1.307 fixed duplicate HTTP MCP tool calls and limited retries to read-only/idempotent calls. These are fixed-release notes, not claims the latest is vulnerable; they show rapid policy-boundary churn.
- **License:** [LICENSE.md](https://github.com/anthropics/claude-code/blob/main/LICENSE.md), blob `645a5d67c6d1e16437bec850dad5bd3b6c81f77c`, says all rights reserved and subject to Anthropic Commercial Terms.

### MCP and Classroom

- **Official:** [MCP 2026-07-28 specification release](https://blog.modelcontextprotocol.io/posts/2026-07-28/) moves tasks to an extension and deprecates roots/sampling/logging for new implementations. The product cannot outsource durable academic state to MCP.
- **Official:** [Configure Classroom MCP](https://developers.google.com/workspace/classroom/guides/mcp/configure-mcp-server) labels it Developer Preview, lists separate coursework and announcement tools, requires Preview/Cloud/OAuth/test-class setup, and recommends Drive MCP for attachments.
- **Official:** [studentSubmissions.turnIn](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn) says the call must come from the Developer Console project associated with the coursework item or corresponding add-on attachment. General student submission of ordinary teacher-created coursework cannot be assumed.

## Product and UX consequences

Expose **academic objects, not harness objects**. The student sees an obligation, source/evidence and freshness, unresolved conflicts, artifact/checkpoint state, and any approval needed. They should not have to understand a Codex thread, OpenCode child session, Claude worktree, or MCP task.

Durable state should be provider-neutral: `academic_task_id`, source IDs/revisions, binding requirements, milestone dependencies, artifact hashes, ownership, worker run IDs, capability grants and external receipts. Harness session IDs are only convenience indexes. After crash/provider swap, reconstruct a fresh worker from this state; never replay an old side effect blindly.

Each worker receives a task-scoped workspace and explicit **capability lease**. A child gets only the intersection of parent lease and child role. MCP tools pass through the same broker. Submission/send/remote-exec authority is kept outside normal research/writer workers and requires adapter-specific authorization plus read-back receipt.

For the de-identified Classroom stress case, discovery must reconcile formal coursework, announcements/Stream, attachments/documents and browser-only/external evidence. Harness memory cannot compensate for an unobserved source channel.

## Strongest alternatives

**No-build:** OpenCode + existing ChatGPT Plus, or Codex directly, with a manually curated academic folder and explicit deny rules. This is likely sufficient for “research/make/check this deliverable” and should be tested before building a full app. It is not a credible unattended detector or general Classroom submitter yet.

**Thin local compiler:** a watcher/capture layer emits small versioned job packets and spins disposable Codex/OpenCode workers only when source state changes. This fits long projects, restart safety and model portability better than a persistent “agent brain.”

**Future managed adapter:** if Classroom MCP reaches GA with accessible OAuth, adequate source coverage and stronger student actions, it could replace much custom LMS plumbing while leaving the provider-neutral ledger intact.

## Reproducible next test and disproof

Create a synthetic/de-identified fixture containing the observed failure classes: 48 formal tasks, one Stream-only obligation, one PDF-only future milestone, one conflicting status, one group-uploader case, one inaccessible attachment, and two multi-stage projects. Run pinned Codex and OpenCode versions (Claude only if already entitled) through at least 20 forced restarts/harness swaps. Assert: external-state reconstruction; child capability subset; task/workspace isolation; source-revision invalidation; MCP remote-exec denial unless explicitly leased; zero paid fallback after 401/403/429; and external receipt/read-back before “done.”

**Disproof criterion:** if one harness alone, using native session state and permissions, achieves complete obligation recall over accessible fixture sources, zero cross-task/capability violations, zero stale-source completions, safe restart behavior, and equal-or-lower student intervention than the external-ledger design, the added academic control plane is unnecessary.

## Explicit unknowns

- This machine did not have the three CLIs installed, so account-specific OAuth, quota and restart behavior remain untested.
- OpenCode's ChatGPT route is documented current behavior, but account/workspace policy must be probed rather than inferred from a model list.
- School policy may block OAuth scopes, Developer Preview, browser automation or third-party clients.
- Classroom MCP was not tested against this school account.
- “Free” OpenCode-hosted model availability, quota and data terms are dynamic; listing is not entitlement.
