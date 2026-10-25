# NUX08 evidence ledger — first-run setup

**Investigation date:** 2026-10-25  
**Method:** desk research plus direct read of the private `context/CLASSROOM_RECONNAISSANCE.md`. No live school account was modified, no OAuth grant was created, and no student usability study was run. Public sources below were checked on 2026-10-25.

## E1 — The real account is a coverage problem, not an account-connection problem

The private reconnaissance shows that a useful first run must discover more than formal assignment objects: obligations appeared in Classwork, Stream prose, comments, linked PDFs/Word files, external Forms/Turnitin, and group workflows. A formal detail page could disagree with a To-do preview; a group member could legitimately have no attachment because a teammate uploaded; a future project schedule could live only in a PDF. The report also recorded a case where a Drive connector could not resolve files that were visible in the authenticated browser.

**Implication:** a green “Google Classroom connected” badge is not evidence of complete academic coverage. First run should prove which source classes are actually readable and preserve “unknown/not checked” states.

Private source: [CLASSROOM_RECONNAISSANCE.md](../../context/CLASSROOM_RECONNAISSANCE.md)

## E2 — Permission requests should be incremental and contextual

Google’s OAuth guidance says to request the smallest scopes needed, use incremental authorization, and ask when the user chooses the feature that requires access rather than collecting unrelated access at sign-in. It also says partial/denied grants must be handled gracefully.

Sources:
- Google Identity, **Authorization best practices**: https://developers.google.com/identity/protocols/oauth2/resources/best-practices
- Google Identity, **Granular permissions**: https://developers.google.com/identity/protocols/oauth2/resources/granular-permissions

## E3 — The browser can provide a low-friction, low-permission starting point

Chrome MV3 supports a side-panel UI without broad site access. `activeTab` grants temporary access after an explicit user gesture and does not trigger an install warning; optional host permissions can be requested later for a particular origin. Chrome explicitly recommends optional permissions and `activeTab` to reduce warning fatigue and improve onboarding.

Sources:
- Chrome, **Permission warning guidelines**: https://developer.chrome.com/docs/extensions/develop/concepts/permission-warnings
- Chrome, **Protect user privacy**: https://developer.chrome.com/docs/extensions/develop/security-privacy/user-privacy
- Chrome, **Side Panel API**: https://developer.chrome.com/docs/extensions/reference/api/sidePanel
- Chrome, **Declare permissions**: https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions

## E4 — Explanations and expectation materially affect permission decisions

A 2021 USENIX Security field study with 1,719 participants across 10 countries/regions found unexpected Android permission requests were more than twice as likely to be denied, while permission requests with explanations had roughly half the denial rate of requests without explanations. A 2026 SOUPS study found people frequently misjudged which permissions apps already held (56.76% mismatch overall), supporting a persistent, inspectable permission/coverage ledger rather than a one-time wizard.

Sources:
- Cao et al., **A Large Scale Study of User Behavior, Expectations and Engagement with Android Permissions**: https://www.usenix.org/conference/usenixsecurity21/presentation/cao-weicheng
- Winterhalter et al., **Understanding Users' Awareness of Different Permission Types on Android**: https://www.usenix.org/conference/soups2026/presentation/winterhalter

## E5 — Google Classroom APIs are useful but not a complete first-run truth source

The Classroom API has distinct resources/scopes for courses, coursework, coursework materials, announcements, student submissions and topics. Google recommends narrow scopes, and Classroom scopes are sensitive for public apps. The API structure itself reinforces that “Stream” is multiple resource types, not one task list.

Sources:
- Classroom API, **API resources**: https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure
- Classroom API, **Choose scopes**: https://developers.google.com/workspace/classroom/guides/auth
- Classroom, **Authentication/authorization troubleshooting**: https://developers.google.com/workspace/classroom/troubleshooting/general-errors

## E6 — Broad Drive access is a poor default permission

`drive.readonly` can view/download all Drive files and is a restricted scope. Google recommends narrower scopes where possible; restricted scopes can trigger substantial verification/security-assessment requirements when data is handled through third-party servers. This is especially disproportionate for a student who only wants the assistant to follow teacher-linked files.

Sources:
- Drive API, **Choose scopes**: https://developers.google.com/workspace/drive/api/guides/api-specific-auth
- Google Identity, **Restricted scope verification**: https://developers.google.com/identity/protocols/oauth2/production-readiness/restricted-scope-verification

## E7 — Native Gemini is now a serious no-build baseline, but its published limits matter

As of 2026, the Google Classroom app in Gemini can help students retrieve recent assignments, due dates, assignment details and announcements, and create study plans from Classroom context. Gemini in Classroom also exposes student learning tools and class-material context. However, Gemini Connected Apps documentation says Drive access cannot read pictures/videos and Docs access cannot read comments. The private account contains meaningful comments and image/photo requirements, so native Gemini should be tested as a substitution baseline, not assumed complete.

Sources:
- Gemini Apps Help, **Ask about your Google Classroom assignments, classes & more**: https://support.google.com/gemini/answer/16865250
- Classroom Help, **Learn about Gemini in Google Classroom**: https://support.google.com/edu/classroom/answer/15410566
- Gemini Apps Help, **Use apps connected to Gemini with a work or school account**: https://support.google.com/gemini/answer/14959807
- Workspace Updates, 2026-06-18, **Classroom app in Gemini**: https://workspaceupdates.googleblog.com/2026/06/classroom-app-in-gemini.html
- Workspace Updates, 2026-08-04, **Gemini in Classroom expanding to students**: https://workspaceupdates.googleblog.com/2026/08/gemini-in-google-classroom-is-expanding-to-users-of-all-ages-with-contextualized-Gemini-starter-prompts-for-students.html

## E8 — Existing ChatGPT Plus can reduce first-run friction, but “Plus = API” is false

OpenAI states that ordinary API billing is separate from ChatGPT Plus. Separately, the newly launched **Sign in with ChatGPT** flow allows participating/open-source apps to let eligible Plus/Pro users opt into using their ChatGPT plan without entering an API key. This permission is separate from identity sign-in and does not share conversations/memory. OpenAI’s terms require supported sign-in flows and user authorization for background use.

Sources:
- OpenAI Help, **What is ChatGPT Plus?**: https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus
- OpenAI Help, **Using your ChatGPT plan in other apps and sites**: https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- OpenAI developer cookbook, **Integrating Sign in with ChatGPT in your Opensource App**: https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt
- OpenAI, **Sign in with ChatGPT Terms** (2026-09-29): https://openai.com/policies/sign-in-with-chatgpt-terms/

## E9 — OpenCode can be a zero-cash fallback, but “free” is volatile and privacy varies

OpenCode’s current catalog lists multiple free models, several explicitly “for a limited time,” and provider retention/training statements differ by model. Its docs also note that the OpenCode provider is absent while signed out until an account/API key is connected. Therefore first run should not force a student to choose providers or assume a particular free model will remain available.

Sources:
- OpenCode, **Models**: https://opencode.ai/v2/docs/models
- OpenCode, **Providers**: https://opencode.ai/docs/providers

## E10 — A browser-side agent is technically plausible, but existing products do not remove the product-design problem

Nanobrowser demonstrates an open-source side-panel agent working in the user’s real signed-in Chrome/Edge browser, with ask-before-submit behavior. Its own docs say Brave is not tested and cloud providers normally require the user’s own API key or local model. It is evidence that the interaction form is practical, not evidence that it is safe or complete enough for academic automation.

Sources:
- Nanobrowser GitHub: https://github.com/nanobrowser/nanobrowser
- Nanobrowser docs: https://nanobrowser.ai/docs

## E11 — Cross-LMS setup argues against an API-only first run

Canvas requires OAuth for multi-user apps and says asking users to manually paste personal access tokens is a policy violation; institution-issued developer keys can be scoped and may be disabled by admins. Microsoft Graph exposes least-privileged delegated assignment reads, but education permissions and tenant policy can still involve admin control. Moodle web services may depend on site-admin enablement. A browser-first path therefore provides a common baseline while API connectors remain optional accelerators.

Sources:
- Canvas, **OAuth2 Overview**: https://developerdocs.instructure.com/services/canvas/oauth2/file.oauth
- Canvas, **Developer Keys**: https://developerdocs.instructure.com/services/canvas/oauth2/file.developer_keys
- Microsoft Graph, **List class assignments**: https://learn.microsoft.com/en-us/graph/api/educationclass-list-assignments
- MoodleDocs, **Mobile web services**: https://docs.moodle.org/401/en/Mobile_web_services

## E12 — Public student reports reinforce the “no single list” failure mode, but are anecdotal

A September 2026 r/canvas thread describes assignments distributed across syllabus, grades, modules, announcements and email, including an undated item absent from the calendar/to-do list. A June 2026 thread reports missed work when items were absent from the mobile To-do list or lived in external tools. These are anecdotes, not prevalence estimates, but they independently resemble the private Classroom fragmentation pattern.

Sources:
- Reddit r/canvas, **Finding ALL Assignments??** (2026-09-15): https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/
- Reddit r/canvas, **Assignments not showing up in the to do list** (2026-06-17): https://www.reddit.com/r/canvas/comments/1u81ihu/assignments_not_showing_up_in_the_to_do_list/
