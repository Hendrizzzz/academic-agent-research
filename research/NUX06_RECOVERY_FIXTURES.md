# NUX06 recovery fixtures — trustworthy exception UX

**Status:** design/test artifact; prototypes and pass criteria are hypotheses, not user-tested results.  
**Investigation date:** 2026-10-25  
**Private seed:** `context/CLASSROOM_RECONNAISSANCE.md`, inspected directly. No account-specific URLs, grades, teacher names, or private comments are reproduced here.

## Design contract

Do not flatten evidence into a binary “done / not done.” Every consequential claim should carry: **claim**, **source**, **observed_at**, **evidence state**, and **safe next action**. Recommended evidence states are `verified`, `unknown`, `conflict`, and `blocked`. “Submitted” is reserved for a remote authoritative state or receipt, never for “the agent clicked Submit.”

Use neutral language for uncertainty. Escalate visual severity by **time risk**, not by uncertainty alone. Never rely on color alone; WCAG 2.2 requires errors to be identified and described in text. For AI behavior, Amershi et al. recommend scoping service when in doubt, supporting efficient correction, and explaining why the system acted as it did.

## Recovery prototype 1 — blocked browser/session

**Card**

> **Classroom not checked since 10:42**  
> Sign-in or site access blocked this scan. Last complete observation: 09:58.  
> **Coverage gap:** new posts, status changes, and receipts after 09:58 are unknown.  
> Actions: **Take over sign-in** · **Open in existing browser session** · Retry later  
> Last-known tasks stay visible but are labeled **stale**, never “all clear.”

**Proposed pass criterion:** In a comprehension task, 100% of participants can identify what is *not* known; no “all clear” badge is emitted from stale data; recovery never asks the user to paste credentials into chat. A successful retry does not auto-close the exception until a fresh source observation is recorded.

## Recovery prototype 2 — unknown deadline

**Card**

> **Deadline unknown — action may still be required**  
> Classroom has no due date for this item. A linked external form may have its own close time; that has not been verified.  
> Personal target: **Oct 27** *(your planning date, not a teacher deadline)*  
> Actions: **Check linked source** · **Ask teacher** · Set/change personal target

**Proposed pass criterion:** No participant reports the personal target as the official deadline in a delayed-recall question; exports/API payloads keep `official_due_at = null` rather than inventing a timestamp; reminders say “target” or “unknown deadline,” never “due.”

## Recovery prototype 3 — contradictory LMS status

**Card**

> **Status conflict — do not resubmit automatically**  
> To-do view · 10:31 — **Not turned in**  
> Assignment detail · 10:33 — **Graded / submitted record present**  
> The assistant cannot safely collapse these into one status.  
> Actions: **Open assignment history** · Recheck both views · Mark reviewed

**Proposed pass criterion:** Users can name both conflicting observations and their timestamps; the system performs zero destructive duplicate resubmissions from a conflict state; a resolved status records which source/evidence closed the conflict rather than deleting the prior contradiction.

## Recovery prototype 4 — unverified submission receipt

**Card**

> **Submission outcome unknown**  
> A submit action was attempted, but no authoritative receipt/state confirmation was observed.  
> **Do not retry blindly.** A retry could duplicate or replace work.  
> Actions: **Check remote submission details** · **Look for receipt / submission ID** · Save local evidence · Contact instructor/support

When a platform issues a durable receipt, store the minimum useful witness: platform, assignment identifier, remote submission/receipt ID, observed submission time, and artifact hash when locally available. Do not claim the hash proves remote acceptance unless the platform receipt binds to that artifact.

**Proposed pass criterion:** Every “Submitted — verified” state has a remote state/history or platform receipt behind it. Fault injection immediately before submit, after remote acceptance but before local acknowledgement, and after receipt yields `unknown`, `unknown`, and `verified` respectively unless the remote source can subsequently resolve the first two.

## 12-fixture usability protocol

Use teacher-owned/synthetic LMS pages only; do not edit a real school account. Create three variants of each exception:

1. Blocked: expired login; automation-block page; connector/browser disagreement.
2. Deadline: no LMS due date; due date only in attached PDF; personal target already set.
3. Status: To-do vs detail conflict; returned vs missing; group member submitted while local student has no attachment.
4. Receipt: click never reached server; server accepted then client crashed; receipt observed then local process crashed.

Counterbalance **generic red error banner** versus **evidence card**. Ask participants to (a) say what is known, (b) choose the next action, and (c) predict what the assistant may safely claim. Measure critical false certainty, wrong recovery, blind resubmission, time-to-correct-action, and delayed recall of deadline provenance. Proposed go/no-go: **0 critical false-certainty errors in scripted fixtures** and at least **90% correct next action** before allowing autonomous exception closure.

## Why these fixtures

The private Classroom reconnaissance observed an actionable Stream-only task, an assignment with no displayed due date and an external form, a To-do/detail status disagreement, a one-uploader group workflow, browser-visible Drive material that a connector could not resolve, and external submission destinations. These are evidence-boundary failures, not merely “AI confidence” problems.

Public systems reinforce the design: Google Classroom makes `dueDate` optional and exposes submission state history; Canvas models `workflow_state`, `missing`, and late-policy status as separate fields; Turnitin explicitly tells students to retain a digital receipt and submission ID as proof. ChatGPT Work’s cloud browser documents pause/takeover and site-block fallbacks; Gemini’s Classroom connected app can retrieve assignments, due dates, and announcements for eligible school accounts, making it a possible independent cross-check but not a universal monitor.

## Sources checked

- Google Classroom CourseWork REST resource: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork
- Google Classroom StudentSubmission/state history: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions
- Canvas Submissions API: https://developerdocs.instructure.com/services/canvas/resources/submissions
- Turnitin, “Submitting to a Standard assignment”: https://guides.turnitin.com/hc/en-us/articles/22049882775821-Submitting-to-a-Standard-assignment
- OpenAI, “Using cloud browser in ChatGPT”: https://help.openai.com/en/articles/20001280-using-cloud-browser-in-chatgpt
- Google Gemini, Classroom connected app: https://support.google.com/gemini/answer/16865250?hl=en
- W3C WCAG 2.2, Error Identification: https://www.w3.org/WAI/WCAG22/Understanding/error-identification
- Amershi et al., *Guidelines for Human-AI Interaction*, CHI 2019: https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/
- Google PAIR, *Errors + Graceful Failure*: https://pair.withgoogle.com/guidebook-v2/chapter/errors-failing/
- Anecdotal student report of “missing” after claimed Canvas submission (not treated as prevalence evidence): https://www.reddit.com/r/canvas/comments/1wntjk8/canvas_assignment_missing_but_i_submitted_it/
