# NCL01 — Explicit coverage map, unseen-task taxonomy and protocol

**Research date:** 2026-10-25. **Nature:** Observations are from the original private eight-course reconnaissance, not a new live audit. Course aliases and fixture IDs are anonymized; no private school/account URLs, names, grades or submissions are reproduced.

## Coverage map (historical observation, not an API completeness claim)

| Course alias | Formal cards | Additional *observed* discovery surface / exceptional case | Remaining uncertainty |
|---|---:|---|---|
| C01 — preparatory shell | 0 | Classwork and visible Stream empty | Absence in opened views does not certify future/hidden obligations |
| C02 — research | 3 | Stream seminars/advisor coordination; linked guideline and template | Some linked content/actual attendance unverified |
| C03 — periodic journal/participation | 20 | Handwritten personal work, photo evidence; repeated weekly patterns | Unexpanded older prompts; predicted next item is **not** an assignment |
| C04 — case presentation | 2 | Group guide and later presentation timing adjustment | Group ownership unknown; schedule conflict unresolved |
| C05 — term project | 9 | PDF-only multi-stage milestone dates; Stream/comment updates; detail/To-do conflict | Unresolved internal video-duration instructions; document completeness unknown |
| C06 — technical group/project | 5 | Assigned undated external Form; team report requirements | External content/closure and group-specific responsibilities unverified |
| C07 — language-tech work | 9 | **One Stream-only essay**, linked project guidance/comment, one-uploader team work | External submission proof and full comment history unverified |
| C08 — resource shell | 0 | Older materials without formal cards | Current obligations outside cards not disproved |
| Archived (separate scope) | 17 in one sampled course | 47 archived listed; 1 inspected in depth | **46/47 archived courses not task-scanned** |
| **Eight-course active total** | **48** | **14 formal items shown Missing** plus separate informal/milestone obligations | No proof of global completion |

### Required channel inventory per active course (not the To-do page)

1. **Identity and scope:** account/principal, profile, course index including archived and membership snapshot; capture scan timestamp. Never combine credentials from different contexts as if they were one observer.
2. **Formal coursework:** Classroom `courses.courseWork.list` all pages, then details, due-date nullability, attachment references, individualized visibility. Track page tokens and request parameters, and reject duplicated/cyclic tokens.
3. **Stream announcements:** `courses.announcements.list` all pages, full description and attached materials, including posts **without** an assignment card. A zero-result scan is valid only for the precise visible/authorized feed and time.
4. **Classwork materials and linked content:** `courses.courseWorkMaterials.list` plus document links from work and announcements. Parse authorized PDF/DOCX/Docs/Slides and all relevant tabs/pages; verify the actual linked ID rather than treating a course Drive folder listing as exhaustive.
5. **Comments and changing teacher instructions:** public API cannot generally list Classroom comments; where allowed, use attended browser views with visible load-state and time. **Do not certify global comment exhaustiveness** from one viewport or an absent comment panel.
6. **Student submission records:** `courses.courseWork.studentSubmissions.list` or get, scoped to user's permitted records; preserve remote detail vs dashboard mismatch, separate own turn-in from teammate-upload report.
7. **External destinations/receipts:** form, originality checker, email handoff, live participation. Observe links where authorized; don't infer completion or remote submission without a real receipt. Gmail/calendar are corroborating feeds, never replacements for items 2–6.
8. **Time / revisions:** persist source ID, updateTime if available, content hash if lawful, screenshot/browser witness time, source audience, contradictory revisions and last successful scan. After a new post or permission change, invalidate affected previous coverage.

### State model

Per `(observer, course, channel, scope)` keep one of `exhausted-at-T`, `partial`, `blocked`, `denied`, `not-scanned`, `stale`, `unsupported`; include last page token, IDs, scan time and reason. Issuing a global **all-clear** is forbidden by this protocol; the strongest safe statement is **“modeled authorized sources exhausted at T”** together with uncovered channels. A zero-card course is not evidence of a zero-obligation course. Keep separate current vs archived scope.

### Unseen-task failure taxonomy

| Code | Failure and conservative response |
|---|---|
| F01 | Only To-do/calendar used → announcement-only or undated work absent; open distinct sources |
| F02 | Ignored/looped pagination or changed list filter → record incomplete feed, no success flag |
| F03 | Stream text actionable but no courseWork object → create sourced *informal obligation*, not phantom formal card |
| F04 | Unreadable Drive/PDF/Docs tab or link-only attachment → mark blocked content and potential milestones |
| F05 | Lazy-loaded/unavailable comments → partial/unsupported, don't infer no revision |
| F06 | Conflicting detail/preview states → retain both with detail as stronger submission evidence |
| F07 | External Form/Turnitin/email and teammate-only upload → distinguish handoff, remote status, and person's own submission |
| F08 | No due date / conflicting schedule / individualized exception → preserve uncertainty, don't guess |
| F09 | Edits, delete, permission drift or other-account browser preview → invalidate/qualify stale or mismatched witness |
| F10 | Cross-posted one task vs similar separate tasks → keep source graph, don't deduplicate by title similarity alone |
| F11 | Archived 46 uninspected → historical coverage partial even when active courses are scanned |

### Reproduction and negative controls

```bash
python3 research/artifacts/NCL01_coverage_fixture.py --test
python3 research/artifacts/NCL01_coverage_fixture.py
```

The standard-library fixture synthesizes **48 cards / 14 Missing / 8 active course aliases**; baseline detects **one Stream-only obligation**, fails to read a linked PDF (three *synthetic* milestones), logs partial comments and an unverified external form, and refuses the `active_modeled_sources_exhausted` flag. Ten local unit tests include pagination drops, cycles, skipped Stream, Drive 404, lazy comments, unknown form receipt, detail/To-do contradiction, duplicate task mentions and asymmetric team submission. A second *simulated* witness setting exhausts these synthetic channels and finds three milestones; this does **not** validate any real login or claim browser comment completeness.

## Public evidence, checked 2026-10-25

- [Google Classroom courses.list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses/list); [courseWork.list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork/list); [announcements.list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements/list); [courseWorkMaterials.list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWorkMaterials/list); [studentSubmissions.list](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/list).
- [Google Classroom API method index](https://developers.google.com/workspace/classroom/reference/rest) and [posts resource](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.posts), for absence of a general public comment-list endpoint.
- [Classroom push notifications](https://developers.google.com/workspace/classroom/best-practices/push-notifications); [Google calendar limitations](https://support.google.com/edu/classroom/answer/6272985).
- [Canvas API resources](https://canvas.instructure.com/doc/api/) (announcements, discussions, assignments, pages/modules are separate); [Canvas community discussion, 2026-09-15](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/) (self-selected anecdotes).
- [Mattlo0546/classroom-mcp](https://github.com/Mattlo0546/classroom-mcp) (MIT, README declares read-only single-file student helper; not locally installed); [DeeptejD/ClassFetch](https://github.com/DeeptejD/ClassFetch) (MIT browser attachment downloader requiring loaded view); [ClassroomScout](https://github.com/adityabagrii/ClassroomScout) (multi-agent, extra NIM/Telegram setup claimed); [Google official Classroom MCP preview](https://developers.google.com/workspace/classroom/guides/mcp/configure-mcp-server) (preview enrollment prerequisite).