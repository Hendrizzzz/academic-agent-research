# R49E evidence matrix — first-run onboarding and permissions

**Checked:** 2026-10-25 (Asia/Manila)  
**Scope:** independent E investigation. No sibling result reports were used. Private student evidence is summarized only at pattern level.

## Claim / source / timestamp

| Claim | Source checked 2026-10-25 | Evidence type | Product implication |
|---|---|---|---|
| The private baseline cannot be represented by one “connected/synced” state: formal Classwork, Stream-only obligations, linked-file milestones, comments, group handoffs, and conflicting To-do/detail status all occurred; a Drive connector also failed on some browser-visible Classroom files. | [`context/CLASSROOM_RECONNAISSANCE.md`](../../context/CLASSROOM_RECONNAISSANCE.md) | Private direct observation, one student/account | First-run must surface per-source coverage and discrepancy, not imply completeness. |
| Classroom exposes narrow read scopes for courses, the student’s coursework/submission state, announcements, and classwork materials. Google explicitly recommends the narrowest scopes needed. | [Classroom API authorization/scopes](https://developers.google.com/workspace/classroom/guides/auth) | Primary vendor documentation | A read-only sync bundle is technically available without roster/profile-email/write scopes. |
| Generic student-side API auto-submit is not generally available for ordinary teacher-created work: modifying a student submission and `turnIn` require the developer project associated with the corresponding coursework, with add-on exceptions. | [Manage CourseWork](https://developers.google.com/workspace/classroom/guides/manage-coursework); [`turnIn`](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn); [FAQ/add-on exception](https://developers.google.com/workspace/classroom/support/faq) | Primary vendor documentation | Do not request write scope or promise autonomous submission at onboarding. Treat submission as browser-assisted/user-approved unless the work is legitimately associated with the project/add-on. |
| Google desktop OAuth should use the system browser and PKCE. Installed apps cannot use incremental authorization. Workspace admin policy can block scopes. | [OAuth 2.0 for Desktop Apps](https://developers.google.com/identity/protocols/oauth2/native-app) | Primary vendor documentation | “Ask one scope at a time later” is not a valid installed-app design. Stage by capability layer instead: browser proof first, then one minimal read bundle. |
| An external Google OAuth app left in Testing gets refresh tokens that expire after seven days unless only basic identity scopes are requested. | [Using OAuth 2.0 to Access Google APIs](https://developers.google.com/identity/protocols/oauth2) | Primary vendor documentation | A semester-long background agent cannot rely on a permanently unverified Testing client; onboarding needs production verification or a browser-only fallback. |
| Chromium `activeTab` grants temporary access to the current tab after user invocation and avoids an install warning; Chrome recommends limited/optional permissions. Brave supports nearly all Chromium-compatible extensions. | [Chrome extension privacy guidance](https://developer.chrome.com/docs/extensions/develop/security-privacy/user-privacy); [Brave extension support](https://support.brave.com/hc/en-us/articles/360017909112-How-can-I-add-extensions-to-Brave) | Primary vendor documentation | A low-friction “inspect this tab” first step is feasible before OAuth. It is a capture mechanism, not proof of exhaustive LMS coverage. |
| Users are more than twice as likely to deny unexpected permission requests; explanations roughly halved denial rate in a 30-day, 1,719-person, 10-country Android permissions study. | Cao et al., USENIX Security 2021, [study page](https://www.usenix.org/conference/usenixsecurity21/presentation/cao-weicheng) | Peer-reviewed empirical study; adjacent mobile-permission domain | Ask after the user sees the concrete benefit and explain exactly why the next grant is needed. Do not treat this as direct evidence for student LMS onboarding. |
| Eligible open-source apps can use Sign in with ChatGPT so Plus/Pro users can power eligible AI requests without providing an API key. OpenAI says access/refresh/ID tokens belong in protected local/self-hosted runtime storage, not browser storage. | [SIWC quickstart](https://developers.openai.com/siwc/quickstart); [accounts/sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions) | Primary vendor documentation, current preview | Defer AI sign-in until first AI use; do not ask the student to paste an OpenAI API key. For this private project, eligibility is not guaranteed: docs say plan usage is available to all open-source partners and selected private clients. |
| Google currently has two similarly named student Gemini/Classroom experiences with different eligibility. The Classroom Gemini tab is available to students of all ages when enabled by admins; the Gemini Apps Classroom connected app requires 18+, a school/work account, admin enablement, Keep Activity, and is English-only. | [Aug. 4, 2026 Classroom Gemini-tab update](https://workspaceupdates.googleblog.com/2026/08/gemini-in-google-classroom-is-expanding-to-users-of-all-ages-with-contextualized-Gemini-starter-prompts-for-students.html); [Gemini Apps @Classroom help](https://support.google.com/gemini/answer/16865250) | Primary vendor documentation | Onboarding must detect/describe the exact mode; “Connect Gemini” is materially ambiguous. Native Gemini is a serious no-build baseline, not proof of exhaustive task discovery. |
| Canvas OAuth developer keys are issued/controlled by institution/root-account administrators; Microsoft Graph Education assignment permissions require admin consent. | [Canvas Developer Keys](https://developerdocs.instructure.com/services/canvas/oauth2/file.developer_keys); [Microsoft Education overview](https://learn.microsoft.com/en-us/graph/api/resources/education-overview?view=graph-rest-1.0); [Graph permission reference](https://learn.microsoft.com/en-us/graph/permissions-reference) | Primary vendor documentation | A universal student-controlled “connect any LMS” OAuth wizard is not realistic. Each adapter needs `available / admin-blocked / browser-only / manual` states. |
| Moodle web services are also site-configurable: admins enable protocols/services. | [Moodle web services documentation](https://docs.moodle.org/500/en/How_to_enable_web_services_for_ordinary_users) | Primary platform documentation | Cross-LMS onboarding must describe capability availability rather than assume API parity. |

## Open-source implementation checks

### ClassFetch — useful proof of the browser-capture idea, and its limit

Repository: [`deeptejd/classfetch`](https://github.com/deeptejd/classfetch), MIT. I inspected `README.md`, `manifest.json`, and `scripts/content.js` through GitHub on 2026-10-25.

* Its MV3 manifest requests `activeTab` + `downloads`.
* The content script scrapes rendered `drive.google.com/file/d/...` anchors from Classroom.
* Its README explicitly tells the user to **open a Classroom post/Stream and scroll so attachments load**; Docs/Slides-style links are skipped.

This is practical evidence that a thin extension can exploit the already-authenticated browser session without asking for the Classroom API. It is also negative evidence: a successful page capture does not establish navigation completeness. The onboarding receipt therefore needs “unvisited/unknown” states.

### ScholarSync — false-success risk found by code inspection

Repository: [`SgAtjiit/ScholarSync`](https://github.com/SgAtjiit/ScholarSync), ISC. I inspected the current `Readme.md`, `server/controllers/classroomController.js`, routes, and Classroom service through GitHub on 2026-10-25.

The README describes “Automated Drive Submit” as uploading a PDF and turning in coursework, and its API table says `/api/classroom/submit` “turns in coursework.” Its setup asks for `classroom.coursework.me`.

However, the current `submitToClassroom` controller path I inspected:
1. generates a PDF;
2. creates/fetches Drive folders;
3. uploads the file;
4. attempts to make the file globally readable;
5. constructs a Classroom link;
6. sets the **local MongoDB assignment status to `submitted`**; and
7. returns the Drive/Classroom links.

I found no `studentSubmissions.turnIn` call in that path. This is consistent with Google’s documented restriction for teacher-created coursework and is a concrete counterexample to equating “uploaded/prepared” with “submitted.” It also shows why post-action receipts must read the authoritative destination state rather than trust a local status transition.

This was source inspection, not a live execution against a Classroom account.

## Prototype and executed falsification

Artifacts:
* [`R49E_proof_first_onboarding.html`](R49E_proof_first_onboarding.html) — self-contained clickable prototype, no external network/assets.
* [`R49E_coverage_probe.py`](R49E_coverage_probe.py) — authored synthetic state-machine probe.
* [`R49E_coverage_probe_output.txt`](R49E_coverage_probe_output.txt) — captured run output.

The probe exercised eight states:
`activeTab_partial`, `api_only`, `hybrid_blocked_attachment`, `fully_checked_synthetic`, `wrong_brave_profile`, `admin_blocks_oauth`, `stale_token`, and `todo_detail_conflict`.

Executed result on 2026-10-25: **8/8 invariants passed**. Unknown/blocked evidence never yields a complete state; account mismatch yields `ACCOUNT_MISMATCH`; an authoritative-source conflict yields `RECONCILE`; only the fully checked synthetic fixture yields `VERIFIED_FOR_CHECKED_SOURCES`. The code deliberately has no `ALL_CLEAR` verdict.

What this falsifies: a UI/state implementation that silently upgrades partial access into a complete state.

What it does **not** falsify: whether students understand the receipt, whether active-tab capture improves recall in real use, whether course-set matching reliably detects the wrong profile, or whether the extra step causes abandonment.

## Proposed discriminating test

Counterbalance two first-run flows on the same anonymized/synthetic mixed-source course fixtures:

* **OAuth-first:** request the minimal Classroom read bundle, then show the dashboard.
* **Proof-first:** user-invoked browser scan → coverage receipt/account match → optional read OAuth.

Record time-to-first-use, successful account match, permission comprehension, abandonment, source surfaces the participant believes are covered, consequential hidden-task misses, and recovery from injected admin-block/token-expiry/profile-mismatch cases. The recommendation loses if proof-first is slower without improving account correctness/coverage understanding/miss rate, or if normal student navigation leaves enough consequential evidence uncaptured that the browser preflight adds no useful signal.

## Anomalies / uncertainty

* Google’s API has a read/write scope whose human-readable description can sound broader than the actual developer-project restriction on submission modification. Scope text alone is not a capability guarantee.
* Google desktop OAuth does not support incremental authorization, so “progressive permissions” must mean progressively enabling **capabilities**, not repeatedly extending one installed-app grant.
* Native Gemini features changed materially during 2026; “Gemini in Classroom” and “Classroom connected app in Gemini Apps” are easy to conflate.
* The private baseline is one student and should not be generalized; its value here is as a failure fixture.
* SIWC is current/preview-era capability and private-client availability may differ from open-source availability.