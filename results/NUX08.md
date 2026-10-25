---
id: NUX08
status: done
investigated_at: 2026-10-25
---

# NUX08 — Great first-run setup

## Bottom line

Do **not** begin with “connect Google, Drive, browser, AI, grant everything.” Make first run a **coverage-proving session inside the student’s already signed-in LMS browser tab**. The student should get one useful, read-only result before granting persistent access. Then add capabilities one at a time: exact LMS site access, linked-file access, optional background/API access, and only later submission rights. Never ask for school passwords, browser cookies, Canvas personal tokens, or API keys in the normal path.

The private Classroom reconnaissance directly supports this: requirements appeared across formal cards, Stream prose, comments, linked documents, external forms, and group-submission states; one connector could not resolve files that the authenticated browser could open, and LMS views could disagree. A single “connected” badge would therefore be false reassurance. [Evidence E1](../research/artifacts/NUX08_evidence.md#e1--the-real-account-is-a-coverage-problem-not-an-account-connection-problem)

Google explicitly recommends incremental OAuth and smallest scopes; Chrome supports warning-free `activeTab` for a user-invoked page check and optional site permissions later. Permission research strengthens the UX case: unexpected requests were over twice as likely to be denied, explanations roughly halved denial, and a 2026 study found users often misremember what access apps already hold. [E2–E4](../research/artifacts/NUX08_evidence.md#e2--permission-requests-should-be-incremental-and-contextual)

## Recommended first run

1. **Open the school site you already use → “Check this page.”** No account authorization yet.
2. **Confirm the school profile** with a masked identity hint and visible-course count.
3. **Show a coverage receipt:** assignments, announcements/Stream, materials, comments, external destinations — each marked Checked / Partial / Unchecked.
4. **Ask only for the next capability:** “keep checking this LMS,” then linked-file sites, then closed-tab/background access if wanted. Avoid broad Drive read access by default; `drive.readonly` is restricted.
5. **Add AI last.** Prefer eligible **Sign in with ChatGPT** plan sharing when available; Plus otherwise does not equal API access. OpenCode free models are a fallback, but availability/privacy terms vary.
6. **Calibrate on three real patterns** — formal assignment, announcement-only obligation, linked-document milestone — before enabling any “all clear” state.

The detailed microcopy, failure recovery matrix, and three-arm test are in [NUX08_first_run_storyboard.md](../research/artifacts/NUX08_first_run_storyboard.md).

## Strongest competing solution

Test **native Gemini–Classroom plus a weekly source sweep** before building the custom onboarding. Gemini can now retrieve assignments, due dates, details and announcements and use Classroom materials. But published Connected Apps limits exclude Drive pictures/videos and Docs comments, while the real account contained meaningful comment/image-related evidence. It is a credible no-build baseline, not yet a proven replacement. [E7](../research/artifacts/NUX08_evidence.md#e7--native-gemini-is-now-a-serious-no-build-baseline-but-its-published-limits-matter)

## Consequence for real student work

“Connected” must mean **which sources were actually checked, when, and with what limits**. If any required channel is unknown, the product must not say “nothing due” or “all clear.”

## What we didn't ask

How often students use multiple school Google profiles; whether Brave can support the intended MV3 path reliably; how often school admins block OAuth; whether persistent browser scanning is acceptable on shared/family computers; and whether accessibility users prefer page-by-page consent or a durable per-site grant.

## What would change my recommendation

A narrow, school-approved API path that demonstrably covers comments and linked materials with less permission breadth than browser mode; or a controlled test showing native Gemini/no-build matches high-stakes recall with lower setup and upkeep.

## Next falsifiable experiment

Compare **native/no-build**, **browser-first progressive**, and **API-first** onboarding on consented or synthetic Classroom/Canvas fixtures containing hidden-announcement, PDF-milestone, undated, conflicting-status, external-form, and group-submission cases. Measure time-to-first-correct-task, permission breadth, wrong-account errors, false “all clear,” setup completion, and one-week manual-check burden. Abandon browser-first if it does not reduce false-green coverage or permission breadth.
