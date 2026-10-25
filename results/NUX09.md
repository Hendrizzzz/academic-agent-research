---
id: NUX09
status: done
investigated_at: 2026-10-25
---

# NUX09 — Accessible and language-flexible UI

## Bottom line

Do **not** build a heavy multilingual dashboard first. The strongest practical design is a thin **source-linked evidence brief**—usable as static/local HTML and optionally surfaced by an extension/desktop helper—that augments the LMS instead of replacing it. The private Classroom reconnaissance shows the dangerous failure is not visual clutter alone: obligations can live in Stream/comments/PDFs, status views can conflict, connector access can be partial, and some work requires genuine human evidence. A clean red/green task list would make those ambiguities less visible, not safer.

The brief should have five hard UI rules: (1) linear mobile-first task cards with source, due/state and expandable evidence; (2) a persistent **coverage receipt** distinguishing Checked / Partial / Unknown sources; (3) an exception queue only for real human facts/participation/approval; (4) English/Filipino/Mixed controls that translate **assistant summaries, not authoritative teacher text**—keep original instructions, dates, filenames and links beside optional translation; and (5) progressive enhancement: semantic HTML remains useful if JavaScript fails. W3C supports 320-CSS-px reflow, keyboard-visible focus, minimum target sizing, language metadata and non-focus-stealing status messages; GOV.UK similarly recommends HTML-first progressive enhancement for accessibility, device and connectivity resilience.

I built and rendered that component. Its custom Playwright suite passed **20/20** invariants: semantic landmarks, `lang`/language-of-parts markup, polite status updates, keyboard disclosure, 3px visible focus, ≥44px tested controls, no horizontal overflow at 320/360/768/1280 px, original-source preservation after Filipino switching, and readable core evidence with JavaScript disabled. This is **not** WCAG certification or an assistive-technology user study. See [evidence/audit](../artifacts/NUX09/NUX09_evidence.md), [prototype](../artifacts/NUX09/NUX09_prototype.html), [test results](../artifacts/NUX09/NUX09_test_results.json), and [responsive comparison](../artifacts/NUX09/NUX09_responsive_comparison.webp).

## Strongest competing solutions

The serious no-build baseline is **native Classroom + browser/OS accessibility + Chrome selected-text/page translation**. Google already documents screen-reader flows, and this may be enough if a weekly multi-source sweep achieves equal recall. A second alternative is a **BetterCampus/BetterCanvas-style extension**: it proves “augment the LMS” can be lightweight and cross-LMS, though mobile/source-coverage limits remain. Canvas/Moodle/Teams also show that accessibility/reading aids are increasingly native platform features, arguing against duplicating an entire LMS shell.

## What we didn't ask

We have not tested bilingual students using NVDA/VoiceOver/TalkBack, switch/voice input, 400% zoom in a complete app, dyslexia/cognitive preferences, Filipino versus Taglish register preference, or whether machine translation changes a teacher’s negation/deadline/tool-policy meaning. Recent public mobile-LMS complaints are anecdotes, not prevalence evidence.

## What would change my recommendation

Stop the custom UI if no-build produces equal high-stakes task recall with less weekly effort. Change the linear brief if AT/bilingual users make fewer source/deadline errors with a richer dashboard. If Classroom later exposes source-complete, provenance-preserving cross-surface task aggregation, this UI becomes largely unnecessary.

## Next falsifiable experiment

Run 24–30 synthetic/consented mixed-source tasks against **native/no-build vs evidence brief vs rich dashboard** at 320px/keyboard/AT/slow-device conditions. Primary measures: missed obligations, wrong-source deadline decisions, correction time, unnecessary human prompts, and translation/source-confusion errors—not aesthetic preference.