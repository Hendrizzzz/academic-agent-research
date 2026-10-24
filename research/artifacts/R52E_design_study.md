# R52E — Design study, test artifacts, and source ledger

**2026-10-25; independent desk research + one executed offline prototype.** Private Classroom reconnaissance read directly but all user-specific school names, grades, teacher identities, and access URLs excluded. No authenticated LMS, school submissions, user research participants, paid tools, or screenshots from the school were touched.

## Three truly different design forms

**The Margin (built):** Editorial evidence brief, not an assignment manager. A source-channel ribbon gives a deliberately incomplete picture; the current decision is decomposed into **Asked / Make / Prove**. Inline source disclosure retains contradictions. A "viewed locally" control never implies remote submission. It is falsified if people miss a Stream-only task, believe local viewed = turned in, or take longer to find their next action than with a simple checklist.

**Relay Baton (concept):** A tiny team-handoff slip with distinct owner, uploader, remote destination, and each student's acknowledgement. It activates at handoff/submission, not all semester. It is falsified if the extra handoff burden outweighs corrected group-status errors, especially for mostly individual work.

**Counterfactual Mirror (concept):** A one-question preflight reflection: which *unchecked* source, if different, would change this action? The fork is explicitly hypothetical, never portrayed as detected teacher instruction. It is falsified if students read counterfactuals as real tasks or lose time to speculative checking.

**Serious no-build control:** Classroom's native Assigned/Missing/Done plus Stream, attachments, manual one-page checklist, and school-enabled Gemini @Classroom questions. Canvas's customizable dashboard is already an alternative. The [Canvas-to-Notion assignment import extension](https://github.com/JamesNZL/notion-assignment-import) provides a narrower starting point but requires Notion authorization; README describes MIT modified with Commons Clause. It was not installed or tested. A dashboard cloning these features is a weak investment.

## Original design language

[Clickable HTML prototype](R52E_prototype.html); [reproducible test script](R52E_test.py). The de-identified five synthetic fixtures correspond to: an announcement-only essay, a multi-stage PDF whose current content is inaccessible, To-do/detail status conflict, teammate-upload-but-no-personal-receipt, and handwritten personal reflection. The interface is offline; no school links, tracker, credential, API, or write operation.

Tokens: parchment #f5f2ea, ivory #fffdfa, forest #19322d, teal #145f4d, warm unknown #fff0e5. State is always named in words, not just tinted. Georgia display conveys a concise personal brief; 16px system UI handles interactions; 11px monospace distinguishes source labels. Split desktop and sequential mobile layout; native buttons, details/summary, focus-visible outline, reduced-motion CSS. It is a prototype, **not WCAG-certified or screen-reader-tested**. Sadino/RG Fitness workspace connectors failed; no Claude reference assets were supplied, so no fabricated direct style comparison.

## Falsification and executed checks

Running `python R52E_test.py` with Playwright and installed Chromium (headless, local `set_content` because direct `file://` navigation was blocked) passed **21 Python assertions** on desktop 1365x930 and mobile 390x844 on 2026-10-25; `node --check` of extracted inline JS passed. Assertions include five cases, contradiction retained in source disclosure, unverified personal/team remote status, local viewed != submitted, comparison table, source denial, mobile no horizontal overflow, and complete positive control. Local desktop/mobile full-page PNGs were generated. No real student outcomes or real LMS integration tested.

**Important negative result:** The first `isAllClear([], ["checked", "checked"])` returned true even though required but unrepresented source channels could remain unscanned. Corrected to `isAllClear(tasks, coverage, requiredChannels)`, requiring a nonempty expected-channel manifest, verified check on each channel, and individually verified completion receipts. The source-manifest fault was *observed*; improved student trust is only a hypothesis. Stale snapshots, incomplete pagination and real accessibility remain untested.

## Proposed test that could overturn the recommendation

Counterbalanced 12–20 consented students, native LMS + short manual checklist vs Margin (and narrow Relay/Counterfactual conditions). Five fixture jobs: locate hidden announcement essay; recover PDF milestone; reconcile To-do/detail; distinguish team upload from own receipt; respond to inaccessible PDF without asserting all clear. Measure missed requirements, false completion, first correct action, median task time, cognitive cost and repeated use. Pre-register an **illustrative** win bar of >=25% fewer misses, no added false completion, and <=20% time penalty. These thresholds are not observed findings. If no-build ties/wins, do not build.

## Claim / source / published date or checked date

| Evidence | Source | Finding and limitation |
|---|---|---|
| Primary help; checked 2026-10-25 | [Google Classroom To-do](https://support.google.com/edu/classroom/answer/6020284) and [Gemini Classroom](https://support.google.com/gemini/answer/16865250) | Formal statuses and school-permission-gated AI source query already exist; no current account eligibility tested. |
| Primary API; checked 2026-10-25 | [Classroom API structure](https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure) | Stream contains Announcements, CourseWork, CourseWorkMaterials; formal cards alone are incomplete in principle. |
| Institutional notice, 2026-05-25 | [Canvas Rutgers dashboard](https://canvas.rutgers.edu/2026/05/25/canvas-student-dashboard-changes/) | Custom coursework/status/announcement widgets weaken generic-dashboard novelty. |
| Official guide updated 2026-09-16 | [Canvas To-do sidebar](https://community.instructure.com/en/kb/articles/662818-how-do-i-use-the-to-do-list-and-sidebar-in-the-dashboard-as-a-student) | Sidebar only up to seven upcoming items, with specific disappearing/non-graded behavior. |
| Community anecdote 2026-09-15 | [r/canvas finding all assignments](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/) | One user reports fractured sources; neither prevalence nor efficacy can be inferred. |
| Community anecdote 2026-08-18 | [r/canvas stale Missing](https://www.reddit.com/r/canvas/comments/1vrgdlu/missing_assignments_in_new_ui_update/) | Raw missing totals can include obsolete assignments. |
| Peer-reviewed conference, 2024 | [Wall et al., Trust Junk](https://dig.cmu.edu/publications/2024-trustjunk.html) | Attractive trust cues can promote miscalibrated reliance; avoid fake certainty gauges. |
| Peer-reviewed July 2024 | [Zhao et al.](https://pubmed.ncbi.nlm.nih.gov/37028077/) | Ordinal uncertainty affects reliance in another domain, not proof for LMS UX. |
| W3C normative/supplemental, 2021 onward | [Cognitive usability](https://www.w3.org/TR/coga-usable/) and [WCAG 2.2](https://www.w3.org/TR/wcag/) | Familiar controls, meaningful headings, visible focus/targets; formal audit still required. |
| Browser and service guidance, checked 2026-10-25 | [MDN details](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/details), [GOV.UK check answers](https://design-system.service.gov.uk/patterns/check-answers/) | Native disclosure and an explicit review-before-action fit a light-weight UX. |

**What we didn't ask:** Can an instructor-owned weekly task statement outperform extraction? Should only decision-impacting gaps generate alerts? Do source provenance metaphors still work for screen-reader users? Novel follow-up questions have been submitted to `research/EMERGENT_QUESTIONS.md`. No sibling investigator drafts read.
