# NUX04 evidence notes — desktop workspace with agent operations

Investigated 2026-10-25. Public sources were checked on the stated date; repository activity is a point-in-time observation, not a durability guarantee.

## 1. Existing surfaces are already close to the desired shell

- **ChatGPT desktop Work/Codex.** OpenAI documents that desktop Work can open local folders, while Codex works with local folders/repositories/terminals; the desktop app also has a built-in browser that can use a shared authenticated page with explicit permission. Plus includes Work and Codex access. This makes a no-build pilot realistic before creating a new shell.  
  Sources: https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex ; https://help.openai.com/en/articles/20001277-using-the-built-in-browser-in-the-chatgpt-desktop-app ; https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan
- **VS Code Agents window.** The current Agents window combines session history with Files, Changes, Terminal/Tasks and Browser; worktrees isolate parallel tasks. This is the closest mainstream precedent for a desktop “operations workspace,” but it remains developer-shaped.  
  Sources: https://code.visualstudio.com/docs/agents/run/agents-window ; https://code.visualstudio.com/docs/agents/run/sessions/manage-sessions ; https://code.visualstudio.com/docs/agents/run/browser-tools
- **Cline.** Tasks persist conversation/tool history, file changes use checkpoints, browser state is part of the task, and interrupted work can resume. This is strong evidence for a readable event history + reversible checkpoints rather than a dashboard of autonomous subagents.  
  Sources: https://github.com/cline/cline/blob/main/apps/vscode/README.marketplace.md ; https://github.com/cline/cline/blob/main/docs/core-workflows/task-management.mdx ; https://github.com/cline/cline/blob/main/docs/core-workflows/checkpoints.mdx
- **OpenCode.** Official docs currently support ChatGPT Plus/Pro sign-in instead of a separate API key and list desktop/terminal/IDE surfaces; current Zen docs list several free models. GitHub metadata checked 2026-10-25 showed `anomalyco/opencode` pushed the same day, MIT licensed. This is a credible zero-new-spend worker option, not evidence that its desktop UI solves academic provenance.  
  Sources: https://opencode.ai/v2/docs/providers ; https://dev.opencode.ai/ ; https://dev.opencode.ai/docs/zen/
- **Smaller open-source references.** OpenYak exposes local projects/tasks/transcripts, a shareable browser, visible progress and scoped approvals; Dex emphasizes live steps and risky-action approvals; Pixie combines Files/Preview/Git/Browser/Terminal and scheduled tasks. They are useful pattern libraries, but their smaller/newer ecosystems make them poor foundations for a student-critical workflow without independent install/restart testing.  
  Sources: https://github.com/openyak/openyak ; https://github.com/Chethan616/Dex ; https://github.com/pixie-agent/pixie

Point-in-time GitHub checks on 2026-10-25:
- `anomalyco/opencode`: pushed 2026-10-25, MIT.
- `cline/cline`: pushed 2026-10-24, Apache-2.0.
- `openyak/openyak`: pushed 2026-09-05, Apache-2.0.

## 2. The academic truth model must be richer than a to-do list

The private `context/CLASSROOM_RECONNAISSANCE.md` was read directly. De-identified design-driving observations: a formal obligation existed only in Stream; project milestones lived inside a PDF; To-do and detail status disagreed; a group task used one member's upload; some work used external Forms/Turnitin; and some tasks required genuine human participation or personal authorship. These patterns require source-linked requirements, conflicts, human-only gates and proof-of-submission states.

Google's current Classroom model confirms that CourseWork, CourseWorkMaterials and Announcements are separate stream resources, with StudentSubmission state separate again. Student read scopes exist, but modifying submissions is further constrained by the developer project associated with the coursework. Classroom push notifications require Cloud Pub/Sub and Google's setup guide says billing must be enabled, so push is not a clean strict-zero-spend default.  
Sources: https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure ; https://developers.google.com/workspace/classroom/guides/manage-coursework ; https://developers.google.com/workspace/classroom/best-practices/push-notifications

Cross-LMS dashboards are also partial projections, not universal truth:
- Canvas supports to-do/agenda/recent-activity views and, in 2026, a customizable coursework widget. https://community.instructure.com/en/kb/articles/662818-how-do-i-use-the-to-do-list-and-sidebar-in-the-dashboard-as-a-student
- Moodle's Timeline can hide restricted activities until they become viewable, shows only five activities per course initially, and limits overdue history. https://docs.moodle.org/503/en/Timeline_block
- Teams divides work into Upcoming/Past Due/Completed with turn-in state. https://support.microsoft.com/en-us/education/assignments/view-and-navigate-your-assignments-student
- Blackboard's Activity Stream mixes deadlines, overdue work and grades. https://help.blackboard.com/copilot/Learn_-_Student_-_Ultra_-_Stay_in_the_Loop_-_Activity_Stream

Therefore adapters should normalize **evidence and state transitions**, not attempt to mimic one LMS dashboard.

## 3. HCI implications

Microsoft's HAX guidance recommends communicating what the system can do, supporting correction, and making AI behavior understandable over time. Microsoft's 2024 human-agent communication review identifies transparency/control gaps, while its current agent-risk guidance explicitly calls for visible planned actions, approvals, summaries, and stop mechanisms. A 2026 Google study of developer-authored agent rules found participants relied on “vibe checks” because rule-following lacked traceability, arguing for stronger attribution/traceability.  
Sources: https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/ ; https://www.microsoft.com/en-us/research/publication/human-agent-interaction-challenges/ ; https://learn.microsoft.com/en-us/security/zero-trust/sfi/manage-agentic-risk ; https://research.google/pubs/from-black-box-to-toolbox-human-centered-explainability-in-developer-authored-agent-rules/

Public user reports are anecdotal but converge on a warning: multiple agent/work modes create mental-model confusion and manual supervision costs. Treat these as hypothesis generators, not prevalence estimates.  
Sources: https://www.reddit.com/r/vscode/comments/1t5nr0h/vs_code_insiders_agents_app_discussion/ ; https://www.reddit.com/r/ChatGPT/comments/1wsbj98/the_chatgpt_appweb_experience/ ; https://www.reddit.com/r/ClaudeCode/comments/1vtfawm/how_are_you_running_multiple_coding_agents_at_the/

## 4. Design decision

The prototype intentionally exposes **one goal + an event/history lane**, not named worker agents. Low-level tool/model details are progressive disclosure. The stable state lives in plain task/source/artifact/receipt files so a fresh model session can reconstruct work. Browser access is an explicit, revocable capability. “All clear” is unavailable while source coverage is incomplete. External submission stays a separate gated operation with post-action read-back evidence.
