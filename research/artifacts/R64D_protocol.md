# R64D synthetic experiment and form-factor comparison (2026-10-25)

**Status: executed; local only.** The generator, worker, and assertions are in [R64D_repro.py](R64D_repro.py); exact observed metrics in [R64D_run.json](R64D_run.json). No private LMS content enters this fixture.

## Repeat

From a clean directory with Python 3.10+ and local SQLite, run:

```sh
python3 research/artifacts/R64D_repro.py --output /tmp/R64D
cat /tmp/R64D/R64D_run.json
# Inspect /tmp/R64D/R64D_digest.txt and /tmp/R64D/R64D_inbox.html
```

Expected process exit **73** for an intentionally killed worker on event 22 (before transaction commit), then full worker recovery and passed assertions. All timestamps in this note denote investigation date rather than school status. Fresh temp output is recommended. One test host used Python 3.13.5/SQLite 3.46.1; other platforms are not checked.

## Fixture

Eight anonymous courses C0..C7; 48 synthetic formal tasks T00..T47 (first 14 labeled missing); one Stream-only essay S1; one PDF-mentioned project milestone P1; one comment on existing T20 (51 event versions / 50 obligations). One task has contradictory To-do missing vs detail turned-in evidence. A separate course/materials source route is permission-denied. Per-course routes are classwork, stream, comments, materials: 32 routes, 31 marked accessible, one denied. The fixture intentionally contains no real names, deadlines, grades, URLs, file contents or credentials.

## Faults and invariants tested

1. Read event queue, hard-exit subprocess on event 22 during SQLite transaction; confirm 21 marked processed, 30 pending.
2. Fresh subprocess resumes; assert 50 tasks, 14 missing, 1 Stream-only, 1 PDF milestone, 1 conflict, 1 denied source, 0 pending.
3. Repeat same 51 events; assert unchanged journal and notifications (51, not 102).
4. Change one comment text; assert an additional event/notice (52) and updated source evidence.
5. Generate a **text-only no-build digest** and an **HTML local evidence inbox** from the same DB. Both are inspectable, not a user preference study. The local inbox explicitly raises source denial and submission contradiction; digest shows denial, but lacks a discrepancy action lane.

Scope boundary: transactional local state and replay are demonstrated; API completeness, extraction correctness, OS installation, UI accessibility with assistive technology, network retries, credential expiry, power-loss durability, remote side effects and school-side submission receipts are **NOT TESTED**. The synthetic worker has no external actions; external uploads require separate idempotency/reconciliation and approval tests. Not a measurement comparing CPU, memory, maintenance or operator time with Temporal/LangGraph/n8n.

## Pre-registered next live test (not run)

With a *consenting teacher-owned test course* and no real student submissions, seed formal cards, announcement prose-only task, course material PDF milestone, comment edit, group-only upload instruction, stale/contradictory To-do, and inaccessible attachment. Blindly compare native Classroom+Gemini daily review, script-only digest, local evidence inbox. Count exact obligation recall by source, false all-clear, time to correct a conflict, human intervention and source-route coverage. Restart laptop and revoke one read-only permission mid-run; no action/write scopes. Reject recommendation if two consecutive weekly 8-course shadow scans silently miss any teacher-confirmed actionable obligation, or if recovery/corrections cost more than the no-build comparator. School permissions and Gemini eligibility must be checked first.