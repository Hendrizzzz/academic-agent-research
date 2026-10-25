# R50E evidence and test ledger

**Investigation date:** 2026-10-25  
**Scope:** Student cognitive load and focus; public web + private de-identified Classroom baseline + synthetic executable probe.  
**Evidence labels:** primary/official, peer-reviewed synthesis, community anecdote, inspected OSS, synthetic prototype.

## Claim/source/timestamp ledger

| Claim | Evidence type | Source | Checked |
|---|---|---|---|
| The private baseline is not a simple due-date list: 8 enrolled courses, 48 formal cards, 14 displayed Missing, a Stream-only essay, future milestones inside a PDF, and conflicting status surfaces. | Private observation; one student, not generalizable | [CLASSROOM_RECONNAISSANCE.md](../context/CLASSROOM_RECONNAISSANCE.md) | 2026-10-25 |
| Notifications can disrupt ongoing cognition even when the user does not act on them; the 2026 experiment reports a transient processing slowdown of about seven seconds. | Peer-reviewed primary experiment | Fournier et al., *Computers in Human Behavior* 179 (2026), DOI: https://doi.org/10.1016/j.chb.2026.108926 | 2026-10-25 |
| Reliable reminders can let people redistribute attention away from remembered intentions, but unexpected reminder removal can impair later retrieval. | Peer-reviewed primary experiment, student sample N=320 | https://pubmed.ncbi.nlm.nih.gov/42613406/ | 2026-10-25 |
| Student-facing learning-analytics dashboards have small average effects and high heterogeneity; the 2026 meta-analysis reports g=0.287 for student-facing dashboards and a literature-wide prediction interval spanning zero. | Peer-reviewed meta-analysis | https://www.sciencedirect.com/science/article/pii/S1096751626000461 | 2026-10-25 |
| Adding goal/explanatory/instructional information to a dashboard did not significantly reduce cognitive load or improve performance in a semester quasi-experiment of 93 learners. | Peer-reviewed primary study | https://eric.ed.gov/?id=EJ1449007 | 2026-10-25 |
| Cognitive-accessibility guidance explicitly recommends limiting interruptions, avoiding too much content, using short critical paths, and providing task expectations/next steps. | W3C official supplemental guidance | https://www.w3.org/WAI/WCAG2/supplemental/objectives/o5-user-focus/ and https://www.w3.org/WAI/WCAG2/supplemental/patterns/o5p04-task-expectations/ | 2026-10-25 |
| Classroom exposes configurable notification types; its due-date reminder is for unsubmitted work due within 24 hours, while teacher posts/announcements are a separate notification category. | Google official docs | https://support.google.com/edu/classroom/answer/6141557 | 2026-10-25 |
| Native Gemini can query Classroom for due/unsubmitted work and announcements, but the connected Classroom app currently requires an eligible 18+ school/work account, admin enablement, Keep Activity, and is English-only. | Google official docs | https://support.google.com/gemini/answer/16865250 | 2026-10-25 |
| The newer Gemini tab in Classroom can use selected class/assignment context and course materials when the school enables Gemini in Classroom / Gemini app or Notebook. | Google official release/docs | https://workspaceupdates.googleblog.com/2026/08/gemini-in-google-classroom-is-expanding-to-users-of-all-ages-with-contextualized-Gemini-starter-prompts-for-students.html | 2026-10-25 |
| A recent Canvas community thread describes assignments spread across syllabus, grades, modules, announcements and email, with the native to-do list not matching everything. This is anecdotal, not prevalence evidence. | Community anecdote | https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/ | 2026-10-25 |
| OSS competitors generally add unified dashboards/planners. BetterCampus is local-first and source-aware but its inspected README requires a Canvas token and OpenAI API key for real AI features; CanvasBuddy and GradePace emphasize dashboards, grades, upcoming/missing work and calendars. | Public OSS inspection; maturity varies | https://github.com/NiharP43/BetterCampus ; https://github.com/philipnisevich/CanvasBuddy ; https://github.com/jackgladowsky/gradepace | 2026-10-25 |

## Executed synthetic falsification

Artifact: [R50E_attention_lease_probe.py](R50E_attention_lease_probe.py)  
Prototype: [R50E_attention_lease_prototype.html](R50E_attention_lease_prototype.html)

The probe uses a de-identified fixture resembling the observed source mix and evaluates one invariant: **a hidden active task must not cross its latest safe start during a promised quiet interval**.

Executed on 2026-10-25 with Asia/Manila fixture time 12:54:

```text
baseline lease: 2026-10-25T14:24:00+08:00
baseline violations: 0
fixed-180m policy after revision: 1 violation
event-driven lease break: 2026-10-25T13:05:00+08:00
recomputed expiry: 2026-10-25T13:10:00+08:00
```

The injected revision moves a previously hidden task to 13:30 with a latest safe start of 13:10. A fixed 180-minute focus timer hides it too long. The event-driven lease remains safe **only because the source change is detected at 13:05**. Therefore the prototype does not prove reduced cognitive load; it exposes the system dependency that could falsify the concept.

## Human falsification plan

Counterbalance two conditions over realistic de-identified multi-course fixtures, then shadow-test with consented students:

1. **Control:** native Classroom + eligible Gemini @Classroom + normal notification settings.
2. **Treatment:** one-action Attention Lease with protected queue, delta briefing, and resume capsule.

Pre-register: consequential misses; manual source checks; task-start latency; interruptions; time to resume after an interruption; false “safe to focus” states; voluntary queue peeks; and user-rated overload/trust. Reject the custom UI if it increases consequential misses, depends on unavailable source coverage, or fails to materially reduce checking/interruption burden.

## Strongest negative evidence / uncertainty

- Dashboard evidence is mixed and implementation-contingent, so “less information” is not automatically better.
- Reminder offloading can create dependency; graceful degradation is part of the cognitive-load design, not only reliability engineering.
- The private Classroom case is rich but one student. Community posts are anecdotes.
- The synthetic probe validates only a timing invariant. It does not measure anxiety, learning, motivation, task quality, or real-world adherence.
