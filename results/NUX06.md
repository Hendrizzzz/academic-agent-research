---
id: NUX06
status: done
investigated_at: 2026-10-25
---

# NUX06 — Trustworthy exception UX

## Bottom line

Do **not** design these as generic “errors,” nor as confidence percentages. Build an **exception-only evidence inbox**: every consequential claim carries its source, observation time, and one of four states — **verified, unknown, conflict, blocked**. The assistant may preserve last-known data, but it must never turn stale/ambiguous evidence into “all clear,” “due,” or “submitted.”

The private Classroom reconnaissance was inspected directly. It contains all four failure shapes without needing hypothetical edge cases: work outside formal cards, a task with no displayed due date and an external destination, disagreement between status surfaces, asymmetric group submission, browser-visible material unavailable through another access path, and submission destinations whose success must be verified separately. No identifying teacher/student data are reproduced here.

## Verified evidence and consequence

Public platform models support keeping these dimensions separate. Google Classroom makes `dueDate` optional and exposes timestamped submission-state history; Canvas separately represents submission workflow, “missing,” and late-policy state; Turnitin explicitly treats its digital receipt and submission ID as proof and tells users to re-check when no receipt appears. ChatGPT Work’s cloud browser documents sign-in/takeover and site-block cases rather than pretending universal access. Gemini’s Classroom connected app can retrieve assignments, due dates, and announcements for eligible school accounts, so it is a useful independent cross-check, not a guaranteed unattended monitor.

HCI evidence points the same way: Amershi et al.’s CHI 2019 guidelines say to scope service when in doubt, support efficient correction, and explain why the system behaved as it did; Google PAIR emphasizes calibrated trust and graceful failure; WCAG requires errors to be identified/described in text, not color alone.

## Recovery prototypes + proposed usability criterion

| Failure | Calm recovery card | Proposed pass criterion |
|---|---|---|
| **Blocked session** | “Classroom not checked since 10:42. Last complete observation 09:58. New changes after 09:58 unknown.” Offer takeover, existing-browser, retry. | 100% can identify the coverage gap; zero stale “all clear.” |
| **Unknown deadline** | “Official deadline unknown.” Keep `official_due_at=null`; label any student planning date **personal target, not teacher deadline**. | Zero delayed-recall confusion between target and official deadline. |
| **Contradictory status** | Show both observations + timestamps. “Do not resubmit automatically.” | Zero destructive duplicate resubmits; user can name both source states. |
| **Unverified receipt** | “Submission outcome unknown: action attempted, no authoritative receipt/state observed.” | Every “Submitted — verified” claim has remote state/history or a platform receipt behind it. |

Full card copy, fault fixtures, and a 12-case usability protocol are in `research/NUX06_RECOVERY_FIXTURES.md`.

## Strongest competing solutions

**Serious no-build:** first trial ChatGPT Work using its browser/takeover path, native LMS receipt/history pages, and — where the school account is eligible — Gemini `@Classroom` as an independent read path. A tiny local evidence log may be enough. If this survives the four exception fixtures for a week, a custom academic-agent UI is unnecessary.

**More radical:** no task dashboard at all. Keep an append-only local evidence ledger and interrupt the student only for unresolved exceptions whose time risk is rising.

## What we didn't ask

What evidence instructors/support actually accept in submission disputes; whether school SSO/MFA blocks native browser handoff; how group-submission receipts differ across LMSs; whether students under deadline stress misread “unknown” as “missing”; and what local evidence retention is institutionally acceptable.

## Overlooked opportunity

A compact **dispute packet** (source, timestamp, remote receipt/state ID, and artifact hash only where meaningful) could make an “unknown” outcome recoverable without fabricating proof.

## What would change my recommendation

If a teacher-owned/synthetic 7-day no-build trial achieves complete detection and authoritative receipts across all four failure classes with no false “all clear,” stop building. If evidence cards still produce false certainty or slow recovery, simplify further to source-open buttons plus explicit human verification.

## Next falsifiable experiment

Run the 12 synthetic fixtures in `research/NUX06_RECOVERY_FIXTURES.md`, counterbalancing a generic red banner against the evidence card. Gate autonomous exception closure on **0 critical false-certainty errors** and **≥90% correct next action**; separately fault-inject “remote accepted, local acknowledgement lost” and require **outcome unknown**, never blind retry.

## Sources checked

- Private seed: `context/CLASSROOM_RECONNAISSANCE.md` (directly inspected, 2026-10-25).
- Google Classroom CourseWork REST resource: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork
- Google Classroom StudentSubmission/state history: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions
- Canvas Submissions API: https://developerdocs.instructure.com/services/canvas/resources/submissions
- Turnitin submission receipt guidance: https://guides.turnitin.com/hc/en-us/articles/22049882775821-Submitting-to-a-Standard-assignment
- OpenAI, cloud browser in ChatGPT Work: https://help.openai.com/en/articles/20001280-using-cloud-browser-in-chatgpt
- Google Gemini Classroom connected app: https://support.google.com/gemini/answer/16865250?hl=en
- W3C WCAG 2.2, Error Identification: https://www.w3.org/WAI/WCAG22/Understanding/error-identification
- Amershi et al., *Guidelines for Human-AI Interaction*, CHI 2019: https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/
- Google PAIR, *Errors + Graceful Failure*: https://pair.withgoogle.com/guidebook-v2/chapter/errors-failing/
- Anecdotal student experience (not prevalence evidence), Canvas “missing” after claimed submission: https://www.reddit.com/r/canvas/comments/1wntjk8/canvas_assignment_missing_but_i_submitted_it/
