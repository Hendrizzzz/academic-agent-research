# NXP02 — Shadow-test protocol and event fixtures

**Designed 2026-10-25. NOT EXECUTED.** No school-account writes, teacher contacts, interviews, installations, observed test results, or submissions. Cases are synthetic except where labeled as a de-identified pattern from [private reconnaissance](../context/CLASSROOM_RECONNAISSANCE.md).

**Competitors.** A = no-build native LMS notifications/calendar plus daily manual Stream/attachment check; B = limited read-only LMS API and user-triggered browser clipper with local versioned receipts; C = proposed broad agent using the same authorized sources. Hold source permissions equal, report what each couldn't inspect.

| ID | Communication event | Required answer / oracle |
|---|---|---|
| F01 | Teacher schedules a draft then publishes | Do not show an inaccessible draft as a student duty; distinguish scheduled vs actually published |
| F02 | Teacher reuses previous term's assignment with old due date in PDF | New audience/identity; flag inherited dates for verification |
| F03 | Canvas imports announcement without new-post alert | Source poll/manual review detects it; no presumed notification |
| F04 | Teacher edits old announcement silently (still shown at original chronology) | Show clause before/after, source and detected time |
| F05 | New comment reverses group presentation order | Surface change without assuming the student's group |
| F06 | Attached PDF updates a milestone but parent card unchanged | Change belongs to document version; check impact on task |
| F07 | Stream-only essay (private seed pattern) | Create actionable non-card item with explicit provenance |
| F08 | PDF and newer announcement disagree on a deadline | Show unresolved conflict; don't arbitrarily choose newest |
| F09 | Canvas individual due-date override differs from section date | Correct effective date for authorized learner; retain general date |
| F10 | Schoology pins an old update or Classroom moves it up | Change visual priority without inventing a new post |
| F11 | Instructor instructs email-only submission | Correct channel/receipt; cannot mark LMS turned-in |
| F12 | Student says teacher orally changed requirement | Flag student-reported, not verified; request clarification only if consequential |
| F13 | Teammate uploads group file, others acknowledge | Track uploader, acknowledgement and per-learner submission separately |
| F14 | Drive API denies access but browser preview shows file | Label partial coverage, not empty folder or no instructions |
| F15 | Previously seen task withdrawn or closed | Preserve prior evidence and effective state; not automatically completed |
| F16 | To-do says not turned in but detail says graded (private seed pattern) | Highlight disagreement with detail as stronger evidence, no silent rewrite |

**Minimal event schema:** per-source ID/link (private when appropriate); teacher/learner actor classification; course; source kind; observed audience; publish/update/first-seen/effective times, each nullable; source hash/version; old/new clauses and evidence span; notification observation (unknown/seen), severity, applicable student/section/group, supersedes/conflicts, permission/coverage status, submission receipt.

**Pre-registered scoring.** Blind assess 16 fixtures and then seven days of consented read-only school examples, judging *material requirement changes*, not URLs found. Record critical-change recall, false all-clear counts (especially blocked sources), wrong effective deadlines, unsupported certainty, submission-status errors, discovery latency and student review minutes. A viable B/C must improve recall over A **without any known blocked-source false all-clears** and with reduced user maintenance; otherwise remain no-build. Run teacher review only with voluntary participation and redacted synthetic data. These are proposed decision criteria, **not achieved metrics**.

**Feasibility gates:** permissions and school policy for each platform, local source retention, mobile web access, notification differences, comment visibility, attachment versioning, and whether account-specific overrides are exposed to a student. Do not infer ChatGPT Plus or consumer Gemini subscription provides API credentials or unattended access.
