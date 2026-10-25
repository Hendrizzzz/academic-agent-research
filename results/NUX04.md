---
id: NUX04
status: done
investigated_at: 2026-10-25
---

# NUX04 — Desktop workspace with agent operations

## Bottom line

**Do not start by building another multi-agent desktop.** First pilot a thin, local-first **academic operations workspace** that makes task evidence and history durable while delegating actual work to tools the student already has. The strongest zero-new-spend baseline is ChatGPT desktop Work on Plus with a local project folder and an explicitly shared signed-in browser tab; Codex or OpenCode can be workers. Current Work can use local folders and an authorized built-in browser, and OpenCode officially supports ChatGPT Plus sign-in. See `research/NUX04_EVIDENCE.md`.

The private Classroom reconnaissance makes the missing layer clear: one obligation existed only in Stream, project milestones lived in a PDF, dashboard/detail status conflicted, group submission could be asymmetric, external Forms/Turnitin existed, and some work required genuine human participation. A normal agent chat or LMS to-do cannot represent that safely.

## Prototype decision

Prototype `prototypes/NUX04-desktop-workspace.html` as **one goal, not many agents**:

- **Left:** task/project files plus a source-coverage meter. “All clear” is disabled when sources are stale, blocked or unchecked.
- **Center:** outcome, requirements, artifacts and evidence. Every requirement carries source + last-checked state; contradictions remain visible instead of being silently resolved.
- **Right:** a readable event history (“Stream checked → PDF requirement added → draft created → verification blocked”) with low-level worker/tool logs hidden behind progressive disclosure. A live browser is docked only after explicit sharing; external/irreversible actions get a separate approval gate and post-action receipt.

This borrows the useful shell pattern from VS Code Agents (Files/Changes/Tasks/Browser) and Cline’s durable task/checkpoint history, while avoiding their developer-centric “supervise sessions” mental model. Public 2026 user reports about VS Code/ChatGPT agent surfaces repeatedly describe mode/session confusion; they are anecdotal, but consistent with minimizing visible agent identities.

## Strongest competing solutions

**No-build:** ChatGPT Work + plain `tasks/`, `sources/`, `artifacts/`, `receipts/` files. **Power-user:** VS Code Agents or Cline. **Model-flexible:** OpenCode; its repo was active on Oct 25 and is MIT-licensed. **Full custom shell:** defer until evidence shows the above cannot recover state or communicate provenance reliably.

Classroom’s API is useful for read normalization, but push notifications require Cloud Pub/Sub billing and submission mutation is constrained; strict zero-spend should prefer read-only polling plus authorized-browser fallback. Canvas, Moodle, Teams and Blackboard also expose different partial task projections, so normalize evidence/state transitions—not one LMS dashboard.

## Next falsifiable experiment

Run `research/NUX04_TEST_PROTOCOL.md` on eight synthetic/de-identified scenarios. Compare the no-build baseline with the prototype on obligation recall, false “done/all clear,” provenance lookup time, conflict detection, human-only escalation and restart recovery. Build a native shell only if the prototype materially wins.

## What we didn't ask

Keyboard/screen-reader quality, battery/background cost, managed-school browser policy, provenance-review frequency, and whether visible source debt increases anxiety.

## Overlooked opportunities

Make **coverage debt** and **submission receipts** portable across LMSes; keep state in plain Markdown/JSON so any future worker can resume it.

## What would change my recommendation

Build the thin shell if Work cannot reliably resume from local task packets plus authorized browser state, or if testing shows mode/history fragmentation causes repeated misses. Shrink further to only an evidence ledger if official Classroom/MCP sources close the browser gaps.
