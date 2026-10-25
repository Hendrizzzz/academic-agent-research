# R09C evidence ledger and technology tournament

**Investigation date:** 2026-10-25  
**Scope:** external forms, Turnitin, LTI/external tools, group handoffs, and submission-status truth.  
**Evidence classes:** primary vendor/specification, inspected open-source code, community anecdote, private observed baseline, and executed offline prototype. No school submission, social interaction, paid service, or unauthorized write was performed.

## Evidence ledger

| Claim | Source checked 2026-10-25 | Evidence class / boundary |
|---|---|---|
| A generic student app cannot use Google Classroom's `studentSubmissions.turnIn` on arbitrary teacher-created coursework. The request must come from the developer project that created the coursework or relevant add-on attachment. | [Google Classroom `turnIn`](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn), [Manage CourseWork](https://developers.google.com/workspace/classroom/guides/manage-coursework) | Primary. This defeats “one student OAuth token submits all Classroom work.” |
| The same creator-project restriction applies to `modifyAttachments`; Form attachments are explicitly unsupported by that method. | [Google Classroom `modifyAttachments`](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/modifyAttachments) | Primary. |
| A Classroom quiz backed by one Google Form can switch to Turned in after the student submits the form, but this is a specific host integration, not a generic linked-form guarantee. | [Classroom: Turn in an assignment](https://support.google.com/edu/classroom/answer/6020285) | Primary. |
| Google Forms response-copy email is configurable, not universal, and Google warns expected copies can be lost to spam/counter-abuse measures. | [Google Forms: View & manage form responses](https://support.google.com/docs/answer/139706/view-and-manage-form-responses) | Primary. Receipt absence alone cannot prove non-submission. |
| Turnitin Standard tells students to wait for completion, then save the digital receipt and submission ID as proof. | [Turnitin: Submitting to a Standard assignment](https://guides.turnitin.com/hc/en-us/articles/22049882775821-Submitting-to-a-Standard-assignment), [Understanding the Standard Assignment](https://guides.turnitin.com/hc/en-us/articles/38265013496589--Student-Understanding-the-Standard-Assignment) | Primary. Strong provider-side proof surface. |
| Turnitin direct-submission links require name/email, EULA acceptance, and a human check; after Submit, success is not confirmed immediately and the user must wait for processing email. | [Turnitin: Uploading a file via direct submission](https://guides.turnitin.com/hc/en-us/articles/22050450016653-Uploading-a-file-via-direct-submission) | Primary. Makes blind autonomous final-submit brittle and sometimes impossible. |
| Official Turnitin Core API access is tenant/institution driven: API keys are created in an administrator area and are unique to the institution/integration. | [Turnitin: Custom API scope creation](https://guides.turnitin.com/hc/en-us/articles/24604061232909-Custom-API-scope-creation), [Turnitin Core API overview](https://developers.turnitin.com/turnitin-core-api/information-for-ithenticate-integrators) | Primary. Not a zero-admin student API. |
| Turnitin fixed a Standard Assignment digital-receipt delivery bug on 2026-05-26 and a Classic receipt-download issue on 2026-03-03. | [Turnitin 2026 release notes](https://guides.turnitin.com/hc/en-us/articles/27251688507533-Turnitin-release-notes) | Primary negative evidence: even native proof channels can fail transiently. |
| Canvas explicitly models External Tool assignments and LTI tools can return submissions/scores when configured. | [Canvas external tools](https://oauth.instructure.com/doc/api/file.assignment_tools.html), [Canvas Student iOS guide](https://community.canvaslms.com/html/assets/Canvas_Student_iOS_Guide.pdf) | Primary. Host truth depends on tool/configuration. |
| LTI Advantage offers Assignment and Grade Services and Deep Linking, but it is a platform↔tool integration standard, not a universal student-side submission endpoint. | [1EdTech LTI](https://www.1edtech.org/standards/lti) | Primary/specification. |
| Blackboard exposes a confirmation number, downloadable receipt, timestamp and attempt metadata after submission. | [Blackboard submission receipts](https://help.anthology.com/blackboard/student/en/original-course-view/assignments/submission-receipts.html) | Primary; useful model for a cross-platform proof ledger. |
| Teams group assignments explicitly allow one group member to turn in for the group, while also representing late/not-turned-in/undo states. | [Microsoft Teams: Turn in an assignment](https://support.microsoft.com/en-us/education/assignments/turn-in-an-assignment-in-microsoft-teams) | Primary. Confirms that “who uploaded?” and “is this member complete?” are separate facts. |
| Dynamic success/wait/error status must be exposed programmatically to assistive technology. | [WCAG 2.2 Understanding 4.1.3](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html), [W3C success-feedback technique](https://www.w3.org/WAI/WCAG21/Techniques/general/G199) | Primary accessibility guidance. |
| The private baseline includes a linked Form with no Classroom attachment, one-uploader group work, a Turnitin handoff announced outside formal Classwork, and contradictory host status. | [Private reconnaissance](../../context/CLASSROOM_RECONNAISSANCE.md) | Direct observation of one account on 2026-10-25; not generalizable. |
| A 2026 Reddit report describes Canvas showing Missing after a student believed a file was submitted; another reports Classroom Turned-in while the Form had no response. | [Canvas anecdote](https://www.reddit.com/r/canvas/comments/1wntjk8/canvas_assignment_missing_but_i_submitted_it/), [Forms/Classroom anecdote](https://www.reddit.com/r/GoogleForms/comments/1wnduyq/students_quiz_submission_missing/) | Community anecdote only; useful as failure hypotheses, not prevalence evidence. |
| A 2026 Turnitin Reddit report describes a student unable to prove a claimed submission after failing to retain the receipt. | [Turnitin anecdote](https://www.reddit.com/r/curtin/comments/1u25h25/curtin_turnitin_glitch/) | Community anecdote only. |

## Open-source inspection

### Candidate to reuse: `Gabriel-Cintron/task-sync`

Repository: <https://github.com/Gabriel-Cintron/task-sync> (MIT; version 0.1.5 inspected).

The project already provides a local Electron/TypeScript UI+CLI, read-only Canvas and Google Classroom adapters, SQLite source/audit state, deterministic dry-run/apply behavior, and an optional/disable-able OpenAI enrichment path. Its 2026-09-21 security review reports 46 unit/integration tests and five packaged Electron smoke tests, while explicitly stating that no live school account was used. Recent commits were present in September 2026. This is the strongest reuse base found because its source adapters are deliberately read-only and it does **not** auto-complete missing LMS items.

Useful files: [README](https://github.com/Gabriel-Cintron/task-sync/blob/main/README.md), [security review](https://github.com/Gabriel-Cintron/task-sync/blob/main/docs/SECURITY-REVIEW.md), [MIT license](https://github.com/Gabriel-Cintron/task-sync/blob/main/LICENSE).

### Negative comparator: `DEVLlN/canvas-todoist-sync`

Repository: <https://github.com/DEVLlN/canvas-todoist-sync>. Its inspected `sync.py` treats a future assignment disappearing from the Canvas ICS feed as “likely submitted” and then closes the Todoist task. That is precisely the inference R09C should reject: feed disappearance is not a provider receipt. The repository's recent 2026 commits also include unrelated “physics toolkit sales page” changes, increasing maintenance/trust uncertainty. Its README says MIT, but no `LICENSE` file existed at the inspected path.

### Other alternatives inspected

- <https://github.com/daaniiieel/homie>: cron/CLI sync from Google Classroom/KRÉTA to Todoist; last inspected commits were from 2020. Useful precedent, weak maintenance signal.
- <https://github.com/Dmoriarty761/Google-Classroom-Assignment-Tracker-Apps-Script-API>: teacher/admin Apps Script → Sheets tracker, last inspected commits Dec 2024; wrong user role for a student product but a credible no/low-build pattern.
- `edieyelovesye/GoogleClassroomAssignmentTracker`: repository was empty when inspected; not reusable.

## Six-design tournament

| Design | UX | Zero-extra-cash feasibility | Maintenance / portability | Status truth | Decision |
|---|---|---|---|---|---|
| **1. No-build: native LMS + bookmarks + save provider receipts** | Familiar; highest manual burden | Excellent | Excellent | Good when student remembers to verify every destination; poor hidden-task coverage | Keep as baseline/control |
| **2. Reuse `task-sync` + receipt/handoff layer** | One local task view; reuse existing adapters | Good with LLM enrichment disabled | Good; MIT, recent, cross-platform Electron | Strong if new receipt contract is added | **Best near-term foundation** |
| **3. Deliberately small browser companion** for Forms/Turnitin/external-tool links | “Finish here” from current LMS; low cognitive load | Good | Medium: DOM/provider changes | Strong only when it records provider/host proof, not click events | **Best MVP surface** |
| **4. Local hybrid: desktop/localhost core + browser companion** | Richest, can preserve projects/sources and guide handoffs | Good; computer must be on | Medium-high engineering burden; adaptable across LMSs | Strongest student-owned architecture | Best eventual product if MVP validates need |
| **5. Institutional LTI/Classroom add-on/Turnitin API integration** | Seamless native host UX | Poor for individual student: admin/license/configuration required | Good once institution maintains it, poor portability between schools | Potentially excellent via host passback | Best institutional alternative, not current default |
| **6. Fully autonomous browser auto-submitter** | Lowest clicks when it works | Nominally free | Worst: UI drift, CAPTCHA/EULA, account/session ambiguity | Dangerous without independent receipts | **Reject as default** |

The tournament separates *preparing work* from *proving delivery*. The student-facing assistant may still prepare files autonomously, but final delivery is a routed handoff whose completion state is evidence-based.

## Proposed receipt contract

Minimum states: `action_required`, `handoff_open`, `provisional`, `verified`, `conflict`, `blocked_wrong_account`.

Minimum evidence fields: task/source ID; destination/method; expected and observed account principal (or local pseudonymous binding); uploader role (self/teammate/unknown); source revision; artifact filename + hash; provider receipt/submission ID if exposed; provider/host timestamp; host status; last verification time; evidence URL/local receipt reference.

Rules:

1. Never convert a click, redirect, local file, calendar/feed disappearance, or “I think I submitted” into `verified`.
2. Prefer provider/host receipts and server-visible state. Preserve disagreement rather than silently choosing a green check.
3. Turnitin direct-submission remains provisional until its documented processing confirmation arrives.
4. For one-uploader group work, track team artifact proof separately from any per-member acknowledgement required by the host/instructor.
5. A principal/account mismatch blocks completion even if the page otherwise looks successful.
6. Success/provisional/error changes must be accessible status messages, not color-only indicators.

## Executed offline probe

Artifact: [`R09C_handoff_probe.py`](R09C_handoff_probe.py)

Command:

```bash
python results/artifacts/R09C_handoff_probe.py
```

Observed locally on 2026-10-25:

```text
PASS 14/14 synthetic handoff cases
```

Cases cover native LMS complete/incomplete, Turnitin Standard receipt/dashboard, Turnitin direct click-vs-processed confirmation, native-vs-linked Forms, group upload + pending member acknowledgement, wrong-account blocking, and LTI host passback/no-passback. This verifies only the state-machine contract; it is **not** a live-platform test.

## Reproducible next test

Use teacher-owned/disposable courses and synthetic files only. Build a fixture set spanning: native LMS upload, native Classroom Form quiz, generic linked Form, Turnitin Standard/direct submission where an authorized test tenant exists, one-uploader group work, and LTI external-tool passback. Freeze expected outcomes from provider receipts and instructor-side records.

Compare three workflows on identical fixtures: (A) no-build manual verification, (B) small browser companion + local receipt ledger, (C) local hybrid + companion. Measure false `verified` outcomes (hard failure), missed obligations, time-to-authoritative-proof, manual interventions, wrong-account catches, stale/conflicting-state catches, and accessibility of status changes. Inject dropped email receipts, stale host summaries, closed assignments, absent due dates, resubmissions, and account switching.

**Disproof:** abandon the receipt/handoff layer if, on the same authorized fixtures and a multi-week shadow run, native/no-build status yields the same zero false-verification and obligation coverage with lower student burden; or if supported student-level APIs become available across the actual destinations and provide immediate authoritative read-back without institution-specific licensing/admin setup.

## What we didn't ask

- How often students are signed into the wrong Google/Microsoft/Turnitin identity when following LMS links.
- Whether a compact local receipt hash + provider ID is enough for disputes, avoiding storage of full receipts containing personal data.
- How one-uploader group proof should propagate when the LMS itself does not expose group membership or per-member acknowledgement.
- Whether mobile handoffs and browser extensions can provide the same receipt capture without accessibility regressions.
- Which institutions already enable native Turnitin/LTI passback; those courses may not need any browser-side receipt logic at all.
