---
id: NIN09
status: done
investigated_at: 2026-10-25
---

# NIN09 — Resource-scarcity imagination

## Bottom line

With no billable APIs, paid cloud, or dependable AI subscription, the highest-value tool is not a chatbot or another planner. Build a **local orphan-obligation detector**: a tiny, offline-capable responsibility ledger that imports the school’s existing calendar/export data, lets the student clip or drop instructions they already see, and shows only mismatches—work mentioned in a syllabus/page/image but absent from the official due-date feed, changed dates, and unresolved completion evidence. AI can be optional; the core must be deterministic and useful without it.

## Verified evidence

The “free substrate” already exists. Canvas documents an iCal feed covering course events/assignments; Moodle exports `.ics` files or subscribable URLs; Google Classroom places due-dated classwork in Classroom/Google Calendar, and Google Calendar itself exports `.ics`. ([Canvas, updated 2025-06-27](https://community.canvaslms.com/html/assets/Canvas_Basics_Guide.pdf); [Moodle](https://docs.moodle.org/405/en/Calendar_export); [Google Classroom](https://support.google.com/edu/classroom/answer/6272985); [Google Calendar](https://support.google.com/calendar/answer/37111), checked 2026-10-25.) But a September 2026 Canvas thread gives the failure mode: students report assignments scattered across syllabus, modules, announcements and grades, while undated items do not appear on the calendar. This is anecdotal, not prevalence data, but directly falsifies “calendar = complete.” ([Reddit, 2026-09-15](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/))

Local operation is technically credible: browsers provide IndexedDB/local storage and service-worker caching for offline use; Tesseract is Apache-2.0 OCR that can run locally on images. ([MDN storage](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Client-side_APIs/Client-side_storage); [MDN offline PWA](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Offline_and_background_operation); [Tesseract](https://tesseract-ocr.github.io/tessdoc/), checked 2026-10-25.)

## Three zero-cash operating modes + independent gates

1. **No-build braid:** subscribe native LMS calendars into the device calendar; once weekly, perform a five-minute “undated/source sweep” into paper, CSV, or existing notes. **Gate:** in a 2-week shadow test, capture ≥90% of known responsibilities with ≤5 minutes/day maintenance; otherwise reject this as sufficient.
2. **Single-file local reconciler:** import ICS/CSV plus dropped syllabus/PDF/image/text; parse dates/rules locally and flag “orphans” rather than auto-create confident tasks. **Gate:** on 40 labeled fixtures, ≥95% orphan recall, zero silently invented due dates, and exact source snippet retained for every claim.
3. **User-opened-page clipper:** a bookmarklet/extension adds the current LMS page or selection to the ledger; no background crawling or school-account mutation. **Gate:** one gesture per capture, no outbound data, and ≥90% extraction accuracy across three target LMS page families; fail closed to raw clip when parsing breaks.

Cross-mode gate: export/import must restore the ledger offline with provenance intact after browser/profile loss.

## Strongest competing hypothesis

A new tool becomes another inbox and loses to **calendar + spreadsheet/paper**. That wins unless mismatch detection measurably finds obligations the native calendar misses without adding more review time.

## Impact, limits, and next falsifiable experiment

Real value is fewer silent misses and less repeated portal-scanning, not prettier prioritization. This investigation did not test live school accounts, OCR accuracy, extension durability, or true orphan prevalence. We also did not ask whether teachers would publish a tiny machine-readable “responsibility manifest,” which could eliminate most student-side reconciliation.

**What would change the recommendation:** if ≥98% of real responsibilities in a representative course sample already appear correctly in native calendars, stop building and ship the no-build workflow.

**Next test:** with consented or synthetic course fixtures, label every responsibility across calendar, modules, announcements, syllabus and images; compare native calendar, manual weekly sweep, and the local reconciler on misses, false alarms, minutes/week, and recovery after an offline week.
