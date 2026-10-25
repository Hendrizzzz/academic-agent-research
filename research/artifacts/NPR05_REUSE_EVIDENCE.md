# NPR05 — Reuse evidence ledger (read-only desk investigation)

**Checked:** 2026-10-25 (Asia/Manila); public documentation/GitHub repository metadata and source-tree inspections. **No package installed, OAuth grant attempted, live school API called, real student interview conducted, or end-to-end test run.** The original private `context/CLASSROOM_RECONNAISSANCE.md` was directly read through the connected GitHub repository; identifying fields, personal results and school-only links are intentionally omitted.

## Candidate reuse graph — rights and maintenance gates

```text
ZERO-BUILD PATH
Native LMS Classwork + Stream + due-date Calendar
  ├─ optional, school-enabled Gemini @Classroom / Gemini tab [eligibility gate]
  └─ human check of undated tasks, comments and linked rubrics
                └──> Super Productivity (MIT) or simple local notes

CAPABILITY-GATED PATH (only if shadow test beats no-build)
Google Classroom official read APIs [OAuth/admin gate] ----┐
  courses, courseWork, announcements, materials, own submissions
Google Drive API [separate permission; some links fail] --+---> local evidence receipts
ClassFetch (MIT) [scroll-to-render; skips Docs] ------------+
Authorized Classroom tab + Playwright (Apache-2.0) --------+
        [browser capture of permitted text/comments where APIs lack coverage]
                      |
                      v
       local source/version/status/capability ledger (small NEW adapter glue)
                      |
         +------------+------------+
         v                         v
   WXT (MIT) source-linked    local process/CLI (optional);
   browser sidebar or         Super Productivity (MIT) as task UI
   user-invoked clipper       free/manual import as fallback
         |
     code/artifact work via separately authorized foreground tools;
     no assumption that Plus/Gemini web is a programmatic API
         |
     student approval -> destination UI when allowed -> independent receipt
     (Classroom external teacher-created turnIn commonly unavailable via API)

OTHER LMSs: Canvas MCP (MIT) -> adapter; Microsoft Graph Teams -> adapter;
Moodle approved REST -> adapter; Schoology/Blackboard -> institution-gated.
OFFICIAL Classroom remote MCP -> possible replacement, Developer Preview ONLY.
```

**Graph interpretation:** arrows depict proposed interoperability, **not tested interoperability**. Reuse dependency priorities are APIs, schema and browser tooling, **not** copying code from unlicensed repositories. A new full task editor, hosted multi-tenant service, always-running browser-agent cluster, or extension store release is not justified without a comparative shadow test.

## Public GitHub candidates and objective hygiene indicators

Repository metadata retrieved through connected GitHub API on 2026-10-25. Stars are volatile, not quality scores. `pushed_at` is repository activity, not proof that the advertised feature works. Licenses below use GitHub metadata **and** root-file checks for the small Classroom projects.

| Candidate | Use / key caveat | Reuse verdict | License | Stars | Latest `pushed_at` UTC |
|---|---|---|---|---:|---|
| [Super Productivity](https://github.com/super-productivity/super-productivity) | Local-first timeboxing and calendar-import task UI; neither Stream nor undated work becomes automatically extractable | **Use intact/no-build**, not a crawling engine | MIT | 23,121 | 2026-10-25 |
| [ClassFetch](https://github.com/deeptejd/classfetch) | Existing Classroom MV3 browser extension downloads rendered Drive attachments; must scroll; skips Google Docs/Slides | **Try intact for authorized files; borrow interaction concepts** | MIT | 10 | 2026-10-17 |
| [WXT](https://github.com/wxt-dev/wxt) | Cross-browser extension framework; does not solve site selectors or school policies | **Reusable foundation only if sidebar needed** | MIT | 10,651 | 2026-10-24 |
| [Playwright](https://github.com/microsoft/playwright) | Browser driver for authorized, site-constrained fallback; UI drift and school policy remain | **Reusable fallback**, not a scheduler | Apache-2.0 | 98,438 | 2026-10-24 |
| [browser-use](https://github.com/browser-use/browser-use) | AI browser framework, but model/cloud usage, nondeterminism and maintenance are unnecessary for routine API polling | **Conditional experiment**, not core dependency | MIT | 119,060 | 2026-10-24 |
| [Canvas MCP](https://github.com/vishalsachdev/canvas-mcp) | Mature-looking student tools, token-based local install, security-gated writes; its README provides an explicit local test command | **Strong specialized alternative for Canvas** if token supported; not Classroom | MIT | 308 | 2026-10-24 |
| [Activepieces](https://github.com/activepieces/activepieces) | Huge automation engine and self-hosted Community Edition; configuring it may exceed task value | **Intact workflow substitute** for advanced users, not embed | CE MIT; enterprise commercial | 25,205 | 2026-10-24 |
| [elijah629/classroom-mcp](https://github.com/elijah629/classroom-mcp) | Remote Next/Bun MCP advertises 104 stable Classroom methods + 8 workflows, own-status and coverage fields, original Drive byte handoffs; no PDF text extraction; teacher-created turn-in still restricted | **Excellent specification/reference, do not copy code pending permission** | No root LICENSE / no GitHub SPDX detected | 0 | 2026-10-12 |
| [gcr-pro](https://github.com/mudasarmajeed5/gcr-pro) | Next.js PWA, Classroom tracking; README/setup depends on Gemini API key and external MongoDB/Redis/KV settings | **Reference UX only; not zero-friction** | No root LICENSE / no SPDX detected | 4 | 2026-08-17 |
| [ClassroomScout](https://github.com/adityabagrii/ClassroomScout) | SQLite polling and CLI; NVIDIA NIM key, Telegram, Pandoc/LaTeX optional; no root license | **Reference behavior only** | No root LICENSE / no SPDX detected | 0 | 2026-02-10 |
| [tirbofish/google-classroom-mcp](https://github.com/tirbofish/google-classroom-mcp) | Local, read-only browser MCP that finds Stream/Classwork and comments, uses signed-in Playwright profile; single initial commit | **Useful fallback design, do not copy code pending permission** | No root LICENSE / no SPDX detected | 0 | 2026-07-26 |
| [ClassroomAgent](https://github.com/31110K/ClassroomAgent) | Classroom/Calendar + Gemini/LangGraph; README acknowledges no requirements.txt and no tests | **No adoption pending run/license gate** | No root LICENSE / no SPDX detected | 0 | 2026-09-10 |
| [IntelliPlan](https://github.com/UAnirudh/IntelliPlan) | Ambitious multi-LMS planning claims; root `App.py` read as empty; no root LICENSE at read; requires multiple credential paths | **Not a verified zero-install solution** | No root LICENSE / no SPDX detected | 1 | 2026-10-24 |

**Specific code/repository evidence:** [Classroom MCP README](https://github.com/elijah629/classroom-mcp/blob/main/README.md), [API_COVERAGE.md](https://github.com/elijah629/classroom-mcp/blob/main/API_COVERAGE.md); [ClassroomScout README](https://github.com/adityabagrii/ClassroomScout); [GCR Pro README](https://github.com/mudasarmajeed5/gcr-pro); [browser MCP README](https://github.com/tirbofish/google-classroom-mcp); [ClassroomAgent README](https://github.com/31110K/ClassroomAgent); [IntelliPlan README](https://github.com/UAnirudh/IntelliPlan); [ClassFetch README](https://github.com/deeptejd/classfetch); [Canvas MCP README](https://github.com/vishalsachdev/canvas-mcp). No claims are made about install success.

## Quantified integration assumptions (model, NOT benchmark)

For the single observed student baseline: **8 enrolled courses, 48 formal cards, 1 additional Stream-only essay, 14 formal cards labelled Missing**, plus milestones in PDFs. This is a dated one-account observation, not evidence of all student experiences. Enumerating the student-facing **four API feed types** (coursework, announcements, course materials, own submissions) requires, on the optimistic **one response page per feed per course** assumption, `1 courses.list + 8 * 4 lists = 33` Classroom requests. A naïve per-card submission listing would instead require `1 + 8 * 3 + 48 = 73` requests; using **courseWorkId = "-"** for per-course own submission listing avoids 40 calls (about **55%** of that naïve model). Eight optional topic lists raise the efficient base to **41**. Real pagination, retries, per-item details, Drive downloads and UI-only comments/Forms add traffic; these estimates predict call topology only, not runtime/coverage. See [studentSubmissions.list wildcard](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/list), [API resources](https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure), and [Classroom quotas](https://developers.google.com/workspace/classroom/reference/limits): standard 1,200 queries/min/user, not an automatic cash charge.

Formal-card-only discovery has a **best-case ceiling of 48/49 = 98.0%** on the narrow set of 48 known formal cards and *one confirmed* non-card action, while failing that non-card action completely. The denominator **excludes** PDF-only milestones, comments and unknown discoveries, so 98% is neither actual recall nor adequate safety evidence. Since the original school Drive connector could not open some browser-visible files and scoped Gmail queries were empty, neither channel can be presumed complete.

**Credential/distribution tax:** Even for personal development Google OAuth grants can be rejected by the school administrator; [Google access-controls](https://developers.google.com/workspace/classroom/best-practices/access-control-enhancements). External OAuth *Testing* authorizations normally expire after 7 days; [Google OAuth audience](https://support.google.com/cloud/answer/15549945). [Google's official Classroom remote MCP](https://developers.google.com/workspace/classroom/guides/mcp/configure-mcp-server) is Developer Preview, needs Cloud project, eligible host and OAuth, and offers a bounded tool set rather than arbitrary comment/Drive coverage. Do **not** assume ChatGPT Plus or consumer Gemini subscription affords a callable unattended API. [Gemini Apps @Classroom](https://support.google.com/gemini/answer/16865250) is 18+ and school-account/integration gated; [Gemini tab within Classroom](https://support.google.com/edu/classroom/answer/15410566) has distinct school-admin eligibility and assignment-based study functions.

**Submission transport:** [Google's `turnIn` reference](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn) allows only the originating developer project or attached add-on; do not label teacher-created ordinary submissions programmable. External Forms/Turnitin and human/team work demand separate evidence/acknowledgement semantics. Any permitted UI action would require explicit targeted approval plus destination read-back.

## Competing LMS interoperability is NOT one generic token

| LMS | Viable read candidate | Boundary / gap |
|---|---|---|
| Google Classroom | Official read-only scopes/API; school Gemini when eligible; approved UI witness | Structured API lacks comments as a normal listed resource; Drive has independent access; turn-in restrictions above |
| Canvas | [Canvas assignments REST](https://canvas.instructure.com/doc/api/assignments.html) + [MIT Canvas MCP](https://github.com/vishalsachdev/canvas-mcp) or [Calendar iCal](https://community.instructure.com/en/kb/articles/662804-unknown) | iCal excludes To-do items and lists at most 1,000 events; token/rights depend on institution |
| Moodle | [Moodle mobile REST services](https://docs.moodle.org/502/en/Mobile_web_services) | Server config/role/capabilities vary; admin can turn service off |
| Microsoft Teams Education | [Graph education class assignments](https://learn.microsoft.com/en-us/graph/api/educationclass-list-assignments?view=graph-rest-1.0) | Work/school account and EduAssignments delegated permissions; no personal-account proxy |
| Schoology | [Schoology OAuth docs](https://developers.schoology.com/api-documentation/authentication/) | Key requires API permission; [2025 cross-school API approval change](https://developers.schoology.com/api-documentation/important-api-authentication-update/) |
| Blackboard Learn | [REST integration](https://help.anthology.com/blackboard/administrator/en/integrations/rest-api-integrations.html) | Institution administrator must register integration; no universal student plug-in path |

[Classroom calendar](https://support.google.com/edu/classroom/answer/6272985) displays due-dated work only. Public first-person [Canvas August 2026 To-do thread](https://www.reddit.com/r/canvas/comments/1vzkcos/assignments_not_showing_up_in_to_do_list/) and [June 2026 thread](https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/) independently describe other assignment channels. These comments are anecdotal, not a prevalence estimate.

## Falsifiable next study — not executed

Use privacy-safe, synthesized task data (no student grades/names/URLs): **48 formal cards + 1 Stream-only essay + PDF future milestones + comment correction + no-due form + group-only uploader + conflicting To-do/detail + unreadable Drive**. For each item, independently label: discovery source, deadline type, status confidence, source snapshot age, evidence owner, allowable automation. Compare **A** native Classroom/Calendar + manual or Gemini-assisted check, **B** 33-request API feed plan plus manual fallback, **C** one-click local WXT browser witness/overlay. Count (1) action-level precision/recall; (2) false “all clear” after denied source or stale page; (3) setup and weekly intervention minutes; (4) failed OAuth/extension privileges; (5) confirmed additional cash charges (must be zero); (6) ability to export signed, portable source receipts.

**Pre-registered promotion gate (proposed, not measured):** require at least 95% recall on *labelled actionable obligations*, zero false all-clears across coverage-denial fixtures, <=10 minutes/week routine human maintenance after setup, and $0 incremental costs. Otherwise keep the simpler no-build workflow. Allow the no-build approach to win even if an elaborate agent is technically feasible.
