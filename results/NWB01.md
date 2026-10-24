---
id: NWB01
status: done
investigated_at: 2026-10-25
---

# NWB01 — Classroom API/browser evidence differential

## Actionable synthesis (documentary differential, not a live account API test)

**Bottom line.** Use read-only Classroom API collections as the stable discovery spine, a deliberately scoped authenticated-browser *review* lane for unresolved comments/attachments/external sites, and a visible **coverage-and-conflict receipt**. Do **not** build an always-on full-browser scraper or promise autonomous submission. Start with a no-build Classroom Classwork/Stream + task-linked local checklist and compare its missed tasks before writing software.

**Verified evidence.** Google exposes separate `courses.list`, `courseWork.list`, `announcements.list`, `courseWorkMaterials.list`, `topics.list`, and own `studentSubmissions.list` operations. Published-only visibility and pagination matter. A student may retrieve only their own submissions; having permission to fetch coursework does **not** guarantee Drive material access. Crucially, Classroom API `studentSubmissions.turnIn` is restricted to the developer project that created the coursework: a third-party student app normally cannot submit teacher-created items through that API, even with a write scope. Documented coursework changes and browser submission actions must not be conflated. [1–6]

The original private 359-line **2026-10-25** read-only browser reconnaissance was inspected directly. It observed eight active/enrolled courses, 48 formal cards, a separate actionable Stream-only essay, multi-week requirements in a linked PDF, meaningful material comments, mismatched To-do/detail status, browser-readable Drive previews that an independent Drive connector returned as 404, an undated external quiz and asymmetric group submission. These are **single-account browser observations**, not proof of actual API omissions or current status. No school API OAuth requests or fresh school browser actions were made in this NWB01 investigation.

**Competing hypotheses.** (A) API-only collection of *all* resource families may recover the Stream-only essay as an announcement—assignment-only tools would miss it. (B) A signed-in browser can show comments and files that a separate connector cannot access, but lazy loading, session expiration and changing DOM make unattended completeness unproven. (C) A zero-install student ritual—review Stream plus Classwork, save uncertain linked requirements in a plain Markdown/Calendar log—may be cheaper and more dependable than an agent. Radical fallback: a local **capture-to-evidence inbox** where the student clips only blocked pages and the system remembers provenance, rather than crawling the account.

**Consequence for real work.** Keep `source_observed`, `access_outcome`, `snapshot_age`, `instruction_revision`, `submission_state`, and `receipt` separate. Never convert `404`, omitted page, old To-do preview or no attachment into “nothing required” or “not submitted.” Preserve AI-prohibited personal-writing and human participation requirements, and do not fabricate responses.

**What we didn't ask.** Can the student's institution authorize Classroom API OAuth scopes at all? Do newer `courses.posts` resources cover previously inaccessible discussion in this particular tenant? Are Drive preview access and API calls being made as the **same user, same OAuth client, and same effective permission**? What is the acceptable time to review a source exception, and how many are tolerable?

**What would change my recommendation.** Consented shadow tests showing >95% requirement-clause recall (including comments and PDF changes), no false “all clear,” durable restart recovery, and less student effort than a two-minute daily manual check; or conversely a permitted no-build Gemini/Classroom workflow that already achieves the same outcomes.

**Next falsifiable experiment.** On a test Classroom course with consent and no production writes, seed one fixture of each type below. Under a student OAuth session, exhaust every page of relevant API lists; independently inspect matching browser panes read-only. Compare observed source IDs and actual requirement clauses, not only assignment counts. Log scopes, `403/404`, version, read-time, and explicit `unread` outcomes; separately test denied OAuth and differing Drive identities. Do **not** test real submission. Report false-negative rate and time-to-reconcile against no-build baseline.

## Access/permission matrix (documentation-backed expectation, not empirically tested here)

Legend: **R** = possible with proper consent/permissions; **B** = browser UI may expose with student's signed-in access; **G** = coverage gap or separate API; **?** = requires empirical test. “API” refers to official REST, not third-party connector behavior.

| Source/action | Student REST read / scope boundary | Signed-in browser | Differential and integrity check |
|---|---|---|---|
| Courses, archived inventory | R: `courses.list`, state filters; accessible courses only | B: enrolled and archived UI | Compare course sets and states; pagination; archive is not current task |
| Formal assignments/questions | R: `courseWork.list`, student `classroom.coursework.me.readonly`; published items | B: Classwork/detail | API returned != all work; no-due and updateTime retained |
| Announcement/Stream-only action | R: `announcements.list`, `classroom.announcements.readonly`; published; not included in coursework list | B: Stream | Extract actionable clauses; don't equate announcement with formal assignment |
| Materials and rubric attachment pointers | R: `courseWorkMaterials.list` and courseWork materials; rubrics on separate endpoint where authorized | B: Classwork/material detail | Pointer not document bytes; attached file permissions independent |
| Teacher/student/private comments | No generally established comments listing in documented `courseWork`/`announcements` endpoints; verify newer Posts API separately | B when permitted, often scroll/reveal | Explicit browser-only/unknown state; never scrape other students' private comments |
| Student status, grade, attachments | R: own `studentSubmissions.list`, `userId=me`, optional `courseWorkId=-`; no other students' submissions | B: own detail and To-do | Keep discrepancy; own state stronger than summary, but log both |
| PDFs, DOCX, Google Docs, multiple tabs | G: independent Drive/Docs auth, permissions and download/export; 403/404 not emptiness | B: preview where viewer can open | Verify identity, scopes, tabs, file revision, byte extraction and OCR fallback |
| YouTube/media, external Forms/Turnitin | G: attachment links only; independent provider rights/content | B: possibly accessible; external login required | Unknown until separately visited; no unsolicited forms or submissions |
| Notifications | Classroom registrations are not a universal proxy for all Stream/comment/file changes | B: native alerts where configured | Poll cross-channel with saved cursors/checksums; track stale scans |
| Turn in teacher-created work | **Not generally possible via third-party API**: `turnIn` requires originating developer project + student owner | B: possible via authorized user UI | **Not tested; no automation without explicit consent, policy check and state read-back** |

Exact scope grants should be confirmed against each endpoint's **Authorization scopes** and the school's OAuth app controls, not inferred from a broad account login. `courseWork` and `announcements` default list results are `PUBLISHED`; exhaust `nextPageToken` until absent. Browser screenshots do not themselves authenticate an API session.

## Representative de-identified synthetic fixtures (not school data, not executed)

```json
[
  {"id":"S01","kind":"announcement","api":{"announcements":[{"id":"a1","text":"One-page response due Friday"}],"courseWork":[]},"browser":{"stream":["One-page response due Friday"]},"expected":"discovered_non_card; assignment_count_zero_does_not_mean_all_clear"},
  {"id":"S02","kind":"material_attachment","api":{"courseWorkMaterials":[{"id":"m1","driveFileId":"synthetic-F"}],"driveGet":{"status":404}},"browser":{"pdfPreview":"Proposal approval before drafting; 3 stages"},"expected":"attachment_unreadable_via_api; browser_observed; reconcile_identity"},
  {"id":"S03","kind":"status_conflict","api":{"ownSubmission":{"state":"TURNED_IN","assignedGrade":null}},"browser":{"todo":"Not turned in","detail":"Turned in"},"expected":"preserve_conflict; do_not_mark_missing"},
  {"id":"S04","kind":"comment_revision","api":{"courseWork":[{"id":"w4","updateTime":"2026-10-20T00:00:00Z"}]},"browser":{"classComment":"Due date changed; see announcement"},"expected":"browser_exception; revision_unverified_until_later_source"},
  {"id":"S05","kind":"pagination","api":{"page1":{"courseWork":[{"id":"w1"}],"nextPageToken":"p2"},"page2":{"courseWork":[{"id":"w2"}]}},"browser":{"classworkCount":2},"expected":"complete_only_after_page2"},
  {"id":"S06","kind":"group_external","api":{"ownSubmission":{"state":"TURNED_IN","assignmentSubmission":{"attachments":[]}}},"browser":{"externalForm":"not inspected","teamUploader":"other member"},"expected":"LMS_state_verified; external_and_team_proof_unverified"},
  {"id":"S07","kind":"oauth_denied","api":{"status":403,"reason":"scope_or_admin_denied"},"browser":{"classwork":"accessible"},"expected":"permission_denied_not_empty"},
  {"id":"S08","kind":"undated","api":{"courseWork":[{"id":"w8","dueDate":null,"materials":[{"link":{"url":"https://example.invalid/mock-form"}}]}]},"browser":{"question":"Assigned; no displayed due date"},"expected":"unknown_deadline; no guessed date"}
]
```

Suggested machine-check contract: each fixture must emit `coverage={source,method,read_at,page_exhausted,authorization,outcome}`; `all_clear` only if all required channels were actually read and required attachments/updates checked; manual resolution flags are acceptable. Baseline success is **0 false all-clears** on S01–S08, not fabricated current-world results.

## Public evidence and competing systems

1. [Classroom resource topology](https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure), verified 2026-10-25.
2. [Coursework list method; published visibility/pagination](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork/list), verified 2026-10-25.
3. [Announcements list method; student visibility/pagination](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements/list), verified 2026-10-25.
4. [Coursework materials list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWorkMaterials/list), verified 2026-10-25.
5. [Own submissions list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/list), verified 2026-10-25.
6. [Coursework management: scopes, Drive rights and developer-project restriction](https://developers.google.com/workspace/classroom/guides/manage-coursework), verified 2026-10-25; [turnIn endpoint](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn), last updated 2026-06-10.
7. [Google Docs multiple-tab handling](https://developers.google.com/workspace/docs/api/how-tos/best-practices) and [Drive downloads/exports](https://developers.google.com/workspace/drive/api/guides/download-files), follow-up verification warranted.
8. [Canvas REST API](https://canvas.instructure.com/doc/api/) and [Microsoft Graph education API](https://learn.microsoft.com/en-us/graph/education-concept-overview): analogous fragmented LMS channels; **no live peer-LMS coverage tests performed**.
9. Private internal observational source: `context/CLASSROOM_RECONNAISSANCE.md`, directly fetched on main 2026-10-25; **not linked to public artifacts or reproduced with school URLs, names or grades**.

**Study validity:** This is independently researched **documentary API-versus-browser capability differential** and a test design, not a measured API/browser coverage matrix. Public GitHub projects and student complaints were used only for hypothesis generation; none were installed or benchmarked during NWB01. No class records changed.
