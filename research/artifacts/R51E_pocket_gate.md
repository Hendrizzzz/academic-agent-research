# R51E Pocket Gate — inspectable interaction prototype

**Investigation date:** 2026-10-25  
**Status:** research prototype; no real LMS write is performed.

## Desktop core

```text
┌─────────────────────────────────────────────────────────────────────┐
│ COURSEWORK WORKSPACE                                                │
│ Prepared action: project report                                    │
│ Source snapshot: S-1042                                            │
│                                                                     │
│ Evidence                                                            │
│ • assignment detail requires one PDF                               │
│ • rubric/source reviewed                                           │
│ • uploader ownership resolved                                      │
│ • destination can provide a read-back receipt                      │
│                                                                     │
│ Proposed change                                                     │
│ Attach project-report.pdf to the named destination                 │
│                                                                     │
│ [Refresh prepared action] [Simulate source change]                 │
└─────────────────────────────────────────────────────────────────────┘
```

## Mobile companion

```text
┌───────────────────────────────┐
│ POCKET GATE · 1 decision      │
│                               │
│ Approve this prepared action? │
│                               │
│ Project report                │
│ Attach one PDF                │
│                               │
│ Why now                       │
│ Desktop work is prepared;     │
│ only authorization remains.   │
│                               │
│ Proof after action            │
│ Destination must be read back │
│ before “submitted” is shown.  │
│                               │
│ Snapshot S-1042               │
│                               │
│ [Approve] [Review on desktop] │
└───────────────────────────────┘
```

## Stale-on-change behavior

1. Desktop prepares the capsule against source snapshot `S-1042`.
2. A teacher/source/destination change creates `S-1043`.
3. The phone's approval control becomes unavailable.
4. The mobile surface says the prepared action is stale and routes back to desktop.
5. Refreshing on desktop creates a new capsule; no prior approval carries forward.
6. Even after a valid approval, the system may only report completion after destination-specific read-back.

## Routing boundary

The phone never receives one-tap approval for any case with a source conflict, incomplete coverage, ambiguous group ownership, integrity-sensitive instructions, a changed source snapshot, large context, or an external destination that cannot supply a completion receipt. Those cases return to desktop review.

This prototype intentionally tests an asymmetric product: desktop is the evidence/work surface; phone is a compact decision, witness-capture, and handoff surface rather than a duplicate LMS dashboard.
