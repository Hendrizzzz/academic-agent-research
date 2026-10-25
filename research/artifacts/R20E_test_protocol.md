# R20E — Window Passport prototype and falsification protocol
**Run date:** 2026-10-25 · Original prototype: Python 3 standard library; 0 paid tokens; synthetic only; not connected to any LMS.

## Two user-facing form factors generated from same engine
1. **HTML card sheet** (“Window Passport”): semantic card title, status, source, original due and close timestamps, in-class window, human-action flag, planned latest start. Static CSS, no third-party JS.
2. **CLI JSON**: deterministic state/decision records for scripting and diffing; no browser required. Unlike a graphic timetable, both can show BLOCKED/UNKNOWN without false green certainty. These were locally rendered; not packaged or deployed.

Run from the locally attached `R20E_window_planner.py`:
```sh
python R20E_window_planner.py --test
python R20E_window_planner.py > R20E_triage.json
python R20E_window_planner.py --render R20E_Window_Passport.html
```
Expected test result from this investigation: **15 tests, 15 passed, ~0.001 s (local stdlib unittest output, 2026-10-25)**. This is not a performance benchmark.

## Synthetic fixture contract (generic, no student names or URLs)

| Case | Fixture perturbation | Required display / rule |
|---|---|---|
| 1 | Essay only in Stream, due 2026-10-30 23:59 +08 | WORK_BLOCK, preserved despite not a formal card |
| 2 | Quiz has no due timestamp | DISCOVER_DATE, not “no tasks” |
| 3 | Class participation 2026-10-26 09:00–09:20 +08, viewed previous day | CLASS_HOLD |
| 4 | Same class slot, viewed 09:08 | IN_CLASS_NOW |
| 5 | Same class slot, viewed 09:21 | MISSED_WINDOW; no fabricated proof |
| 6 | Draft blocked by instructor proposal approval | UNBLOCK; no arbitrary fake due date |
| 7 | Close already passed | CLOSED, no assumption that submissions accepted |
| 8 | Drive/PDF retrieval inaccessible | CHECK_SOURCE, no all-clear |
| 9 | To-do and assignment-detail disagree | CHECK_SOURCE |
| 10 | Due 2026-10-25 10:00 but close 2026-10-27 10:00 | Two clocks preserved separately |
| 11 | Due-only item becomes late after due | LATE_CHECK, not CLOSED |
| 12 | +00:00 timestamp equivalent is parsed correctly vs Asia/Manila snapshot | Offset-aware comparison |
| 13 | Circular dependency A→B→A | **Known failure:** both remain UNBLOCK, not detected by v0 |
| 14 | Class 09:00–09:20, duration 10 min | Latest start 09:10, not 08:50 |
| 15 | Class 09:00–09:05, needed 10 min | WINDOW_TOO_SHORT, ask human |

## Real falsification obtained during construction
v0 selected the window **start** as the “irreversible deadline”; this computed latest action as 08:50 for a 09:00–09:20 class, misleadingly advising pre-class action. Fixed to use window **end**, then added test 14. **Known uncorrected failure:** dependency cycles and resource contention are not solved. Future work must use DAG validation and interval conflict checking before calendar writes.

## Pre-registered live/consented shadow test
- Scenarios: source-linked 8-course private baseline after de-identification, with 48 formal cards, a Stream-only task, no-deadline work, a PDF multi-stage project, contradictory status; plus isolated permission and per-student override fixtures. These observed quantities from 2026-10-25 are **not current LMS state**.
- Comparator A: no-build native Classroom/Google Calendar/Google Tasks + paper/Sheet checklist; B: read-only Window Passport; C: single-query Uncertainty Auction.
- 2 human annotators first create ground-truth obligations; blinded reconciliation, then counterbalanced participant order.
- Metrics: obligations missed/100, irrecoverable class windows missed, false “all clear,” due vs close interpretation, first useful action time, interactions/day, corrections/day, perceived trust, and comprehension with screen reader/keyboard.
- Falsify a custom app if baseline A catches as many obligations with less upkeep, or B/C raises anxiety/false reassurance; test a reminder-free washout week to observe reliance.
- Never automatically submit, edit grade, scrape a login wall without authorization, or simulate an attendance receipt.

## Future implementation acceptance checks
- Same input always yields same visible sort; no irreversible action from an unverified window.
- Detect cycles; reject impossible class duration; compare UTC/local offsets including DST.
- Distinguish due from hard submission close and personalized Canvas overrides.
- Reconcile source version and status at point of action; no green checkmark without coverage proof.
- Desktop down/offline: planned reminders that did not run are visibly missed at next start.
- Accessibility: keyboard navigation, plain text statuses, no color-only cues, and announced errors per https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html.

**Scope note:** Code and HTML built/tested locally and linked in the research chat; this protocol is a repository-persisted spec/log, **not** proof of cross-platform packaging or student usability.
