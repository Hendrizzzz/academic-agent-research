# R51C technology tournament — desktop core + companion mobile

**Investigation date:** 2026-10-25  
**Evidence classes:** primary vendor documentation; inspected public GitHub source/issues; public community anecdotes; private de-identified user reconnaissance; executed synthetic responsive prototype.  
**Privacy:** no teacher names, grades, account identifiers, or school-only URLs are reproduced here.

## Decision frame

The private baseline is not a normal planner problem. Across eight current courses there were 48 formal work cards, but one actionable requirement existed only in Stream, a future project schedule lived in a linked PDF without a matching formal card, and at least one To-do status conflicted with assignment detail. Group work, external Forms/Turnitin, and human participation further break a one-row-per-assignment model. See the private [Classroom reconnaissance](../../context/CLASSROOM_RECONNAISSANCE.md).

The architectural question is therefore: **where should truth gathering happen, and what should the phone be allowed to claim or do?**

## Tournament

Scores below are **ordinal engineering judgments (1 weak–5 strong), not benchmark measurements**. “Coverage fit” means ability to represent multi-source evidence and gaps, not a claim that the implementation already extracts every LMS source.

| Design | Coverage fit | Mobile reach | Zero-new-cash | Maintenance | Truth/receipt fit | Verdict |
|---|---:|---:|---:|---:|---:|---|
| A. Native LMS apps + manual calendar/checklist (no-build) | 2 | 5 | 5 | 5 | 2 | Baseline/control. Lowest maintenance, but the observed hidden Stream/PDF/status-conflict cases can escape a due-date/task-list workflow. |
| B. Reuse **Shiori** | 3 | 4 | 4 | 3 | 2 | Strong shortcut for planner UI: MIT, React/Vite/Zustand, PWA, MV3 extension, Classroom sync, BYO Gemini. Its documented path still centers on Classroom coursework and Supabase/Google OAuth setup; evidence completeness and destination receipts would need new work. |
| C. Tiny MV3 “clip inbox” only | 3 | 1 | 5 | 5 | 3 | Deliberately small. User-invoked capture of a Stream post, assignment, or visible attachment into local evidence is cheap and privacy-friendly, but intervention burden remains high and it does not give approval-anywhere. |
| D. **Local desktop core + MV3 source witness + responsive PWA companion** | **5** | **4** | **5** | **4** | **5** | **Recommended.** Desktop owns SQLite/evidence, adapters, artifact generation and verification. Phone is a thin approval/evidence/receipt console. Private remote access can be Tailscale Serve; no app-store distribution is required. |
| E. Tauri 2 desktop + native Android/iOS | 4 | 5 | 2 | 2 | 4 | Technically attractive single UI codebase, but mobile adds Rust/native toolchains; iOS development requires macOS/Xcode and normal distribution needs the paid Apple Developer Program. Too much first-version surface for a zero-spend student tool. |
| F. Electron desktop + companion web app | 4 | 4 | 5 | 2 | 4 | Familiar JS and excellent desktop ecosystem, but Electron embeds Chromium+Node and has an 8-week major cadence. It adds packaging/update weight without solving mobile itself. |
| G. Radical “approval baton” (no phone dashboard) | 5 | 4 | 5 | 4 | 5 | UX variant of D: phone shows only version-bound decisions, exceptions and receipts; semester overview stays desktop. Worth testing against a conventional responsive dashboard. |

## Primary/implementation evidence checked 2026-10-25

- Google’s Android Classroom help says class cards show only a small upcoming slice, while To-do is divided into Assigned/Missing/Done; students can also review announcements/assignments offline. Native mobile is useful, but a due-date surface is not evidence of exhaustive source coverage: <https://support.google.com/edu/classroom/answer/6020284?co=GENIE.Platform%3DAndroid&hl=en>.
- Classroom student notifications include teacher work/posts and due reminders for unsubmitted work due within 24 hours: <https://support.google.com/edu/classroom/answer/6141557?co=GENIE.Platform%3DAndroid&hl=en>.
- Classroom exposes Announcements with `updateTime`, but push registrations only cover roster changes and CourseWork/StudentSubmission changes; registrations expire after a week and require Cloud Pub/Sub. Google explicitly says to enable billing for the Pub/Sub project. Thus a zero-cash local client should not make correctness depend on push; poll/diff allowed sources instead: <https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements>, <https://developers.google.com/workspace/classroom/best-practices/push-notifications>.
- Generic API submission is a hard limit: `studentSubmissions.turnIn` must be called by the owning student **and** by the Developer Console project whose OAuth client created the corresponding coursework. A student sidecar therefore cannot promise API turn-in for arbitrary teacher-created assignments: <https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn> (same restriction is documented in generated client references).
- **ClassFetch** is a useful “small extension” proof: MIT, plain MV3, no build step, Chrome/Edge/Brave plus Firefox loading. Its README instructs users to open Classroom and scroll until attachments render; Docs/Slides are skipped. Its open issue #8 documents a real multi-account `authuser` 403 failure. Source: <https://github.com/deeptejd/classfetch>, <https://github.com/deeptejd/classfetch/issues/8>.
- **Shiori** is a serious reuse candidate rather than a hypothetical: MIT; React/Vite/Zustand; PWA + MV3 extension; Classroom sync; self-host path needs Supabase and Google OAuth, with optional free Gemini API key. Source: <https://github.com/kaorii-ako/Shiori-v1>.
- **Singularity** demonstrates a different OSS direction: Python CLI archival of Classroom and D2L Brightspace content/announcements to local files, resumable and background-capable, but credential/cookie setup and potentially large downloads make it an archive engine rather than a student decision UI: <https://github.com/amolvenkataraman/singularity>.
- Tauri 2 supports one UI codebase across desktop + Android/iOS, but its prerequisites include Rust, Android Studio/SDK/NDK for Android, and macOS/Xcode/CocoaPods for iOS: <https://v2.tauri.app/start/prerequisites/>. Apple’s standard Developer Program is USD 99/year: <https://developer.apple.com/help/account/membership/program-enrollment/>.
- Electron embeds Chromium and Node for Windows/macOS/Linux and follows an 8-week major release cycle: <https://www.electronjs.org/docs/latest/>, <https://www.electronjs.org/docs/latest/tutorial/electron-versioning>.
- A PWA avoids app-store spend. WebKit supports Home Screen web apps and Web Push on iOS/iPadOS 16.4+, but MDN still marks Background Sync as limited availability; correctness must not depend on background sync: <https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/>, <https://developer.mozilla.org/en-US/docs/Web/API/Background_Synchronization_API>.
- Tailscale Personal is currently $0 for individuals, and **Serve** routes a local service only to devices on the private tailnet with access controls. This is a practical zero-extra-cash way for a phone PWA to reach an on-PC core when the PC is on: <https://tailscale.com/pricing>, <https://tailscale.com/docs/features/tailscale-serve>. Do not use public Funnel for private academic data.

## Community evidence (anecdotal, not representative)

A Sep. 15, 2026 Canvas student described obligations split among syllabus, grades, modules, announcements and email and said the dashboard/To-do did not show everything: <https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/>. An Oct. 6, 2026 professor thread shows the inverse: an adjunct relies on announcements for extra guidance while commenters report students using only Canvas calendar and missing module/announcement context: <https://www.reddit.com/r/Professors/comments/1wz8eqt/announcements/>. These anecdotes align with the private Classroom pattern but do not establish prevalence.

## Executed prototype/test

Artifacts:
- [`R51C_companion_prototype.html`](R51C_companion_prototype.html) — 9,482 bytes, SHA-256 `c5f422e8da8acf18be00f348bac1e54b6651c8d4242d88849cdb2f45c28dc9cb`.
- [`R51C_probe.py`](R51C_probe.py) — Playwright/Chromium responsive assertions, SHA-256 `7398eaaca19b18b41a9126d4473ad5afd8768e038c67f7e6ec5cedab73a9e557`.

Executed locally with system Chromium at **1280×800 desktop** and **390×844 phone**. Both had a 44 px minimum visible button height, retained the unresolved-coverage warning, exposed **no direct Submit control**, and kept submission blocked after “Approve preparation.” Desktop showed navigation + coverage side panels; phone hid them and used a compact bottom bar. Result: `PASS: responsive evidence/approval invariants hold in synthetic desktop + phone viewports`.

This is a **synthetic interaction test**, not a usability study, real device benchmark, LMS login test, or proof of extractor correctness. The first attempt using `file://` was blocked by managed Chromium policy; the final reproducible probe injects the identical HTML with Playwright `set_content`.

## Recommended runtime boundary

1. **Desktop core (local process):** SQLite/event log; source adapters; source/version provenance; artifact workspace; change detector; model-worker adapter. AI providers are late-bound capabilities—do not assume ChatGPT Plus/Gemini consumer subscriptions provide unattended APIs.
2. **Browser witness (MV3):** user-invoked or narrowly scoped observation of signed-in pages when APIs/connectors miss browser-visible evidence. Prefer `activeTab`/optional permissions and record account/source provenance. No autonomous school writes.
3. **Phone PWA:** “Need you,” Evidence, Receipts. Approvals reference an exact evidence/version digest and expire if desktop facts change. No independent LMS scraping; no “all clear” when any expected source is stale/blocked.
4. **Connectivity:** local LAN first; optional Tailscale Serve for private away-from-desk access. If the desktop is off/unreachable, the phone says so rather than serving stale authority.
5. **Submission:** prepare locally; when an LMS API cannot authoritatively perform the teacher-created action, use explicit browser/manual completion and **read back the destination** before claiming submitted.

## Reproducible next test

Replay one de-identified packet containing the 48 formal-card shape plus: Stream-only obligation, PDF-only future milestone, conflicting status, one inaccessible attachment, external form, group uploader asymmetry, and multi-account browser state. Counterbalance A (no-build), B (Shiori), C (clip inbox), D (desktop+PWA) and G (approval baton). Measure missed obligations, false all-clears, wrong “submitted” claims, time to evidence, student interventions, repair minutes, and accessibility/keyboard success. Fault-inject a teacher edit **after a phone approval but before desktop execution**.