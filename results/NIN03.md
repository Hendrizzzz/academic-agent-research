---
id: NIN03
status: done
investigated_at: 2026-10-25
---

# NIN03 — A course ledger that can say “I don't know”

**Bottom line.** Borrow *atomic notes* from Zettelkasten and *source-linked annotations* from Zotero, but do not build another student wiki or chatbot memory. Invent **Proof-Carrying Commitments (PCC)**: a durable ledger of what a student might owe, why, and what remains unverified. Its unusual feature is a **coverage receipt**: each reviewed course surface records *where and when it was checked*, so “no tasks found” differs from “the announcement board was never checked.” Chat becomes a disposable interface, not the database.

**Verified outward evidence (public research, reviewed 2026-10-25).** A 2008 ethnographic study of 27 knowledge workers found information scraps persist because capture, flexibility and availability matter [1]; a 2018 lab study observed 32 students finding/saving information for real tasks [2]. Zettelkasten advocates one idea per linked note [3], while Zotero notes retain links to PDF pages and citations [4]. W3C PROV models derivation, attribution and revisions [5]. These are mechanisms, *not proof* PCC works. Google Classroom exposes distinct due-date, update-time, link and assignee fields [6]; Canvas distinguishes due from lock times [7]. Canvas's dashboard To Do area shows up to seven upcoming items [8]. Reddit reports from February 2025 and June/August 2026 describe missed work when due dates lived in prose or mobile/To Do views omitted items [9]; anecdotes suggest failure modes, not prevalence.

**Invented organization model.** Three plain-text/SQLite-compatible records, exportable as JSON/Markdown, need no paid service: (1) **Source capsule:** immutable excerpt, locator, author/channel, observed time, audience, content fingerprint and access caveat; (2) **Commitment card:** *action → deliverable → actual due time / last permissible submission time / optional personal work target*, progress, linked evidence and field-level *confirmed / inferred / disputed* state; (3) **Coverage receipt:** surface, scan time, accessible scope and gaps. A deterministic reconciler connects later revisions to prior capsules, flags contradictions rather than silently replacing dates, and distinguishes **student says done** from **LMS confirms submitted**. Student view: **Do now / Verify / Not yet inspected**, each card reopening its source. Prioritize obligations over exhaustive lecture-note capture. Never turn a missing date into “no deadline.”

**Strongest competing hypothesis.** A no-build workflow—LMS browser + syllabus checklist + calendar—may beat an extra capture layer. Obsidian backlinks and todo.txt are existing low-cost alternatives [3,10], but neither independently guarantees channel coverage or due-vs-lock semantics. Frequent reconciliation could create a second, *less* trustworthy syllabus: then PCC should lose.

**Falsification scenarios and next experiment.** Make *synthetic* course packs with (a) prose-only deadline, (b) later conflicting announcement, (c) section-specific date, (d) due-vs-lock time zones, (e) duplicates, (f) inaccessible/revoked page and (g) self-reported completion without submission proof. Compare manual checklist/calendar and minimal PCC mock in counterbalanced, timed sessions with consenting students, using invented material only. Record missed/false duties, conflicts surfaced, source re-find time and daily upkeep. **Reject PCC** for any unflagged, falsely certain deadline, or if it cannot cut misses without increasing upkeep against baseline. No participants or product tests were run.

**What we didn't ask / overlooked opportunities.** Who outranks whom if a teacher contradicts the LMS? Can coverage gaps avoid inducing compulsive checking? Does a teammate's upload fulfill *my* duty? Explore offline recovery, accessibility and data minimization. **Change the recommendation** if students already reliably cross-check channels or authorized access cannot sustain coverage: keep a one-tap, cited manual checklist.

## Public evidence links

1. Bernstein et al., *Information scraps*, ACM TOIS (September 2008): https://eprints.soton.ac.uk/266461/
2. *Search systems and their features: What college students use to find and save information*, Library & Information Science Research (April 2018): https://www.sciencedirect.com/science/article/abs/pii/S0740818817303055
3. Zettelkasten Method, *Getting Started* (accessed 2026-10-25): https://zettelkasten.de/overview/
4. Zotero, *PDF Reader and Note Editor* (accessed 2026-10-25): https://www.zotero.org/support/pdf_reader
5. W3C, *PROV Overview* (30 April 2013): https://www.w3.org/TR/prov-overview/
6. Google Classroom API, *CourseWork resource* (accessed 2026-10-25): https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork
7. Instructure, *Difference between assignment due dates and availability dates* (updated 5 May 2026): https://community.instructure.com/t5/Instructor-Guide/What-is-the-difference-between-assignment-due-dates-and/ta-p/897
8. Instructure, *Dashboard To Do list* (accessed 2026-10-25): https://community.instructure.com/en/kb/articles/662818-how-do-i-use-the-to-do-list-and-sidebar-in-the-dashboard-as-a-student
9. Student/teacher anecdotes (2025–2026): https://www.reddit.com/r/college/comments/1ilswjl/ ; https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/ ; https://www.reddit.com/r/canvas/comments/1vzkcos/assignments_not_showing_up_in_to_do_list/
10. todo.txt, plain-text task principle (accessed 2026-10-25): https://github.com/todotxt/todo.txt
