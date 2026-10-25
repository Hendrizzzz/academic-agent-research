---
id: NXP03
status: done
investigated_at: 2026-10-25
---

# Underrepresented student access — decision brief

**Bottom line.** Do **not** default to a desktop agent or build a new app yet. Pilot a **phone-first, offline-aware evidence slip** against the genuinely serious **no-build** alternative: official LMS mobile app + permitted Wi-Fi downloads + existing phone Notes/Calendar + a brief daily check of Stream/announcements, tasks, comments, attachments and submission receipts. Make “not scanned,” “offline snapshot” and “teacher confirmed receiving it” different statuses. The private original 359-line Classroom reconnaissance was read as an **October 25 single-account observation**, never as a representative survey; its de-identified Stream-only, PDF-milestone, contradictory-status and group-uploader patterns seeded the test deck.

**Strongest evidence.** GSMA reports **3.1 billion** people living within mobile-broadband coverage yet not using mobile internet (2025), warning that coverage ≠ practical access [1]. A 2026 qualitative Philippine study documents siblings sharing devices during simultaneous classes [2]. A Philippine Deaf-student ethnography describes poor data, shared devices and disrupted sign-language video [3]. These are access mechanisms, **not** estimates of today's LMS failure rates. A 2026 blind-student PDF demonstration shared on Reddit illustrates how unlabeled charts defeat otherwise working screen readers [4]; a September 2026 parent report describes multi-child school-login friction [5], both **anecdotal**.

**Native products already solve parts of this.** Classroom's mobile app supports offline review of announcements/assignments and downloaded attachments, but background refresh is described as every **24 hours** while online [6]. Canvas Student and Schoology Android offer **read-only** offline course materials [7,8]; Blackboard permits offline download of supported files but not tests/assignments [9]. Moodle's free-to-students app supports offline activities, but **iOS syncing needs the app foregrounded** and the **free site tier limits push to 50 active devices/month** [10,11]. Teams for Education's clients officially require a connection, though mobile Immersive Reader assists eligible material [12]. School configuration and external tools still differ; **offline work is not a submission receipt**.

**Competing solutions and impact.** (A) **No-build mobile routine** costs nothing and avoids extra credentials/installation, but manual cross-channel checking remains work. (B) **Student-invoked clip/share slip**, optionally on paper, survives blocked installs and preserves teacher-source links, but only captures what the student sees. (C) **Accessible PWA/local companion** could detect authorized cross-channel differences and present audio/linear text, one-card actions, a byte-budget Wi-Fi pack, explicit profile switching and source/receipt state; it costs engineering/maintenance, needs a mobile-capable execution path, and must not pretend consumer Plus/Gemini web subscriptions provide an unattended API. (D) **Teacher-side four-field posts** (“action, due/undated, who submits, proof”) may beat all software if teachers cooperate. The official Moodle mobile app is maintained open source (Apache-2.0), but its server-specific integration is **not** a drop-in multi-LMS agent [13].

**What we didn't ask.** Which school-managed devices prohibit installs? Who shares a phone? Is signing video essential, are captions available, can students read/submit offline, and which account owns a group handoff? What data/energy/storage limits and permissible accommodations exist? Do source labels and reminders themselves create surveillance risk?

**What would change my recommendation.** A blinded, accommodated comparison showing materially better **consequential-task recall** for a phone-first companion than the no-build routine, without more false “submitted/all clear” claims, account leakage or data usage. Or reliable first-party mobile source coverage and a teacher posting standard would make building unnecessary.

**Next falsifiable experiment.** Run the **14 synthetic fixtures** and counterbalanced N0/N1/N2 study in [protocol](../research/artifacts/NXP03_protocol.md), observing phone-only, disabled and shared-device participants with consent. Score hidden tasks noticed, false assurance, receipt accuracy, bytes, screen-reader/switch completion, account separation and minutes of weekly maintenance. **No application, interviews, usability passes or network benchmarks were performed** in NXP03. Access-barrier matrix and four annotated flows: [NXP03 access matrix](../research/artifacts/NXP03_access_matrix.md).

## Public evidence (reviewed 2026-10-25)
1. GSMA, *State of Mobile Internet Connectivity 2025*, Sep 9, 2025: https://www.gsma.com/newsroom/press-release/gsma-calls-for-renewed-focus-on-closing-the-usage-gap-as-more-than-3-billion-people-remain-offline-despite-available-mobile-internet-services/
2. BMC Public Health (2026), student/parent/educator qualitative study in the Philippines: https://link.springer.com/article/10.1186/s12889-026-27305-4
3. *Journal of Deaf Studies and Deaf Education*, Philippines ethnography: https://academic.oup.com/jdsde/article/31/3/422/8329291
4. r/accessibility blind-student PDF report (Apr 7, 2026; anecdote): https://www.reddit.com/r/accessibility/comments/1sf2r2p/could_you_imagine_listening_to_that_all_day_asks/
5. r/nycparents multi-school-account experience (Sep 9, 2026; anecdote): https://www.reddit.com/r/nycparents/comments/1wbspka/advice_for_managing_2_kids_nyc_email_accounts/
6. Google, *Use Google Classroom offline*: https://support.google.com/edu/classroom/answer/11015503
7. Instructure Canvas Student Android offline guide (May 16, 2026): https://community.instructure.com/en/kb/articles/661720-how-do-i-view-course-content-offline-in-the-canvas-app-on-my-android-device
8. PowerSchool Schoology Android offline: https://uc.powerschool-docs.com/en/schoology/latest/using-mobile-offline-mode-on-the-schoology-android-app
9. Anthology Blackboard App offline scope: https://help.anthology.com/blackboard/student/en/blackboard-app/assessments-and-grades-in-blackboard-app.html
10. Moodle offline and iOS sync: https://docs.moodle.org/501/en/Moodle_app_offline_features
11. Moodle free-tier mobile limitations: https://support.moodle.com/support/solutions/articles/80000985140-moodle-app-limitations
12. Microsoft Teams for Education client requirement (2025): https://learn.microsoft.com/en-gb/microsoftteams/teams-quick-start-edu ; Immersive Reader: https://support.microsoft.com/en-us/teams/education/immersive-reader-on-mobile-for-students
13. Moodle App source/LICENSE (GitHub checked 2026-10-25): https://github.com/moodlehq/moodleapp

Also see standards cited in matrix: W3C [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [COGA](https://www.w3.org/TR/coga-usable/). No private account identities, grades, school-only URLs, or user-specific submission content are reproduced here.
