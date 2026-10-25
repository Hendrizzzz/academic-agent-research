---
id: NIN15
status: done
investigated_at: 2026-10-25
---

# NIN15 — Replace investigation-count with a responsibility benchmark

## Bottom line

The 250-investigation program may be optimizing knowledge volume rather than student risk. My repo-blind pass found a tighter center: school-work systems fail when they lose **responsibility integrity**—the student cannot reliably tell what must be done, which timestamp means what, whether requirements changed, or whether “nothing due” means “nothing found.” Before more topic research, build and falsify a local-first **Responsibility Compiler**: ingest authorized read-only LMS/API/browser evidence plus student-captured notes, emit versioned obligations with source receipts, role-labeled dates (`due`, `lock`, `reply`, `personal start`), conflicts/coverage gaps, and a bounded **Now / Soon / Verify** queue. Never turn incomplete coverage into “all clear.”

## Verified evidence

A 2024 survey of 324 students and 14 faculty found deadlines were the most important syllabus information, yet most students checked **four distinct LMS locations** for them. Google Classroom’s own help says its homepage “Due soon” shows only up to five upcoming assignments across classes; Canvas’ API separately models due, unlock, lock, and per-user override dates. Current student reports describe assignments that appear in modules, grades, announcements or free text but not the default to-do surface. Meanwhile, a 2026 prospective-memory experiment found on-time action at 84% with reminders and 92% with scheduled email versus 37% without external support; another 2026 student study found trusted reminders can reduce internal intention maintenance when later withdrawn. The design target is therefore not “more reminders,” but **evidence-backed offloading that stays inspectable**.

## Research-process experiment

I sampled seven adjacent evidence families, generated six rival mechanisms in parallel, then ran an eight-case adversarial desk tournament: hidden free-text deadline, due/lock split, changed date, multi-stage discussion, missing to-do item, individual override, source conflict, and undated responsibility. Native LMS and calendar-first designs passed 2/8; chat-only 5/8; a manual weekly cross-source audit and the Responsibility Compiler each passed 8/8. This is design-level scoring, not a user study. The important result is that **the real competitor is a diligent no-build audit**. Future research should compete on a benchmark, not report count: missed responsibilities, false obligations, unresolved conflicts, false “all clear,” correction actions, and time-to-valid-next-action. Parallel prototyping has experimental support for reducing fixation and improving design outcomes.

## Strongest competing solutions and consequence

The strongest alternative is no app: a weekly LMS/syllabus/email audit plus ordinary calendar and self-authored if-then plans. A chat copilot is second-best but weak without durable provenance/change tracking. For real student work, prioritize source receipts, typed dates, change detection, explicit uncertainty, concrete first actions, and a small work-in-progress queue over prediction-heavy prioritization.

## Limitations, overlooked opportunities, and reversal criteria

No students were interviewed and no real school account was edited; Reddit evidence is anecdotal. We did not test spoken/whiteboard obligations, group dependencies, accommodations, grade-value triage, offline completion proof, or teacher-published manifests. If a two-week consenting shadow study shows the no-build audit matches compiler recall with less repair burden—or a single LMS surface proves >99% complete across real courses—abandon the app.

## Next falsifiable test

Run a zero-cost, read-only, within-student shadow comparison of native/no-build versus compiler prototype. Primary outcome: legitimate responsibilities discovered before consequential deadlines/locks. Secondary: false positives, corrections, false all-clears, and no-reminder-day initiation.

Evidence artifact: `results/NIN15_evidence.md`.
