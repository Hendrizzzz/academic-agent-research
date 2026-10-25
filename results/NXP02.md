---
id: NXP02
status: done
investigated_at: 2026-10-25
---

# NXP02 — Teacher communication reality

**Bottom line.** The student's real workload is not a static LMS task list; it is a **mutable, unevenly delivered stream of teacher communications**. Investigate a *source-linked change/clarification ledger* before building another planner, much less a fully autonomous submitter.

**Ground truth.** I read the [full original private Classroom reconnaissance](../context/CLASSROOM_RECONNAISSANCE.md), not only the sanitized index. Its 2026-10-25 snapshot covered 8 enrolled courses and 48 formal cards, yet found a consequential essay only in a Stream post, milestones embedded in a linked guide, teacher comments amending expectations, revised event timing, and conflicting To-do/detail status. These are **single-account observations, not live states or general prevalence**. Google explicitly supports [scheduled announcements](https://support.google.com/edu/classroom/answer/6020270), [reused posts](https://support.google.com/edu/classroom/answer/6272593), and separate coursework/announcement/material records. Canvas permits [edits without student notice](https://community.instructure.com/en/kb/articles/660645-how-do-i-edit-an-announcement-in-a-course); its [notification defaults](https://community.instructure.com/en/kb/articles/387041-unknown) can delay or omit change alerts. A [2026 educator discussion](https://www.reddit.com/r/Professors/comments/1wz8eqt/announcements/) describes mandatory clarifications delivered only as announcements, while a commenter says students rely on calendars. These voices are **anecdotal**.

## Communication-event taxonomy → product consequence

| Teacher event | Handling required |
|---|---|
| Draft → schedule → publish | Separate invisible drafts, visible posts and actual first-seen time. |
| Duplicate, reuse, import | New course/audience may inherit outdated text, rubric or attachment. |
| Edit, correct, retract | Show source-version differences even if **no notification** is sent. |
| Clarify in comment, Stream, PDF, rubric | Link precise evidence to a task without requiring a formal assignment card. |
| Target individual, section or group | Resolve applicability and overrides; never impose one class-wide deadline. |
| Announce by email, verbally or outside LMS | Permit student-supplied capture, mark unverified; do not read private chats unsolicited. |
| Change hand-in or participation rule | Distinguish team upload, individual acknowledgement, external form and live evidence. |

**Key technical limit.** Classroom's [push notifications](https://developers.google.com/workspace/classroom/best-practices/push-notifications) cover roster changes and coursework/submissions—not announcements or comments. Its [announcements API](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements) can be polled, while comments and independently changing attachments need permitted complementary witnesses. Canvas, Moodle, Schoology, Blackboard and Teams each have different notification and release behaviors. Track **posted ≠ edited ≠ notified ≠ seen ≠ understood**, plus last check/blocked channels. A notification-only monitor cannot truthfully promise completeness.

**Serious alternatives.** **No-build:** existing LMS alerts + daily two-minute Stream/attachment sweep + calendar/Sheet exception notes. **Low-build:** periodic read-only APIs and a local browser clipper feeding a source-linked change ledger. **Radically upstream:** teachers publish a two-line change receipt: “what changed / applies to whom / effective when / canonical link.” The [MIT Classroom-to-Discord notifier](https://github.com/jozsefsallai/discord-google-classroom) demonstrates polling but is neither a complete requirement verifier nor tested here.

**What we didn't ask.** Which channel does each teacher treat as authoritative when it conflicts with a guide? Who confirms instructions heard in class without burdening teachers?

**What would change my recommendation.** A consented, blinded comparison showing the larger agent catches materially more changes than the no-build/hybrid approaches, with no false all-clears on blocked sources, correct learner-specific deadlines, and lower maintenance.

**Next falsifiable experiment.** Run the [16-fixture shadow protocol](NXP02-test-protocol.md), then a seven-day read-only, consented comparison; measure missed amendments, false assurance and review time. **No such test was run.** See [separate source evidence](NXP02-evidence.md) and new questions in [the research backlog](../research/EMERGENT_QUESTIONS.md).
