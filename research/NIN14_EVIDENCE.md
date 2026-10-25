# NIN14 evidence appendix — 2026-10-25

Blind-first public evidence gathered before reviewing repository research context.

| Source | Date / checked | What it supports |
|---|---|---|
| [Canvas resubmit confusion — r/college](https://www.reddit.com/r/college/comments/14bdi1i/) | 2023-06-17 | Student inferred that an available resubmit control implied regrading was legitimate; professor did not regrade. |
| [Students Resubmitting — r/Professors](https://www.reddit.com/r/Professors/comments/1v0ekl0/students_resubmitting/) | 2026-07-19 | Instructor reports weekly unsolicited resubmissions despite a written discussion-first policy; peers suggest limiting attempts in Canvas as a workaround. |
| [Google Classroom: Turn in an assignment](https://support.google.com/edu/classroom/answer/6020285) | checked 2026-10-25 | “Mark as done” changes status to Turned in; unsubmit/resubmit mechanics are technically available before due date. |
| [Google Classroom: Grade & return](https://support.google.com/edu/classroom/answer/6020294) | checked 2026-10-25 | Returned work can be edited and resubmitted, even though whether that earns a new grade is course policy. |
| [Canvas student guide — attempts](https://community.canvaslms.com/html/assets/Canvas_for_Elementary_Student_Guide.pdf) | guide updated 2024-08-21 | Canvas can mechanically limit attempts, showing platform capability and instructor policy can sometimes be aligned by configuration. |
| [LSE Turnitin wrong-submission recovery](https://lse.atlassian.net/wiki/spaces/TUR/pages/1981054977/) | updated 2025-08-22 | Wrong-activity submission can create a 100% self-match on the correct submission unless the mistaken repository copy is removed first. |
| [CSULB Canvas upload incident](https://www.reddit.com/r/CSULB/comments/1g9p2dv/) | 2024-10-22 | Student lost marks after a submitted PDF could not be opened; discussion highlights inconsistent instructor treatment and the need to verify file requirements. |
| [Moodle wrong-file question](https://www.reddit.com/r/moodle/comments/1p02niu/) | 2025-11-18 | Student asks whether retract/resubmit is safe; answer depends on cutoff and attempt settings, reinforcing action-policy ambiguity. |
| [Cubbie](https://cubbie.ai/) | checked 2026-10-25 | Syncs Canvas, finds context, plans work, and explicitly leaves submission to the student; no first-class affordance-vs-policy guard found in page review. |
| [Uluru App Store listing](https://apps.apple.com/us/app/uluru-assignment-tracker/id6740403493) | checked 2026-10-25 | LMS assignment sync, task breakdown, calendar planning. |
| [StudentVision Canvas planner](https://studentvision.app/canvas-planner) | checked 2026-10-25 | Assignment/due-date/grade sync plus study AI; no action-permission layer described. |
| [Heartily](https://heartily.app/) | checked 2026-10-25 | Read-only LMS assignment organization and assistant connection; no course-policy interpretation of LMS action controls described. |

## Feasibility note

The first prototype does not need write access or paid infrastructure: a static browser overlay can compare visible LMS action/state with student-provided or locally indexed course-policy text. A later read-only integration could use Canvas submission state and Google Classroom `StudentSubmission` state, both exposed in official APIs, but the research recommendation does not depend on automated submission or school-account edits.

## Falsification fixture

Create 30 scenarios: 10 aligned (UI action and course policy agree), 10 permissive-UI/restrictive-policy, 5 restrictive-UI/explicit-exception, 5 genuinely ambiguous. Ground every policy label in a cited source span. Primary failure metric: student chooses an academically disallowed action. Safety metric: false-warning rate; recommendation fails above 5%.
