---
id: NIN01
status: done
investigated_at: 2026-10-25
---

# NIN01 — Redesign the idea of a study assistant

**Bottom line.** The real job is to **notice obligations, resolve ambiguity, take a next action, and verify completion**. An aggregated deadline feed is an unreliable proxy. Test a **no-build ritual first**; build only if it reduces misses and false “done” claims. This blind design was locked before repository inspection.

**Verified evidence.** A 2024 survey (324 students, 14 faculty) found deadlines consulted across multiple LMS locations [E1]. Canvas documents four-week visibility of overdue dashboard items and manual removal of paper work [E2]; on **14 October 2026**, Melbourne University reported inaccurate Canvas work counts [E3]. Warwick distinguishes Moodle “Draft (not submitted)” from “Submitted for grading” [E4]. A 2024 experiment (85 younger students) found reminders helped on reminder days but worsened studying on non-reminder days [E5]. A 2026 child meta-analysis found modest if–then planning benefits [E6]. These do **not** demonstrate product efficacy.

**Three incompatible paradigms** (different primary owners):

1. **Pocket Dispatch — student owns the loop, no new software.** Twice weekly, scan course pages/messages/notes and fill one paper card: *source → deadline confidence → first five-minute move → proof required*. Cross off only after checking hand-in. Handles offline/unlisted work; changes between scans and manual effort remain risks.
2. **Receipt Rail — existing submission surfaces own the loop.** A local-only checklist at an LMS/email hand-in page records actual acceptance state, filename/version, time and source. Draft/unknown means **not verified**. No calendar, credentials, automated submissions or generated answers. Prevents “uploaded ≠ submitted”; cannot discover unseen work and may fail on mobile.
3. **Course Pact — the instructor/class owns the loop.** Weekly teacher-authored whiteboard/existing-announcement contract: *what, when, where, what counts as received, what changed*. No student tracker. Removes ambiguity upstream, including offline work, but requires reliable teacher participation.

**Competing hypothesis:** the correct solution is simply better use of the school's existing calendar and assignment view, without a new product. Its low cost is compelling; its completeness is contradicted by documented exceptions [E1–E4]. Conversely, a receipt-only intervention may improve finishing while doing nothing for discovery. Do not merge paradigms prematurely: doing so hides which mechanism works.

**Decisive next test.** Recruit 12 consenting students and 3 instructors. Counterbalance each approach against existing-tools baseline on **eight synthetic incidents**: text-only deadline, personal override, changed instructions, paper hand-in, unlisted task, saved draft, group duty and verified submission. Measure discoveries, correct actions, *false “done” claims*, minutes, and week-later voluntary reuse. Try a teacher-controlled whiteboard Pact for two weeks if authorized; researchers make no school-account edits. Pre-register: ≥90% high-stakes obligations found; zero draft-as-submitted errors; ≤5 student minutes/day; ≤2 instructor minutes/week. **Recommendation flip:** Pocket Dispatch wins → publish a printable protocol; Receipt Rail wins → build only that verification aid; Course Pact wins with faculty uptake → share a teaching template, not an app.

**What we did not ask / overlooked:** Who resolves date conflicts? What is “done” for group/paper work? Can low-connectivity users participate? Would logging become surveillance? Separate test protocol and case fixtures: [NIN01-test-protocol.md](NIN01-test-protocol.md). Evidence, dates and limitations: [NIN01-evidence.md](NIN01-evidence.md). No interviews, pilots, code runs or submissions occurred.