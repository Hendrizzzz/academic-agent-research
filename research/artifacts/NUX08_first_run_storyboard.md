# NUX08 first-run storyboard and failure-recovery prototype

**Status:** evidence-informed storyboard; not yet usability-tested.  
**Design goal:** a normal student reaches a truthful first useful result without seeing OAuth jargon, API keys, browser-cookie instructions, or a request for blanket account access.

## Core idea: prove coverage before asking for automation

The first run is not “connect every service.” It is: **open the school page you already use, let the assistant inspect one thing, show what it could and could not verify, then progressively add only the capabilities the student actually wants.**

### Screen 0 — “Start where you already are”

**Primary copy**

> Open the school site you normally use, then choose **Check this page**.  
> I won’t ask for your school password or read other sites.

Buttons:
- **Check this page** — user gesture grants temporary `activeTab` access.
- **See how access works** — plain-language drawer: “Only this tab now; more sites only if you ask.”

Do not ask for Google/Microsoft/Canvas authorization yet. Do not ask for an AI provider.

### Screen 1 — “Is this your school profile?”

Show only enough identity to prevent profile mistakes:
- LMS name and origin.
- Masked account hint if the page exposes one (for example, `h***@school.edu`), never the full address in logs by default.
- Number of currently visible classes, not grades or teacher names.

Buttons:
- **Yes, use this profile**
- **Wrong profile** → opens browser profile/account-switch instructions; does not log the user out.

Success criterion: the student can distinguish school vs personal/multiple-school profiles without understanding browser profiles technically.

### Screen 2 — “Here’s what I can actually see”

After a small read-only reconnaissance, show a **coverage receipt**, not a generic green connection badge:

| Source | State | Plain-language meaning |
|---|---|---|
| Assignments / Classwork | Checked | Formal work visible on the LMS |
| Announcements / Stream | Checked | Notices may contain extra tasks or changed dates |
| Materials / linked files | Partial | Some links were found; only opened/readable files are counted |
| Comments / feedback | Partial or unchecked | Never imply these were read if the connector/browser did not inspect them |
| External forms / Turnitin / other tools | Links found | Destination detected; submission state unknown unless separately verified |

Footer: **“Useful coverage, not ‘everything checked.’”**

Use three de-identified calibration examples modeled on the private seed:
1. one normal formal assignment;
2. one obligation found only in an announcement/Stream;
3. one milestone found inside a linked document.

If the product fails to recover #2 or #3, stop onboarding and say coverage is incomplete.

### Screen 3 — “Want me to keep checking?”

Ask one capability at a time, with a user-visible consequence.

**A. Keep checking this LMS while the browser is open**  
Requests persistent access only to the exact LMS origin (for example, `https://classroom.google.com/*`) via optional host permission.

**B. Follow teacher file links automatically**  
Prefer opening teacher-linked files in the already signed-in browser and asking for that file site when first needed. Do **not** start with “read all Google Drive.” If later background scanning truly requires a Google restricted Drive scope, explain that separately and let the student decline without losing the basic product.

**C. Check even when this tab is closed**  
Only now offer an LMS API/background connector if it is available and institution policy allows it. Ask read-only scopes first. The copy is about the feature (“check for new work without opening Classroom”), not OAuth terminology.

**D. Submit work automatically**  
Not part of first-run. Introduce later, per destination, with explicit irreversible-action controls and receipt verification.

### Screen 4 — “Choose how AI help runs”

No model picker by default.

Order:
1. **Use my ChatGPT plan** — when Sign in with ChatGPT/token sharing is actually available to the app. Explain: “No API key. Uses your included plan subject to its limits.”
2. **Use a free/local worker** — optional. Show the current provider/model’s privacy/retention statement before private coursework is sent.
3. **Set up AI later** — always available; task discovery and coverage checks should still work deterministically.

Do not imply ChatGPT Plus includes arbitrary API access. Do not treat consumer Gemini web login as an unattended API credential. Native Gemini–Classroom should instead be offered as the no-build baseline in the comparison test.

### Screen 5 — “Prove it before enabling background mode”

Show the three calibration items and ask:

> Did these match what your school site actually says?

Choices:
- **All 3 look right**
- **Something is missing or wrong**

Only enable a recurring/background “all clear” state after:
- at least one formal item was checked;
- at least one non-card channel was checked where the LMS supports it;
- linked-material coverage is explicitly known;
- the student confirmed the profile;
- no unresolved wrong-account or blocked-source error exists.

Completion card:

> **Ready with known limits**  
> I can check: [sources].  
> I cannot yet verify: [sources].  
> I will never call your coursework “all clear” while a required source is unchecked.

## Failure recovery matrix

| Failure | Student-facing recovery | Internal rule |
|---|---|---|
| Wrong Google/Microsoft/browser profile | “This looks like a different school profile. Switch accounts in this tab, then retry.” | Never ask for credentials; clear only the local source binding, not unrelated sessions. |
| User denies site access | “No problem — I can still check a page when you press **Check this page**.” | Fall back to `activeTab`; do not immediately reprompt. |
| School admin blocks OAuth/API | “Your school doesn’t allow background Classroom access. I can keep working from the signed-in browser.” | Browser mode remains first-class; show background capability as unavailable, not setup failure. |
| Linked Drive/OneDrive file fails through connector but opens in browser | “I can read this only through the school page you opened.” | Record source as browser-only; do not silently mark attachment coverage complete. |
| Broad Drive permission would be required | “This would let the app read all Drive files. Skip it and keep browser-only file checking?” | Default to **Skip**. Request restricted scope only for a demonstrated feature need. |
| AI plan sharing unavailable / limit reached | “Schoolwork tracking still works. AI drafting/research is paused.” | Detection and evidence ledger must not depend on a cloud model. Offer an allowed alternate worker only after disclosure. |
| Free model disappears or changes privacy terms | “This worker is no longer available under the same terms. Choose another for future AI tasks.” | Never silently migrate private coursework to a different provider. |
| Browser is closed | “Checks pause while this browser is closed.” | Do not claim unattended coverage. If user wants closed-browser checks, offer API/background connector later. |
| External Form/Turnitin/quiz detected | “I found the submission site, but I haven’t verified a submission.” | Treat as external destination with its own receipt requirement; no inferred completion from LMS attachment state. |
| Group task has no personal attachment | “This may be a shared submission. Confirm who owns the upload before I flag it missing.” | Preserve team-submission semantics; never equate “no attachment” with “not submitted.” |
| LMS views disagree on status | “Two school views disagree. I kept both and marked this for review.” | Prefer direct detail evidence where justified, but retain contradiction instead of overwriting it. |
| Brave/unsupported Chromium variant | “This browser may work, but it has not been validated yet.” | Do not present compatibility as proven; test Chrome/Edge/Brave explicitly before release. |

## First usability experiment — falsifiable, three-arm

Recruit consenting students across at least two LMS families (e.g., Classroom + Canvas) and use their own read-only accounts or teacher-owned/synthetic fixtures. Randomize first-run approach:

- **A — Native/no-build:** Gemini–Classroom or LMS-native tools plus a written weekly scan routine.
- **B — Browser-first progressive:** storyboard above.
- **C — API-first:** conventional “connect accounts and grant read-only scopes” wizard.

Inject or select tasks representing: normal assignment, announcement-only task, linked-document milestone, undated task, conflicting status, external form, and group submission.

Measure:
- time to first correctly identified actionable task;
- onboarding completion/dropout;
- wrong-account connections;
- number and breadth of permissions granted;
- false “all clear” states;
- recall of what access was granted 24 hours later;
- number of manual checks required during one week;
- whether any required source remains silently uncovered.

**Falsifier:** abandon browser-first as the default if it does not materially reduce false-green coverage or permission breadth compared with API-first, or if native Gemini/no-build achieves equal high-stakes recall with lower setup and upkeep.

## Implementation constraints implied by the storyboard

- MV3 side panel + local service/localhost UI is a strong first prototype; keep persistent state and tokens local.
- Use `activeTab` for first proof, exact optional host permissions for recurring browser coverage, and read-only APIs only as optional accelerators.
- Keep an explicit source/permission ledger with last-checked timestamp and coverage state.
- Separate task discovery from model inference so AI outages or plan limits do not hide coursework.
- Treat every external submit/send/upload as a later capability with an independent approval and receipt trail.
