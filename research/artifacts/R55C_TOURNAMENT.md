# R55C technology tournament — evidence, experiments, and test plan

**Investigation date:** 2026-10-25  
**Scope:** independent C investigation; sibling R55 reports were not read. Private Classroom evidence was used only as de-identified test requirements. Public sources were checked on the investigation date unless noted.

## 1. Decision criteria

A candidate wins only if it can be truthful under incomplete sources, works with zero new spending, preserves state across sessions/restarts, is maintainable by one student, and can later generalize beyond Classroom. “Can browse the page” is not enough: the baseline requires handling informal Stream obligations, linked-document milestones, no-date work, group-only uploads, human-only rules, and conflicting status.

Weighted tournament criteria used qualitatively: **coverage/truthfulness > recovery/maintenance > zero-cost > portability > visual polish > autonomous reach**. This weighting deliberately penalizes systems that look autonomous but can silently miss or misreport school work.

## 2. Tournament

| Candidate | Source coverage | Truth/failure behavior | Maintenance / portability | Zero-new-cost fit | Verdict |
|---|---|---|---|---|---|
| **A. Native LMS + calendar + manual ChatGPT/Gemini** | Whatever the LMS exposes; student manually checks secondary sources | Truthful when the student notices the source, but no cross-source conflict model | Excellent; no code | Excellent | **Control / no-build fallback.** Hard to beat for setup, but the private baseline already falsifies “native To-do is enough.” |
| **B. `classroom-mcp` + existing agent** | Courses, coursework/submissions, announcements, materials, Drive files | Read-only reduces consequence; does not model conflicts, comments, external-form state, or browser/API disagreement | Single Python file, no dependencies, MIT, macOS/Linux/Windows; code is small enough to audit | Strong, subject to Google OAuth/admin policy | **Reuse its reader/OAuth patterns, not its UX as the finished product.** |
| **C. MV3 capture-on-contact extension** | Excellent on pages the student actually opens | Can preserve exactly what was seen; cannot claim unseen-course coverage | Small JS surface; Chrome service worker lifecycle requires persistent state outside memory | Excellent | **Optional witness tool.** `activeTab` is temporary/user-invoked, so it has selection bias precisely against neglected courses. |
| **D. Local Python/SQLite daemon + localhost PWA** | API polling first; browser/file adapters only when needed | Can retain competing evidence, nulls, source timestamps and coverage gaps | Python stdlib/SQLite is cross-platform and low-dependency; PWA needs no desktop packaging | Excellent; periodic polling avoids Pub/Sub billing | **WINNER.** Smallest architecture that can honestly represent the baseline. |
| **E. Tauri desktop wrapper over D** | Same as D | Same as D | Small binaries because Tauri uses system WebViews; adds Rust toolchain, installer/update work | Good | **Defer until the web UI earns packaging.** Useful for startup/tray integration later, not for validating product value now. |
| **F. Browser-agent-first autonomous desktop app** | Potentially widest: comments, external forms, browser-only attachments | Highest silent-failure risk; requires independent postcondition verification | High churn from web UI changes, browser profiles, anti-bot/login state and agent runtime | Variable; model calls can break strict zero-cash | **Reject as authority; retain as escalation worker.** |
| **G. No-AI “evidence compiler”** | Same readers as D | Deterministic reconciliation/policy gates remain usable even if models disappear | Lowest model/provider maintenance; UI can be extremely small | Best | **Radical control that survived the prototype.** AI should improve artifacts, not define truth. |

### OSS reuse findings

[`Mattlo0546/classroom-mcp`](https://github.com/Mattlo0546/classroom-mcp) is unusually aligned with this project: its README describes read-only Classroom access, local OAuth, one dependency-free Python file, course/assignment/announcement/material tools, and Drive download/export. Source review confirmed PKCE loopback OAuth, read-only scopes, pagination, submission-state reads, Drive export, local sync state, and offline fake-API tests. It is **very new** (GitHub metadata: created 2026-10-09; 0 stars/forks when checked), so reuse should mean audit/fork small modules, not depend on community maturity.

[`Rama-chandra55/classpilot-ai`](https://github.com/Rama-chandra55/classpilot-ai) was also inspected. It advertises a richer Classroom MCP bridge, but GitHub metadata exposed no license when checked; treat it as inspiration, not reusable code unless licensing becomes explicit. An older Discord student assistant (`NnmnsP/student-assistant`) demonstrates the reminder/chat pattern but had not been pushed since 2023 and also exposed no license in metadata; it is not a foundation for a 2026 local-first product.

## 3. API/browser boundary

Google’s public v1 reference exposes coursework, student submissions, announcements, materials, topics and related resources, but no method for reading ordinary class/private comments. The `courses.posts` resource only exposes add-on context rather than persistent post/comment data. Therefore “API complete” would be a false claim for the observed baseline where a comment changed a requirement.

Classroom push notifications are also a poor strict-zero-spend default: Google requires Cloud Pub/Sub, explicitly tells developers to review Pub/Sub pricing and **enable billing**, and registrations expire after one week. A personal local poller is operationally simpler and far below normal Classroom API quotas. The harder issue is permission: Workspace for Education administrators can block third-party apps and force an approval request. The product therefore needs a capability ladder: **API → authenticated browser readback → explicit unknown**, not a single assumed connector.

For browser fallback, direct Playwright is preferable to an LLM-driven browser for known extraction/check steps because it auto-waits for actionability and supports retriable assertions. Browser agents remain useful for unfamiliar flows, but should not certify submission. A current Browser Use issue supplies synthetic known-answer cases where agents can report success despite no state change; one posted baseline had 3/3 false-success runs on a 403 case and 3/3 on stale cache for one model/version. The lesson is architectural: “click succeeded” is never the receipt. Read the exact destination/state back independently.

## 4. Executed prototype / falsification

### Evidence-ledger probe

Artifact: [`R55C_evidence_ledger.py`](R55C_evidence_ledger.py)

The stdlib SQLite probe seeds six de-identified cases derived from the private baseline and executes deterministic reconciliation rules. Latest sandbox run:

```text
PASS stream task survives without card
PASS conflict preserved
PASS direct detail wins but preview retained
PASS PDF milestones survive without card
PASS unknown due date not invented
PASS group no-attachment not called missing
PASS human-only generation gate
PASS coverage receipt exposes source classes
receipt {"exam-conflict": ["assignment_detail", "todo_preview"], "final-project": ["coursework_scan", "linked_pdf"], "stream-essay": ["announcement"]}
benchmark {"2000_task_reconciliations_seconds": 0.2167, "insert_seconds": 0.1895, "rows": 100000}
```

This does **not** validate extraction from a live LMS or human usability. It does falsify the need for a heavyweight database/app framework to preserve these semantics: SQLite is sufficient at this scale.

### Inspectable interaction prototype

Artifact: [`R55C_inbox_prototype.html`](R55C_inbox_prototype.html)

The static prototype contains five de-identified cards with three primary modes: attention items, conflicts, and project horizon. It adds a coverage receipt and a source-proof drawer instead of a chat-first home screen. Playwright was run against the HTML through system Chromium at 1440×1100 and 390×844. Both runs reported:

```text
overflow: false
h1: 1
conflict_tab: 1
visible_after_filter: 1
drawer_open: 1
drawer_title: Exam status disagrees
```

A rendered screenshot was generated locally as part of the check. This is an engineering smoke test, not evidence that students understand or prefer the interface.

## 5. UX implications

1. **Start with exceptions, not a giant dashboard.** “Now” should contain only actions requiring attention; “Conflict” should surface disagreement; “Horizon” should expose the next dependency in long projects.
2. **Coverage is a first-class state.** Show “comments need browser check” or “external form not opened,” not an opaque confidence percentage or cheerful all-clear.
3. **Proof should be one click away.** Every requirement needs source type, observed time, and competing evidence where applicable.
4. **Autonomy is task-specific.** Personal facts, human-only writing, participation and submission are gates; research, source mapping and draft artifacts can be prepared.
5. **AI is downstream.** OpenCode can run as a headless local server and provides a replaceable worker interface. Free-model availability is useful but volatile. ChatGPT subscription billing is separate from API billing, so ChatGPT Plus should not be treated as unattended API capacity; Gemini API currently has a free tier for certain models, but that is a separate API product from consumer web use.

## 6. Reproducible human usability test plan (not yet executed)

Recruit 8–12 consenting students or run the first pass with anonymized/synthetic fixtures. Counterbalance three conditions: **native/no-build**, **local evidence inbox**, **browser-agent-first**. Give each participant the same 12-task corpus containing: formal task, Stream-only task, updated comment, linked-PDF milestone, no-due-date form, status conflict, group-only upload, canceled/superseded instruction, human-only policy, long-project dependency, browser-only attachment, and one clean control.

Measure: task recall; false “all clear”; false missing/false complete; time-to-first-correct-next-action; clicks/source openings; number of times the participant re-checks the LMS; incorrect approval of human-only work; recovery after a source changes; System Usability Scale only as a secondary outcome. The recommendation is disproved if the evidence inbox does not materially improve hidden/conflicting-task recall **or** if its coverage/provenance UI causes enough checking friction that native LMS + manual audit is faster and equally accurate.

For any future submission test, use a disposable/teacher-authorized class only. Pre-bind the approval to course/task/source digest and require an independent postcondition readback. Never test real school submissions as an experiment.

## 7. Strongest negative evidence / anomalies

- The baseline’s direct-detail vs To-do disagreement means a single Classroom-derived status field is not trustworthy enough for “done.”
- API availability can fail for organizational reasons even when the code is correct; school admin approval is a product dependency.
- API-first still misses an observed requirement-update channel: ordinary comments.
- Extension capture can be privacy-friendly precisely because it is user-invoked, but that makes its dataset behaviorally biased.
- Browser automation’s broad reach does not make it a reliable transaction oracle.
- Rich desktop packaging is premature optimization until a simpler web surface has human evidence.

## 8. Source ledger

| Claim | Source | Type | Checked |
|---|---|---|---|
| Classroom lists viewable coursework and exposes submission resources | [Google Classroom API reference](https://developers.google.com/workspace/classroom/reference/rest) and [`courseWork.list`](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork/list) | Primary documentation | 2026-10-25 |
| Public v1 has no ordinary comment-read method; `courses.posts` has no persistent data | [`courses.posts`](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.posts) | Primary documentation | 2026-10-25 |
| Push uses Pub/Sub; registration lasts a week; billing must be enabled | [Push notifications in Classroom API](https://developers.google.com/workspace/classroom/best-practices/push-notifications) | Primary documentation | 2026-10-25 |
| Workspace Education admins can block third-party applications | [Classroom Help: access settings](https://support.google.com/edu/classroom/answer/11081157?hl=en) | Primary documentation | 2026-10-25 |
| Small local read-only Classroom MCP exists and is MIT | [`Mattlo0546/classroom-mcp`](https://github.com/Mattlo0546/classroom-mcp) + connector source review | Primary code / project claim | 2026-10-25 |
| `activeTab` is temporary and user-invoked | [Chrome privacy guidance](https://developer.chrome.com/docs/extensions/develop/security-privacy/user-privacy) | Primary documentation | 2026-10-25 |
| MV3 service workers are ephemeral | [Chrome extension service-worker lifecycle](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle) | Primary documentation | 2026-10-25 |
| Tauri uses system WebViews and can keep minimal package size small | [Tauri overview](https://v2.tauri.app/start/) | Primary documentation | 2026-10-25 |
| Playwright checks visibility/stability/events/enabled before clicks | [Playwright actionability](https://playwright.dev/docs/actionability) | Primary documentation | 2026-10-25 |
| Browser-agent false-success is a live, measured failure mode | [Browser Use issue #6031](https://github.com/browser-use/browser-use/issues/6031) | Community engineering evidence / synthetic benchmark | 2026-10-25 |
| OpenCode supports a headless local HTTP server | [OpenCode CLI](https://dev.opencode.ai/docs/cli/) | Primary documentation | 2026-10-25 |
| ChatGPT and API billing are separate | [OpenAI Help Center](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform) | Primary documentation | 2026-10-25 |
| Gemini API currently offers a free tier for certain models | [Gemini API billing](https://ai.google.dev/gemini-api/docs/billing) | Primary documentation | 2026-10-25 |
| Canvas students also report assignments fragmented across syllabus/modules/announcements/email | [r/canvas: “Finding ALL Assignments??”](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/) | Unsolicited community anecdote; not representative | 2026-10-25 |

## 9. What we didn't ask

- How often school administrators approve a self-made Classroom OAuth client, and how long approval takes.
- Whether comment coverage can be safely obtained through a permitted browser extraction without brittle full-page automation.
- Whether a student actually wants continuous background scans or prefers an explicit “check everything now” ritual.
- Whether the same evidence object can map cleanly to Canvas/Moodle/Blackboard without lowest-common-denominator UX.
- Whether the assistant remains worth using after two weeks with **all model generation disabled**; this is the most important radical control because it separates source-management value from AI novelty.