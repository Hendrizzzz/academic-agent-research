# R69C detailed evidence, technology tournament, and test plan

**Investigation date:** 2026-10-25  
**Evidence boundary:** independent C investigation. Before locking evidence, only the original private Classroom reconnaissance and research/ACTIVE_STRATEGY.md were read; sibling investigator reports were not opened. Private evidence below is deliberately de-identified. Public sources were checked on 2026-10-25 unless an explicit source update date is stated.

## Method and private baseline

The tournament asks whether a design can recover obligations across heterogeneous sources while minimizing credential/private-data blast radius, being truthful about incomplete access, surviving provider/LMS differences, remaining maintainable on a student laptop, and adding no cash spend.

The private single-student baseline is evidence of possible failure modes, not prevalence: eight enrolled courses and 48 formal task/question cards were observed, but at least one actionable requirement lived only in a Stream post; future milestones appeared in PDFs; status surfaces conflicted; group evidence did not map cleanly to "my uploaded file"; and one browser-visible Drive item could be inaccessible through a separate connector. No identifiable names, grades, or school-only URLs are reproduced here.

## Claim / source / timestamp matrix

| Claim | Source | Checked / source timestamp | Evidence class |
|---|---|---|---|
| Students can list published Classroom coursework with classroom.coursework.me.readonly; pagination is explicit. | https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork/list | checked 2026-10-25; page updated 2026-06-10 | Primary vendor docs |
| Students can separately list published announcements with classroom.announcements.readonly. | https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements/list | checked 2026-10-25; page updated 2026-06-10 | Primary vendor docs |
| Students can list only their own submissions; courseWorkId=- can span course work. | https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/list | checked 2026-10-25 | Primary vendor docs |
| Current Classroom REST navigation contains courses.posts, but the public posts resource is not a generic student Stream/comment list. | https://developers.google.com/workspace/classroom/reference/rest and https://developers.google.com/workspace/classroom/reference/rest/v1/courses.posts | checked 2026-10-25 | Primary vendor docs; API-surface anomaly |
| Drive drive.file is recommended per-file access; drive.readonly can read/download all Drive files and is restricted. Server storage/transmission of restricted-scope data requires a security assessment. | https://developers.google.com/workspace/drive/api/guides/api-specific-auth | checked 2026-10-25 | Primary vendor docs |
| Google API data access/use/share must be disclosed; apps should request the minimum relevant permission and use contextual/incremental auth where possible. | https://developers.google.com/terms/api-services-user-data-policy | checked 2026-10-25; policy updated 2024-02-15 | Primary policy |
| Classroom push requires Cloud Pub/Sub, billing enabled, week-long registrations, and documented feeds cover roster or coursework/submission changes rather than announcements. | https://developers.google.com/workspace/classroom/best-practices/push-notifications | checked 2026-10-25; page updated 2026-09-03 | Primary vendor docs |
| School-account Gemini Connected Apps depend on Workspace/admin configuration; Classroom connected app is English-only and 18+; each new conversation must explicitly invoke the app; Google warns answers can be stale/hallucinated. | https://support.google.com/gemini/answer/14959807 | checked 2026-10-25 | Primary vendor help |
| Workspace for Education Gemini chats/uploads have enterprise-grade protection and are not human-reviewed or used to improve generative models. | https://support.google.com/gemini/answer/14620100 | checked 2026-10-25 | Primary vendor help |
| Gemini Developer API Free tier states that content is used to improve Google products; paid tier states it is not. | https://ai.google.dev/gemini-api/docs/pricing | checked 2026-10-25 | Primary vendor pricing/privacy |
| Personal ChatGPT Free/Plus/Pro model-improvement sharing can be turned off; that setting also applies to Codex tasks. Temporary chats are not used for improvement and may be retained up to 30 days. | https://help.openai.com/en/articles/7730893-data-controls-in-chatgpt and https://help.openai.com/en/articles/7039943-how-openai-handles-data-in-consumer-services | checked 2026-10-25 | Primary vendor help |
| Eligible ChatGPT Go/Plus/Pro users can authorize participating apps to consume included plan usage without an API key. | https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites | checked 2026-10-25; page updated 2026-10-25 | Primary vendor help |
| OpenCode documents an OpenAI / ChatGPT Plus-Pro sign-in path. | https://docs.opencode.ai/docs/providers/ | checked 2026-10-25 | Primary project docs |
| Chrome warns authenticated browser-agent outputs, including comments, can contain indirect prompt injection; it recommends deterministic origin restrictions and confirmation for actions. | https://developer.chrome.com/docs/agents/security | checked 2026-10-25; published 2026-06-09 | Primary platform security guidance |
| MCP authorization requires audience binding/validation, secure token storage and PKCE; upstream token passthrough is forbidden and confused-deputy risk is explicit. | https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/basic/authorization/security-considerations.mdx | checked 2026-10-25; spec path 2026-07-28 | Primary protocol spec |
| Google's official Classroom MCP is Developer Preview and contains both read tools and mutations such as create/update coursework and announcements. | https://developers.google.com/workspace/classroom/guides/mcp/configure-mcp-server and https://developers.google.com/workspace/preview | checked 2026-10-25 | Primary vendor docs / pre-GA |
| Under-18 Workspace for Education students cannot access unconfigured third-party apps unless an admin grants access. | https://support.google.com/edu/classroom/answer/15163043 | checked 2026-10-25 | Primary vendor help |

## Competing solutions

### 1. No-build: school Gemini + native LMS/manual review
Serious control condition: zero install and zero additional spend where the school account qualifies. School-account Gemini has strong vendor-stated privacy and Connected Apps can reach Classroom/Drive. It loses as an unattended completeness system because access is configuration/age/language dependent, each new conversation must invoke the connected app, and connected-app feature limits exclude some comments/images/actions.

### 2. Remote read-only Classroom MCP
Inspected implementation: elijah629/classroom-mcp, https://glama.ai/mcp/servers/elijah629/classroom-mcp, checked 2026-10-25. It exposes read-only courses, assignments, submissions, announcements/materials/topics and Drive text extraction, and itself documents that public Classroom APIs do not expose every website post/comment. Its security notes say multi-user deployments need persistent revocation, one-time code use and token rotation/reuse detection. Valuable reference; poor default because private data/tokens cross a remotely deployed service and attachment coverage can encourage broad Drive scope.

### 3. Browser-first extension/agent
Concrete OSS precedent: ClassFetch, https://github.com/DeeptejD/ClassFetch and https://chromewebstore.google.com/detail/classfetch/dbjklefiffdfemplccpoenafhnpimjil. Checked 2026-10-25; store listed v1.6.5, updated 2026-10-11, 29.2 KiB and 30 users. It demonstrates a tiny extension can use an already-authenticated Classroom page to recover visible attachment links. It still depends on opening/rendering the relevant Stream/post; Chrome's own security guidance makes broad browser autonomy the riskiest option because hostile third-party text can become prompt injection.

### 4. Deliberately small local REST collector — ship first
Python 3 + official Classroom REST + SQLite + localhost UI; OS scheduler runs on login/wake and bounded intervals. Start with read-only course discovery, classroom.coursework.me.readonly and classroom.announcements.readonly; add own-submission read only when needed. Keep refresh tokens in an OS credential store rather than SQLite. Persist normalized obligations/provenance, not indefinite raw-page caches. This is intentionally boring: few dependencies, no server bill, easy fixtures, stable API surface. Ceiling: generic comments/browser-only state and some attachments remain outside public API, so blank must mean "coverage incomplete", not "nothing due."

### 5. Local hybrid evidence airlock — tournament winner if the gap persists
Add a user-invoked MV3 capture extension restricted to LMS origins. Pass page fragments to localhost; locally strip credentials/identifiers, separate untrusted source data from instructions, compute provenance digests, and emit minimum task packets through a provider allowlist. Free providers receive public/de-identified material unless current policy is explicitly approved. Keep write adapters separate from read collectors. A later Tauri 2 shell is plausible because its capability system can restrict which windows/webviews receive plugin permissions: https://tauri.app/security/capabilities/ (checked 2026-10-25). Tauri is packaging, not the security policy.

### 6. Radical privacy alternative: manual capture + proof ledger
No standing browser automation and no broad Drive access. Student clicks "save requirement"; local code extracts due date/requirement and stores a source digest. Workers see only selected/de-identified packets. Strongest credential containment; higher capture burden. Important fallback for schools that block third-party OAuth.

### 7. Official Classroom MCP Preview
Promising future adapter, not present security foundation. The Google remote MCP is in the Workspace Developer Preview Program, which describes preview features as pre-GA/as-is, and its tool set mixes reads with create/update operations.

## Cross-LMS portability

A portable product should standardize capability receipts, not pretend credentials/status semantics are uniform.

- Canvas: developer keys are account-scoped unless global and endpoint scopes are controlled by root admins. https://developerdocs.instructure.com/services/canvas/oauth2/file.developer_keys
- Blackboard: by default no REST app can access Learn until an administrator enables it. https://docs.blackboard.com/docs/blackboard/rest-apis/getting-started/framework
- Schoology: OAuth1 tokens have a 90-day maximum lifetime; personal API keys cannot access other users; cross-school third-party access requires App Center approval. https://developers.schoology.com/api-documentation/important-api-authentication-update/
- Microsoft Teams/Graph: delegated students see their associated assignments/submissions, and Graph exposes a submit action that changes working to submitted. https://learn.microsoft.com/en-us/graph/api/educationclass-list-assignments ; https://learn.microsoft.com/en-us/graph/api/educationassignment-list-submissions ; https://learn.microsoft.com/en-us/graph/api/educationsubmission-submit

Recommended adapter output: source, principal hash, can_read, cannot_read, can_write, scope expiry, last complete scan, and unknown_items_possible. The UI must derive "all clear" only from a complete receipt.

## Executed synthetic probe

Run from repo root:

    python results/artifacts/R69C_airlock_probe.py

Executed 2026-10-25: 12/12 assertions passed. Fixture included a refresh-token canary, cookie canary, synthetic identities, formal coursework, an announcement-only requirement containing a hostile exfiltration instruction/URL, a restricted private comment and a PDF milestone.

The naive raw-bundle negative control contained the secret. The airlock normalized obligations locally; never marked retrieved text as trusted instructions; stripped source URLs/identities/secrets from approved-worker payload; withheld restricted comments; sent no private facts to unapproved/no-consent workers; denied an arbitrary hostile network target; and denied mutation in the read lane.

What it proves: the reference transfer/authority policy is executable against seeded cases.  
What it does not prove: live OAuth correctness, OS secret storage, encryption, extension safety, LLM prompt-injection resistance, provider compliance, or usability.

## Tournament scoring

Scores in R69C_tournament.csv are investigator decision scores (1=poor, 5=strong), not measured benchmarks. The hybrid wins only because the private baseline includes evidence classes an API-only collector can miss. If that empirical gap disappears in a shadow test, the smaller/no-build option should win.

## Reproducible next test

Build 30 teacher-owned or synthetic cases with a ground-truth source manifest: formal coursework; announcement-only work; PDF milestone; generic comment; inaccessible attachment; stale/conflicting status; group uploader/acknowledgement; external form/Turnitin handoff; token revocation; wrong account; laptop sleep; and prompt-injection canary.

Run no-build, local REST, browser-first and hybrid on the same cases. Capture actionable-requirement recall; false all-clear; false verified-submission claims; credential/identity/private fields transferred outside localhost; authorization prompts; 401/403 recovery; intervention time; and catch-up latency after sleep.

Hard gates before autonomous mutation: zero credential transfers, zero unapproved private-source transfers, zero false verified-submission claims.

## Anomalies and uncertainty

1. courses.posts appears in current Classroom REST navigation but is not currently a generic list/get surface for all student Stream posts/comments; resource names alone can overstate coverage.
2. Browser access to a linked school file and separate API/connector access can differ; the private baseline observed one such mismatch, but prevalence is unknown.
3. Classroom push is incomplete for this use case because its documented feeds omit announcements and require billing-enabled Pub/Sub.
4. "Local-first" still has attack surface: compromised device, extension host permissions, local IPC, backups/sync folders and poisoned browser content.
5. Public OSS demonstrates useful patterns but small user counts, changing APIs and license ambiguity in some projects argue for selective reuse after audit rather than wholesale adoption.
