# NUX09 evidence, accessibility audit, and test protocol

**Investigation date:** 2026-10-25  
**Scope:** Accessible, language-flexible academic-agent UI for small screens, slow machines, keyboard/assistive technology, and mixed English/Filipino use.  
**Evidence classes:** private de-identified Classroom reconnaissance; current public standards/product documentation; public open-source/product inspection; recent public user anecdotes; executable synthetic UI tests. No school account was modified and no student/teacher interview was conducted.

## 1. De-identified real-work seed

The private Classroom reconnaissance was read directly. It shows why an accessibility layer cannot be only a prettier to-do list:

- Current work was spread across formal Classwork, Stream announcements/comments, linked PDFs/Word files, and external forms; one actionable essay existed only in Stream and a future project schedule existed only in a PDF.
- A detailed assignment record and a To-do preview could disagree about status.
- Some work had no displayed due date; the correct behavior is to preserve “unknown,” not invent urgency.
- Some tasks require genuine human evidence or participation (for example a personal experience, photo, attendance, group role, or live activity), so the UI needs a small exception/clarification path rather than autonomous fabrication.
- Group submission mechanics can be asymmetric: one student may upload the shared artifact while another only acknowledges/marks work turned in.
- Some linked files could be rendered in the authenticated browser while a connector could not resolve them. “Not fetched” therefore cannot be rendered as “no requirement.”

Private identities, grades and school-only URLs are deliberately omitted here.

## 2. Accessibility audit: proposed component contract

| Risk / requirement | Proposed design | Test performed | Result / boundary |
|---|---|---|---|
| 320 CSS-px reflow (WCAG 1.4.10) | One-dimensional mobile reading order; two-column desktop enhancement only | Chromium at 320, 360, 768, 1280 px; checked `scrollWidth-clientWidth` | Pass in synthetic component at all four widths; not a full-app conformance test |
| Keyboard access | Native `button`, `a`, `details/summary`; skip link; no drag-only actions | Keyboard-opened disclosure with Enter; semantic landmark checks | Pass in Chromium synthetic test |
| Visible focus / no sticky obstruction | 3px `:focus-visible` outline; no sticky bottom action bar | Computed outline-width check; visual screenshot inspection | 3px focus rule present; focus-not-obscured still needs manual AT/browser matrix |
| Pointer target robustness | Controls/actions use >=44px block size (stricter than WCAG 2.2 AA 24px minimum) | Bounding-box checks | Pass for tested buttons/action link |
| Status updates | One `role="status" aria-live="polite"` region; announce language switch without focus move | DOM/interaction check | Pass; interruption burden not user-tested |
| Language of page/parts | Switch document `lang`; mark Filipino passages `lang="fil"` | DOM checks before/after language switch | Pass for prototype; Taglish pronunciation quality needs AT study |
| Source fidelity during translation | Translate assistant UI/summary only; preserve teacher/source text verbatim beside optional translation | Toggle to Filipino; assert original source text unchanged | Pass synthetic invariant |
| Slow/failed JavaScript | Semantic HTML contains the task cards and source evidence; JS only changes presentation language | Reloaded content with JavaScript disabled | Three core task articles + source evidence remained readable |
| Reduced motion / forced colors | `prefers-reduced-motion` disables motion; `forced-colors` restores explicit borders | Static source inspection only | Implemented, not independently AT/OS validated |
| Uncertainty and provenance | Cards expose source, state, discrepancy and a separate “source coverage” receipt | Visual/DOM inspection | Implemented; comprehension not user-tested |

**Important:** 20/20 custom assertions passed. This is evidence that the prototype obeys its own invariants, **not** a WCAG certification, VPAT, usability result, or screen-reader user study.

## 3. Public evidence and product comparison

### Standards and implementation guidance

- W3C WCAG 1.4.10 requires reflow without two-dimensional scrolling at a width equivalent to 320 CSS px: https://www.w3.org/WAI/WCAG21/Understanding/reflow
- WCAG 2.2 adds Focus Not Obscured (AA) and Target Size (Minimum), whose minimum is 24×24 CSS px with exceptions: https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/
- Language of Page and Language of Parts let assistive technology choose appropriate pronunciation rules: https://www.w3.org/WAI/WCAG22/Understanding/language-of-page.html and https://www.w3.org/WAI/WCAG22/Understanding/language-of-parts
- Status messages should be programmatically exposed without taking focus: https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html
- GOV.UK progressive-enhancement guidance starts from usable HTML, explicitly notes device/connectivity benefits, and warns that JavaScript-only SPA navigation can create accessibility/recovery problems: https://www.gov.uk/service-manual/technology/using-progressive-enhancement

### Language and Philippine context

- A September 2026 *Scientific Data* descriptor documents Taglish as a widely used English–Tagalog contact variety in the Philippines. That supports offering mixed-language UI, but does not prove one preferred register for this student: https://www.nature.com/articles/s41597-026-08264-2
- Chrome supports full-page and selected-text translation on desktop, plus page/selected-text translation on mobile, making a no-build translation path available: https://support.google.com/chrome/answer/173424
- Google Classroom’s own help says its interface language follows the preferred Google Account language, so per-task bilingual assistance is not the same thing as merely switching Classroom’s UI language: https://support.google.com/edu/classroom/answer/6315899

### LMS / competing-product comparison

| Product/form | Verified strength | Gap relevant to NUX09 |
|---|---|---|
| Google Classroom + browser/OS AT | Google documents screen-reader use on desktop/mobile and workflows for checking work; no new app needed: https://support.google.com/edu/classroom/answer/6084551 | Private seed shows source completeness/status consistency can fail even when the native interface itself is operable |
| Canvas | Current accessibility guidance includes high-contrast UI and Immersive Reader; Canvas documents screen-reader/AT support. Immersive Reader works on core course pages/assignments but not external-tool content: https://community.instructure.com/en/kb/articles/662723-what-are-the-canvas-accessibility-standards and https://community.instructure.com/en/kb/articles/661279-how-do-i-use-the-microsoft-immersive-reader-in-a-course-as-a-student | Accessibility features do not solve cross-surface task discovery or third-party tool completeness |
| Moodle | Moodle Developer Resources list a May 2026 WCAG 2.2 AA audit accredited 2026-09-30, plus WCAG 2.2 AA accreditation for the app: https://moodledev.io/general/development/policies/accessibility | Native LMS quality varies by deployment/plugins; still not evidence that a replacement agent is needed |
| Microsoft Teams | Immersive Reader can read assignment/chat content aloud and adjust reading presentation: https://support.microsoft.com/en-us/education/learning-accelerators/use-immersive-reader-in-microsoft-teams | Feature richness does not guarantee source completeness across external assignment systems |
| BetterCampus / BetterCanvas-style extension | BetterCampus presents a free browser-extension model spanning Canvas, Blackboard, Brightspace, Moodle and Classroom, demonstrating that “augment the LMS” is viable: https://bettercampus.com/ | Its site says mobile app is still coming soon; an extension also inherits browser/mobile/source-access boundaries |
| Local-first BetterCampus prototype | A separate open-source local-first Canvas workspace/extension explicitly explores provenance and review-before-submit: https://github.com/NiharP43/BetterCampus | Very early project; real AI path requires credentials/API access, so it is not a proven zero-extra-spend substitute |

Recent Canvas Reddit posts reported To-do items missing in the app while appearing elsewhere or on desktop; comments also point to undated/external-tool work as a source of omissions. These are useful counterexamples, not prevalence data, and should not be treated as a study: https://www.reddit.com/r/canvas/comments/1vzkcos/assignments_not_showing_up_in_to_do_list/ and https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/.

## 4. Prototype behavior to keep

1. **Evidence brief, not dashboard first.** Linear reading order: “needs attention” → source text → explanation → next safe action. Desktop may add a coverage sidebar, but mobile retains the same semantics.
2. **Coverage receipt.** Show Checked / Partial / Unknown per source family. Never convert partial or failed access into “no work due.”
3. **Provenance-safe language controls.** English, Filipino and mixed UI are user-controlled. Translate summaries and explanations; keep authoritative teacher/source text, dates, filenames and links unchanged beside optional translation.
4. **Exception queue.** Interrupt only for facts the software cannot ethically know: genuine participation, personal history, team ownership, authentic evidence, approval for irreversible actions.
5. **Progressive enhancement.** Core brief is server/static HTML; JavaScript adds language/view conveniences. Avoid a required SPA shell for the task-reading path.

## 5. Next falsifiable user study

Create 24–30 synthetic or teacher-consented tasks spread across formal cards, announcements, comments, PDFs and external links. Include conflicting statuses, unknown due dates, updated instructions, one group-submission case, human-only evidence, and English/Filipino/Taglish text. Counterbalance three interfaces: **native/no-build**, **source-linked linear brief**, and **richer dashboard**.

Test at 320 CSS px (or equivalent zoom), keyboard-only, and at least a small NVDA+Chrome/Firefox, VoiceOver, and TalkBack sample; add CPU/network throttling for a low-end profile. Primary outcomes: high-stakes task false negatives, wrong-deadline/source decisions, time to correct action, unnecessary human prompts, translation/source-confusion errors, horizontal scrolling, and keyboard traps. Record subjective ease only after correctness metrics.

**Kill criterion:** stop building the custom UI if native Classroom + browser translation/accessibility achieves equal high-stakes recall with lower weekly effort and fewer errors. Revise the linear brief if bilingual/AT users complete the same scenarios faster or more accurately with the richer dashboard.

## 6. Executed artifacts

- `artifacts/NUX09/NUX09_prototype.html` — responsive semantic prototype.
- `artifacts/NUX09/NUX09_prototype_test.py` — executable Playwright assertions.
- `artifacts/NUX09/NUX09_test_results.json` — 20/20 passed custom checks.
- `artifacts/NUX09/NUX09_responsive_comparison.webp` — 360px versus 1280px Chromium render.
- `artifacts/NUX09/NUX09_filipino_mobile.webp` — Filipino-mode mobile render.
