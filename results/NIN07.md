---
id: NIN07
status: done
investigated_at: 2026-10-25
---

# NIN07 — Examine student routines without LMS access

## Bottom line

A useful zero-LMS product is plausible, but it should not be another planner. Build a **local-first Responsibility Inbox**: a capture compiler for student-initiated paste/selected text, PDF, screenshot/photo, URL clip, or `.ics`. It produces *candidate* responsibilities with source excerpt, source type, confidence, and explicit “time unknown” state. The student confirms hard facts before they enter the plan. Inferred next-actions/work blocks stay separate from sourced requirements. Export via `.ics`/CSV or copy-to-existing task tools; no school login or paid service is required.

Privacy posture: process PDFs/images in-browser; discard raw files by default; store only confirmed fields plus minimal provenance. PDF.js parses PDFs in-browser, Tesseract.js runs OCR in browser/WebAssembly, and IndexedDB stores structured client-side data. A PWA share target is useful where supported, but MDN marks it limited/experimental, so upload/paste must remain first-class fallbacks.

## Verified evidence

The routine already exists manually. Public student threads from 2021–2026 repeatedly describe copying syllabus deadlines into paper planners, Google Calendar, Sheets/Notion, then re-checking course pages because dates move or appear in inconsistent places. A 2025 thread says semester-long syllabus transcription “takes forever”; a 2026 thread shows students still choosing manual entry because they want to double-check automated extraction. Google Tasks can create tasks from Gmail, Apple Reminders accepts shared content from other apps, and Todoist extracts tasks from text/images: the unmet need is **cross-source capture + trustworthy review**, not another destination list.

Current syllabus parsers validate demand but weaken the free/private requirement: SyllabusSync advertises $5 for five conversions; Syllabuddy advertises $4.99/month, and one SyllaBuddy privacy policy says uploads are sent to an AI provider and warns users to verify extracted data. That creates a credible wedge for local processing and provenance-first confirmation.

## Usability benchmark (acceptance gate, not yet measured)

Against each participant’s current method: median single-item capture + confirmation **≤10 s and at least 2× faster**; 20-item syllabus review **≤3 min**; extraction recall **≥95%** on blinded public/consented fixtures; **0 silent low-confidence hard deadlines**; weekly maintenance **≤2 min**. If these fail without reducing misses, do not build the planner layer.

## Strongest competing solutions and impact

The strongest no-build control is Google Calendar/Tasks or Apple Reminders plus a paper/spreadsheet semester sweep. A narrower competitor is one-shot syllabus→calendar conversion. The inbox wins only if ongoing email/handout/screenshot/announcement changes become easier to capture while preserving student control. Value is fewer forgotten obligations and less transcription, not more dashboards.

## Limitations / what we didn’t ask

Evidence is public documentation plus self-selected student posts; no interviews or timing study were performed. Local OCR/date accuracy, accessibility, multilingual material, verbal/whiteboard-only work, group obligations, and browser-storage durability remain untested.

## Overlooked opportunities

Re-importing a revised source could show a minimal **fact diff** (“due date changed Tue→Fri”) without monitoring school systems. A “source receipt” can answer *why is this on my list?* while storing far less than a full syllabus. Date-only requirements should remain date-only rather than inventing 11:59 PM.

## What would change the recommendation / next falsifiable experiment

Run `research/artifacts/NIN07_usability_protocol.md`. If local capture cannot beat manual/native tools by 2×, or verified recall stays below 95%, pivot to a no-build setup guide or one-shot syllabus exporter. If most missed work comes from sources students cannot voluntarily capture, zero-LMS is insufficient and integration should be reopened.

## Sources checked 2026-10-25

- Reddit, r/communitycollege (2025-09-05), manual syllabus transcription: https://www.reddit.com/r/communitycollege/comments/1n9auea/
- Reddit, r/csuf (2024-08-26), syllabus→Google Calendar routine: https://www.reddit.com/r/csuf/comments/1f20fgq/
- Reddit, r/college (2025-07-12), Calendar + Tasks / paper + digital routines: https://www.reddit.com/r/college/comments/1lyatw7/
- Reddit, r/uoguelph (2026-09-13), manual entry vs extraction trust: https://www.reddit.com/r/uoguelph/comments/1wflre6/
- Google Tasks Help: https://support.google.com/tasks/answer/7675838
- Apple Support, share to Reminders: https://support.apple.com/en-us/102484
- Todoist text/image capture: https://www.todoist.com/help/todoist/product-updates/capture-tasks-from-text-and-images-february-5-0W88IbvvW
- SyllabusSync: https://syllabussync.com/
- Syllabuddy pricing/product: https://www.syllabuddy.co/
- SyllaBuddy privacy/verification warning: https://syllabuddy.app/privacy
- PDF.js: https://mozilla.github.io/pdf.js/
- Tesseract.js: https://github.com/naptha/tesseract.js
- MDN IndexedDB: https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API
- MDN Web Share Target: https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/share_target
