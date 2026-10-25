# R60D synthetic probe execution log — 2026-10-25

Execution: `R60D_CHROMIUM=/usr/bin/chromium python R60D_probe.py` in isolated container with Python 3, Playwright 1.57.0, Chromium 144.0.7559.96 (Debian); headless, `page.set_content`, no network requests, school login, or student data. Run completed; **7/7 assertions passed**. The fixture uses invented task labels and predefined feed contents: those feeds are *not* live Google Classroom API responses, PDF extraction, or a real screenshot vision comparison.

| Condition | Gold | Fixed CSS | Role/link | Simulated coursework+announcements | Same + seeded PDF text |
|---|---|---|---|---|---|
| Baseline | F1,F2 | F1,F2 | F1,F2 | F1,F2 | F1,F2 |
| CSS class rename | F1,F2 | none | F1,F2 | F1,F2 | F1,F2 |
| Lazy, before click | F1,F2 | F1 | F1 | F1,F2 | F1,F2 |
| Lazy, after click | F1,F2 | F1,F2 | F1,F2 | F1,F2 | F1,F2 |
| Visually rendered but aria-hidden F2 | F1,F2 | F1,F2 | F1 | F1,F2 | F1,F2 |
| Cross-channel work | F1,F2,S1,P1 | F1,F2 | F1,F2 | F1,F2,S1 | F1,F2,S1,P1 |
| Login wall / API denied | F1 | none | none | none | none |

Pooled **task appearances**, not independent tasks: fixed CSS **9/15** (60.0%); role/link **10/15** (66.7%); simulated two API feeds **13/15** (86.7%); seeded hybrid **14/15** (93.3%). **Zero false positives in this tiny constructed benchmark**; not a precision estimate. One unreachable task in the login-wall case must be flagged `auth_denied`, not treated as confirmed absent. The other omitted hybrid task is none: all accessible seeded sources are explicitly listed.

Separate deterministic status-merge check: To-do `NOT_TURNED_IN`, detail `GRADED` → display `GRADED` with `conflict=true`. This is a chosen reconciliation policy illustrated in the probe, **not** validation of actual Classroom state.

**Execution boundaries:** One Chromium version, no hostile site, mixed input fixtures repeated across conditions, no timings collected, no authenticated LMS interaction, no cross-browser reliability estimate, no visual extraction implementation. Chromium role behavior for `aria-hidden` establishes a failure possibility, not typical incidence.

Source file: [R60D_probe.py](R60D_probe.py).
