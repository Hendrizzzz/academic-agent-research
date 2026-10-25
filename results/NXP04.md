---
id: NXP04
status: done
investigated_at: 2026-10-25
---

# NXP04 — Cross-platform user pain tournament

**Bottom line.** The dominant failure is **false completeness**, not missing AI prose generation: students treat To-Do, Calendar, Activity or Overdue as an inventory, although those surfaces filter out legitimate work. The private October 25 Classroom observation found one substantive Stream-only task alongside 48 formal cards, milestone requirements in PDFs and contradictory status views; it is one account, not prevalence evidence. Public Canvas students independently describe missed mobile tasks and a manual weekly spreadsheet workaround. [Original private source](../context/CLASSROOM_RECONNAISSANCE.md) · [Canvas student/teacher thread, September 2026](https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/).

## Tournament: where student work disappears

| Ecosystem | Real/documented failure | Best current workaround → transferable interaction |
|---|---|---|
| **Google Classroom** | Announcements, Materials and formal CourseWork differ; notification complaints and the private Stream-only task undermine To-do completeness. | Check Stream, Classwork, comments and linked files → **source-by-source coverage receipt**. [API](https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure) |
| **Canvas** | Mobile/To-Do omissions, undated or module-only work; iCal feed excludes To-Do items. | Desktop Modules + weekly spreadsheet + optional iCal → **rolling 7-day + undated change log**. [Student reports](https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/) · [iCal limits](https://community.instructure.com/en/kb/articles/662804-unknown) |
| **Moodle** | Student seeks cross-course list; Timeline requires dated/completion-configured, accessible items (documented for 3.11). | Native Timeline + ICS export + course scan → **explicit release/deadline visibility**. [Student](https://www.reddit.com/r/moodle/comments/16pbbv1/moodle_extension_to_list_all_assignments_in_one/) · [Docs](https://docs.moodle.org/311/en/Timeline_block) |
| **Blackboard** | Activity Upcoming initially shows five; dismissals disappear; non-graded dated items need not enter Calendar. | Expand Activity + inspect Course Content and Details → **never interpret absent alert as absent task**. [Docs](https://help.anthology.com/blackboard/student/en/getting-started/navigate-outside-a-course/activity-page.html) |
| **Schoology** | External/LTI submissions cannot automatically produce overdue detection; a student built checkboxes. | Materials/Updates + [Schoology Plus](https://github.com/aopell/SchoologyPlus) or checklist → **external-completion reconciliation**. [Vendor](https://uc.powerschool-docs.com/en/schoology/latest/overdue-notifications-for-students-and-parents) |
| **Teams for Education** | Attachment ≠ Turn in; students report upload-without-submit anxiety. | Confirm Turn-in timestamp in Assignments → **verified submission state, not file presence**. [Student](https://www.reddit.com/r/MicrosoftTeams/comments/m40jdm) · [Microsoft](https://support.microsoft.com/en-us/education/assignments/view-and-navigate-your-assignments-student) |
| **Messaging/email/other sites** | Requirements and changes migrate into chat, syllabus, forms, external sites or teacher email. | Read-only leads + human confirmation → **source confidence, revision history and ownership**. [Professor account](https://www.reddit.com/r/Professors/comments/1n1mn1c) |

**Winner now:** **No new app**—native LMS, calendar where supported, and a tiny source-linked Sheet with columns for task, latest instruction, channel checked, last checked, evidence, deadline ambiguity and submission receipt. This is genuinely zero-extra-cash, though not zero-maintenance. If checks become burdensome, test a **read-only change/coverage overlay**, *before* a full agent. Existing [Canvas Task Manager](https://github.com/ansidian/Canvas-LMS-Task-Manager) and [Canvas Learning Agent](https://github.com/zijinz456/learning-agent-canvas-extension) demonstrate alternative interaction patterns; neither was installed or validated here.

**What we didn't ask.** How many instructor updates never become formal tasks? Which institutions prohibit extensions or API tokens? Can teachers cheaply publish a canonical task-and-revision line? Does a simple once-daily discrepancy postcard beat another dashboard, including for keyboard/screen-reader users?

**What would change my recommendation.** A consented read-only witness recovering meaningful tasks that the Sheet baseline misses, or cutting repeated checking without false “all clear” or false “submitted” claims. Prefer first-party school-enabled integrations if they prove equivalent coverage.

**Next falsifiable experiment.** Anonymize the 48-card/Stream/PDF seed; add 24 synthetic cross-LMS visibility and submission-state traps. Counterbalance native+Sheet, source-receipt overlay and full-agent mock; score critical-task recall, false-all-clear rate, correct submission evidence, alerts and human minutes/week. **Zero missed high-stakes seed tasks and zero false submission confirmations** are the initial safety gates, not claimed outcomes. No new user testing or app execution occurred. Detailed evidence and protocol: [NXP04_EVIDENCE.md](../research/artifacts/NXP04_EVIDENCE.md). Emergent questions: [EMERGENT_QUESTIONS.md](../research/EMERGENT_QUESTIONS.md).
