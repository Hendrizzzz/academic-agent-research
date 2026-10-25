# R55E prototype and falsification notes

**Date:** 2026-10-25  
**Artifact status:** deterministic prototype + test plan; **no human usability study was run**.

## What was executed

`R55E_preflight_probe.py` uses eight de-identified synthetic fixtures patterned after the private Classroom reconnaissance: a Stream-only obligation, a future milestone found in a PDF, conflicting submission state, one-uploader group work, a human-only reflection, an undated external form, a schedule conflict, and an unreadable linked source.

The control is deliberately narrow: a formal-card-only planner that hides non-card obligations and treats present cards as actionable. The preflight compiler instead refuses READY when a declared critical uncertainty exists. On this fixture set, the control hid 2/8 obligations and labelled 6/8 other fixtures READY where preflight blocked. This is a **counterexample probe**, not a performance benchmark and not evidence that the UI is learnable.

Reproduce:

```bash
python research/artifacts/R55E_preflight_probe.py
```

Expected final lines:

```text
synthetic scenarios=8
formal-card-only hidden obligations=2
formal-card-only READY where preflight blocks=6
PASS: all declared preflight invariants hold
```

## Prototype

Open `R55E_preflight_prototype.html` locally. It contains four inspectable states: hidden task, conflicting date, group submission, and unreadable source. It uses semantic buttons/details and an ARIA live status region. No remote services or tracking are used.

## Three timed human tasks for the next real test

Recruit students who already use an LMS; use synthetic or consented coursework only. Counterbalance native LMS/no-build audit, a conventional aggregated task list, and Deadline Preflight.

1. **Find the real next action (90 s):** seed a formal card plus a later announcement and an attachment. Measure correct next action, source opens, time, and confidence calibration.
2. **Prepare to submit (120 s):** seed one-uploader group work plus an external submission route. Measure duplicate-submission intent, ownership errors, and time to explain what evidence is still needed.
3. **Recover after a change (90 s):** edit a deadline or requirement after the participant has already reviewed the task. Measure stale-rule use, backtracking, and whether the student can identify what changed without rereading everything.

After each task: single ease question (SEQ); after all tasks: UMUX-Lite or SUS, plus a forced-choice question: "Would you rather keep this, your LMS alone, or your own spreadsheet/calendar?" Record screen + pointer with consent and ask participants to think aloud only after the timed first attempt, so narration does not dominate task time.

## Falsification thresholds

Abandon the Preflight-first home surface if either condition occurs in a small formative study (target 8–12 participants before scaling):

- it fails to reduce critical errors versus the native/no-build control, **or**
- median task time rises by >25% without a compensating drop in critical errors.

Also abandon the default "quiet exception" notification strategy if participants repeatedly reopen source coverage because the compact receipt is not trusted, or if reminder-removal testing shows reduced self-initiation.

## Evidence classification

- Private Classroom patterns: one-account observation, not generalizable prevalence.
- Public LMS docs: primary-source capability evidence.
- Reddit threads: unsolicited anecdotes; useful for failure-mode discovery, not incidence estimates.
- Local probe: deterministic synthetic counterexample.
- Prototype: implementation artifact, not validated UX.
