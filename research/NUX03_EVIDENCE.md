# NUX03 evidence, safety analysis, and comparative walkthrough

**Investigation date:** 2026-10-25  
**Scope:** authorized read-only contextual companion for Google Classroom; public research plus de-identified patterns from the private reconnaissance.  
**Important:** No live school account was modified, no submission was attempted, and no human usability study was run. The comparison below is a deterministic cognitive walkthrough over synthetic/de-identified scenarios.

## 1. Evidence that materially changed the recommendation

### Google now covers much of the generic “AI helper” job

Google's current Gemini/Classroom integration weakens the case for building a generic assistant. For eligible school accounts, the Google Classroom connected app in Gemini can retrieve recent assignments, due dates, assignment details and announcements, and can create study plans grounded in Classroom. Classroom itself also has a student Gemini experience that can use an assignment's title, instructions and materials for context-aware help. Eligibility/admin configuration must be tested on the actual school account rather than assumed.

Sources, accessed 2026-10-25:
- Google Gemini Help — “Ask about your Google Classroom assignments, classes & more in Gemini Apps”: https://support.google.com/gemini/answer/16865250
- Google Classroom Help — “Learn about Gemini in Google Classroom”: https://support.google.com/edu/classroom/answer/15410566
- Google Workspace Updates, 2026 rollout: https://workspaceupdates.googleblog.com/2026/06/updates-to-gemini-in-google-classroom.html
- Google Workspace Updates, August 2026 student expansion: https://workspaceupdates.googleblog.com/2026/08/gemini-in-google-classroom-is-expanding-to-users-of-all-ages-with-contextualized-Gemini-starter-prompts-for-students.html

**Consequence:** a new product should not compete on “summarize my assignment” or “what is due?” until Google-native coverage has been falsified on the hard cases.

### Classroom is structurally multi-source

The official Classroom API separates CourseWork, CourseWorkMaterials, Announcements and StudentSubmissions. CourseWork includes description, materials, due date/time and update time; Announcements and Materials are separate stream-item resources. The published primary resource list does not expose a general class/private-comment resource. The private reconnaissance found meaningful requirements/updates in Stream posts, comments and linked files as well as formal cards.

Sources:
- API structure: https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure
- CourseWork: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork
- Announcements: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements
- CourseWorkMaterials: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWorkMaterials
- Private baseline: ../context/CLASSROOM_RECONNAISSANCE.md

**Consequence:** use the API as primary evidence, but represent visible page-only sources as coverage gaps when they cannot be read. Never turn “not observed” into “does not exist.”

### Push is not a completeness signal

Classroom push notifications document roster changes and course-work/student-submission changes. They do not document a complete notification feed for announcement text, materials, comments or linked-file content. Registrations expire after one week and use Cloud Pub/Sub.

Source: https://developers.google.com/workspace/classroom/best-practices/push-notifications

**Consequence:** for a zero-extra-cash prototype, push is optional optimization rather than the truth layer. Foreground refresh or low-frequency scans still need source-coverage receipts.

### The browser side panel is a native fit

Chrome's Side Panel API provides persistent companion UI alongside a webpage and can be enabled only on selected sites. Content scripts can read the page DOM while running in an isolated world. Chrome's extension-security guidance recommends minimal permissions and treating content-script/page data as untrusted.

Sources:
- Side Panel API: https://developer.chrome.com/docs/extensions/reference/api/sidePanel
- Content scripts: https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts
- Extension security: https://developer.chrome.com/docs/extensions/develop/security-privacy/stay-secure
- Chrome Web Store user-data policy: https://developer.chrome.com/docs/webstore/user_data

## 2. Open-source implementation checks

### LintLearn

Repository: https://github.com/lintware/LintLearn  
README inspected 2026-10-25.

LintLearn is a Chrome Manifest V3 side-panel companion for Canvas and Blackboard. Its README documents LMS API adapters, announcement/file extraction, browser-local storage, an in-page bubble, and a privacy mode that can point at a user-controlled OpenAI-compatible endpoint. It uses the user's active LMS session for client-side tools. This validates the *form factor* and adapter approach, not Classroom support or NUX03's provenance model.

### BetterCampus

Repository: https://github.com/NiharP43/BetterCampus  
README inspected 2026-10-25.

BetterCampus is a local-first Canvas desktop workspace plus companion extension/rail. Its README explicitly describes a source trail, uncertainty flags, a loopback-only local bridge with pairing, and explicit review before submission. It is architecturally close to a provenance-first assistant, but live AI requires an OpenAI API key and its current personal Canvas connection uses an access token, so it is not a zero-extra-cash drop-in for this user.

### ClassFetch

Repository: https://github.com/DeeptejD/ClassFetch  
Manifest inspected 2026-10-25.

ClassFetch's Manifest V3 configuration uses an active-tab/download permission set and injects content scripts only on `https://classroom.google.com/*`. Its purpose is bulk file download, not requirement reasoning. It is useful evidence that a narrow Classroom content-script integration is practical.

## 3. Proposed interaction model: “Evidence Lens,” not dashboard

The extension should be available only on Classroom and remain collapsed by default. On an assignment, material or Stream page it shows four compact rows:

1. **What this page requires** — one-sentence normalized requirement with source chips.
2. **Newer context** — newer announcement/comment/material that may supersede or clarify it.
3. **Dependencies** — milestone chain, prerequisite approval, group ownership, external destination.
4. **Confidence / unknowns** — contradictory status, inaccessible attachment, missing deadline or stale scan.

Only three conditions justify proactive interruption: a high-confidence hidden obligation; newer evidence that changes the task; or a contradiction/coverage failure. Everything else stays behind a quiet badge.

Every claim gets “open exact source.” Never show “done,” “safe to ignore,” or “submitted” without authoritative receipt evidence. NUX03 is read-only.

## 4. Interaction safety analysis

**Permission boundary.** Prefer `sidePanel`, `storage`, and a Classroom-specific host permission (or `activeTab` for explicit capture). Do not request browsing-history or all-sites access.

**Credential boundary.** Keep Classroom OAuth credentials/tokens out of the content script. Page-derived text is untrusted input; privileged fetches and durable storage belong in the service worker or local backend.

**Prompt-injection boundary.** Teacher/student page text, linked documents and external sites are evidence, not agent instructions. Normalize observations into typed fields—source, timestamp, task ID, clause, confidence—before model use. Never let DOM text choose arbitrary privileged URLs or extension actions.

**Action boundary.** Turning in, editing, commenting, emailing or performing an external form action is out of scope. Any later write capability must be separately permissioned, require explicit approval for the exact action, and read the destination back afterward.

**Truth boundary.** The UI must distinguish `checked`, `not checked`, `unavailable`, `stale` and `conflicting`. A quiet side panel is dangerous if “no warning” can mean “parser/source failed.”

## 5. Comparative task-completion walkthrough

This is a **simulated cognitive walkthrough, not measured human performance**. An “operation” is a scripted navigation or source-opening step.

| Seed scenario | Native Classroom path | Evidence Lens path | Native ops | Lens ops | Failure targeted |
|---|---|---|---:|---:|---|
| Stream-only one-page essay, not a formal assignment | enter course → Stream → scan posts → open relevant post | current context shows “untracked Stream obligation” → open exact post | 4 | 2 | assuming To-do/Classwork is exhaustive |
| Project PDF contains future milestones not represented as cards | open Classwork → material → PDF → scan timeline → return to task | panel shows extracted milestone chain → open PDF to verify | 5 | 2 | forgetting dependencies hidden in attachments |
| To-do preview disagrees with assignment-detail status | open To-do → item → compare detail → decide authority | panel flags both observations → open detail source | 4 | 2 | false “missing” or false “done” |
| Group task where one member uploads a shared file | open assignment → inspect own state → inspect instructions/comment → infer mechanics | panel separates team artifact evidence from personal receipt → open source | 4 | 2 | treating team upload as individual receipt |

**Total scripted operations: 17 native vs 8 Lens.** This analytical count does not establish faster human completion, higher accuracy or lower cognitive load.

Design-transfer evidence, not Classroom outcome evidence:
- “From Tabs to Structures: Understanding and Supporting Web Page Management,” CHI 2026, reports tab/page-management overload and tests structured alternatives in knowledge-work browsing: https://doi.org/10.1145/3772318.3791979
- “INLAY: Preemptive, In-Context Intelligence for Casual Web Browsing,” CHI 2026, studies proactive in-context cues during browsing; its preliminary study is not an LMS study: https://www.microsoft.com/en-us/research/publication/inlay-preemptive-in-context-intelligence-for-casual-web-browsing/

## 6. Falsifiable comparative study

Run a counterbalanced within-subject test with **12–20 consenting students** using a synthetic Classroom-like fixture, not live coursework.

Conditions:
- **A — Native:** Classwork/Stream/To-do only.
- **B — Lens:** same fixture plus Evidence Lens.
- **C — No-build:** eligible Gemini/Classroom flow, if the test account is actually eligible.

Use the four seeded patterns above plus neutral controls with no hidden issue. Primary outcomes: obligation recall; wrong-complete judgment; exact-source verification success; navigation count; time-on-task; and unnecessary Lens openings/alerts. Secondary outcomes: perceived effort, trust calibration and “would you leave this enabled?”

**Reject the extension** if native/Gemini reaches equivalent obligation/conflict recall with equal or lower effort, if Lens false alarms materially increase distraction, or if provenance cannot be traced back to exact source evidence.

## 7. Prototype

Open `../prototypes/NUX03-context-lens.html` locally. It is a dependency-free synthetic mock with three scenario buttons: hidden Stream obligation, PDF milestone chain and status conflict. It intentionally contains no real course names, grades, URLs, teacher identities or school data.
