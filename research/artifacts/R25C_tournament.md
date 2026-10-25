# R25C — Competing solutions and technology tournament

Investigated: 2026-10-25. Evidence artifact for results/R25C.md. Private Classroom observations are de-identified. This investigation did not read sibling result drafts.

## Tournament criteria

The private eight-course baseline makes four properties non-negotiable: detect obligations outside formal assignment cards; preserve source provenance and conflicting states; distinguish human-only, participation-required and team-owned work from automatable work; and avoid a false “all clear” when a source is inaccessible. Secondary criteria are zero new cash, installation friction, local-first storage, portability, maintenance, accessibility and model-provider independence.

## Six genuinely different designs

| Design | Concrete implementation | Coverage / trust | Maintenance / portability | Zero-new-cash reality | Verdict |
|---|---|---|---|---|---|
| **A. No build: Gemini + native Classroom** | Use Classroom directly; ask Gemini’s official Classroom connected app for recent assignments, due dates, announcements and study plans. Add a lightweight manual check of Stream + linked docs. | Strong benchmark because it is first-party and low-friction. Official docs guarantee assignments and announcements, but do not establish complete extraction of comments, arbitrary attachment milestones, group ownership or contradiction resolution. | Almost no student maintenance; admin eligibility can block it. | No new software spend if the school account is eligible; student connected app requires age 18+. | **Benchmark / possible winner.** A custom build must beat it on consequential omissions, conflicts and attention, not feature count. |
| **B. OSS reuse: Shiori v1** | MIT React/Vite/Zustand + Supabase + Chrome MV3 extension; assignment manager, study tools and Classroom integration. | Promising pieces, but current extension DOM scraping uses hard-coded selectors, lower-cased title-only dedupe and generic Date parsing; weak against same-title tasks, locale dates and UI churn. Imported items become tasks rather than durable source claims. | Public project created Apr 2026; repo metadata checked Oct 25 showed pushed Jul 25, updated Oct 21, 46 stars and 5 forks. React stack is conventional; Supabase/cloud + feature breadth add moving parts. | Self-hosting can start on free tiers, but free cloud/API quotas are external dependencies; README names an optional free Gemini API key. | **Mine components, don’t adopt wholesale.** Reuse MIT code/patterns only after replacing ingestion/provenance. |
| **C. Deliberately tiny PWA** | One installable web page: Now / Changed / Uncertain, local IndexedDB, import from exported/API data, no chat. | Excellent clarity and portability; weakest autonomous source access/background reliability. | Single web codebase, easiest to maintain; desktop PWA installation differs by browser. | Strong: can be entirely local and deterministic. | **Best one-week falsification prototype**, not final autonomous assistant. |
| **D. MV3 side panel + local evidence worker** | Chromium extension side panel + source highlights; localhost Node/Python worker; SQLite evidence ledger; Classroom API first, explicit user-authorized DOM capture only as fallback. | Best fit for observed failures: stays beside source, shows “why I think this,” and can refuse all-clear when coverage is partial. | Extension APIs and LMS DOM can change; local worker adds packaging. Core truth must not depend on DOM selectors. | Strong if parsers/rules are local and LLM calls optional. | **Recommended MVP architecture.** |
| **E. Tauri desktop companion** | Tauri 2 shell + web UI + Rust/SQLite worker; browser extension or OAuth/API feeds it. | Strong offline state, background work and durable project memory; can host the same postcard UI. | More build/release complexity than D, but Tauri uses the OS webview instead of bundling a browser. | Strong after install; no mandatory cloud. | **Upgrade path** if background scheduling/restarts become decisive. |
| **F. Radical source lens + postcard, no dashboard** | Browser annotations on the original LMS + one launch/daily postcard showing only changed/action/uncertain claims. Chat is secondary and invoked from a claim, never the home screen. | Maximizes provenance and minimizes context switching; makes ambiguity visible instead of inventing a canonical task record. | UI surface is intentionally small. Cross-LMS adapters still need per-LMS maintenance. | Strong; can run deterministically with optional models. | **Recommended interaction model.** Combine with D technically. |

### Electron fallback

If a consistent embedded Chromium runtime becomes necessary, Electron is mature but inherits Chromium’s multi-process architecture and carries a larger runtime footprint than a system-webview approach. Do not choose it merely for familiarity when the target is one student’s low-maintenance local companion.

## Executed source/code checks

1. **Private baseline — primary, 2026-10-25.** context/CLASSROOM_RECONNAISSANCE.md was read directly. It records 48 formal current-course cards, 14 displayed Missing, a Stream-only essay, future project milestones in PDFs, a To-do/detail status disagreement, group-only uploads and connector gaps. No names, grades or school-only URLs are reproduced here.
2. **Target non-overwrite check — primary, 2026-10-25.** results/R25C.md returned 404 on main before writing.
3. **Shiori source audit — primary code, 2026-10-25.** extension/content-classroom.js scrapes selectors including .h3X2ie, .K3Qzod, .YVvGBb and .Ik5nvb; background.js deduplicates by lower-cased title and uses new Date(str); manifest.json is MV3. Repository metadata reported MIT license and the activity counts/dates above.
4. **Prototype execution — local, 2026-10-25.** R25C_prototype.html was generated as dependency-free HTML/JS and parsed successfully with Python HTMLParser. A Chromium headless screenshot attempt timed out in this container; therefore no claim of browser-render validation is made.

## Source ledger — public web, checked 2026-10-25

### Primary / official

- Gemini Classroom connected app for students: https://support.google.com/gemini/answer/16865250 — assignment details, due dates, announcements and study plans; students must be 18+; school/admin availability applies.
- Classroom API resource model: https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure — CourseWork, CourseWorkMaterials, Announcements, attachments and submissions are distinct entities.
- Classroom OAuth scopes: https://developers.google.com/workspace/classroom/guides/auth — narrow read-only scopes exist; public apps using user-data scopes may require verification.
- OAuth sensitive-scope verification: https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification — personal/testing exceptions exist; production use may require review.
- Chrome side panel: https://developer.chrome.com/docs/extensions/reference/api/sidePanel — Chrome 114+ MV3 and persistent side-panel UI.
- Brave extension compatibility: https://brave.com/learn/using-chrome-extensions-in-brave/ — Brave states Chrome Web Store extensions and MV3 work in Brave.
- Tauri architecture/start: https://v2.tauri.app/concept/architecture/ and https://v2.tauri.app/start/ — system-webview architecture; project docs state a minimal app can be less than 600 KB.
- Electron process model: https://www.electronjs.org/docs/latest/tutorial/process-model — Chromium-style main/renderer multi-process model.
- WCAG 2.2 use of color: https://www.w3.org/WAI/WCAG22/Understanding/use-of-color — state must not be conveyed by color alone.
- OpenCode models: https://opencode.ai/v2/docs/console/models/ — many free models are explicitly described as limited-time; treat them as opportunistic workers, not a hard dependency.

### OSS primary code

- Shiori v1: https://github.com/kaorii-ako/Shiori-v1 — MIT.
- Classroom content script: https://github.com/kaorii-ako/Shiori-v1/blob/master/extension/content-classroom.js
- Background worker: https://github.com/kaorii-ako/Shiori-v1/blob/master/extension/background.js

### Community anecdote, not prevalence evidence

- Canvas users reporting To-do omissions / source fragmentation, Aug–Sep 2026:
  - https://www.reddit.com/r/canvas/comments/1vzkcos/assignments_not_showing_up_in_to_do_list/
  - https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/
  These are self-selected anecdotes, but they independently mirror the private baseline’s “not one canonical list” problem.

## Product behavior implied by the evidence

- **Home is not a dashboard.** It is a compact postcard with a handful of claims: Do now, Changed, Uncertain and Coverage gaps.
- **Every claim is a source receipt.** Show source type, observed timestamp, evidence pointer, inferred fields and what is not known.
- **Conflicts remain conflicts.** Never silently resolve To-do vs detail, PDF vs later announcement, or team ownership using “latest wins.”
- **No universal red Missing state.** Separate LMS-displayed state, assistant interpretation and student choice such as intentional defer, team-owned, requires participation and human-only.
- **Chat becomes a drill-down tool.** Why is this here?, compare these sources, or help with allowed research starts from a claim, so provenance is already attached.
- **Coverage is first-class.** The product can say “3 of 4 linked PDFs read; comments unverified” and must not show all-clear while mandatory sources are blocked.
- **Model routing is degradable.** Dates/status/source graph are deterministic. Optional LLMs interpret ambiguous prose; temporary free models can disappear without breaking core task awareness.

## Falsification / next test

Run a prespecified two-week shadow tournament with consented or synthetic coursework packs across Classroom plus at least one other LMS. Conditions: **A** native LMS + Gemini where eligible, **B** tiny PWA postcard, **C** source-lens extension. Ground truth is adjudicated from source packs while preserving genuinely ambiguous cases. Measure consequential obligations found, false obligations, false all-clear, wrong status/owner, seconds/day, clicks to source, student correction rate, accessibility issues and voluntary abandonment.

**Kill the custom product if native LMS + Gemini matches the custom conditions on consequential recall and conflict handling while requiring materially less attention.** Prefer Tauri only if restart/background reliability materially improves outcomes over extension + localhost.
