---
id: NIN04
status: done
investigated_at: 2026-10-25
---

# Challenge all visible UI — blind first-pass result

**Bottom line.** Avoid a dashboard *and* avoid replacing it with a chat bot or a stream of nagging notifications. Prototype **Relay**, a nearly interface-free, student-invoked **one-next-action card**: show the next 10-minute starter and its source; one tap starts work, a second records progress, and `/` captures anything a student spots. A secondary **coverage receipt** reveals undated tasks and contradictory dates only when requested. Completed work is never represented as submitted without a deliberate, self-reported check of the school-system receipt. No paid dependencies or school-account actions.

**Verified outside evidence (before examining any repository context).** Google's Classroom student help states only work *with* due dates enters its calendars; Classroom's teacher help states assignments have **no due date by default** [1][2]. Instructure's Canvas guide confirms its existing multi-course list/dashboard and manually completable non-graded items: a full list is a *strong competing option*, not a feature to pretend is absent [3]. A September 2026 r/canvas thread gives specific but **unrepresentative anecdotes** of syllabus-, module-, grades- and announcement-only work [4]. A 2025 quasi-experiment (53 Moodle students) found push notifications improved engagement/self-regulation and reduced procrastination [5]; a separate 2025 mixed-methods study (160 survey / 18 interview) associates *fatigue and attention disruption*, rather than simply notification count, with worse well-being [6]. Evidence therefore supports **selective, student-controlled cues**, not a categorical ban on reminders. Todoist's global Quick Add also shows capture without opening a list is already feasible [7].

**Artifact and measured friction.** The self-contained, offline, responsive HTML fixture [8] exercises discovering, starting, recording progress, inspecting a date conflict, capturing and finishing. Headless Chromium/Playwright measured actual DOM inputs on eight scripted paths [9]: **8/8 assertions passed**; next action visible at **0 clicks after open**, start **1**, progress **2 total**, find an unlisted deadline **1**, focus contradictory deadline **2**, record *self-attested* submission **3**. Capture with pasted text used **2 keydowns, 0 clicks** (the text-entry effort was excluded). Median **1.5 clicks** across dissimilar scenarios is descriptive, **not a UX score**. Timings in [9] measure automation, **not students**. No LMS scrape, interviews, submission, task-completeness recall, or comparison against live Canvas was performed.

**Alternatives and consequences.** Strongest no-build comparator: institutional LMS's own list plus a five-minute manual syllabus/announcement sweep in a native notes app; lower adoption burden, but no reliable cross-source completeness guarantee. Push-only design may outperform Relay for habitual non-openers, yet increases interruption exposure. Radical alternative: an OS shortcut/lock-screen cue, but browser/platform support, privacy and notification permissions differ; avoid platform dependence in v1 [10]. Relay keeps the student's locus of work in their real school tools and treats missing deadlines as *uncertainty to investigate*, never inferred facts.

**What we didn't ask / unknown unknowns.** Who notices a task never published anywhere? Which course source has authority when due dates conflict? Is opening another surface worse than scrolling one LMS page? Can students with limited connectivity, screen readers, shared devices or unreliable schedules recognize the cue? Why would they return without alerts? **Overlooked opportunity:** measure *coverage honesty* (unknown/mismatched sources disclosed) and *false-finish rate*, not only clicks.

**Next falsifiable experiment.** With consent, recruit 8–12 students; randomize counterbalanced 10-task synthetic packets across **Relay vs native LMS-like list + manual sweep**, including two undated tasks and one conflicting deadline. Time from a task announcement to a correct next action, count actual taps and misidentified deadlines, assess task recall, externally verified hand-in vs self-reported done, interruption acceptability and WCAG keyboard use. **Switch recommendation** if Relay misses more tasks, produces more false-completions, or fails to lower median actions without degrading recall; use participant observation, not the scripted benchmark, to decide.

## Evidence and artifacts

[1] Google Classroom, *View due dates and events in a calendar* (accessed 2026-10-25): https://support.google.com/edu/classroom/answer/6272985
[2] Google Classroom, *Create an assignment* (accessed 2026-10-25): https://support.google.com/edu/classroom/answer/6020265
[3] Instructure, *List View Dashboard as a student* (accessed 2026-10-25): https://community.instructure.com/en/kb/articles/662819-how-do-i-use-the-to-do-list-for-all-my-courses-in-the-list-view-dashboard-as-a-student
[4] r/canvas, *Finding ALL Assignments??* (2026-09-15; anecdote, not representative): https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/
[5] Mumcu & Çebi, *International Journal of Educational Technology in Higher Education* (2025-06-16): https://link.springer.com/article/10.1186/s41239-025-00537-x
[6] Khanday et al., *Asian Journal of Education and Social Studies* (2025-12-24): https://journalajess.com/index.php/AJESS/article/view/2743
[7] Todoist, *Use Task Quick Add* (updated 2026-09-01): https://www.todoist.com/help/todoist/features/use-task-quick-add-in-todoist-va4Lhpzz
[8] `research/prototypes/NIN04-relay.html` (static interaction prototype; fake tasks, no network)
[9] `research/prototypes/NIN04-benchmark.py` and `research/prototypes/NIN04-measurements.json` (reproducible instrumented browser test and raw metrics)
[10] MDN, *Web Share API* (support limitations, accessed 2026-10-25): https://developer.mozilla.org/en-US/docs/Web/API/Web_Share_API; Apple, *Live Activities HIG* (glanceable short-term cues and privacy): https://developer.apple.com/design/human-interface-guidelines/live-activities

**Firewall record:** All public research, concept, offline prototype and measurements above were completed without opening the project's PRD, existing architecture/app plans, prior worker reports or original Classroom report.