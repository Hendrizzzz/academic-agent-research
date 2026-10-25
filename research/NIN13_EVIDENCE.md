# NIN13 evidence notes — architecture inversion

Investigated: 2026-10-25. Public sources only. No private school account was accessed; no submissions, social actions, interviews, or live student measurements were performed.

## Evidence ledger

| ID | Observation | Source checked 2026-10-25 | Architectural implication |
|---|---|---|---|
| E1 | Canvas exposes a subscribable iCal feed containing events and assignments, but explicitly says **To Do items are not included**; the feed is capped at 1,000 items and covers future 366 days / past 30 days. | Instructure, “How do I view the Calendar iCal feed…”, updated 2026-09-30: https://community.instructure.com/en/kb/articles/662804-how-do-i-view-the-calendar-ical-feed-to-subscribe-to-an-external-calendar | Calendar is a cheap discovery adapter, not a completeness oracle. |
| E2 | Instructure says Canvas→Google Calendar updates may take **up to 24 hours**. | https://community.instructure.com/en/kb/articles/662797-how-do-i-subscribe-to-the-calendar-feed-using-google-calendar | “Due soon” automation must expose staleness and re-open the source before high-stakes decisions. |
| E3 | Google Classroom officially puts classwork due dates in its Classroom calendar and class calendars in Google Calendar. | Google Classroom Help: https://support.google.com/edu/classroom/answer/6272985 | Existing calendars can be the zero-build baseline. |
| E4 | A September 2026 Canvas student report describes assignments distributed across syllabus, grades, modules, announcements and email, with those views not matching. This is anecdotal, not prevalence evidence. | Reddit r/canvas, 2026-09-15: https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/ | Test cross-channel recall and false “all clear”, not dashboard polish. |
| E5 | iCalendar defines a standard VTODO component with UID, status, percent complete, due time, URL, alarms, etc. | RFC 5545 §3.6.2: https://datatracker.ietf.org/doc/html/rfc5545 | A technology-neutral task interchange exists, but an LMS feed’s published subset still determines real coverage. |
| E6 | Chrome Manifest V3 extension service workers are normally terminated after ~30 seconds of inactivity; Chrome explicitly recommends persisting state rather than relying on globals. | Chrome for Developers: https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle | Do not make the browser extension the durable agent or state owner. |
| E7 | Chrome Native Messaging lets an extension communicate with a registered local application in a separate process. | https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging | A thin capture extension can hand off to a local durable ledger without a paid backend. |
| E8 | OneRoster and LTI are designed for institutional/system interoperability; OneRoster covers roster/resources/gradebook and LTI connects tools to institutional learning environments with OAuth/JWT-based services. | 1EdTech OneRoster: https://www.1edtech.org/standards/oneroster ; LTI: https://www.1edtech.org/standards/lti | Rich standards are a later school-sponsored lane, not the first zero-friction student PoC. |
| E9 | Microsoft PowerToys Command Palette provides a free, extensible, keyboard-first system launcher. | https://learn.microsoft.com/en-us/windows/powertoys/command-palette/overview | A global “what next?” palette is a plausible interaction form that avoids a persistent planner dashboard. |
| E10 | DeLine & Parnin surveyed 371 programmers and then tested automated task-resumption cues; both automated cue designs produced twice the task-completion success rate of note-taking alone in the lab. | Microsoft Research / CHI 2010: https://www.microsoft.com/en-us/research/publication/evaluating-cues-for-resuming-interrupted-programming-tasks/ | Preserve “where I was / what next” alongside an obligation, not only title + deadline. |
| E11 | A 2022 mobile-learning study found users liked resumption cues, but its small lab study did **not** find significant objective performance gains; field N=16 mainly supported perceived usefulness. | Schneegass et al., 2022: https://www.mdpi.com/2414-4088/6/1/2 | Resumption-cue benefit for students remains a hypothesis requiring direct testing. |

## Architecture ladder considered

1. **No build:** subscribe existing LMS calendars; use the calendar/task app the student already has; manually capture exceptions.
2. **Small script:** scheduled local fetch of ICS/authorized exports into SQLite/Markdown; print “next three” with source links and freshness.
3. **Recommended PoC — responsibility compiler:** thin browser capture + local durable ledger. Normalize only minimal facts: source, observed time, candidate deadline(s), confidence, next action, resumption cue, verification state. It never becomes the authoritative submission surface.
4. **Ambient OS service:** global palette/share target/notification action that captures or resumes work in place. Browser component is disposable; local process owns durable state.
5. **Institutional integration:** OneRoster/LTI/API connectors only when the school sponsors the credentials and maintenance.

## Falsifiable shadow-test protocol

Run for 14 days with consented, read-only student accounts or fully synthetic fixtures; do not submit work.

Compare:
- A: native LMS + existing calendar only;
- B: calendar + manual “capture exception” shortcut;
- C: local responsibility compiler with calendar ingestion + browser capture + source freshness.

Create the reference set from a human end-of-day review of every authorized course channel (assignment list, announcements/modules, syllabus/attachments, email if authorized). Predeclare outcomes:
- responsibility recall by source type;
- false “all clear” count;
- wrong/stale deadline count;
- median daily maintenance time;
- time from invoking “resume” to meaningful work;
- number of alerts/captures ignored.

Suggested stop rule: do **not** build beyond B if it reaches ≥98% reference-set recall with zero high-stakes misses and ≤1 minute/day maintenance. Reject C if it creates any false verified-complete state, or if its capture/resume overhead is not lower than B.

## Not tested / limitations

The public evidence establishes feasibility and failure modes, not student adoption, school-device policy, cross-browser parity, or real multi-LMS recall. Reddit items are qualitative signals only. No claim is made that resumption cues improve schoolwork until the proposed trial is run.
