---
id: NIN11
status: done
investigated_at: 2026-10-25
---

# NIN11 — Portable open ecosystem

## Bottom line

Build a **student-owned Open Coursework Bundle (OCB)** as a thin portability layer, not a replacement LMS and not a new cloud service. The bundle should preserve active responsibilities, the student's own submissions/feedback, source provenance, unknown raw data, and an explicit **migration-loss receipt**. Existing standards solve adjacent slices but leave a student-shaped hole: Common Cartridge moves course content; OneRoster moves institutional roster/grade data; CLR/Open Badges represent verified achievements; Caliper/xAPI-style records describe activity. None is a good canonical home for “what I still owe, what I turned in, what feedback I received, and where that fact came from.”

## Verified evidence

The gap is concrete. Canvas course exports use IMSCC but explicitly omit student interactions and grades, while its student submission export only includes submitted files and excludes instructor-modified/annotated copies. Google Classroom's student export is richer: submissions plus comments, grades, rubrics and practice-set grades, though school accounts may restrict availability. Moodle lets students download selected course content only when administrators and teachers enable it. Brightspace Common Cartridge/course exports intentionally exclude user data. Common Cartridge itself is broadly interoperable, but real version skew remains: current Moodle documentation still says it imports CC 1.0/1.1 while 1EdTech has CC 1.4 at Candidate Final. These facts argue for **loss-aware adapters plus raw preservation**, not pretending one standards conversion is lossless.

## Interop sketch + migration prototype

`OCB 0.1` is an ordinary directory/ZIP: `bundle.json` (version + SHA-256 inventory), `objects.ndjson` (provider-neutral `course`, `assignment`, `submission`, `resource` graph with stable provider-scoped URNs), `calendar.ics` (RFC 5545 `VTODO` projection for deadlines), `migration-receipt.json` (imported/skipped/not-fetched/lost), and `raw/` (byte-preserved source snapshots). Rights travel separately from possession; unknown course-material redistribution rights default to `unknown/personal-study`.

The prototype supports a synthetic Canvas-API-shaped JSON snapshot and IMSCC input. It never contacts or writes to an LMS, never follows remote links, refuses to overwrite its output directory, preserves raw input hashes, and validates graph relations/calendar projection. Local test run on 2026-10-25: **3/3 tests passed**. The IMSCC test deliberately succeeds *with a recorded loss* for absent student state rather than claiming full migration.

## Strongest competing solution

The best no-build baseline is simpler: keep each provider's native export plus a local folder/calendar. For a single LMS, open-source Canvas downloaders already beat a new ecosystem on capture breadth. OCB becomes worthwhile only if cross-provider merge, school transitions, or future re-import actually reduce student recovery work.

## Consequence, limits, and next falsifiable test

Real student impact is continuity: after changing schools/computers, a learner can still see unfinished work, evidence of submission, feedback, and exactly what failed to migrate. I did **not** test real school accounts, Google Takeout file structure, LTI-hosted content, collaborative ownership, accessibility fidelity, or copyright/licensing policy; fixtures are synthetic and the IMSCC fixture is minimal.

**What we didn't ask:** can two providers' records be safely recognized as the same assignment without leaking a persistent student identity? How should revocable access/licensing survive an offline archive?

**What would change the recommendation:** if real exports from Canvas, Classroom, Moodle and Brightspace can already round-trip student state with low loss, use native standards instead. Next test: collect consented/redacted exports from 3+ LMSs, migrate → OCB → local viewer/ICS, then score field retention, broken links, duplicated tasks, and time to resume work against native-export-only baseline.

## Artifacts

- `prototypes/NIN11_OCB/README.md`
- `prototypes/NIN11_OCB/migrate.py`
- `prototypes/NIN11_OCB/fixtures/canvas_api_fixture.json`
- `prototypes/NIN11_OCB/fixtures/minimal_imsmanifest.xml`
- `prototypes/NIN11_OCB/tests/test_migrate.py`

## Sources (checked 2026-10-25)

1. 1EdTech, Common Cartridge: https://www.1edtech.org/standards/cc
2. Instructure, Canvas course export: https://community.instructure.com/en/kb/articles/660734-how-do-i-export-a-canvas-course
3. Instructure, student submission export (updated 2026-09-14): https://community.instructure.com/en/kb/articles/661234-how-do-i-download-assignment-submissions-from-all-my-courses
4. Google Classroom export: https://support.google.com/edu/classroom/answer/10204459?hl=en
5. Moodle, download course content: https://docs.moodle.org/502/en/Download_course_content
6. Moodle, IMS Common Cartridge import/export: https://docs.moodle.org/503/en/IMS_Common_Cartridge_import_and_export
7. Brightspace, import/export/copy components: https://community.d2l.com/brightspace/kb/articles/16767-about-import-export-copy-components
8. 1EdTech CLR: https://www.1edtech.org/standards/clr
9. RFC 5545 iCalendar `VTODO`: https://www.rfc-editor.org/rfc/rfc5545.html
10. RFC 8493 BagIt preservation packaging: https://www.rfc-editor.org/rfc/rfc8493.html
11. Open-source Canvas Downloader (adjacent competitor): https://github.com/BrkBuilds/Canvas-Downloader
