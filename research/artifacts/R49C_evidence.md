# R49C evidence appendix — first-run onboarding and permissions

**Checked:** 2026-10-25  
**Scope:** Independent C investigation. Public/authorized read-only evidence only. No schoolwork was modified or submitted. Sibling result drafts were not used as evidence.

## Private baseline (de-identified)

The authorized Classroom reconnaissance in [`context/CLASSROOM_RECONNAISSANCE.md`](../../context/CLASSROOM_RECONNAISSANCE.md) is the local falsification fixture, not a universal student sample. Its relevant pattern is source fragmentation: eight current courses, 48 formal assignment/question cards, 14 displayed Missing, one actionable task found only in Stream, future milestones inside linked PDFs, a To-do/detail state conflict, group work where another member supplied the shared artifact, and browser-visible Drive items that a connector did not resolve. Therefore “OAuth succeeded” cannot honestly mean “coursework coverage is complete.”

## Technology tournament

| Design | First-run UX | What was verified | Main failure mode | Zero-new-cash fit | Verdict |
|---|---|---|---|---|---|
| **Native Gemini `@Classroom` (no-build)** | Ask in Gemini; connect when prompted | Google documents student access to recent assignments, due dates/details and announcements. Requires an 18+ school/work account, admin-enabled Classroom app, and Keep Activity; personal accounts do not qualify. | Admin/age/account gate; docs do not claim exhaustive comments or attachment-derived milestones. | Yes when school permits it. | **Always test first; do not build a duplicate if it passes the hidden-channel benchmark.** |
| **Classroom API local desktop** | Google OAuth, then local sync | Read-only scopes exist for courses, coursework, announcements, materials and student submissions. Desktop loopback OAuth is recommended on desktop. | Classroom scopes are sensitive; testing refresh tokens expire after 7 days, school admins can restrict third-party apps, and API object coverage is not the same as rendered/source-body coverage. | Yes for API calls themselves. | **Optional background accelerator, not the first-run dependency.** |
| **Existing OSS DOM extension reuse** | Install extension; browse Classroom | ClassFetch v1.6.5 (MIT, recently active) uses a Manifest V3 extension and DOM extraction for Drive links. Its code shows resilient filename fallbacks. | Narrow function, DOM coupling, and an open multi-account `authuser` bug. SearchBarForClassroom shows an older API-first extension pattern but was last pushed in 2022. | Yes. | **Reuse patterns/tests, not the product wholesale.** |
| **Minimal `activeTab` sidecar + local SQLite** | Install once; click “capture/check this page” when needed | Chrome documents `activeTab` as temporary access from a user gesture; it is an alternative to broad host access and can avoid install warnings. Brave supports nearly all Chromium-compatible extensions. | No background completeness unless the student visits/captures the relevant view. | Yes. | **Best default first run: lowest permission surface with truthful coverage receipts.** |
| **Persistent browser automation** | Create/login to a dedicated automation profile | Playwright supports persistent profiles and extension attachment. | Playwright warns against automating the default Chrome profile; one profile can be locked by one browser instance. UI navigation is brittle. | Yes, but maintenance-heavy. | **Advanced fallback after explicit setup, never silently attach to the daily profile.** |
| **Universal API-first cross-LMS connector** | Per-LMS app registration/OAuth/admin setup | Canvas developer keys are account-admin scoped; Moodle web services depend on site settings; Microsoft Education delegated assignment permissions require admin consent; Schoology tightened cross-school API app approval in 2025. | “One universal OAuth” is fiction; permission semantics vary by LMS and institution. | Maybe, but organizational cost is high. | **Adapter layer later, not onboarding v1.** |

## Permission and action implications

1. **Separate source permission from model permission.** ChatGPT Plus does not include ordinary API billing, but eligible participating tools can use a ChatGPT plan through **Sign in with ChatGPT**; Codex also supports signing in with ChatGPT. This makes a zero-extra-cash local worker path legitimate where the integration is supported. Do not proxy a ChatGPT web session or pretend Plus is an API key. OpenCode currently exposes several free models, explicitly described as limited-time; treat them as a fallback pool, not a permanent SLA. Gemini API has a free tier for certain models, but the consumer Gemini subscription itself is not the API contract.

2. **Progressive read-only escalation.** First launch should need no Google OAuth at all. Start with a browser-side capture bound to the currently active Classroom tab. Only offer read-only Classroom OAuth after showing the benefit (“background assignment/announcement refresh”), and ask for Drive access only if attachment-body coverage is demonstrably needed. Never request write scopes during onboarding.

3. **Do not make browser-profile selection a setup step.** The extension already runs inside the chosen Brave profile/account context. A local daemon should pair to the extension, not inspect or clone browser profile directories. This also avoids current Chromium automation restrictions and profile-lock conflicts.

4. **Treat “connected” as a capability matrix, not a green check.** Example states: `Browser page: checked now`; `Classroom API: background read enabled`; `Drive body: unavailable`; `Comments: not covered`; `AI worker: ChatGPT plan / free fallback / unavailable`. The product may say “all clear” only when the relevant configured sources have receipts.

5. **Submission is a distinct capability.** Google documents that `studentSubmissions.turnIn` and `modifyAttachments` can only be called by the developer project associated with the coursework (or a qualifying add-on attachment). Therefore a normal student-side API connector cannot universally submit teacher-created assignments. The onboarding UI must not advertise “auto-submit Classroom” merely because read access works.

## Provider and LMS evidence (claim → source → checked)

- **Gemini Classroom connected app requirements and capabilities** → Google Gemini Help, “Ask about your Google Classroom assignments, classes & more” → 2026-10-25  
  https://support.google.com/gemini/answer/16865250
- **Classroom OAuth scopes; narrow-scope guidance** → Google Classroom API authorization guide → 2026-10-25  
  https://developers.google.com/workspace/classroom/guides/auth
- **Testing refresh token lifetime is 7 days; admin policy can block access** → Google OAuth 2.0 guide → 2026-10-25  
  https://developers.google.com/identity/protocols/oauth2/
- **Sensitive-scope verification and personal/test exceptions** → Google sensitive scope verification → 2026-10-25  
  https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification
- **Desktop loopback OAuth is recommended for desktop apps** → Google OAuth 2.0 for Desktop Apps → 2026-10-25  
  https://developers.google.com/identity/protocols/oauth2/native-app
- **Classroom submission mutation restrictions** → `turnIn`, `modifyAttachments`, and Manage CourseWork docs → 2026-10-25  
  https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn  
  https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/modifyAttachments  
  https://developers.google.com/workspace/classroom/guides/manage-coursework
- **`activeTab` is temporary user-gesture access; can substitute for host permissions** → Chrome Extensions docs → 2026-10-25  
  https://developer.chrome.com/docs/extensions/develop/concepts/activeTab  
  https://developer.chrome.com/docs/extensions/develop/security-privacy/user-privacy
- **Brave supports nearly all Chromium-compatible extensions** → Brave Help → 2026-10-25  
  https://support.brave.com/hc/en-us/articles/360017909112-How-can-I-add-extensions-to-Brave
- **Default browser-profile automation is discouraged; persistent profiles are single-instance** → Playwright BrowserType/profile docs → 2026-10-25  
  https://playwright.dev/docs/api/class-browsertype  
  https://playwright.dev/mcp/configuration/user-profile
- **ChatGPT Plus API billing is separate; participating tools can use plan allowance with approval** → OpenAI Help → 2026-10-25  
  https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus  
  https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- **Open-source apps can integrate Sign in with ChatGPT for eligible plan usage** → OpenAI cookbook → 2026-10-25  
  https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt
- **OpenCode free models are limited-time and provider-specific** → OpenCode models docs → 2026-10-25  
  https://opencode.ai/v2/docs/console/models/
- **Gemini API has a Free tier distinct from paid billing tiers** → Gemini API billing docs → 2026-10-25  
  https://ai.google.dev/gemini-api/docs/billing
- **Canvas developer keys are created/enabled by account admins and can be scoped** → Instructure developer docs → 2026-10-25  
  https://developerdocs.instructure.com/services/canvas/oauth2/file.developer_keys
- **Moodle mobile/web services depend on site configuration** → Moodle 5.3 docs → 2026-10-25  
  https://docs.moodle.org/503/en/Enable_mobile_web_services
- **Microsoft Education assignment delegated permissions require admin consent** → Microsoft Graph permissions reference → 2026-10-25  
  https://learn.microsoft.com/graph/permissions-reference
- **Schoology cross-school API access requires approved apps** → Schoology developer update → 2026-10-25  
  https://developers.schoology.com/api-documentation/important-api-authentication-update/
- **Real-user anecdote: current iOS review complains notification taps do not deep-link to the referenced assignment/announcement** → Apple App Store review page → 2026-10-25. Anecdote, not population evidence.  
  https://apps.apple.com/us/app/google-classroom/id924620788?platform=iphone&see-all=reviews
- **ClassFetch implementation/maintenance** → GitHub repo/manifest/content script/issues; v1.6.5 manifest checked 2026-10-25, latest repo activity observed 2026-10-17; MIT.  
  https://github.com/DeeptejD/ClassFetch

## Reproducible probe

Run:

```bash
python research/artifacts/R49C_tournament.py
```

The script prints the six-design comparison and the explicit disconfirmation threshold. It is a deterministic rules/capability probe, **not** a measured student benchmark.

### Next empirical test

Use an anonymized 12–20 case corpus containing formal assignments, an announcement-only obligation, a comment revision, a PDF milestone, a group upload, an external Form, and a conflicting status. In a 14-day shadow trial compare (A) native Gemini, (B) Classroom read-only API, and (C) activeTab sidecar. Pre-register: first-run minutes, permission prompts, reauth/admin failures, consequential-obligation recall, false “all clear,” captures/day, and correction time. Do not enable writes.

**Disconfirmation:** switch the default away from activeTab if native/API gets **≥95% consequential recall including hidden channels**, **≤3 minutes first-run setup**, **zero new spend**, and **no admin/reauth failure**; reject activeTab if it misses **≥10%** of consequential obligations or needs **>2 manual captures/day**.

## Anomalies and uncertainty

- Google’s current Gemini docs are explicit about assignments/announcements but do not establish exhaustive comments/attachment-body recall.
- Browser DOM capture observes what is rendered, not what was never visited or lazy-loaded.
- OSS maintenance evidence is project-specific; ClassFetch demonstrates the feasibility and fragility of a small extension, not an academic-agent benchmark.
- App-store/Reddit experiences are anecdotal and selected.
- No authorized school admin settings were changed and no live OAuth production verification or student submission write was attempted.
