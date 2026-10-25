# R17E evidence ledger — adaptive orchestration versus simpler approaches

**Investigation date / source-check timestamp:** 2026-10-25 (Asia/Manila)  
**Scope:** independent public-web/source-code research plus the private, de-identified Classroom baseline. No sibling R17 reports were read. No schoolwork was modified or submitted. No paid service or credits were used.

## Claim/source ledger

| Claim / observation | Source and type | Checked | Qualification / implication |
|---|---|---:|---|
| Multi-agent research can help on genuinely breadth-first retrieval, but Anthropic reports its research system used ~15× the tokens of ordinary chat and its 90.2% advantage was an internal research evaluation. | Anthropic, primary vendor engineering report: https://www.anthropic.com/research/multi-agent-research-system | 2026-10-25 | Positive evidence for temporary parallel research workers, not for default student orchestration; vendor-internal evaluation. |
| Under equal reasoning-token budgets, single-agent systems matched or outperformed multi-agent architectures on multi-hop reasoning across Qwen3, DeepSeek-R1-Distill-Llama and Gemini 2.5. | Tran & Kiela, arXiv 2604.02460: https://arxiv.org/abs/2604.02460 | 2026-10-25 | Preprint, not a student/LMS benchmark; directly attacks the “more agents = better” assumption when compute is normalized. |
| A single LLM can simulate homogeneous multi-agent workflows with comparable performance across seven benchmarks and lower inference cost; true heterogeneity remains a possible exception. | Xu et al., arXiv 2601.12307 (OneFlow): https://arxiv.org/abs/2601.12307 | 2026-10-25 | Preprint; supports staged prompts/tools on one strong model as the baseline. |
| Seven multi-agent frameworks exhibited recurrent design, inter-agent-misalignment, verification and termination failures; MAST defines 14 failure modes from 1,600+ traces. | Cemri et al., NeurIPS 2025 Datasets & Benchmarks: https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html | 2026-10-25 | Peer-reviewed negative evidence. Domain coverage includes coding, math and general agents rather than LMS work. |
| Learned routing between strong and weak models can cut inference cost without degrading benchmark quality. | RouteLLM, ICLR 2025: https://proceedings.iclr.cc/paper_files/paper/2025/hash/5503a7c69d48a2f86fc00b3dc09de686-Abstract-Conference.html | 2026-10-25 | Supports an escalation ladder, but its cost objective assumes billable inference and trained routing data; R17E proposes a risk gate, not this exact router. |
| Reconciliation loops explicitly compare desired and current state; incremental build systems construct dependency graphs and only redo affected work. | Kubernetes controllers: https://kubernetes.io/docs/concepts/architecture/controller/ ; Bazel guide: https://docs.bazel.build/versions/main/guide.html | 2026-10-25 | Adjacent-domain inspiration for the Academic Reconciler and diff-first UI. |
| Human-AI interfaces should make capability/quality clear, scope service when uncertain, support correction and explain actions. Status updates should be accessible without stealing focus. | Amershi et al., CHI 2019: https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/ ; W3C WCAG 4.1.3: https://www.w3.org/WAI/WCAG21/Understanding/status-messages | 2026-10-25 | Supports evidence receipts, explicit uncertainty and non-interruptive status UI. |
| Classroom's Developer Preview MCP can list/get coursework and announcements but exposes no student `turnIn` tool. Announcement summaries truncate text over 200 characters; full announcement retrieval is a separate call. | Google Classroom MCP reference: https://developers.google.com/workspace/classroom/reference/mcp ; summary tool: https://developers.google.com/workspace/classroom/reference/mcp/tools_list/list_announcement_summaries ; get announcements: https://developers.google.com/workspace/classroom/reference/mcp/tools_list/get_announcements | 2026-10-25 | Primary source. Preview membership + Cloud project required. A summary-only scan can miss requirements beyond 200 characters. |
| Generic student submission mutation is not available for arbitrary teacher-created Classroom work: `turnIn` and submission modifications require the Developer Console project associated with the coursework/add-on. | Google `turnIn`: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn ; manage coursework: https://developers.google.com/workspace/classroom/guides/manage-coursework | 2026-10-25 | Critical feasibility limit: default workflow should prepare/open/verify and fall back to browser/manual submission rather than promise API submission. |
| Classroom push notifications require Cloud Pub/Sub, OAuth grants, and registrations that expire after a week. | Google push notification docs: https://developers.google.com/workspace/classroom/best-practices/push-notifications | 2026-10-25 | Poll-on-wake / periodic reconciliation is a legitimate simpler alternative, especially under zero-new-spend constraints. |
| Canvas exposes assignments, announcements, student submission APIs, and a List View that can include announcements and to-do items. | Canvas API: https://canvas.instructure.com/doc/api/ ; submissions: https://canvas.instructure.com/doc/api/submissions.html ; student List View guide: https://community.canvaslms.com/t5/Student-Guide/How-do-I-use-the-to-do-list-for-all-my-courses-in-the-List-View/ta-p/345 | 2026-10-25 | Cross-LMS evidence that some platforms already centralize more student state; no-build may be stronger there than in the observed Classroom case. |
| Teams for Education exposes assignments/submissions through Microsoft Graph. | Microsoft Graph education assignments: https://learn.microsoft.com/en-us/graph/assignments-and-grades-scenarios | 2026-10-25 | Cross-LMS adapter feasibility; tenant permissions still need real school testing. |
| ChatGPT-plan Codex supports Sign in with ChatGPT and Plus includes Codex usage, while API-key use is separately billed. | OpenAI Help: https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan ; auth: https://learn.chatgpt.com/docs/auth | 2026-10-25 | Plus is a legitimate strong local worker within plan limits; it does not imply a free general API key. |
| OpenCode currently offers multiple zero-price models but explicitly marks them limited-time / removable. | OpenCode model catalog: https://opencode.ai/v2/docs/console/models/ | 2026-10-25 | Treat as opportunistic bounded workers behind a fail-closed budget gate, not a core dependency. |
| Consumer Google-login access for Gemini CLI / Code Assist ended June 18, 2026. | Google developer deprecation notice: https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals | 2026-10-25 | Existing Gemini consumer web access should be treated as an interactive surface unless a separate supported automation path is verified. |
| A public MIT Google Classroom CLI advertises file upload + submission, but its implementation calls `modifyAttachments` and `turnIn` and contains a 403/manual-browser fallback. Latest inspected commit was 2025-08-28. | xau-dev/classroom-cli README/source: https://github.com/xau-dev/classroom-cli ; submit implementation: https://github.com/xau-dev/classroom-cli/blob/main/src/gclass/cli.py ; pyproject license: https://github.com/xau-dev/classroom-cli/blob/main/pyproject.toml | 2026-10-25 | Useful implementation pattern (explicit fallback), but the generic write path is constrained by Google's associated-developer rule. |
| Another Classroom CLI has not had an inspected commit since 2021-05-10. | adrienjoly/classroom-assignments-cli: https://github.com/adrienjoly/classroom-assignments-cli | 2026-10-25 | OSS presence is not equivalent to maintained/reusable product quality. |
| Community anecdotes report ambiguous Classroom notifications and historical submission-state anomalies. | Reddit (2025 notification complaint): https://www.reddit.com/r/GoogleClassroom/comments/1p0712y/how_do_i_solve_this/ ; older sysadmin submission mismatch thread: https://www.reddit.com/r/k12sysadmin/comments/g6t85v | 2026-10-25 | Anecdotal, self-selected, not prevalence evidence. Used only to generate failure cases, not to generalize student behavior. |
| The private baseline showed 48 formal current-course items, 14 displayed Missing, one Stream-only actionable task, PDF milestones, a group-upload pattern, external-form hand-in and conflicting status surfaces. | Private repository `context/CLASSROOM_RECONNAISSANCE.md`, observed 2026-10-25. | 2026-10-25 | Single-user observation; identifiers deliberately omitted. It is a stress fixture, not population evidence. |

## Public implementation inspection

### `xau-dev/classroom-cli`
- Python 3.10+, Google Classroom + Drive APIs, MIT declared in `pyproject.toml`.
- Reads courses and coursework; uploads to Drive; attempts `studentSubmissions.modifyAttachments()` and `turnIn()`.
- Its explicit 403 fallback opens the assignment and uploaded Drive file for manual completion. That fallback is more truthful than promising generic API submission.
- Latest commit returned by GitHub connector during this investigation: `b2674a2` on 2025-08-28.
- No live school-account test was performed.

### `adrienjoly/classroom-assignments-cli`
- Node CLI for courses/students/assignments/submitted URLs.
- Latest commit returned during this investigation: `4d18680` on 2021-05-10.
- Demonstrates that small Classroom utilities exist, but maintenance age makes direct adoption risky.

### `codeblech/autogcr`
- Python project using browser automation, Google GenAI, document conversion and scraping dependencies.
- README/setup and `pyproject.toml` were inspected; no license file was found at the checked conventional paths.
- Latest commit returned during this investigation: `519b451` on 2025-05-03.
- This is evidence of experimentation, not a safe reuse recommendation; no live execution was attempted.

## Executed prototype and falsification

Artifact: `research/artifacts/R17E_reconciler_probe.py`  
Fixture: synthetic only; no private URLs, names, grades or real submissions.

The reducer models seven conditions derived from the de-identified baseline:
1. Stream-only actionable requirement.
2. PDF-only future milestone attached to a formal project.
3. Conflicting Missing vs Turned-in status.
4. Group-work receipt.
5. External-form completion without authoritative receipt.
6. Teacher comment superseding an earlier due date.
7. Linked attachment unreadable to the connector.

Executed result on 2026-10-25:

```text
full: 7/7 expectations; false_closed=0; missed=[]; unlinked=[]
drop_stream: 6/7 expectations; false_closed=0; missed=[('essay', 'requirement')]; unlinked=[]
drop_pdf: 6/7 expectations; false_closed=0; missed=[('project', 'milestone')]; unlinked=[]
unlinked_stream_alias: 6/7 expectations; false_closed=0; missed=[('essay', 'requirement')]; unlinked=['e1']
PASS: expected failure modes reproduced.
```

**Interpretation:** a deterministic reconciler is strong when source adapters provide complete, linked evidence. It predictably fails when a source is absent or when cross-channel identity must be inferred. Therefore semantic linking is a legitimate place for AI escalation; it is not evidence that every task needs multiple autonomous agents.

## Prototype UX

Artifact: `research/artifacts/R17E_reconciler_prototype.html`

The interface is a **diff cockpit**, not a chat transcript. Default cards are:
- NEW TASK
- CONFLICT
- CHANGED
- READY
- WAITING FOR RECEIPT
- BLOCKED

Every card exposes a short “Why surfaced” explanation and an evidence receipt. Filters use buttons with `aria-pressed`; dynamic result counts use `role=status` / `aria-live=polite` so updates do not need to steal keyboard focus.

## Technical recommendation

Minimum architecture to test:
- local SQLite or similarly simple state store; event rows contain source, source object ID/version, observed timestamp, normalized task ID (nullable), fact type, value and provenance pointer;
- source adapters run on demand / login / wake and append observations;
- deterministic reducer materializes task state and dependency graph;
- one strong model performs semantic linking, instruction extraction, research and artifact work through staged prompts/tools;
- opportunistic free models are allowed only for bounded leaf tasks with a zero-price assertion and no paid fallback;
- a separate mutation layer requires explicit capability + receipt; Classroom generic submission defaults to manual/browser fallback;
- temporary parallel research workers are permitted only when a breadth trigger is satisfied (many independent unknowns, source diversity, and enough remaining quota).

## Uncertainties

No live multi-LMS account, real school OAuth policy, Codex unattended-restart behavior, or current student submission was tested. The prototype measures state-reconciliation logic, not model quality. Public Reddit evidence is anecdotal. The two 2026 single-vs-multi-agent studies are preprints and not academic-assistant benchmarks. Anthropic's positive result is a vendor internal evaluation. These gaps are exactly why the next experiment must equalize source access and model-token budget.
