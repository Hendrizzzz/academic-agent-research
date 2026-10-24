# NPR03 — evidence, accounting and falsifiable protocol
**Research date:** 2026-10-25. **Type:** primary-document review, one public OSS-source inspection, public forum triangulation, retrospective analysis of a private read-only reconnaissance. **Not performed:** new school login, Gemini eligibility check, hands-on deployment, time trial, participant interview, benchmark execution or hand-in. No personal school links, grades, student names or teacher identities reproduced here.

## A. The no-build workflow to try

**Enrollment audit, once per term (school Google profile, private local workspace).**
1. Open enrolled and recently relevant archived course list; record which courses were inspected (never equate an archive count with fully scanned history).
2. For *each* active course, inspect Classwork topics/cards and detail status, then Stream announcements since last inspection, teacher comments on pertinent posts and materials, linked teacher PDF/DOCX and any external destination. Note incomplete loads, account switch and disabled downloads explicitly.
3. Check To-do Assigned/Missing/Done *after* direct detail reads; check class/Google Calendar for due-dated items; inspect notification settings. Calendar is a convenient index, not the coverage authority.
4. When enabled for the **school account**, ask Gemini at gemini.google.com: `@Classroom List pending assignments and teacher announcements for my enrolled courses. For each result include the class, source and deadline; distinguish no due date. Do not say all clear if you cannot read streams, comments, files or external Forms.` Independently open the cited original. The separate Classroom Gemini tab/Notebook is a studying aid; neither route is verified to audit *every* source.
5. Maintain a private Sheet / CSV with exactly these conceptual fields: `course_alias | item_alias | source_type | source_link [private only] | seen_at | instruction_updated_at [if shown] | due_date + timezone/unknown | required_output | owner | participation_needed | evidence_status | draft_path | submission_channel | remote_status | remote_receipt + seen_at | confidence/blocked_reason | next_check`. Never publish the actual private source links.
6. Put verified due-dated work in Calendar and an ordinary `semester/` folder with `TASKS.csv`, `NEXT.md`, `sources/`, `drafts/`, `final/`, `receipts/`; update `NEXT.md` with recent requirement changes and next checkpoint. Manual Google Docs/Sheets/Slides, ChatGPT Plus Projects, Codex CLI (Plus sign-in) and school Gemini provide creation help without buying inference APIs.
7. Before hand-in, re-open last teacher instructions, rubric and output in final format; check the task's AI policy and your own participation. Submit using Classroom/other first-party form by the authorized student or designated group member. Observe current remote state and save a privacy-protected receipt. 'Ready', 'marked done', 'form submitted', 'another member uploaded', and 'teacher graded' are distinct claims.

**Cadence.** On five study days, spend 10–20 minutes looking for new Stream/comments, new cards, statuses and moved deadlines. Once weekly spend 45–90 minutes opening linked files and long-term project plans. Before a deadline and after a teacher update, recheck the relevant original. When offline or signed out, mark sources 'unscanned since [timestamp]', never green/complete.

## B. Time, cost, intervention and failure accounting

These are **planning ranges, not performance measurements**. Intervals assume eight current enrolled courses. No real account actions were undertaken for NPR03.

| Phase | Student time (estimate) | Human intervention | Money (incremental) | Failure/exposure |
|---|---:|---|---:|---|
| One-time full source inventory + private ledger | 90–150 min | account/profile, select classes, open every channel, enter known source facts | $0 software | archived courses remain partially unknown; 403-linked materials and unbounded deep PDF review |
| Daily checks, 5 weekdays | 10–20 min/day = 50–100/wk | read each changed Stream/comment/card, reconcile differences | $0 | lag of up to next check; missed posts not loaded or below fold |
| Weekly linked-material/project audit | 45–90 min/week | open PDFs/Docs/rubrics; revise milestones, compare source revisions | $0 | stale rubric, undocumented teacher edit, long PDF schedule |
| Draft research/output using already-used products | **variable; excluded from check time** | input permitted sources, evaluate factual citations, review exported final format | $0 additional if within included quotas | AI hallucination; allowance exhausted; course AI restriction |
| Native final submission | **variable; excluded** | account authorization, personal/team confirmation, click Submit, read-back | $0 | closed submissions, off-platform form, group asymmetry, no receipt |
| Total administrative checking after initial setup | **95–190 min/week** | **daily + weekly**, plus exception reviews | **$0 additional subscription** | not autonomous, device/account dependency |

No use of paid OpenCode Go/Zen credits, extra ChatGPT/Codex credits, paid automation hosting, paid Google Cloud Pub/Sub or purchased APIs is assumed. Existing ChatGPT Plus is a **sunk/current subscription**, not newly zero-priced; electricity, connectivity and time are real costs. If any flow asks for a payment method or paid token usage, stop and fall back to native editors and included interactive tools. If school permissions prevent Gemini, step 4 is omitted; the workflow still runs.

**Intervention triggers and resolutions**: conflicting To-do/detail -> open authoritative task detail, retain both observations; Stream-only item -> manually add with post link; linked file 404 via connector -> use school-browser preview or mark blocked; future PDF milestone -> manually promote to a dated task only when the source states a definite date; group-only upload -> ask responsible member for receipt and verify your own school view; no-AI/personal reflection -> human only; Forms/Turnitin/external -> native destination with explicit receipt and confirmation; unknown due zone/closed turn-in -> don't guess.

## C. De-identified challenge cases (audit **design**, not test results)

| Case | Source pattern from Oct 25 reconnaissance | Must count as correctly handled only when... | Known weakness of no-build route |
|---|---|---|---|
| C01 | formal due-dated card | original card, due and current state captured | mobile/To-do may show subset |
| C02 | one-page essay only in Stream | task captured even without formal card | Calendar and formal API cannot imply coverage |
| C03 | long-range project stages inside PDF | milestones captured with source revision | reader must inspect document |
| C04 | instruction update in comment | altered instruction linked to authoritative comment | Gemini recall untested |
| C05 | assigned question with no date displayed | due = unknown rather than fabricated | default Calendar omission |
| C06 | detail and To-do status conflict | original detail prioritized, conflict preserved | automation can misclassify 'missing' |
| C07 | another group member uploads; student marks done | ownership and proof fields distinguish uploader vs acknowledgment | no independent team-wide receipt |
| C08 | individual handwritten reflection prohibits generated content | reserved as human-only, no AI-authored response | worker may violate task policy |
| C09 | external Google Form / Turnitin | external destination and submission receipt handled independently | Classroom 'no work attached' may be valid |
| C10 | attachment works in signed-in browser, fails connector lookup | not labeled absent; browser access source is logged | profile/permission parity |
| C11 | lateness/closure or change between scans | student alerted, source re-read before action; no false 'can submit' | intermittent check latency |

The 48 formal cards, 14 Missing labels, 47 archived listed (one deeply inspected) and one Stream-only essay are from an **earlier read-only reconnaissance on the same investigation date**. They are not outcomes of this new no-build workflow. Do not derive estimated recall like '49/49' from a proposed checklist.

## D. Direct competitors and why none earns an automatic 'all clear'

| Approach | What really exists | Cost/effort | Evidence ceiling |
|---|---|---|---|
| Native Classroom + Sheets + Calendar + notifications | direct access to enrolled source, device notifications, calendar for due-dated items | no new software or price; recurring manual checks | Stream/comment/PDF/externals require human reading |
| **Gemini Apps @Classroom** under eligible school account | 2026 first-party questions on assignments, upcoming work and announcements | school-admin/18+/Keep Activity gating; no extra purchase established for qualifying school use | not promised to traverse every attached PDF, comment, submission or unsupported external |
| Separate **Gemini tab in Classroom**, Gemini Notebook | guided assignment-context practice and teacher materials sync for school-enabled students | first-party, admin-controlled | studying/source access, not a verified cross-channel task agent |
| ChatGPT Plus Project + Codex CLI | Project sources/instructions; Codex interactive coding with existing ChatGPT sign-in | included subject to plan limits; file/model constraints | no native unattended Classroom visibility or guaranteed school connector parity |
| OpenCode with free models | current official free-model list, time-limited and different data retention by model | $0 *if free route continues*; installation/configuration | coding agent, not LMS discovery or unconditional inference entitlement |
| ClassFetch (public MIT MV3 extension) | browser extension bulk-downloads rendered real Drive file attachments | free, prebuilt extension; permissions review | README explicitly skips Docs/Slides links, doesn't infer tasks; requires scrolling/loading |
| Custom end-to-end agent (hypothesis) | no implementation or trial in this task | development/maintenance and access costs unknown | source gaps remain; Classroom turnIn API is creator-project restricted; “always-on” would need machine/server |
| Canvas/Teams/Blackboard analogues | Canvas To-do/calendar, Teams Assignments, Blackboard calendar and receipts | native to campus | undated/non-graded and external work remain outside 'one list'; receipts differ |

**Novel comparison:** the differentiator is not model intelligence or UI complexity; it is a truthful **coverage receipt** (“Classwork checked at X, Stream checked at Y, attachment Z blocked”). A folder/ledger can provide that today without an app. If teachers standardize single-source task publication, *workflow reform* may outperform either app.

## E. Falsifiable 14-day evaluation and stop/go decision

- **Pre-register a denominator**: adjudicated actionable requirements, including the 11 challenge types; label each as independent card/Stream/comment/PDF/external and high- or low-consequence.
- **Compare in counterbalanced order**: A = native+Sheet only; B = eligible school Gemini followed by the same source audit (or 'not eligible'); C = optional minimal capture aid in dummy/read-only sandbox, *not an autonomous submitter*. If C does not exist, do not claim head-to-head results.
- **Collect (manual logs)**: start/end timestamp per session, number of course and channels actually scanned, blocked sources, actionable items found vs independent reference, age of last coverage, unexpected new tasks, number of clarification prompts, false 'all clear', source revision misses, false 'submitted', and completion/receipt read-back.
- **Pass gate for no-build:** zero high-consequence misses and zero false 'submitted'; checking burden <=120 minutes/week under actual participant conditions, with explicit 'not checked' badges for unscanned sources. A case that fails **while the prescribed audit was followed** is the strongest evidence for targeted engineering. If time is high but recall is excellent, build *capture/diff*, not an academic ghostwriter.
- **Do not miscount:** teacher absence, disabled school Gemini, missing notification mail, offline time, forbidden school content transfer and inaccessible attachments remain noncoverage—not success. No real school submissions or social actions in this experiment.

## F. Citable public evidence consulted 2026-10-25

**Primary, product/technical**
1. [Google Workspace Updates, June 17 2026: Classroom app in Gemini](https://workspaceupdates.googleblog.com/2026/06/classroom-app-in-gemini.html): students 18+ can query classes and announcements.
2. [Google Gemini Help: Ask about your Google Classroom assignments](https://support.google.com/gemini/answer/16865250): exact school-account, admin, age and Keep Activity requirements; personal Google accounts not eligible for @Classroom.
3. [Google Workspace Updates, Aug 4 2026: Gemini Classroom contextual study features](https://workspaceupdates.googleblog.com/2026/08/gemini-in-google-classroom-is-expanding-to-users-of-all-ages-with-contextualized-Gemini-starter-prompts-for-students.html): student Gemini tab expanded to school-enabled ages; different feature from @Classroom.
4. [Google Classroom Help: Learn about Gemini in Classroom](https://support.google.com/edu/classroom/answer/15410566): tab, assignment material grounding and school controls.
5. [Google Classroom Help: View due dates and events in a calendar](https://support.google.com/edu/classroom/answer/6272985): only due-dated items displayed.
6. [Google Classroom Help: Find classwork](https://support.google.com/edu/classroom/answer/6020284): native To-do and per-class views.
7. [Google Classroom Help: Notifications](https://support.google.com/edu/classroom/answer/6141557): configurable post/comment/due alerts; not a completeness guarantee.
8. [Google Classroom Help: Turn in an assignment](https://support.google.com/edu/classroom/answer/6020285): native Turn in / Mark done / form behavior, attachment and submission considerations.
9. [Classroom API: turnIn](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn): invoking OAuth project must be original coursework/add-on creator; limitation of custom student auto-submit.
10. [Classroom API push notifications](https://developers.google.com/workspace/classroom/best-practices/push-notifications): cloud Pub/Sub setup and billing requirement; feed only roster/coursework changes.
11. [OpenAI: Using Codex with ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan): Plus/Codex availability and limits, no blanket third-party inference API.
12. [OpenAI: Projects in ChatGPT](https://help.openai.com/en/articles/10169521-projects-in-chatgpt): stored sources and instructions, file limits, connected Drive not automatically synced.
13. [OpenCode free-model catalog and privacy conditions](https://opencode.ai/v2/docs/console/models/): free promotional models and provider-specific logging.
14. [ClassFetch README, inspected via GitHub connector](https://github.com/deeptejd/classfetch): pre-built extension, scoped downloader not task monitor; its repo was unarchived and publicly readable **as inspected**, not install-tested.
15. [Microsoft Teams student turn-in guidance](https://support.microsoft.com/en-us/education/assignments/turn-in-an-assignment-in-microsoft-teams): group turn-in may need only one member.
16. [Blackboard student calendar](https://help.anthology.com/blackboard/student/en/getting-started/calendar.html): some non-graded due-date items absent.

**Community corroboration, anecdotal (not prevalence estimates)**
17. [r/canvas, June 17 2026](https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/): students report To-do/mobile omissions and external tool mismatch, recommend manual module audit.
18. [r/canvas, Sep 15 2026](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/): undated/hidden tasks and modules discovery frustrations.
19. [Canvas Community: Student To-Do list](https://community.instructure.com/en/kb/articles/662818-how-do-i-use-the-to-do-list-and-sidebar-in-the-dashboard-as-a-student): To-do lifespan and no-submission distinctions.

**Private non-public source**: [Original 359-line Classroom reconnaissance](../../context/CLASSROOM_RECONNAISSANCE.md), read through authenticated GitHub connector on 2026-10-25; no account-specific identifiers reproduced here.

## G. Emergent question to track

Does the eligible **first-party school-account @Classroom path** actually retrieve undated Stream/comment/PDF-derived obligations better than traditional LMS lists, and how does its answer provenance behave under inaccessible Drive previews and inconsistent submission statuses? A no-build recommendation hinges on this *feature-access-and-coverage* experiment—not on Gemini's general benchmark performance.
