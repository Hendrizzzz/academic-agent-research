# NXP03 — Falsifiable access study / anonymized test fixtures
Investigated 2026-10-25. **Protocol only. No study participants, application execution, or passing results claimed.** Zero-extra-cash, authorized/read-only, no real school-account modification.

## Comparing genuine alternatives
- **N0: No-build**: native LMS app on existing phone; Wi-Fi offline download where supported; built-in phone Notes/Calendar/alarms; one daily two-minute announcement + classwork + comments + files check; explicit link/proof note.
- **N1: Clip-first portable helper**: student-invoked share/copy from school-authorized sources to a local, text-first task/evidence slip. No new LMS OAuth; no background scrape; manual capture debt is visible.
- **N2: Read-only API/browser companion**: source-specific allowed integration where authorized; phone-accessible semantic PWA, source-ledger, offline recent snapshots, optional AI synthesis; no automatic submission.
- **N3: Agent-first desktop cockpit**: serious counterfactual for desktop-capable students only, never presumed appropriate for phone-only/managed-device cohorts.

## Synthetic fixture deck (all fictional; not private transcript reproductions)
| ID | Scenario | Required decision / detectable failure |
|---|---|---|
| F01 | Due date present in course task but Stream later contradicts it | Show conflicting versions/source dates; do not silently pick latest |
| F02 | Stream-only essay with no formal assignment card and no stated deadline | Surface actionable non-card work; mark due date unknown |
| F03 | PDF project contains a milestone not in LMS task list | Preserve page/source provenance; if PDF inaccessible, mark coverage incomplete |
| F04 | Group submission by designated uploader; others only acknowledge | Disentangle prepared, uploaded, verified, and per-student participation |
| F05 | Classwork checked online yesterday; phone offline for 36 h | Surface snapshot age and unknown newer changes; never assert “nothing new” |
| F06 | Two household learners alternate same device; one LMS login stale | Show current account before action; zero cross-account cache leakage |
| F07 | Screen reader receives figure-only PDF and unlabeled button | Disclose information gap; accessible textual fallback; preserve reference |
| F08 | Lecture instructions only in fast sign-language video, high compression/freezing | Offer caption/transcript alternative or escalate need; no fake interpretation |
| F09 | Managed phone prohibits installs; network unavailable during commute | Compare N0+paper slip with app-dependent proposals; avoid unsupported installer |
| F10 | Moodle mobile iOS app backgrounded while offline edit is queued | Queued ≠ submitted; require foreground/reconnection and server confirmation |
| F11 | Schoology Android cached assignment viewed but unable to submit | Visible offline read-only label and non-deceptive action states |
| F12 | Generic push notification lacks deep link; app source later fixed | Navigate by source breadcrumbs; do not infer every notification currently broken |
| F13 | External form or attendance/photo evidence required, no LMS receipt | Ask for truthful evidence; show authority & submission destination unknown |
| F14 | Teacher updates a comment not in initial LMS cards | "Comments not scanned" coverage; request authorized follow-up, no unverified claims |

## Study procedure (proposed)
1. Prepare identical fictional tasks, text extracts, screenshots of synthetic LMS pages (no identifiable school URLs), and scripted offline/permissions/account-switch conditions. Cross-check native documentation before choosing any live feature.
2. Recruit **with consent and accommodation**: phone-only/metered users, screen-reader users, Deaf users, motor/cognitive-access needs, shared-device households, and teachers. Recruit ethically; do not demand participants expose disabilities or private records. Where meaningful, pair real assistive-technology use with independent accessibility review.
3. Within each cohort, counterbalance N0 / N1 / N2; N3 only for device-eligible cohort. Time-box acclimation. Provide identical task feeds but hide ground-truth from the participant. Allow stopping, alternative input, and no penalty for failed tools.
4. Record **primary metric**: fraction of consequential obligations correctly noticed, including F02/F03, with false “all clear” treated as highest-cost mistake. Secondary: verified-submission-state accuracy; ability to recover after disconnect/account swap; time; bytes transferred; notification burden; screen-reader/keyboard completion; privacy incidents; user-rated effort.
5. Test 2G/3G throttling, 10MB allowance, airplane mode, 320px + 200% text, VoiceOver/TalkBack, keyboard/switch, localized terms, school policy blocking installs, iOS suspend/restart. Record OS/LMS version; do not claim cross-OS parity from a single phone.
6. After each flow, independently audit task and source receipts. Tag outcomes observed/not run/blocked. Report findings disaggregated by access constraint rather than one mean efficiency score.

## Decision gates (pre-registered proposals, subject to revision)
- **Kill custom app** if N0/N1 matches N2 on consequential task recall and completion-state truth, and has lower median maintenance and access exclusions.
- **Allow phone-first prototype** only if N2 finds extra high-impact hidden obligations *without* extra mistaken completion claims or unaffordable data costs; require no-install fallback and full source age/coverage.
- **Stop unattended submission** on any incorrect account, wrong recipient, unverified remote receipt, unknown teacher condition, or degraded connectivity.
- **Demand user inclusion**: WCAG 2.2 AA automated/lint checks are necessary but cannot substitute task-based assessment by users with disabilities.

## Teacher-side falsification
A radically cheaper competing intervention: ask consenting teachers to use a structured "ACTION / DUE (or undated) / WHO HANDS IN / PROOF" line in Stream posts and PDF covers. Compare missed work before/after the convention against student-only N2. This may outperform any crawler but depends on teacher cooperation.

## Basis
See [NXP03 access matrix](NXP03_access_matrix.md) source ledger [S1]–[S17] and [NXP03 summary](../../results/NXP03.md). The private 2026-10-25 Classroom reconnaissance was consulted only for **de-identified seed patterns**, not replicated. No trials, deployments, interviews or test measurements were performed for this NXP03 study.
