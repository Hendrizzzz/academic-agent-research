# NWB04 — Evidence register and read-only identity test

**Investigated:** 2026-10-25. **Scope:** official docs, publicly visible issue/README inspection, direct reading of the private 359-line reconnaissance. **No live school OAuth permission grant, account login, field test, install, browser scraping, export, interview, or school account change was performed.** This file is a research reference and proposed experiment, not a test-passed artifact.

## Access/permission evidence

| Source (accessed 2026-10-25) | Verified fact or constrained inference |
|---|---|
| [Google Workspace for Education access guidance](https://support.google.com/edu/classroom/answer/11081157); [Developer access-control guidance, updated 2026-09-03](https://developers.google.com/workspace/classroom/best-practices/access-control-enhancements) | Admins can block third-party OAuth clients; developer document specifies access_not_configured and admin_policy_enforced errors. Under-18-designated school accounts face additional app review controls. |
| [Admin app access policy](https://support.google.com/a/answer/7281227) | Control applies to apps, scopes, services and organizational policies. The student's consent alone does not override it. |
| [Chrome profiles](https://support.google.com/chrome/answer/2364824) | Profiles separate browser data but Google warns anyone with device access can switch into another profile; NOT an OS security boundary. |
| [Chrome remote debugging changes, March 17, 2025](https://developer.chrome.com/blog/remote-debugging-port); [Playwright authentication](https://playwright.dev/docs/auth) | Chrome 136 refuses remote-debugging flags targeting the default data dir; Playwright warns saved authentication state contains sensitive impersonation material. Dedicated consented browser profiles are preferable to debugging the student's everyday profile. |
| [Classroom API resource structure](https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure); [coursework list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork/list); [announcements list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements/list) | Coursework, announcements and coursework materials are distinct. Readable items are constrained by account/course role; pagination matters. A coursework-only client is necessarily incomplete for announcement-only tasks. |
| [Classroom REST reference catalog](https://developers.google.com/workspace/classroom/reference/rest) | No general-purpose public comments-list method is shown among the indexed resources. Treat comment harvesting as an unverified gap rather than claiming it is impossible forever. |
| [Coursework management guide](https://developers.google.com/workspace/classroom/guides/manage-coursework) | Read permission for a coursework object does not imply permission to attached materials or material metadata. Student submission mutation has additional developer-project ownership constraints. |
| [Classroom sharing modes](https://support.google.com/edu/classroom/answer/6020260) | Teachers can share a file for student viewing, editing, or make individual student copies; course-folder children alone are not a reliable attachment inventory. |
| [Drive API 404 handling](https://developers.google.com/workspace/drive/api/guides/handle-errors) | The same notFound response can mean inaccessible or nonexistent file; do not silently classify it as deletion. |
| [Drive OAuth scope matrix](https://developers.google.com/workspace/drive/api/guides/api-specific-auth); [scope verification](https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification) | drive.file is non-sensitive, narrow, and user-shared/opened-with-app via Picker; broad drive.readonly is restricted. Personal-use verification exceptions do not waive school admin policy. |
| [Gemini connected Classroom](https://support.google.com/gemini/answer/16865250) | School/work identity, administrator controls, age designation 18+, Keep Activity on, English. Consumer Gemini web login does not provide the school connector. |
| [Official Classroom MCP configuration](https://developers.google.com/workspace/classroom/guides/mcp/configure-mcp-server) | Developer Preview with Workspace Developer Preview Program membership, OAuth and Google Cloud setup. Published tools include course/announcement/submission retrieval, but no demonstrated general comment-read or student turn-in coverage. |
| [SalShah20 classroom_mcp](https://github.com/SalShah20/classroom_mcp) | README describes a read-only OAuth MCP serving courses, announcements, submissions and attachment references. README inspection only; functioning student login, code behavior, license suitability and ongoing maintenance NOT validated. |
| [adriasantacreu Google Classroom MCP](https://github.com/adriasantacreu/google-classroom-mcp) | README explicitly targets teacher role and lists many broad write scopes; unsuitable as a least-privilege student default without redesign. |
| [ClassFetch issue #8, opened May 11, 2026](https://github.com/deeptejd/classfetch/issues/8) | An unverified community report says multi-account authuser mismatch caused a Drive 403. Use as a failure hypothesis, not a reproduced result. |
| [Teams education submissions API](https://learn.microsoft.com/en-us/graph/api/educationassignment-list-submissions?view=graph-rest-1.0) | Separate institution-scoped delegated permissions; reinforces that cross-LMS connectors require distinct identity policies, not a universal login. |

## Private case, deliberately de-identified

The authorized private report at context/CLASSROOM_RECONNAISSANCE.md was read directly through the connected GitHub tool. On **2026-10-25** it recorded selected browser-accessible linked PDFs/Docs but inaccessible file IDs through an independently connected Drive source; empty direct-child course Drive folder listings were also observed. It also recorded a Stream-only task, PDF project milestones, important comments, and discrepant To-do/detail status. These are **observations**, not a live status query or demonstration of the cause of access failure. No user identifiers, account URLs, grades, private text or teacher names are reproduced here.

## Proposed falsifiable matrix (no test has been executed)

**Setup:** obtain institution approval if necessary; use only synthetic/owned test Docs, PDFs and classroom posts; never use classmates' data. Humans complete any permitted Google OAuth consent on Google's own sign-in page. Tools must never solicit passwords, tokens, cookies or verification codes. Record only nonidentifying aliases and response classes.

| Probe | Browser UI | OAuth/Classroom | Drive/read scope | Expected diagnostic, not asserted outcome |
|---|---|---|---|---|
| A. File shared to the test student | Open file in dedicated school profile | Query course work, material and announcement feeds through final pageToken | Read metadata/content only under approved scope | Matching principal and file identity are necessary to claim parity |
| B. School account second among Google logins | Note browser's active Google account selection without storing email | Same student principal using its own OAuth grant | Compare permitted same-account access vs wrong/default account | Wrong-principal 403 must not create a phantom missing task |
| C. Teacher-owned file not shared | Access may be denied | Coursework metadata may be visible | 403/404 may occur | Mark blocked_or_missing; do not infer deletion |
| D. Synthetic invalid/deleted ID | UI error | Link may remain in a stale post | 404 possible | Mark blocked_or_missing pending owner attestation |
| E. Third-party OAuth client blocked by institution | Native school UI may still work | No successful authorization | Do not call Drive | Admin_blocked, never zero-items |
| F. drive.file granted but file not selected/opened via Picker | Browser link may work | Post metadata visible | App might not access file yet | selected_file_gap; not a whole-course scan |
| G. Stream-only task or follow-up comment | Visible if loaded in authorized UI | Announcement may cover original post but public catalog lacks general comments method | Not applicable | comments_unverified; need human/authorized browser coverage |
| H. All pages not traversed | Loaded UI may show partial cards | Response has nextPageToken | Not applicable | coverage_incomplete rather than all-clear |

**Minimal result schema:** case_alias, principal_alias, source_channel, requested_scopes, allowed_scopes, resource_kind, http_or_ui_status, page_traversal_complete, observed_at, last_success, read_visibility, access_denial_reason, unknown_items_possible. Do not store secrets or raw school URLs. The tool must stop if a denied permission or account mismatch appears, and avoid retries that would bypass policy.

**Decision rule:** for a claim like "no actionable coursework remains," require receipts for relevant courses AND coursework/announcement/material feeds, all pages traversed, successful file interpretation for critical attachments, and explicit unresolved-comments state. Any denied/partial/unvisited source must preserve an incomplete-coverage warning.

## Rival concepts to compare

**Native/no-build:** school Gemini @Classroom + hand-reviewed Stream/PDF checklist, low setup, low automation. **Approved Classroom API or official MCP:** better repeatability and structured data, limited by admin and attachment/preview constraints. **Read-only local profile observer:** captures some UI-only material without remote school credentials but only when a student-approved profile/page is actually accessible; account-index errors and session security are real. **Radical minimal UI:** a once-daily, source-linked "what changed / what wasn't checked" postcard may beat another dashboard.

**Stop condition:** if no account/channel obtains legitimate access to a source, use a manual permitted handoff; do not build credential extraction, cookie export, unauthorized cross-account Drive access, or account-policy bypass.
