# NUX02 — interruption-count test and next user study

## Status

The deterministic trace below was executed during the 2026-10-25 investigation. It is a **synthetic policy test**, not an interview, usability study, telemetry sample, or measurement of the private student's actual notification history.

Executable fixture: [NUX02_interruption_model.py](NUX02_interruption_model.py)  
Interactive UI: [../prototypes/NUX02_tray_prototype.html](../prototypes/NUX02_tray_prototype.html)

## Synthetic trace seed

Twenty-two events over three synthetic days cover: normal sync/no change; formal assignment; grade; Stream-only action; PDF milestone; due-date and format changes; status contradiction; unreadable then restored linked source; one-member group upload receipt; human-only reflection; external undated form; old missing work; due-under-24-hours unfinished work; same-day schedule change; and verified submission receipt.

These are de-identified event classes inspired by the private reconnaissance, without course names, teacher names, grades, URLs, or personal content.

## Policies compared

### A. Dashboard-first

Every meaningful change creates an attention call and requires opening a full dashboard. Silent heartbeats and deduplicated events do nothing.

### B. Exception-first tray

- Silent: unchanged syncs, duplicate events, low-value wording churn.
- Digest: ordinary new work, grades, future milestones, non-urgent changes, group receipts, human-only work, external/undated work, restoration notices.
- Just-in-time: status conflicts, coverage failures that undermine confidence, unfinished work under 24 hours, same-day requirement/schedule changes.
- Digest windows: next 08:00 / 15:00 / 21:00 boundary.
- Full dashboard/context view only when the exception needs multi-source reconciliation.

## Executed result

| Metric | Dashboard-first | Exception-first tray |
|---|---:|---:|
| Total synthetic events | 22 | 22 |
| Attention calls | 16 | 9 |
| Full-window opens | 16 | 2 |
| Immediate JIT alerts | 4 | 4 |
| Digest surfaces | 0 | 5 |
| Items batched | 0 | 12 |

Arithmetic effect: **43.8% fewer attention calls** and **87.5% fewer full-window opens**.

These figures validate only that the routing policy behaves as intended on the fixture. They do not establish better learning, fewer missed assignments, lower anxiety, or user preference.

## Failure-state acceptance tests

The prototype must distinguish:

1. **Fresh + complete:** configured sources checked within freshness TTL; no unresolved actionable change.
2. **Stale:** computer slept/offline or scanner has not completed within TTL.
3. **Permission/auth failure:** OAuth revoked, wrong account/profile, or permission denied.
4. **Partial coverage:** linked document/comment/form cannot be read.
5. **Contradictory evidence:** formal To-do and detail/submission evidence disagree.
6. **Delivery unknown:** artifact prepared/upload observed but authoritative turn-in/receipt state is absent.

For 2–6, show text such as **Coverage incomplete**, **Last verified 7h ago**, or **Submission not verified** and suppress any global "all clear."

## Next falsifiable experiment

Run a zero-spend, consented, counterbalanced within-subject usability test with 8–12 students across at least two LMSs:

- Condition A: full dashboard required for review.
- Condition B: exception-first tray + three digest windows + on-demand dashboard.
- Scenario families: hidden prose task, attachment milestone, status contradiction, team/human-only evidence.
- Primary outcomes: critical-change misses, false "all clear" judgments, time to correct next action, attention calls, full-window opens.
- Secondary outcomes: perceived control, anxiety/annoyance, trust calibration, accessibility errors.
- Predeclare success only if critical-change detection is non-inferior and full-window opens fall by at least 40%; otherwise keep dashboard-first or raise escalation.
- Add a one-week washout/real-use phase so novelty does not masquerade as lower interruption burden.
