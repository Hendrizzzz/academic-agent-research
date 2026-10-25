# NUX10 evidence ledger

**Checked:** 2026-10-25  
**Purpose:** public evidence supporting the design tournament. Public anecdotes are treated as anecdotes, not prevalence estimates. No school account was edited and no public source received private school identifiers.

## 1. Private seed — design failures to reproduce

Source: [CLASSROOM_RECONNAISSANCE.md](../../context/CLASSROOM_RECONNAISSANCE.md), read directly on 2026-10-25.

De-identified patterns used as test fixtures:

- eight concurrent courses with heterogeneous work formats;
- a substantive obligation found in a Stream post rather than a formal assignment;
- future project milestones embedded in a PDF;
- a visible To-do/detail status disagreement;
- a later announcement contradicting an earlier schedule;
- group work where one teammate uploads while other members have different visible actions;
- external Forms/Turnitin-like handoffs;
- human-only attendance/photo/personal-reflection requirements;
- browser-visible course files that were not all reachable through a connector;
- tested Gmail searches that did not recover useful Classroom notifications.

These are one student's observed conditions, not population prevalence.

## 2. Official platform evidence

| Source | Verified point | Design consequence |
|---|---|---|
| [Google Classroom calendar help](https://support.google.com/edu/classroom/answer/6272985) | Only items with due dates appear in Classroom/Google calendars. | A calendar cannot be the completeness oracle for undated obligations. |
| [Gemini + Google Classroom](https://support.google.com/gemini/answer/16865250) | Eligible students 18+ can ask Gemini for recent assignments, due dates/details and announcements; school admin controls connection. | Treat Gemini @Classroom as a serious zero-build control condition. |
| [Classroom push notifications](https://developers.google.com/workspace/classroom/best-practices/push-notifications) | Course-work feed covers CourseWork and StudentSubmission changes; registrations require OAuth/PubSub and expire after a week. | Push can reduce polling for formal work but is not a complete Stream/comment change bus. |
| [Classroom assignment workflow](https://developers.google.com/workspace/classroom/tutorials/assignment-workflows) | Student submission comments are not exposed through the API. | “API-connected” must not be displayed as “all sources checked.” |
| [Classroom turnIn](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn) | Turn-in is limited to the owning student **and** the developer project that created the coursework or an add-on attachment on it. | An independent student app cannot promise generic official-API submission for arbitrary teacher-created work. |
| [Classroom manage coursework](https://developers.google.com/workspace/classroom/guides/manage-coursework) | StudentSubmission modification has creator-project restrictions; attachment metadata access can differ from CourseWork access. | Separate read coverage from action authority and attachment coverage. |
| [Schoology overdue rules](https://uc.powerschool-docs.com/en/schoology/latest/overdue-notifications-for-students-and-parents) | LTI/external-tool items can have due dates yet Schoology does not automatically detect their submissions. | “Overdue” can be an integration state, not a fact about student completion. |
| [Moodle Timeline](https://docs.moodle.org/501/en/Timeline_block) | Timeline visibility depends on due/reminder fields; only five activities per course show before “more”; access restrictions can hide work until accessible. | Cross-LMS normalization must preserve native visibility semantics. |
| [Blackboard calendar](https://help.blackboard.com/copilot/Learn_-_Student_-_Ultra_-_Stay_in_the_Loop_-_Calendar) | Some non-graded items with due dates do not appear automatically in the course calendar. | A universal calendar view still misses platform-specific obligations. |
| [Teams assignment turn-in](https://support.microsoft.com/en-us/education/assignments/turn-in-an-assignment-in-microsoft-teams) | Group assignments can require only one member to turn in; status/action labels change by state. | Group ownership must be modeled separately from individual “done/missing.” |

## 3. Public lived-experience signals

These are self-selected public reports and are used to generate failure hypotheses, not to estimate frequency.

- [Canvas student/professor thread, 2026-08-27](https://www.reddit.com/r/canvas/comments/1vzkcos/assignments_not_showing_up_in_to_do_list/): students report known assignments absent from To-do; a professor describes To-do as unreliable when instructors put dates in page text rather than the due-date field and advises checking Modules.
- Public Canvas/teacher threads found during the search repeatedly describe the behavioral consequence of students relying on automated To-do/calendar views and instructors responding with master checklists, weekly modules, or “one source of truth.” These reports conflict in details, which is itself useful: the UI should expose source scope instead of pretending one universal workflow.

## 4. Existing augmentation pattern

- [Tasks for Canvas / BetterCampus](https://chromewebstore.google.com/detail/tasks-for-canvas-%E2%80%93-now-su/kabafodfnabokkkddjbnkgbcbmipdlmb) was listed with **1,000,000 users** and supports Canvas, Blackboard and D2L Brightspace. Its premise is an in-place better To-do/sidebar.
- [Better Canvas source](https://github.com/UseBetterCanvas/bettercanvas) implements UI augmentation such as better To-do, assignment/announcement previews and reminders.

**Inference, not proof:** students already accept extensions that augment an LMS in place, so an evidence sidecar has a lower interaction novelty burden than a wholly separate academic operating system. Adoption figures do not demonstrate safety, accuracy or suitability for Classroom.

## 5. Browser/local feasibility

| Source | Verified point | Consequence |
|---|---|---|
| [Chrome Side Panel API](https://developer.chrome.com/docs/extensions/reference/api/sidePanel) | Chrome 114+ MV3 supports persistent extension UI alongside webpages and site-specific availability. | A contextual sidecar is technically plausible without replacing the LMS. |
| [Extension service-worker lifecycle](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle) | Service workers can terminate after ~30 seconds of inactivity and should persist state. | Do not put durable academic memory only in the extension worker. |
| [Native messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging) | Extension pages/service worker can communicate with a local native app. | Sidecar + local SQLite daemon is a plausible local-first split. |

No extension or scraper was built or run against a real school account in NUX10.

## 6. AI-worker / zero-spend feasibility

| Source | Verified point | Consequence |
|---|---|---|
| [OpenCode CLI](https://opencode.ai/v2/docs/cli) | **opencode run** is explicitly designed for scripts/automation; a background service mode exists. | A local orchestrator can dispatch bounded non-interactive jobs. |
| [OpenCode permissions](https://docs.opencode.ai/docs/permissions/) | Actions can be allow/ask/deny; defaults are permissive for many operations. | Unattended workers need explicit deny rules for network, external directories, destructive actions and submission-like operations. |
| [OpenCode models](https://opencode.ai/v2/docs/console/models/) | Several current “Free” models are described as free **for a limited time**. | Free-model routing is opportunistic, not a durable product dependency; fail closed rather than silently change privacy/provider policy. |
| [OpenAI ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus) | API usage is separate from the ChatGPT subscription; eligible participating tools may share included allowance only after authorization. | Plus does not imply a prepaid general API budget. |
| [Codex with ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) | Codex CLI can sign in with ChatGPT; plan limits apply. | Existing Codex entitlement can be a bounded local worker where its product flow fits, without assuming API credits. |

## 7. HCI evidence

- [Amershi et al., CHI 2019](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/) proposed 18 human-AI interaction guidelines and validated them through multiple rounds including 49 design practitioners evaluating 20 AI products. Particularly relevant here: make capability/quality clear; support dismissal/correction; scope service when uncertain; explain why; provide global controls; notify about change.
- [2026 learning-analytics-dashboard meta-analysis](https://doi.org/10.1016/j.iheduc.2026.101119) pooled 21 controlled studies. The reported student-facing effect was small (g=0.287); heterogeneity was high and the 95% prediction interval crossed zero. This does **not** show dashboards are bad; it argues against treating “build a dashboard” as an evidence-backed default intervention.

## 8. Evidence boundaries

NUX10 did **not** run interviews, a real multi-LMS account study, an extension, a background daemon, or any school submission. The comparison scores in the prototype artifact are hypotheses. Public anecdotes are not representative samples. Official documentation establishes platform behavior and constraints but not how often the private seed's failure modes occur for other students.
