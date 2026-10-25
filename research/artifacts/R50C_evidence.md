# R50C evidence and technology tournament

Checked: 2026-10-25. Public-source claims below were rechecked on that date. Private Classroom observations are de-identified and are not copied here with names, grades, or school-only URLs.

## Decision frame

The cognitive-load problem is not "show every task better." The observed baseline contains formal work, Stream-only obligations, requirements hidden in files, undated external forms, group handoffs, human-only work, and a disagreement between two Classroom status surfaces. A useful system therefore needs broad evidence internally while showing very little by default.

## Technology tournament

| Design | Student UX | Source coverage / failure mode | Maintenance / zero-new-cash fit | Verdict |
|---|---|---|---|---|
| **1. No-build: Classroom + Calendar + Gemini in Classroom** | Native, familiar, no new dashboard; Gemini can study from selected class materials and contextualized assignments. | Excellent formal-source baseline, but public documentation does not establish exhaustive discovery of obligations embedded only in files/comments or reconciliation of conflicting status surfaces. | Best maintenance. Starting Aug. 10, 2026, the Gemini tab in Classroom expanded to students of all ages when school controls permit it. The separate Gemini Apps Classroom connected app still requires an admin-designated 18+ work/school account and is English-only. | **Control condition and immediate fallback.** If it matches custom recall in a real test, do not build. |
| **2. Reuse the OSS Google Classroom Student MCP** | Ask "what's due?" in an MCP client; no dedicated UI. | The current code reads courses, CourseWork, StudentSubmissions, announcements and CourseWorkMaterials and exposes Drive links. It does not parse attached-file bodies or general Classroom comments. | MIT, Node 20+, local credentials, compact codebase. Setup still requires a Google Cloud OAuth client; test-mode refresh tokens can expire after 7 days and a school admin can block third-party access. | **Reuse as an adapter, not the product or source of truth.** |
| **3. Deliberately small local "Next One" sidecar** | Default screen: one next action, one-sentence "why", blocker/human-required state, source trail; "show all" is secondary. Student can pin the current task. | Union API/MCP evidence with a browser-capture repair lane for rendered-only/comments/files; preserve conflicts instead of flattening them. | SQLite + small local service + localhost/PWA UI; core ranking is deterministic and model-independent. Existing ChatGPT/Gemini/Codex can be invoked manually/on demand; no assumption that consumer subscriptions grant APIs. | **Recommended shape.** Build only this thin reconciliation/focus layer first. |
| **4. API-first autonomous daemon** | Invisible sync and alerts. | Classroom push feeds cover CourseWork and StudentSubmission changes, not every announcement/material/comment channel; registrations expire after one week. Attachment access has separate permission limits. | OAuth, Pub/Sub, token renewal, admin policy and background-operation burden. | **Do not make primary.** Useful later for cheap change hints, never as completeness proof. |
| **5. Browser extension / source-local overlay** | Captures what the student can actually see; can put "why this matters" beside a source. | Can recover rendered evidence the API misses, including source context, but only after navigation; DOM churn and accessibility isolation are real risks. | Zero service cost but recurring selector/permission maintenance. | **Optional repair adapter**, not the central UX. |
| **6. Conventional multi-course analytics dashboard** | Many cards, charts, filters, priorities and alerts. | Can centralize data, but completeness still depends on ingestion. | Larger product surface and continuous UI maintenance. | **Reject as default.** A 2026 meta-analysis found only small, heterogeneous student-facing dashboard effects (g=0.287; prediction interval spans zero), while a 2024 semester study found added goals/explanations/instructions did not significantly reduce cognitive load or improve performance. |
| **7. Radical: focus reconciler with ranking hysteresis** | Same complete internal evidence as design 3, but the chosen next action remains stable during a focus block unless completion, a material source change, or loss of a realistic action window justifies switching. Interruptions are exceptional. | Prevents "priority thrash" while retaining an expandable queue and explicit unknown/coverage state. | Small addition to design 3; no model required. | **Best hypothesis to test.** This is a choice-budget product, not another planner. |

## Verified implementation evidence and anomaly

The current Google Classroom Student MCP (v0.1.6 in its package metadata when inspected) uses read-only Classroom scopes and directly lists `courseWork`, `studentSubmissions`, `announcements`, and `courseWorkMaterials`. Its material tool returns attached Drive links but does not open file bodies. Source: https://github.com/AnonymousOnyx22/google-classroom-student-mcp and inspected `src/tools.ts` / `src/auth.ts` at commit `f3c1bd8e6a11b8d325d2f5ca558d1caf61cb3718`.

**Anomaly / strongest OSS negative evidence:** the project currently reads a synthetic `assignedComment` property from a StudentSubmission, and its tests inject that property into a fake server fixture. Google's current StudentSubmission documentation does not document such a general comment field, and Google's assignment-workflow documentation says student submission comments are not currently exposed through the API. Treat that feature as **unverified/likely unsupported against the real API** until an authorized live-account test proves otherwise; do not infer OSS test coverage equals provider-contract coverage.

Relevant official sources:
- Classroom API resources and distinct stream-item types: https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure
- StudentSubmission / attachment permission limits: https://developers.google.com/workspace/classroom/guides/manage-coursework
- Submission-comment API limitation: https://developers.google.com/workspace/classroom/tutorials/assignment-workflows
- Push notifications: https://developers.google.com/workspace/classroom/best-practices/push-notifications
- OAuth token expiration behavior: https://developers.google.com/identity/protocols/oauth2
- Gemini in Classroom all-ages expansion (Aug. 4, 2026 notice): https://workspaceupdates.googleblog.com/2026/08/gemini-in-google-classroom-is-expanding-to-users-of-all-ages-with-contextualized-Gemini-starter-prompts-for-students.html
- Gemini Apps Classroom connected-app requirements/capabilities: https://support.google.com/gemini/answer/16865250

Cross-LMS portability evidence: the actively maintained Canvas MCP exposes student due-date/TODO/submission workflows and supports local MCP clients; it is evidence that an LMS-adapter boundary is practical, not evidence that Canvas behavior generalizes to Classroom: https://github.com/vishalsachdev/canvas-mcp . A Moodle student MCP likewise exists but depends on Moodle web-service availability: https://github.com/AnonymousOnyx22/moodle-student-mcp .

## Cognitive-load evidence

**Strong negative evidence against "just build a better dashboard":**
- Gestiardi & Yuniawatika, 2026, meta-analysis of 21 controlled dashboard studies: student-facing effect g=0.287, randomized trials g=0.219, high heterogeneity, 95% prediction interval spanning zero, bias-adjusted mean near 0.17. https://doi.org/10.1016/j.iheduc.2026.101119
- Cheng et al., 2024, semester quasi-experiment with 93 learners: adding goal, explanatory, or instructional information to dashboards did not significantly change cognitive load or performance overall. https://doi.org/10.1007/s10639-024-12606-1
- Herodotou et al., LAK 2025, 30 undergraduates: students particularly valued prescriptive elements that made actions explicit. Small, incentivized case study; useful directional evidence, not a universal effect. https://doi.org/10.1145/3706468.3706508
- Fournier et al., 2026: smartphone-style notifications caused about seven seconds of transient processing slowdown in a controlled Stroop paradigm. This is not an academic-planner study, but it is direct negative evidence for per-item alerting. https://doi.org/10.1016/j.chb.2026.108926

Community anecdotes (selection-biased, not prevalence estimates) also describe LMS dashboards where near-term and distant work look equally salient and high notification volume becomes noise. These anecdotes are consistent with, but do not prove, the focus hypothesis.

## Executed reproducible probe

Run:

    python research/artifacts/R50C_focus_tournament.py

Recorded output: [R50C_focus_tournament_output.txt](R50C_focus_tournament_output.txt).

The seven synthetic/de-identified cases represent: formal due work, Stream-only work, a file-embedded milestone, conflicting status, a group handoff, a human-only reflection, and an undated external form. This is **not a human cognitive-load experiment**.

Observed deterministic result:

| Policy | Relevant-case recall | Unsafe interpretation defects | Primary choices exposed |
|---|---:|---:|---:|
| formal due only | 0.667 | 3 | 4 |
| API union | 0.833 | 1 | 5 |
| browser union / full list | 1.000 | 0 | 6 |
| focus reconciler / one next | 1.000 | 0 | 1 |

The probe establishes only that source completeness and choice compression can coexist in the model. It does **not** establish that students prefer the UI, that one-next reduces subjective load, or that the ranking is correct in real courses.

## Next falsifiable test

Within-subject comparison on a consented or synthetic eight-course packet:

1. Native Classroom + available Gemini.
2. Full-list reconciler with the same evidence.
3. One-next focus reconciler with expandable queue and pinned focus.

Tasks: identify what to do now; find a hidden obligation; resolve a status conflict; identify a long-term milestone; handle a human-only task. Pre-register: correct next action, consequential misses, time to decision, source openings, rank switches, interruptions, and a short perceived-effort measure. **Disprove the recommendation** if one-next causes more consequential misses than the full reconciler without a meaningful reduction in checking/decision burden, or if the native no-build baseline matches its recall and is easier to use.

## New product idea: ranking hysteresis

Once a student accepts/pins a next action, small score changes should not reshuffle the surface. Break focus only for evidence that changes feasibility: completion, teacher revision, a newly discovered requirement, a blocked dependency becoming available, or remaining slack falling below the next planned review window. This makes stability a product invariant rather than a notification preference.
