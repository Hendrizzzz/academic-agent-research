# NUX02 — evidence notebook

Investigated: 2026-10-25. This contains the public and de-identified internal evidence behind [results/NUX02.md](../../results/NUX02.md). It does not reproduce private grades, teacher identities, school URLs, or private comments.

## E1 — Real student seed: discovery is multi-channel

The original private reconnaissance was read directly: [context/CLASSROOM_RECONNAISSANCE.md](../../context/CLASSROOM_RECONNAISSANCE.md). Public-safe index: [docs/RECONNAISSANCE_FINDINGS.md](../../docs/RECONNAISSANCE_FINDINGS.md).

Relevant de-identified patterns: a substantive task existed only in a Stream announcement; future milestones lived only in a linked PDF; formal To-do and assignment-detail state conflicted; a group task used one uploader while another student acknowledged the upload; some work required genuine participation or personal reflection; external forms and non-LMS destinations existed; some browser-visible Drive materials were not reachable through the tested connector.

**Implication:** a calm assistant cannot equate "no notification" or an empty formal list with "all clear." Its quiet state needs a freshness/coverage contract.

## E2 — Classroom exposes distinct evidence channels

Google documents Announcement, CourseWork, and CourseWorkMaterial as distinct stream item types, with attachments and assignee subsets; announcements are separately listable.

- https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure
- https://developers.google.com/workspace/classroom/reference/rest/v1/courses.announcements/list

## E3 — Official Classroom push is not a clean zero-spend local default

Google Classroom push notifications are delivered through Cloud Pub/Sub. Google instructs developers to review pricing and enable billing; registrations expire after a week and must be renewed. Course-work change feeds cover CourseWork and StudentSubmission changes, not every semantic requirement hidden inside attachments.

- https://developers.google.com/workspace/classroom/best-practices/push-notifications

**Implication:** prefer local polling/change detection while the computer is on; treat Pub/Sub as optional infrastructure, not a zero-spend assumption.

## E4 — LMS notification systems already converge on batching

Google Classroom allows category controls and due-date reminders for unsubmitted work due within 24 hours.

- https://support.google.com/edu/classroom/answer/6141557

Canvas exposes immediate, daily, weekly, or off delivery. Its current guidance says some "immediate" notifications are intentionally delayed to prevent multiple notices while instructors are still editing.

- https://community.instructure.com/en/kb/articles/662894-how-do-i-manage-my-canvas-notification-setting
- https://community.instructure.com/en/kb/articles/387041-unknown

**Implication:** batching is not exotic; the assistant's value is semantic filtering, cross-source coverage, and receipts.

## E5 — Recent public student reports show To-do/dashboard incompleteness

These recent Canvas discussions are anecdotal evidence, not prevalence estimates:

- 2026-08-27, assignments absent from To-do: https://www.reddit.com/r/canvas/comments/1vzkcos/assignments_not_showing_up_in_to_do_list/
- 2026-06-17, undated/external work and mobile To-do misses: https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/
- 2026-09-15, students hunting across syllabus/modules/undated work: https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/
- 2026-08-25, activity badge versus actionable To-do mismatch: https://www.reddit.com/r/canvas/comments/1vydy94/why_does_it_say_i_have_90_notifications_when_i/

**Implication:** opening a richer dashboard more often does not fix source incompleteness.

## E6 — Notifications have measurable attention cost

Stothart, Mitchum & Yehnert (2015) found that merely receiving phone notifications significantly disrupted an attention-demanding task even without interacting with the phone.

- PubMed PMID 26121498: https://pubmed.ncbi.nlm.nih.gov/26121498/

A 2026 university-student study found cross-sectional associations between smartphone interruption salience, attentional residue, and lower perceived study effectiveness; because variables were measured concurrently, it is not causal evidence.

- PubMed PMID 42826553: https://pubmed.ncbi.nlm.nih.gov/42826553/

## E7 — Predictable batching has experimental support

Fitz et al. (2019) randomized 237 smartphone users to notification schedules for two weeks. Three batches/day improved reported attentiveness, productivity, mood, control, and stress relative to usual delivery; hourly batching showed little benefit; fully suppressing alerts increased anxiety/FoMO.

- DOI / abstract: https://doi.org/10.1016/j.chb.2019.07.016
- Study-design summary: https://communities.springernature.com/posts/batching-notifications-can-improve-attention-well-being-and-productivity

This does not prove that three academic-assistant batches/day is optimal; it supports testing predictable batching instead of per-event interruption or total silence.

## E8 — OS UX guidance favors useful, quiet, actionable notifications

Windows says notifications should be informative, valuable, non-noisy, save time, and can be suppressed into Notification Center; selecting one should open the relevant context.

- https://learn.microsoft.com/en-us/windows/apps/design/shell/tiles-and-notifications/toast-ux-guidance
- https://learn.microsoft.com/en-us/windows/apps/get-started/best-practices

Apple says notifications should be timely/high-value, avoid duplicates, offer useful actions, accurately represent urgency, and avoid exposing sensitive/private information because notifications may be visible to others.

- https://developer.apple.com/design/human-interface-guidelines/notifications
- https://developer.apple.com/design/human-interface-guidelines/managing-notifications

**Implication:** OS notification copy should be generic ("1 requirement changed") with detailed course/task content revealed only in the authenticated tray panel.

## E9 — Accessibility supports status without stealing focus

WCAG 2.2 Success Criterion 4.1.3 requires status messages to be programmatically determinable so assistive technologies can announce them without receiving focus.

- https://www.w3.org/WAI/WCAG21/Understanding/status-messages
- https://www.w3.org/TR/wcag/

**Implication:** tray/panel updates should use status semantics/ARIA live regions rather than focus-grabbing modals; color must not be the only state carrier.

## E10 — A lightweight tray companion is technically realistic

Tauri v2 provides system tray/menu-bar APIs, native desktop notifications, and autostart support on desktop platforms.

- Tray: https://tauri.app/learn/system-tray/
- Notifications: https://v2.tauri.app/plugin/notification/
- Autostart: https://v2.tauri.app/plugin/autostart/
- Project: https://github.com/tauri-apps/tauri

Caveat: Tauri's notification plugin notes that Windows native notifications work for installed apps; development behavior differs.

## E11 — Extension-only background autonomy is fragile by design

Chrome Manifest V3 replaces persistent background pages with service workers and states it does not plan to support persistent service workers. chrome.alarms may be delayed and has a 30-second minimum cadence.

- https://developer.chrome.com/docs/extensions/develop/migrate/known-issues
- https://developer.chrome.com/docs/extensions/reference/api/alarms

**Implication:** use an extension as an authenticated browser capture/overlay helper when needed, not as the single long-running scheduler/state owner.

## Design consequence

The best candidate is not "a tiny dashboard." It is an **exception-first local companion**:

1. background collector stores source/coverage state and change hashes;
2. ordinary new work and edits enter predictable digest windows;
3. only high-risk exceptions interrupt immediately;
4. tray/menu-bar panel is the default review surface;
5. dashboard is secondary for reconciliation, weekly planning, history, or settings;
6. stale/incomplete scans can never render the same quiet state as a fresh verified scan.
