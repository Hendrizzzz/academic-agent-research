---
id: NWB02
status: done
investigated_at: 2026-10-25
---

# NWB02 — Legitimate public site extraction tournament

## Decision-ready synthesis (2026-10-25)

**Bottom line.** Do not build a browser-first universal scraper or a new multi-LMS app yet. For genuinely public sources, choose **structured API/metadata → RSS/Atom/sitemap → static HTML extraction → document-specific parser → headless JavaScript/accessibility inspection only when justified**. For enrolled LMS material, use authorized, least-privilege interfaces separately; a public page being viewable is not evidence that a school-only page may be scraped. The proposed product differentiator is a **source-coverage and contradiction ledger**, not another unified due-date calendar.

**Empirical result, precisely scoped.** I executed a localhost-only synthetic benchmark on October 25, 2026: seven intentionally distinct task clues spread over paginated JSON (2), RSS (1), static HTML (2), JavaScript-rendered HTML (1), and a text PDF (1). Individual routes recovered **2/7 API, 1/7 feed, 2/7 static HTML, 3/7 headless DOM, 3/7 accessibility snapshot, 1/7 PDF**; the tiered union recovered **7/7**, with no false positives against fixture IDs. Seven assertions passed, including differentiated 403, 404, 429 with Retry-After=120, and a robots-disallowed path never requested. The browser executed inline JavaScript using Playwright `page.set_content`; navigation via Chromium to localhost was blocked by this environment. These are **synthetic fixture results, not live-site success rates**, and no OCR/visual approach was tested. See [code](../research/artifacts/NWB02_extraction_benchmark.py) and [machine-readable results](../research/artifacts/NWB02_benchmark_results.json).

**Independent evidence.** Public official documentation confirms a real source-channel split: Classroom has separate coursework, materials, announcements and submissions; Drive attachments require their own permissions; its student-submission modification API is restricted to coursework from the same developer project. Canvas announcements need distinct retrieval and can use unexpectedly narrow default date ranges; its pagination needs the opaque Link header. Moodle web services need site/user enablement; Schoology and Blackboard have their own APIs; Microsoft Graph education assignment lists may omit instructions in its all-classes shortcut. A public Canvas student discussion (Aug 2026) independently warns that To-do may omit tasks written into course Modules. The original **private** October 25 Classroom report adds a Stream-only essay, PDF milestones, inaccessible browser-visible attachments and contradictory statuses; these are one-account observations, not live data.

**Strong alternatives.** **No-build:** try eligible school-account Gemini @Classroom (18+, administrator-controlled) for assignments *and announcements*, plus native LMS links and Zotero RSS; verify against a manual source checklist. **Light-build:** local SQLite source-receipt watcher plus a single discrepancy digest, with browser capture only for consented gaps. **Radical alternative:** in-LMS, read-only browser overlay that adds “checked/blocked/stale” badges, leaving source content in place. Do not deploy Crawl4AI/Playwright by default merely because they exist; Trafilatura is better suited to public prose pages than official API records.

**Impact, failure boundaries.** Record origin URL, object/section, timestamp, content hash, extraction route, task claim, confidence and permission/coverage state. Never collapse 403, 404, 429, robots block, parsed-empty and not-scanned into “nothing due”; back off on Retry-After. RFC 9309 requires disallow when robots.txt is temporarily unreachable. A YouTube caption download through the official API requires edit permission, so public video accessibility is not a general transcript API.

**What we didn't ask.** Are permissioned classroom comments, edited PDFs and image-only instructions more likely to cause actionable misses than JavaScript? Can a minimal no-build checklist beat automation in semester-long maintenance? Which parts of a changed rubric invalidate already-drafted artifacts?

**What would change my recommendation.** If a pre-registered, lawful 20-site live cohort shows persistent high-value misses from API/feed/static/PDF but reliable authorized browser recovery with modest maintenance, promote browser fallback; if Gemini plus an audit checklist captures virtually all actionable work, stop building.

**Next falsifiable test.** Blind-score task-clue recall, false positives, source-coverage debt, elapsed time, requests, 429 events and monthly maintenance across 20 publicly permitted sites (HTML, JS, PDF, captions where licensed), then a **separate opt-in sandbox-LMS** experiment; do not touch real school submissions or hidden sources.

## Evidence / references (public, checked 2026-10-25)

- [Google Classroom API resources](https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure); [manage coursework and developer-project submission restriction](https://developers.google.com/workspace/classroom/guides/manage-coursework); [Drive changes](https://developers.google.com/workspace/drive/api/reference/rest/v3/changes/list).
- [Canvas announcements (with date-window defaults)](https://documentation.instructure.com/doc/api/all_resources.html); [Canvas pagination](https://developerdocs.instructure.com/services/canvas/basics/file.pagination).
- [Moodle external services](https://moodledev.io/docs/5.0/apis/subsystems/external); [Schoology REST](https://developers.schoology.com/api-documentation/rest-api-v1/); [Blackboard REST](https://developer.blackboard.com/portal/displayApi).
- [Graph user assignments, v1.0](https://learn.microsoft.com/en-us/graph/api/educationuser-list-assignments?view=graph-rest-1.0); [Graph list class assignments](https://learn.microsoft.com/en-us/graph/api/educationclass-list-assignments?view=graph-rest-1.0).
- [Gemini Classroom connected app](https://support.google.com/gemini/answer/16865250); [Zotero feeds](https://www.zotero.org/support/feeds); [Trafilatura published self-benchmark](https://trafilatura.readthedocs.io/en/latest/evaluation.html) (**author-run, not reproduced here**).
- [RFC 9309 robots exclusion](https://www.rfc-editor.org/rfc/rfc9309.html) ([public PDF reviewed](https://www.rfc-editor.org/rfc/rfc9309.pdf)); [HTTP 429 Retry-After](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429); [YouTube caption permission](https://developers.google.com/youtube/v3/docs/captions/download).
- [Playwright accessibility snapshots](https://playwright.dev/docs/aria-snapshots); [public Canvas To-do discussion, Aug 2026](https://www.reddit.com/r/canvas/comments/1vzkcos/assignments_not_showing_up_in_to_do_list/).
- Local original (private; do not export identifiers): `context/CLASSROOM_RECONNAISSANCE.md`. No authorized live Classroom extraction or external-site rate/performance test was conducted in NWB02.
