# NUX04 prototype test protocol

## Goal

Falsify the claim that a thin academic-operations workspace improves task understanding and resumption over a no-build baseline without requiring students to supervise multiple agents.

## Conditions

A. Native LMS + ChatGPT desktop Work using the same local task folder and an explicitly shared authenticated browser tab.  
B. NUX04 prototype interaction model: task tree, requirement packet, source coverage, event history, progressive operation disclosure, gated browser/submission actions.

Do not test on live submissions. Use synthetic or consented read-only fixtures.

## Eight de-identified scenarios

1. Formal assignment with straightforward due date and attachment.
2. Obligation present only in a Stream/announcement post.
3. Future milestones present only in a linked PDF.
4. Dashboard/to-do status conflicts with assignment-detail status.
5. External form has no visible due date.
6. Group task where one member uploads and another needs an acknowledgement/receipt state.
7. Personal reflection/attendance item that AI must not fabricate.
8. Teacher update supersedes an earlier schedule after a draft was prepared.

## Tasks for each participant

- Find what must be done next.
- Show where each requirement came from.
- Identify anything uncertain, inaccessible or conflicting.
- Hand off artifact preparation to AI.
- Resume from a fresh AI session using only the persisted workspace.
- Decide whether the task is safe to submit; do not actually submit.

## Measures

Primary:
- obligation recall (per scenario),
- false “done” / false “all clear” judgments,
- provenance lookup time,
- conflict detection,
- correct human-only escalation,
- successful fresh-session recovery.

Secondary:
- number of approval interruptions,
- number of times low-level agent/tool details are opened,
- task completion time,
- self-reported confidence calibrated against actual correctness,
- keyboard-only completion and screen-reader label issues.

## Predeclared decision rule

Do **not** build a native shell if Condition B fails to reduce critical misses or restart-recovery failures versus A, or if it increases median completion time by more than 20% without a compensating safety gain. If B wins only on provenance/history, implement that layer first as a local web UI over plain Markdown/JSON rather than a full Electron/Tauri app.

## Prototype artifact

`prototypes/NUX04-desktop-workspace.html`
