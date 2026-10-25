---
id: NUX07
status: done
investigated_at: 2026-10-25
---

# NUX07 — One-tap human involvement

## Actionable synthesis

**Bottom line:** do not build a general approval dashboard. Build an **exception-only human rail**: the assistant works silently until a missing human fact changes truth, ownership, or an irreversible external action. The private Classroom reconnaissance provides four concrete seeds: authentic handwritten/photo evidence, genuine personal-experience answers, asymmetric group uploading, and an assigned task with no displayed due date. Those are qualitatively different from ordinary model uncertainty.

The strongest external evidence points the same way. Microsoft’s 18 Human-AI Interaction guidelines were evaluated with 49 practitioners across 20 AI products; Google PAIR explicitly recommends more automation when failure tolerance is high and returning control when automation fails. Apple says alerts should be sparse/actionable and warns against duplicate notifications; its “Time Sensitive” category is for information relevant in the moment. A 2023 field experiment (N=247 workers) found fewer notification interruptions improved performance and reduced strain. This is not student-specific evidence, but it argues against modal-by-default UX.

**Recommendation:** first test a no-build baseline using current ChatGPT Work for selected signed-in web tasks plus native LMS/Drive surfaces. Work can continue remotely and pauses for input/confirmation, so it is a serious zero-new-spend comparator, but it is not an event-driven, student-specific exception queue and websites can block automation. If that baseline misses hidden/long-running academic state, build only a thin local companion (browser overlay/PWA + durable task ledger), not another full planner.

The key interaction contract is: **ask once, at the latest safe moment, with the smallest truthful choice set.** A photo request should open camera/file selection and then compare objective requirements (file type, framing, legibility heuristics) without claiming authenticity. Group ownership should be stored **task-scoped**, because Canvas normally lets one group member submit while Moodle can require all members. Unknown deadlines stay unknown; an optional “remind tomorrow” is personal metadata, never an official due date.

A critical feasibility limit reinforces browser/manual handoff: Google Classroom’s current `studentSubmissions.modifyAttachments` and `turnIn` mutations require the Developer Console project that created the coursework or an attached add-on. A generic student assistant therefore cannot promise direct API submission of arbitrary teacher-created assignments.

**Competing hypothesis:** frequent confirmations are safer. I would reject that unless testing shows the exception rail misses critical human-only cases; repeated prompts create their own attention cost and can teach users to approve reflexively.

**Next falsifiable experiment:** 24 synthetic/consented tasks, counterbalanced between (A) confirm-on-uncertainty, (B) exception rail, and (C) ChatGPT Work/native LMS baseline. Inject photo evidence, personal fact, group-role ambiguity, unknown deadline, status conflict, and final submit. Measure prompts/task, critical misses, false human asks, fabricated facts/roles, response latency, and perceived burden. The custom rail should be abandoned if it cannot reduce prompts by ~30% without increasing critical misses.

## Decision timing matrix

| Situation | Default agent behavior | When to involve the student | One-tap interaction | Escalation / fallback |
|---|---|---|---|---|
| Routine research, drafting, citations, formatting, reversible local edits | Continue silently; log provenance | Never solely because confidence is imperfect | None | Show in history/source receipt |
| Authentic photo / handwritten / participation evidence | Prepare everything around the missing evidence | When the artifact is otherwise ready, or earlier if delay threatens a **known** deadline | **Take / choose photo**; then preview against objective requirements | Queue while safe; active reminder inside a testable 24 h window; “time-sensitive” only in final hour if opted in |
| Genuine personal fact or lived experience | Draft around a typed placeholder; do not invent | At the latest point the fact blocks a truthful deliverable | Compact choice/text request tied to the exact prompt | No repeated nags; preserve “unknown” |
| User-image comparison | Run comparison after upload without extra approval | Only if objective checks fail or user must choose between candidates | **Use this / Retake** | Never claim authorship/authenticity from appearance |
| Group submission ownership unclear | Do not assume uploader from prior projects | Once, before work distribution or final submission path depends on it | **I upload / Teammate / Everyone / Not sure** | Scope answer to task/group; re-ask only on contradictory evidence |
| External/irreversible action (submit, send, share) | Prepare exact action and target | Immediately before the consequential action | **Submit now** / cancel | Require post-action read-back/receipt where possible |
| Deadline absent from authoritative source | Keep official deadline = unknown | Only if the student wants a personal planning checkpoint | **Tomorrow 7 PM / Next app open / No fallback** | Personal fallback must never overwrite later LMS data |
| Source/status contradiction | Continue safe work; retain both source claims | When the contradiction changes priority, submission state, or required action | **Open conflict** rather than “approve AI guess” | Prefer authoritative detail only when evidence supports it; keep discrepancy receipt |
| Login/permission/source unavailable | Continue with cached/readable sources and mark coverage gap | When blocked source is necessary, or an imminent known deadline makes the gap material | **Reconnect / Open source** | Batch non-urgent auth problems; never treat inaccessible as empty |

**Initial timing thresholds are hypotheses, not established optima.** The final-hour “time-sensitive” concept follows platform guidance; the proposed 24-hour active-reminder threshold needs user testing.

## Two lightweight interaction prototypes

1. **Exception queue:** [`research/artifacts/NUX07_exception_queue.html`](../research/artifacts/NUX07_exception_queue.html)  
   Demonstrates authentic-photo capture/file fallback, local preview + dimension check, explicit non-claims about authenticity, task-scoped group-role choices, and a “everything else keeps running” rail.

2. **Deadline fallback:** [`research/artifacts/NUX07_deadline_fallback.html`](../research/artifacts/NUX07_deadline_fallback.html)  
   Demonstrates strict separation between an unknown official deadline and a personal fallback, plus a known-deadline human blocker with one alert + snooze rather than repeated nags.

Both are dependency-free static prototypes. They were code-inspected during this investigation but **not browser/device compatibility tested**.

## Strongest alternatives

- **No-build:** ChatGPT Work + current LMS/Drive UI. Best first comparator because it already supports signed-in browser work and pauses for input/confirmation. Weaknesses: not guaranteed to cover Classroom comprehensively, not a custom event-driven semester ledger, and website automation may be blocked.
- **Radical low-build:** no dashboard at all—only a local/browser **exception rail** plus source-coverage receipt. This is my preferred custom direction.
- **Framework-backed build:** use a resumable human-in-the-loop runtime (for example LangGraph interrupts/checkpoints or equivalent) behind the same thin UI. Useful for persistence, but the framework should not dictate when to interrupt.
- **Native-notification-only:** Classroom/OS alerts + manual student handling. Lowest maintenance, but the private reconnaissance already shows why formal cards/notifications alone can miss important context.

## Verified evidence and citations

- Private, de-identified observational seed: `context/CLASSROOM_RECONNAISSANCE.md` (2026-10-25). Relevant patterns: authentic photo/handwritten work; genuine personal experience; one-uploader group workflow; Stream-only task; undated task; contradictory status views. No teacher identities, grades, or school-only links are reproduced here.
- Microsoft Research, **Guidelines for Human-AI Interaction** (CHI 2019): 18 guidelines; evaluation included 49 design practitioners and 20 AI-infused products. https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/
- Google PAIR, **Patterns / Feedback + Control / Errors + Graceful Failure**: automate more when failure tolerance is higher; provide paths forward and return control on failure. https://pair.withgoogle.com/guidebook-v2/patterns
- Apple HIG, **Managing notifications** and **Alerts**: interruption levels, sparse/actionable alerts, avoid duplicate notifications. https://developer.apple.com/design/human-interface-guidelines/managing-notifications and https://developer.apple.com/design/human-interface-guidelines/alerts
- Ohly & Bastin (2023), field experiment N=247: reducing notification-caused interruptions improved performance and reduced strain. https://doi.org/10.1002/1348-9585.12408
- W3C WCAG 2.2, **Target Size (Minimum)**: at least 24×24 CSS px or sufficient spacing; status messages should be exposed without stealing focus. https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum and https://www.w3.org/WAI/WCAG21/Understanding/status-messages
- MDN, HTML `capture`: useful camera hint but explicitly **not Baseline**, so the prototype must retain normal file-picker fallback. https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/capture
- Google Classroom API, **turnIn** / **modifyAttachments**: student mutation exists but is restricted to the Cloud project that created the coursework or relevant add-on. https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn and https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/modifyAttachments
- Canvas Student Guide (updated 2025-06-27): a group assignment generally needs one group member to submit on behalf of the group. https://community.canvaslms.com/html/assets/Canvas_Student_Guide.pdf
- Moodle 5.2 Assignment settings: group submission can be configured so one member is enough **or** all members must submit. https://docs.moodle.org/502/en/mod/assignment/mod
- OpenAI Help, **Using cloud browser in ChatGPT** (checked 2026-10-25): ChatGPT Work can operate supported signed-in sites and pauses for input/sign-in/confirmation. https://help.openai.com/en/articles/20001280-using-cloud-browser-in-chatgpt
- Open-source implementation precedent: LangGraph interrupts persist state and resume after human input; OpenAI Agents JS exposes approval interruptions. https://github.com/langchain-ai/docs/blob/main/src/oss/langgraph/interrupts.mdx and https://github.com/openai/openai-agents-js/blob/main/docs/src/content/docs/guides/human-in-the-loop.mdx
- Public anecdotal support only, not generalized evidence: a 2023 Google Classroom Reddit thread includes a university student reporting lost Classroom notifications and reliance on others to notice posts. https://www.reddit.com/r/GoogleClassroom/comments/10k2zv2

## Impact on real student work

The design removes “approve?” from trivial work while making human-only steps extremely obvious. A handwritten reflection becomes “take the real photo,” not “review my generated reflection.” A group project becomes one task-scoped ownership choice, not duplicate uploads. An undated quiz remains undated while still allowing a personal reminder. A final submission becomes a single exact-target confirmation followed by a receipt/read-back when the platform permits.

## Overlooked opportunity

Treat every human answer as a **typed, scoped lease**, not free-form chat memory: `kind=group_role`, `scope=task_id`, `value=teammate_uploads`, `expires=task_close`; or `kind=personal_fallback`, explicitly non-authoritative. This prevents a helpful answer from silently becoming a global assumption.

## What we didn't ask

We did not test real students, device/browser combinations, accessibility technology, school extension policies, or whether the student wants phone alerts while their computer is off. We also did not establish the optimal 24-hour escalation threshold or whether group ownership can be reliably inferred from each LMS without roster/privacy overreach.

## What would change my recommendation

I would favor **no custom UI** if ChatGPT Work/native LMS workflows reliably discover the same hidden-source obligations, preserve semester state, and surface only the four human exception classes with lower maintenance. I would favor direct API submission if Google removes the creator-project/add-on restriction for generic student-authorized submissions. I would favor a daily digest over immediate exceptions if testing shows notification anxiety or response burden outweighs deadline benefit.

## Limitations

This investigation used one private Classroom reconnaissance as a design seed, public documentation/research, one public Reddit anecdote, and static prototypes. No real school account was modified, no submission was attempted, no student interview was conducted, and no prototype usability/compatibility claim is made.
