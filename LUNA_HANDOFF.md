# LUNA_HANDOFF — copy-and-wait instructions for two GPT-6 Luna operators

Adapted from the actual private `Hendrizzzz/gowhix-research` and `Hendrizzzz/gurohq-research` two-operator workflows. **Luna agents do not research, evaluate, edit prompts or choose strategy.** They only copy an exact prompt, paste into a new ChatGPT web chat, wait, check GitHub results, and repeat. The researchers themselves must investigate deeply and creatively.

| Lane | Codex operator | Browser | Scope |
|---|---|---|---|
| 1 | Luna 1 | Brave (browser-use) | Real Classroom evidence, UI/UX, AI orchestration, privacy, deliverables, open invention |
| 2 | Luna 2 | Chrome (`@chrome`) | Students/teachers, other LMS, existing solutions, web scraping/browser, product form and stack, continuity, cross-system audits |

The **316 active jobs** are in `research/ACTIVE_MANIFEST.csv`: 250 independent investigators, 50 evidence-gated synthesizers, and 16 cross-system audits. Lane allocation is fixed. The original `manifest.csv` is just a reserve archive.

## Setup, once

1. Clone `https://github.com/Hendrizzzz/academic-agent-research` locally; install Node.js if necessary. `node tools/next.mjs`, `get.mjs` and `check.mjs` require no npm packages.
2. In your assigned Brave or Chrome browser, sign in at `https://chatgpt.com/`. Connect ChatGPT's GitHub app to THIS private research repository with write rights. Use the strongest available thinking/research model and web search.
3. For every research job, open a FRESH chat. Do not reuse another research chat, and do not give an investigator access to another independent worker's draft.
4. `get.mjs` adds the right context and output instructions itself. Relevant work receives the full **original** Classroom Markdown file at `context/CLASSROOM_RECONNAISSANCE.md` by private-repo link. Context-blind invention workers intentionally receive NO proposed architecture before their initial report.
5. Do not change prompts, contexts, manifests, or scripts. Each Luna only writes its own run-log and fallback result paths.

## Repeat — at most 5 ChatGPT research tabs per operator

1. Run `git pull`.
2. Run `node tools/next.mjs <lane> 5 <comma-separated IDs already running>`. Example: `node tools/next.mjs 1 5 R31A,R31E`. It prints up to five READY IDs for your lane, skipping verified results, running IDs, and unmet synthesis dependencies.
3. For each offered ID: `node tools/get.mjs <ID>`, copy ALL text, paste UNCHANGED into a new ChatGPT tab, send. Write down which tab belongs to which ID.
4. **Sleep 10 minutes. Do not inspect tabs sooner.**
5. Wake and run `git pull`. For each running tab use `node tools/check.mjs <ID>`:
   - **Still researching/generating:** do not interrupt; leave tab open.
   - **Finished and check prints `DONE`:** close it. The whole report already exists in GitHub, even if ChatGPT reply merely says "Committed". Do not copy that short confirmation or overwrite the saved report.
   - **Finished but check prints `MISSING`, or answer ends `GITHUB WRITE FAILED`:** copy the FULL research answer, save it in the exact result path shown by `check.mjs`, including full header and evidence. Commit `<ID> saved by operator`, then `git pull --rebase` and `git push`. If copied text is only a confirmation and not the report, retry the ID in a new chat instead. Run `check.mjs` again.
   - **Check prints `INVALID`:** never overwrite the file. Record the ID for a reviewer to repair in `run-log/failures-lane-<lane>.csv`; do not judge or rewrite the result.
   - **Error, cut-off output or "something went wrong":** restart the identical ID ONCE in a fresh chat using the exact `get.mjs` output. If it fails again, record the ID/lane/time/error in your own failure CSV and move on.
   - **Consent/permission dialogue:** inspect only the requested service/scope. Routine authorized web read or GitHub write to this specific repo's expected `results/<ID>.md` can be approved if already permitted. If new school-account access, account-wide permissions, destructive actions, payment, unfamiliar external tools or unrelated sites are requested, PAUSE that tab and record the exact request for the owner to review. Do not auto-approve or bypass authentication.
6. Fill freed slots with newly ready IDs and repeat. Up to five tabs per lane.

## Exact routine replies

For a nonessential clarification, reply EXACTLY:
`Proceed with your best judgment, complete the entire research assignment using the supplied context, and save the full answer to the specified GitHub file.`

For a researcher that stops too soon, reply EXACTLY:
`Continue from where you stopped and complete the research and GitHub save exactly as instructed.`

## Logging and completion

- Once per hour, overwrite ONLY your own `run-log/lane-<lane>.md` with local time, `next.mjs` progress, running IDs and blocked/permission IDs. Commit and `git pull --rebase` before `git push`.
- Write errors only to your own `run-log/failures-lane-<lane>.csv`. No force-pushing or overwriting research results.
- On session restart: `git pull`, check any still-open research tabs, pass their IDs to `next.mjs`, and resume. Existing verified result files are skipped.
- When `next.mjs` prints `NONE`, read its progress numbers: stop with a `DONE-lane-<lane>.md` marker ONLY if **all jobs in your lane show DONE**, not when jobs are blocked by missing evidence/permissions or work still running.
- The operators do not need to make product decisions or evaluate whether the research findings are good. They simply preserve and deliver the research outputs for synthesis.
