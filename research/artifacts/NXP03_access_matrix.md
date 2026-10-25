# NXP03 — Access barrier matrix and interaction prototypes
Investigated 2026-10-25. Research/design hypotheses, **not tested user interfaces**. No live school-account access or writes. Anonymized synthetic scenarios below; none represent a named student.

## Access barriers → failure modes → practical alternatives
| Cohort / context | Evidence or bounded observation | How a desktop/AI agent can fail | Alternative interaction prototype | Acceptance gate (to test, not passed) |
|---|---|---|---|---|
| Metered data / intermittent connection | GSMA 2025: 3.1B in coverage but not using mobile internet; Google Classroom mobile offline lists/announcements and selected downloaded files; 24-hour background refresh when connected [S1, S2] | Always-connected cloud calls, image/PDF re-downloads, unjustified “all clear” | **P1 Wi-Fi Pack:** “Download text + selected files on Wi-Fi”; data-estimate, offline age, download status; never assume unseen updates absent | Under throttling + disconnect, cached list remains readable, download byte budget visible, reconnect makes changed-source disclosure; no accidental upload |
| Phone-only / cramped workspace | Mobile is primary or only access for many LMIC users [S1]; school-age Philippines qualitative study documents device/resource difficulties [S9] | Desktop installers, browser extensions, drag-drop-only upload, tiny tables | **P2 One-card Inbox:** one next action, large “Open original” and “Later” controls, share-sheet “Capture instruction”; no PC required | At 320 CSS px and 200% zoom no lateral scroll/obscured actions; file naming not required to save |
| Blind / low-vision, screen-reader users | Classroom mobile screen readers supported, but a user report describes unlabeled diagrams in professor PDFs [S8, S10]; WCAG 2.2 [S11] | OCR output lacks reading order and source pages; progress/status icons silent; AI confidently invents a chart | **P3 Voice/linear evidence:** task heading → source channel/date → excerpt → uncertainty → single action; support VoiceOver/TalkBack, not chatbot voice as only channel | Entire source/check/receipt sequence reachable by linear screen-reader and keyboard; status announced; ambiguous images explicitly flagged |
| Deaf/signing students | Philippines Deaf-student ethnography describes frozen signed video and no data/devices [S12] | Audio-first “assistant”, low-bandwidth video decimation that destroys sign intelligibility | **P4 Text-first transcript:** captions/transcript with timestamps + downloadable slides; user-selectable visual/video quality, never substitute automatic summaries for sign-language interpretation | Action and changed instructions can be obtained without sound; critical signed-only content has an accessible equivalent or flagged gap |
| Motor disabilities, limited dexterity | WCAG 2.2 requires 24px targets at minimum (exceptions apply), no mandatory dragging; [S11] | Swipe-only controls, long-press, multi-step screenshot workflows, accidental submit | **P5 Tap or keyboard:** single-pointer alternatives; generous 44px preferred action targets; review before external action | Complete all prototype flows using keyboard/switch navigation and one finger; no drag/hold needed |
| Cognitive load / ADHD / dyslexia / language processing | W3C COGA recommends clear purpose, familiar controls, structured content [S13] | Ten-column priority dashboard; constant alarms; “agent confidence = 99%” without evidence | **P2 One-card Inbox** with “What changed / Why it matters / How sure / Next action”; quiet digest; easy-read mode | User identifies deadline change, unscanned source, and owner in ≤3 planned steps; alerts grouped, not repeated |
| Multiple students / shared household device | Philippines qualitative study documents sibling-shared devices [S9]; Sept 2026 parent reports multi-child sign-in confusion [S14] | Cross-account task merges, home-screen grade exposure, wrong-account upload, prior user's cached assignments | **P6 Profile Gate:** student-neutral initials/avatar, explicit account + LMS on each action, optional privacy mode (no preview on lock screen), lock/switch before protected data | Switch A→B→A, including offline: zero task/attachment crossover; credentials never copied/shared; no silent auto-submit |
| Institution-managed device / blocked installs | NYC DOE states app store installs can be disabled on loaned iPads [S15] | “Just install extension/daemon” impossible; push notifications not permitted | **P7 No-install evidence slip:** authenticated LMS app/browser + built-in Notes/calendar, teacher-link clipping if permitted; printable/paper fallback | Works without installing an app, adding browser extensions, or bypassing school policy |
| LMS-specific offline limitations | Canvas Student: enabled per institution and read-only offline [S3]; Schoology Android review-only [S4]; Blackboard downloadable materials exclude offline tests/assignments [S5]; Teams clients require online connectivity [S6] | Generic “offline capable” promise across providers; queued answers assumed turned in | **P8 Receipt ribbon:** states “downloaded / locally edited / ready to send / uploaded / server confirmed”; LMS-specific capability label | In airplane mode no prototype displays “submitted”; on reconnect require source-specific proof |
| Moodle free-tier/site rules and iOS sleep | Moodle App free for student, but school must enable; site free tier has 50 active push-device limit/month; iOS app must be open in foreground to sync [S7, S16] | Budget-free implies reliable notification service or unattended sync | **P9 Sync debt ticket:** per-site “last confirmed sync”, “pending on this device”, “push eligibility unverified” | Force-kill/foreground/back-to-online experiment distinguishes queued vs confirmed, never promises timely push |

## Alternative interaction prototypes (annotated wireflows)

**Prototype A: Wi-Fi Pack (offline-first, phone only)**
```text
[Course A] Source check: 12:40 today • OFFLINE since 12:43
  Announcements  ✓ saved     Comments   ? not downloaded
  Tasks          ✓ saved     PDF rubric ✓ saved (1.8 MB)
  Deadline note: possibly changed since this snapshot
[OPEN LAST SAVED]   [PACK ON WI-FI]   [ASK TEACHER]
```
Notes: readable even without network; question mark means NOT CHECKED, never "nothing there"; Wi-Fi pack estimates size, does not auto-cache another household member's data.

**Prototype B: One-card “evidence not deadline” inbox**
```text
[School profile: Student A] [Privacy mode]
ACTION NEEDED  •  essay mentioned in announcement
  Where: Course A › Stream › post (captured 25 Oct)
  Deliverable: draft essay; deadline NOT STATED
  Coverage: assignment list checked; comment thread not checked
  WHO HANDS IN: unknown    PROOF: none yet
[OPEN ORIGINAL]   [MAKE REMINDER]   [NOT MINE]
```
Notes: a single exception over semester-wide dashboard; link goes to original, synthesized prose isn't taken as teacher authority; easy-read and linear screen-reader order must agree.

**Prototype C: Submission-proof ribbon (prevent false finish)**
```text
Group presentation · My role: presenter
[✓] Slides prepared locally
[?] Group uploader identity unconfirmed
[ ] File submitted to school platform
[ ] Remote acknowledgment/receipt checked
Next safe action: Ask designated uploader / open school task
```
Notes: may be used for verbal, physical, group or external-form tasks; never turns “prepared” into “teacher received.”

**Prototype D: Shared-phone profile/privacy gate**
```text
This phone may be shared.
Student profile: [Student A ▾]    LMS: Classroom
[HIDE TITLES ON LOCK SCREEN] [LOCK LOCAL COPIES]
"Switching to Student B will hide A's tasks and cached files."
[SWITCH PROFILE] [CANCEL]
```
Notes: default notification reads “School task needs review” with no title/grade; cache/account isolation is an implementation and security question, not proved by mockup.

## Platform reality check (vendor-documented, not independently tested)
| Platform | Officially documented offline path | Stop condition |
|---|---|---|
| Google Classroom | Mobile announcements, assignments and predownloaded attachments [S2] | Connection required for new downloads and actual turn-in; cached source may be stale |
| Canvas Student | Enable/sync selected content; read-only offline; school can control feature [S3] | No external tool interaction or verified submission offline |
| Moodle | Course/activity offline features; app free to students [S7] | Mobile access enabled by site; app/sync/platform limits; free-site push limit [S16] |
| Schoology | Android course-material predownload on Wi-Fi [S4] | No offline assignments submissions/discussion posting |
| Blackboard | App downloads supported files for offline study [S5] | Tests, assignments, web links not available in offline content |
| Teams for Education | Mobile Immersive Reader in eligible assignments/posts [S17] | Official client setup says active network required, no offline mode [S6] |

## Source ledger (accessed 2026-10-25)
- [S1] GSMA, *State of Mobile Internet Connectivity 2025* (9 Sep 2025): https://www.gsma.com/newsroom/press-release/gsma-calls-for-renewed-focus-on-closing-the-usage-gap-as-more-than-3-billion-people-remain-offline-despite-available-mobile-internet-services/
- [S2] Google, *Use Google Classroom offline*: https://support.google.com/edu/classroom/answer/11015503
- [S3] Instructure, *Canvas Student Android offline* (updated May 16, 2026): https://community.instructure.com/en/kb/articles/661720-how-do-i-view-course-content-offline-in-the-canvas-app-on-my-android-device
- [S4] PowerSchool, *Schoology Android offline mode*: https://uc.powerschool-docs.com/en/schoology/latest/using-mobile-offline-mode-on-the-schoology-android-app
- [S5] Anthology, *Assessments and grades in Blackboard App*: https://help.anthology.com/blackboard/student/en/blackboard-app/assessments-and-grades-in-blackboard-app.html
- [S6] Microsoft, *Quick start: Set up Teams for Education* (updated Oct 9, 2025): https://learn.microsoft.com/en-gb/microsoftteams/teams-quick-start-edu
- [S7] Moodle, *App offline features*: https://docs.moodle.org/501/en/Moodle_app_offline_features ; *free to students*: https://support.moodle.com/support/solutions/articles/80001074803-is-the-moodle-app-free-to-download-and-use-
- [S8] Google, *Use a screen reader with Classroom for students*: https://support.google.com/edu/classroom/answer/6084551
- [S9] *BMC Public Health* (2026), Philippine child/guardian/educator reports of shared devices and connectivity: https://link.springer.com/article/10.1186/s12889-026-27305-4
- [S10] r/accessibility discussion relaying a blind student screen-reader demonstration (Apr 7, 2026; anecdote): https://www.reddit.com/r/accessibility/comments/1sf2r2p/could_you_imagine_listening_to_that_all_day_asks/
- [S11] W3C, *WCAG 2.2* (Recommendation, republished Dec 12, 2024): https://www.w3.org/TR/WCAG22/
- [S12] *Journal of Deaf Studies and Deaf Education*, Philippines Deaf student ethnography (2025/26): https://academic.oup.com/jdsde/article/31/3/422/8329291
- [S13] W3C, *Making Content Usable for People with Cognitive and Learning Disabilities*: https://www.w3.org/TR/coga-usable/
- [S14] r/nycparents, two-school-account parent report (Sep 9, 2026; anecdote): https://www.reddit.com/r/nycparents/comments/1wbspka/advice_for_managing_2_kids_nyc_email_accounts/
- [S15] NYC Department of Education, *Your DOE-loaned devices*: https://www.schools.nyc.gov/learning/digital-learning/ipads-and-laptops/your-doe-loaned-ipad-or-laptop
- [S16] Moodle, *App limitations*, free-site notification cap of 50 active devices/month (checked Oct 25, 2026): https://support.moodle.com/support/solutions/articles/80000985140-moodle-app-limitations
- [S17] Microsoft, *Immersive Reader on mobile for students*: https://support.microsoft.com/en-us/teams/education/immersive-reader-on-mobile-for-students

Scope limitations: official documents describe capability, not school-specific enablement; small qualitative studies and online posts are not population prevalence estimates. Synthetic designs only; no student recruiting, performance measurement, screen-reader audit, accessibility certification, or live submission test.
