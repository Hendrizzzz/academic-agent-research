---
id: NIN05
status: done
investigated_at: 2026-10-25
---

# NIN05 — Human–AI teamwork without delegated schoolwork

**Bottom line.** Test a **student-authored progress loop**: AI highlights uncertainty, removes friction, and challenges thinking; the learner chooses, acts, and can later explain the result unaided. Start as a free, read-only workflow, not another app to maintain.

## Three distinct collaboration models

1. **Obligation Radar (AI as fallible scout; human as adjudicator).** Surface candidate obligations from student-provided sources with quoted evidence, explicit unknowns, and deadline conflicts. Student adjudicates, then optionally copies verified items into an existing calendar. Use a two-minute *change review*, never claim an LMS feed is complete.
2. **Ignition Contract (AI as starting partner; human as maker).** Ask for time and obstacle; offer two sub-two-minute first actions and an *if–then* fallback. Never draft answers. Checkpoint: a student-created change to a real artifact, not chat activity. Suggest a real peer/body-double when useful.
3. **Counterexample Witness (AI as skeptic; human as author).** Student makes an original attempt; AI asks one counterexample or offers a bounded hint, never a solution. Student records acceptance/rejection with reasons, revises, then gives a **no-AI explain-back**. Preserve human decisions over polished AI text.

## Verified evidence and competing explanations

A 2024 meta-analysis of **106 experiments** found human–AI combinations underperformed the better solo performer on average (g = −0.23) [1]. In a 2025 high-school math field experiment, unconstrained GPT-based help improved supported practice yet impaired performance without AI; hint-oriented safeguards reduced harm [2]. A 2026 randomized university study (2,379 students) reported lower grades and LMS participation with access to an integrated tutor, although other 2025–26 trials report benefits from pedagogically structured or well-integrated tutoring [3,4]. None tested these models.

A 2025 randomized procrastination intervention (N=81) improved self-reported task initiation with obstacle-linked if–then planning [5]. Instructure's own Canvas guide lists at most seven dashboard to-dos and excludes some items after their due date; students publicly describe missing tasks absent from calendars [6,7]. Reddit posts are anecdotes, not prevalence [7]; retrieval/distributed practice has stronger evidence than answer generation [8].

**Strongest rival:** existing LMS/calendar, paper checklist, instructor clarification, or peer session may win with less overhead. Unrestricted tutoring may also help some learners [4].

**Impact / limits.** Respectively target omissions, initiation, and independent understanding. Extraction errors, privacy friction, over-prompting, accessibility and course AI policies may reverse benefits. No school-account connections in pilots.

**Unasked opportunities:** Does displaying uncertainty beat automation? Could a peer beat simulated companionship? Could an AI **quiet exit** after ignition be the key feature?

**Next falsifiable experiment.** Run the preregistered, no-cost four-condition real-student crossover in [`results/NIN05_protocol.md`](NIN05_protocol.md). Advance only if authentic progress improves without worse 48-hour no-AI understanding or more deadline errors. **Reverse** if a checklist matches results with less setup or hints crowd out learning.

### Sources (public, consulted 2026-10-25)

[1] Vaccaro et al., *Nature Human Behaviour* (2024), https://www.nature.com/articles/s41562-024-02024-1
[2] Bastani et al., *PNAS* (2025), https://pmc.ncbi.nlm.nih.gov/articles/PMC12232635/
[3] Liu et al., EdWorkingPaper 26-1598 (Oct 2026), https://doi.org/10.26300/y3f8-vh05
[4] Fischer et al., IZA Discussion Paper 18338 (Dec 2025), https://www.iza.org/publications/dp/18338/ai-tutoring-enhances-student-learning-without-crowding-out-reading-effort ; Oreopoulos et al., NBER w35621 (Aug 2026), https://www.nber.org/papers/w35621
[5] *Acta Psychologica* (2025/2026 indexing), https://doi.org/10.1016/j.actpsy.2025.106168
[6] Instructure, Canvas Student To Do Guide (accessed Oct 2026), https://community.instructure.com/en/kb/articles/662818-how-do-i-use-the-to-do-list-and-sidebar-in-the-dashboard-as-a-student
[7] r/college, anecdotal example (2022), https://www.reddit.com/r/college/comments/ycv1yx/a_course_on_my_canvas_doesnt_show_some_activities/
[8] Dunlosky et al., *Psychological Science in the Public Interest* (2013), https://doi.org/10.1177/1529100612453266
