# NPR02 — Evidence, tournament scorecard, and prototype protocol

Investigated **2026-10-25**. The original [private reconnaissance](../../context/CLASSROOM_RECONNAISSANCE.md) was read directly; only de-identified patterns are repeated here. Public sources accessed on 2026-10-25. No live LMS integration or user study was run.

## Tournament (reasoned estimates, NOT measured scores)

Five-point ratings: 1 poor, 5 strong. Weighted score = sum(weight × rating) / 5. Weights reflect the stated student case, not a validated preference survey.

| Candidate | Channels (30%) | Restart (20%) | Low friction (15%) | Evidence / permission control (15%) | Portability (10%) | No new spend (10%) | Score /100 |
|---|---:|---:|---:|---:|---:|---:|---:|
| No-build: native LMS/Calendar + manual ledger + existing chat | 2 | 2 | 5 | 3 | 2 | 5 | **58** |
| Reusable existing harness/script + Markdown/folder | 3 | 3 | 3 | 3 | 4 | 5 | **66** |
| Extension or side-panel only | 4 | 2 | 4 | 3 | 2 | 5 | **67** |
| Background local service + localhost evidence desk | 3 | 5 | 3 | 5 | 4 | 5 | **80** |
| Packaged desktop app with local worker | 3 | 5 | 2 | 4 | 4 | 4 | **72** |
| Hosted web app with remote collector | 2 | 5 | 3 | 4 | 5 | 1 | **65** |
| **Local service plus opt-in extension bridge** | **5** | **5** | **2** | **5** | **5** | **4** | **89** |

**Interpretation.** These are *architectural ceilings under assumptions*, not product test outcomes; especially the hybrid's 89 is not evidence that it is worth building. A shell adds no LMS permissions. Cloud hosting cannot access a signed-in local browser without an authorized bridge and may trigger recurring cost. Start no-build/manual + existing harness; earn the local service on measured task recall and resumption; add extension only for observed browser-only sources; package a desktop wrapper later if necessary. A consistent no-build win means stop development.

## Four form-factor discriminators from real-work patterns

| De-identified synthetic journey | No-build | Browser lens | Local worker / desk | Gated hybrid |
|---|---|---|---|---|
| Action hidden only in Stream | Manual inspection | Capture on page | Read permitted published announcements, but comments may be incomplete | Both paths with visible source provenance |
| Milestones only inside PDF | Manually extract | Clip visible preview | Fetch/process when permitted; record 403/404 honestly | Permission-aware fallback |
| To-do/card contradiction or edited teacher comment | Compare manually | Capture displayed version | Store both version/source observations | Alert only on meaningful disagreement |
| Shared group upload + personal attendance/form | Human ownership / proof | Capture requirement | Track uploader, individual acknowledgment, external receipt | Same; no fictional participation or submit claims |

## Primary independent sources and surprising boundaries

1. **Google Classroom reads vs submission.** [CourseWork guide](https://developers.google.com/workspace/classroom/guides/manage-coursework) separates coursework, materials, announcements and student submissions; attachment access is a distinct permission. [Announcement listing](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements/list?hl=en) supports students reading published announcements. Crucially, [studentSubmissions.turnIn](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn) is **developer-project constrained**: the modifying client normally must belong to the project that created the coursework/add-on attachment. Therefore ordinary third-party Classroom submission is not solved by having student OAuth.
2. **API not a full Stream/comment index.** [Current REST inventory](https://developers.google.com/workspace/classroom/reference/rest) lists courses.posts, but only a getAddOnContext method for that resource, not a general list of all posts/comments. Read-only [OAuth scopes](https://developers.google.com/workspace/classroom/guides/auth) require user/institution permission and possibly app verification. Therefore neither API nor extension alone earns an "exhaustive" badge.
3. **Push is no zero-cost shortcut.** [Classroom push docs](https://developers.google.com/workspace/classroom/best-practices/push-notifications) specify roster/coursework feeds via Google Cloud Pub/Sub, registration renewal and billing setup; they do not promise announcement/comment change coverage. Local bounded polling while device is awake is a more honest initial option.
4. **Extension persistence mismatch.** Chrome's [Manifest V3 service worker lifecycle](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle) terminates idle workers, so a pure extension cannot guarantee durable unattended long jobs. [Native messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging) can connect a local host but creates installation complexity.
5. **Reuse, don't duplicate.** [ClassFetch](https://github.com/DeeptejD/ClassFetch) is an open-source, build-free MV3 Classroom attachment downloader; its instructions require scrolling for lazy-loading and state that Docs/Slides are skipped and owner-disabled downloads can fail. [Chrome store listing](https://chromewebstore.google.com/detail/classfetch/dbjklefiffdfemplccpoenafhnpimjil) lists an October 4, 2026 update. It's a practical optional building block, not a complete homework agent. [Canvas MCP](https://github.com/vishalsachdev/canvas-mcp) already exposes student upcoming work/grades/status, and [its student write tools](https://github.com/vishalsachdev/canvas-mcp/blob/main/AGENTS.md) are operator-controlled, not silently enabled.
6. **Other LMSs need adapters.** [Microsoft Graph Education](https://learn.microsoft.com/en-us/graph/api/educationassignment-list-submissions?view=graph-rest-1.0) documents student-delegated reads of their own submissions on organizational accounts. [Moodle mobile web services](https://docs.moodle.org/502/en/Mobile_web_services) depend on site configuration. [Blackboard REST](https://docs.blackboard.com/docs/blackboard/rest-apis/getting-started/basic-authentication) relies on registered app OAuth. Do not generalize Classroom scraping to Teams/Canvas/Moodle/Schoology.
7. **Model execution needs separate proof.** [OpenCode provider docs](https://opencode.ai/docs/providers) expressly describe ChatGPT Plus/Pro OAuth and [OpenCode](https://opencode.ai/) advertises some free models. This offers a documented interactive reuse route, **not** raw API credits, guaranteed capacity, or verified unattended automation. Gemini consumer access likewise does not imply an API entitlement. [Tauri autostart](https://v2.tauri.app/plugin/autostart/) helps packaging but confers zero extra LMS rights.
8. **Independent UX signal.** The [official Classroom student guide](https://support.google.com/edu/classroom/answer/9582544?co=GENIE.Platform%3DDesktop&hl=en) documents separate Stream/Classwork surfaces. An [older r/GoogleClassroom anecdote](https://www.reddit.com/r/GoogleClassroom/comments/j6cmk3/i_wanted_to_know_what_you_guys_think_of_the_app/) complains that Stream/Classwork/To-do lack one comprehensive view and undated work falls through cracks. Anecdotal only; not user-test evidence.

## Working prototype artifacts

- [NPR02_lens.html](NPR02_lens.html): standalone synthetic Classroom page with contextual capture, hidden mock PDF milestone, visible coverage limitations. **Not an installed extension**; never reads a school account.
- [NPR02_desk.html](NPR02_desk.html): standalone local service *UI mock* of channel manifests, team read-back, human-required work and persistence via browser localStorage. Not a scheduler or SQLite-backed service.
- [NPR02_logic.js](NPR02_logic.js), [NPR02_logic.test.cjs](NPR02_logic.test.cjs): shared coverage guard; run with **node research/artifacts/NPR02_logic.test.cjs** from repo root. **Seven synthetic logic tests passed under Node 22.16.0 on 2026-10-25**, executed on a local copy of identical logic: empty-partial, PDF blocked, partial Stream, pending personal work, missing submission receipt, read-back verified, locally complete. Neither HTML page was browser-render-tested, and neither was linked to an LMS.

## Discriminating field test

Use consented or fully synthetic 12–20 seeded packets containing quiet ordinary weeks, Stream-only instructions, lazy pagination, PDF link mismatch, edited comment, group acknowledgment, handwritten participation and external destination. Counterbalance native LMS+manual ledger, contextual lens, local desk and hybrid. Blind adjudicate **missed actionable tasks**, **false all-clear**, **unverified submission claims**, minutes to correct source, weekly interactions, setup minutes, and recovery after restart/device sleep. Stop a variant if a permission gap produces a confident completion claim. Promote service/hybrid **only** if they beat no-build on accuracy *and* total student maintenance.

**What we didn't ask:** Are device policies extension-hostile? Which source's timestamp defines freshness after laptop sleep? Would teacher-side structured announcements outperform any crawler? Is mobile accessibility more important than unattended execution? How high is extension update/DOM-breakage maintenance each semester?

**What would change the recommendation:** Institution-approved comprehensive read and submit APIs reduce extension value; managed devices strengthen no-build; a proven free always-on permitted hosting path improves hosted; and an empirical tie with manual+OpenCode means **do not build**.
