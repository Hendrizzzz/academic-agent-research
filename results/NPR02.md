---
id: NPR02
status: done
investigated_at: 2026-10-25
---

# NPR02 — Competing app form tournament

## Bottom line

**Conditional winner: a small local background worker with a localhost evidence desk, plus an *optional* point-of-reading browser extension. Do not start with Electron/Tauri or hosted SaaS.** More importantly, run a no-build/manual + existing OpenCode/ChatGPT harness baseline first: a new app is justified only if it prevents misses and lowers weekly effort. Evidence and [scored seven-form tournament](../research/artifacts/NPR02_evidence.md) suggest an aspirational **89/100 hybrid, 80 service, 72 desktop, 67 extension, 66 script harness, 65 hosted, 58 no-build**. These are explicit, subjective design-criterion scores, **not measured usage outcomes**.

## Strongest evidence and real-student consequence

I read the [original private 2026-10-25 reconnaissance](../context/CLASSROOM_RECONNAISSANCE.md). Eight current courses exposed 48 formal cards, but a consequential task appeared only in Stream, future milestones only in a PDF, and some To-do versus detail states differed. A browser-visible document failed a separate connector lookup; group upload and human participation have different owners and evidence. An always-on assignment-list clone would still miss essential work. The product's useful primitive is **versioned source evidence + access gaps + explicit handoff/receipt states**, not an omnipotent completion checkbox.

Google documents student-readable [announcements](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements/list?hl=en) but its [REST inventory](https://developers.google.com/workspace/classroom/reference/rest) does **not** provide a general list of every post/comment under courses.posts. More decisively, [Classroom turnIn](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn) is restricted to the developer project associated with the coursework/add-on: ordinary third-party API submission cannot be promised. Cloud Pub/Sub [push notifications](https://developers.google.com/workspace/classroom/best-practices/push-notifications) require billing setup and do not cover all channels. Chrome [MV3 extension workers sleep](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle); they are capture companions, not the unattended scheduler.

## Genuine alternatives and proposed build

**Serious no-build:** native Classroom, Calendar, a maintained task/source ledger, plus existing interactive ChatGPT/OpenCode; supplement with [ClassFetch](https://github.com/DeeptejD/ClassFetch) for user-triggered attachment downloads. For Canvas campuses, try existing [canvas-mcp](https://github.com/vishalsachdev/canvas-mcp) before writing an adapter. [OpenCode officially documents ChatGPT Plus OAuth](https://opencode.ai/docs/providers) and some free models, but this does not establish independent API credits, unlimited use or unattended model access. Fail gracefully to deterministic local scans and an actionable human handoff.

If warranted: a modest Python/Node process, SQLite evidence ledger, localhost read-only UI, scoped LMS API adapters, and an optional browser capture bridge for permitted browser-only content. Keep school-platform submission manual/explicit unless a *supported* write channel and subsequent authoritative read-back are demonstrated. Personal facts, handwriting, attendance and team upload ownership must remain human-provided. Desktop packaging is optional later; hosted data processing remains a distinct consent/cost hypothesis.

## What we didn't ask

Would school device policy block extensions/OAuth? How does laptop sleep change the promised freshness window? Can a simple teacher posting convention eliminate hidden tasks upstream? Does mobile accessibility outweigh continuous monitoring? Is maintaining DOM selectors costlier than manual review?

## What would change my recommendation

A sanctioned, comprehensive student read-and-submit API would weaken the extension and manual-submission case. Real restrictions on local installation would favor no-build. If a counterbalanced, consented 12–20-case test shows the manual harness matching or outperforming the hybrid at lower weekly effort, **build nothing**. Conversely, repeatable browser-only missed obligations with tolerable capture friction justify the bridge.

**Next falsifiable experiment:** pit no-build, contextual capture, local desk and hybrid against hidden Stream/PDF, incomplete pagination, conflicting updates, human participation, group receipts and quiet ordinary weeks. Record missed obligations, false all-clears, source-verification time, weekly interventions and restart recovery. **No real account modifications performed.**

**Prototypes:** [A — contextual lens](../research/artifacts/NPR02_lens.html) vs [B — local evidence desk](../research/artifacts/NPR02_desk.html). [Method, full scoring, sources, and protocol](../research/artifacts/NPR02_evidence.md). [Seven synthetic guard tests](../research/artifacts/NPR02_logic.test.cjs) passed on a local copy under Node 22.16.0; neither UI nor LMS integration has been browser-tested.
