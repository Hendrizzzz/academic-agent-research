# R66E evidence, anomalies, prototype and test plan

**Research date:** 2026-10-25  
**Scope:** public documentation, public GitHub/reddit evidence, private de-identified Classroom baseline, and a local synthetic prototype. No schoolwork was modified or submitted; no paid credits were purchased; no consumer-session cookies were extracted.

## Claim/source/timestamp ledger

| Claim | Evidence class | Source (checked 2026-10-25) | Product consequence / uncertainty |
|---|---|---|---|
| ChatGPT-plan authentication is a supported Codex access path. | Primary provider documentation | [OpenAI — Using Codex with your ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) | A Plus subscription can legitimately back Codex without assuming API credit. Plan limits still apply. |
| Codex exec is explicitly intended for scripts, CI and scheduled jobs. | Primary provider documentation | [OpenAI — Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) | This is the strongest supported embedded worker discovered for the existing subscription. |
| Work and Codex share the plan allowance; API usage is separate. | Primary provider documentation | [OpenAI — Managing usage with GPT-6 Astra in Work and Codex](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex) | Background academic jobs need a reserve/stop policy so they do not starve foreground use; “zero new spending” means never auto-buy credits. |
| ChatGPT Work cloud browser can use supported signed-in sites and continue after the user's computer closes. Some sites can block it. | Primary provider documentation | [OpenAI — Using cloud browser in ChatGPT](https://help.openai.com/en/articles/20001280-using-cloud-browser-in-chatgpt) | Serious no-build alternative. Exact Google Classroom compatibility was **not** tested here. |
| Plus supports scheduled/monitoring tasks, but active-task limits exist and connected-app event triggers are not universal. | Primary provider documentation | [OpenAI — Scheduled tasks in ChatGPT](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt) | Native scheduling can replace some local cron; do not infer that every connector has an event trigger. |
| OpenAI consumer Terms prohibit automatic/programmatic extraction of service data/output and bypassing restrictions. | Primary legal source | [OpenAI — Terms of Use](https://openai.com/policies/row-terms-of-use/) (effective 2026-01-01) | Do not build a reverse-engineered ChatGPT-web-to-API bridge as the fallback. Supported Codex/Work clients are different from scraping consumer web output. |
| Google stopped serving Gemini CLI/IDE consumer Google-login requests on 2026-06-18, including Google AI Pro/Ultra. | Primary provider documentation | [Google — Gemini Code Assist consumer accounts](https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals) | A Gemini consumer subscription is no longer a Gemini CLI entitlement. Any architecture that assumes otherwise is stale. |
| Antigravity has a $0 individual tier and supports direct headless scripting and recurring/background schedules. | Primary provider documentation | [Pricing](https://antigravity.google/pricing), [headless mode](https://www.antigravity.google/docs/cli/headless/), [schedule command](https://www.antigravity.google/docs/commands/schedule), [remote-control daemon](https://antigravity.google/docs/remote-control/) | Useful zero-cash native worker, especially when the computer may remain on. |
| Consumer Antigravity login may not be wrapped by third-party agents/apps; agy -p is for direct scripting/CI. | Primary provider documentation/legal source | [Antigravity FAQ](https://www.antigravity.google/docs/faq/), [Terms](https://www.antigravity.google/terms) | The academic assistant cannot silently treat Antigravity OAuth as its own model API. Use Antigravity natively or use a separately authorized API route. |
| Gemini @Classroom can retrieve recent assignments, due dates/details and announcements for eligible students. | Primary provider documentation | [Gemini Apps Help — Classroom](https://support.google.com/gemini/answer/16865250) | Strong no-build/manual cross-check for eligible school accounts. |
| Google Classroom connected app is currently supported in Gemini **Chats only**, while Google Workspace supports Chats/Tasks/Live. | Primary provider documentation | [Gemini connected-app availability](https://support.google.com/gemini/table/17434654) | Gemini Tasks cannot simply become an unattended Classroom watcher today. This is the most important product-surface mismatch found. |
| Gemini API has a free tier, but not all projects/accounts are eligible; free-tier content is marked as used to improve products. | Primary provider documentation | [Troubleshooting](https://ai.google.dev/gemini-api/docs/troubleshooting), [pricing](https://ai.google.dev/gemini-api/docs/pricing) | Treat free API as an independently probed fallback. Do not send school-private material there by default without a privacy decision. |
| OpenCode currently exposes multiple free models but labels many “free for a limited time”; models can disappear and explicit selection then fails. | Primary project documentation | [OpenCode models](https://opencode.ai/v2/docs/console/models/) | Runtime model-catalog check is mandatory; “free” is not a durable provider contract. |
| A current OpenCode issue reports a documented free model unavailable in the client while other free models worked. | Community/project issue; anecdotal | [OpenCode issue #58133](https://github.com/anomalyco/opencode/issues/58133), opened 2026-10-22 | Concrete evidence of catalog/entitlement drift, not a prevalence estimate. |
| Codex ChatGPT-auth automation has current reports of token invalidation and non-TTY stdin hangs. | Community/project issues; anecdotal | [Codex #26303](https://github.com/openai/codex/issues/26303), [#48716](https://github.com/openai/codex/issues/48716) | Even supported clients need timeouts, stdin discipline, health probes and explicit re-auth states. These issues do not prove all installations fail. |
| Unofficial Gemini web APIs commonly use browser cookies/internal endpoints; one current project documents fragile cookie auth, rotating sessions and wrong-account risk unless pinned. | Public OSS implementation; unsupported | [FarisHijazi/gemini-web-api](https://github.com/FarisHijazi/gemini-web-api), [gemini_webapi](https://github.com/trungnghia112/gemini-api) | Technically inventive but unsuitable as the product's low-maintenance core; it expands credential exposure and can break with web changes. |
| A public reverse-engineered ChatGPT client explicitly labels its browser route as breaking terms of service. | Public OSS implementation; unsupported | [ChatGPT-Rev](https://github.com/leoxqyarchived/ChatGPT-Rev) | Confirms that “works on GitHub” is not equivalent to legitimate subscription automation. |
| A recent Canvas student report described an assignment posted without the expected notification; another described a due date only inside assignment text; recent Moodle posts describe uploaded work remaining draft without the final submit action. | Community anecdotes | [r/canvas, 2026-07-20](https://www.reddit.com/r/canvas/comments/1v1h35e/need_help/), [r/college, 2025-02-09](https://www.reddit.com/r/college/comments/1ilswjl/), [r/Monash, 2026-07-17](https://www.reddit.com/r/Monash/comments/1uyvaj2/did_anyone_ever_have_a_moodle_assignment_left_in/) | Cross-LMS evidence that “dashboard says nothing” or “file uploaded” can be semantically incomplete. Anecdotal and self-selected; use only as failure-shape evidence. |
| The private baseline contained 48 formal current-course cards, 14 displayed missing, one Stream-only obligation, PDF-only future milestones, conflicting status surfaces and nontrivial group/external submission patterns. | Private direct observation, 2026-10-25 | context/CLASSROOM_RECONNAISSANCE.md | Acceptance tests must cover cross-surface recall and truthful completion, not just assignment-card enumeration. This single account does not generalize to all students. |

## Anomalies and strongest negative evidence

1. **Documentation can contradict itself during product transitions.** OpenAI's current cloud-browser article says signed-in sites are supported, while an older allowlisting article still carries launch-era wording that cloud browser could not sign in. The architecture should therefore trust a dated runtime capability probe more than a static hard-coded capability matrix.
2. **Supported does not mean unattended forever.** Current Codex issues show auth/session and non-TTY failure shapes. A worker should have bounded timeouts, a last-success timestamp, an explicit reauth_required state and a non-paid fallback.
3. **Native automation surfaces are intentionally non-equivalent.** Gemini Classroom is available in chat but not Tasks; Antigravity headless is allowed for direct scripting but not third-party wrapping. “Same account + same model family” does not imply the same automation rights.
4. **The most tempting zero-cost hack has the worst maintenance profile.** Reverse-engineered web APIs can expose full account cookies, bind to the wrong browser account, break on internal RPC changes, and collide with provider terms. That is the opposite of a low-maintenance student assistant.

## Novel system concept: Capability Switchboard

~~~text
ACADEMIC AGENT — WORKER STATUS

SOURCE CAPTURE
  Classroom formal/API       ✓ supported source path (separate project work)
  Classroom via Work cloud   △ PILOT — signed web supported; exact site unverified
  Gemini @Classroom          ◇ NATIVE CHAT — useful cross-check, not schedulable

REASONING / ARTIFACT WORKERS
  Codex exec                 ✓ AUTO — ChatGPT auth; reserve Plus allowance
  Antigravity                ◇ NATIVE — direct CLI/scheduler only; do not wrap login
  Gemini API free            ○ CONDITIONAL — probe eligibility; deidentified/public only
  OpenCode free              ○ CONDITIONAL — probe current catalog; deidentified/public only

NEVER SILENTLY FALL BACK TO
  ChatGPT/Gemini web reverse proxies | paid credits | wrong account | private→free route

If no green route exists: package evidence + exact job → OPEN NATIVE APP → IMPORT RESULT.
~~~

The key UX invention is **not** a model picker. It is an explanation of *why* autonomy is currently available: “supported and healthy”, “native only”, “pilot required”, “quota exhausted until …”, “reauth required”, or “privacy ceiling blocks this route.” The student should never need to know API taxonomy to understand why the system paused.

## Executed prototype and falsification attempt

artifacts/R66E/capability_broker.py models six worker surfaces with capability, evidence, zero-cash, unattended, embeddable, privacy, quota and auth fields. It was executed locally on 2026-10-25; artifacts/R66E/prototype_run.txt records the output. The assertions deliberately try to force unsafe/unsupported fallbacks:

- private unattended reasoning → supported codex_exec;
- private unattended embedded Classroom read → **manual handoff**, because no verified route was established;
- private native/manual Classroom read → gemini_classroom_chat;
- unattended native browser Classroom read → chatgpt_work_cloud, but only pilot_required;
- every worker quota-exhausted → manual handoff, not purchase;
- remove Codex for a private reasoning job → manual handoff, not a lower-privacy free route;
- reverse-engineered consumer-web bridges are absent from the routing pool.

All assertions passed. **What this falsifies:** the prototype rejects the architecture assumption “subscription present ⇒ automate provider web UI/API.” **What it does not falsify:** whether the supported routes work reliably on the student's actual devices/accounts, whether Work can traverse Classroom, or whether the UX is delightful.

A small environmental probe also found codex, agy, and opencode were not installed in the research container. That says nothing about the student's machine and is recorded only to avoid pretending a live CLI test occurred.

## Reproducible next test

Create a teacher-owned or synthetic Classroom with five deliberately adversarial cases: formal assignment; Stream-only obligation; PDF milestone; edited announcement; and a task whose overview/detail state disagree. For seven days:

1. Run ChatGPT Work cloud-browser checks on a bounded schedule and record whether the site is supported, login persistence, interruptions and source receipts.
2. Ask Gemini @Classroom the same five questions manually once daily as an independent native cross-check; do not treat it as scheduled automation.
3. Run Codex exec only for local reasoning/artifact work with a fixed timeout, closed stdin where appropriate, usage checks and no credit purchase.
4. If available, run Antigravity as a **native** direct script/scheduler, never embedded in the academic app; exchange only a deidentified job/result file.
5. Force quota exhaustion, logout, network loss and model removal. Expected behavior is a visible downgrade/handoff, never a hidden paid or unofficial route.

**Pass threshold for the no-build option:** zero false “all clear” states, zero wrong-account events, zero unsupported writes, ≤1 student intervention/day, and acceptable Plus usage. If it passes, the custom source/browser layer should be removed from the product plan.
