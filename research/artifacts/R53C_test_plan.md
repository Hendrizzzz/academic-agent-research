# R53C prototype tests and falsification plan

**Date:** 2026-10-25

## Executed

Prototype: [`R53C_accessible_task_reader.html`](R53C_accessible_task_reader.html). It contains only synthetic/de-identified assignment information and intentionally covers five source states: confirmed formal task, announcement-only requirement, undated external form, document-derived milestones, and conflicting LMS status.

Command:

```bash
python research/artifacts/R53C_static_checks.py research/artifacts/R53C_accessible_task_reader.html
```

Observed result: **12/12 PASS**. Assertions cover page language, exactly one H1, main landmark, named navigation, valid article labels, native `details/summary`, image alt coverage (zero images), no script dependency, reduced-motion CSS, forced-colors CSS, viewport metadata, and a working skip-link target.

This is a structural smoke test, **not WCAG conformance certification**.

## Dynamic-test anomaly

I attempted to exercise the prototype in managed Chromium to inspect keyboard tab order, rendered 320px reflow, JavaScript-disabled behavior, `prefers-reduced-motion`, and the browser accessibility tree. In this execution environment, Chromium showed an organization policy block for `file:`, `localhost`, and `data:` test URLs. Therefore none of those rendered checks is claimed as passed. The static artifact remains runnable in an ordinary local browser.

## Next reproducible test matrix

Use the same five seeded scenarios and compare three conditions: (A) native LMS + browser Reading Mode/Translate + a written source checklist, (B) MV3 sidecar semantic reader, (C) sidecar “task packet” linear view.

Run at minimum these modalities, without treating one participant as representative of a disability population:

- keyboard-only desktop;
- NVDA + Chrome/Firefox on Windows;
- VoiceOver on macOS/iOS where available;
- 400% desktop zoom / approximately 320 CSS px viewport;
- mobile portrait with large text;
- reduced-motion and forced-colors/high-contrast preferences;
- readers who self-report difficulty with dense academic instructions or lower reading fluency;
- at least one code-switched/multilingual assignment fixture.

Seed these failure conditions deliberately: Stream/announcement-only task, external form with no deadline, linked-document future milestones, group one-uploader submission, and conflicting overview/detail status. Add one inaccessible/unavailable source so “nothing urgent” is false unless coverage is surfaced.

## Primary outcomes and kill criteria

Record, in order: (1) consequential requirement/deadline misses, (2) false “complete/all-clear” judgments, (3) correct conflict/unknown interpretation, (4) task completion time, (5) source openings/re-checks, (6) perceived control/trust, and (7) preference.

**Kill the sidecar recommendation** if the zero-build condition matches or beats it on the first three outcomes without materially increasing repeated checking or completion time. **Forbid any “all clear” claim** if any seeded unavailable-source case can be presented as complete. Treat screen-reader/keyboard blockers as release blockers even if sighted mouse performance is faster.

## Additional engineering tests before real use

- DOM extractor fixture with renamed CSS classes, lazy-loaded content, language changes, iframe/external-tool content and signed-out state.
- API/DOM reconciliation tests that preserve two disagreeing source claims instead of silently choosing one.
- HTML-sanitization tests before rendering extracted rich text; use a maintained sanitizer such as DOMPurify.
- Source-to-summary trace test: every simplified sentence should link to the exact original evidence; critical tokens such as due dates, output format, human-only/AI policy and submission destination must not disappear.
- Performance budget on low-end laptop/mobile hardware; semantic reader should remain useful with JavaScript disabled after data has been captured.
