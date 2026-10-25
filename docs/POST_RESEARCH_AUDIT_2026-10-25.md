# Independent Post-Research Audit — 2026-10-25

**Status:** Critical evidence/decision audit, NOT an approved architecture or proof of production readiness. **Primary repository:** private `Hendrizzzz/academic-agent-research`. Research happened on 2026-10-25; the student's authenticated Classroom reconnaissance is a point-in-time source, not continuously refreshed account state.

## 1. Scope and verification

- Repository tree inventoried: **1,583 tracked files, approximately 8.74 MB**.
- **316/316 expected canonical research output paths exist**: 250 investigator reports, 50 topic syntheses, 16 cross-system audits. Both Luna lane logs report all 156 and 160 assigned work units done respectively; completion is *file-based* and does not independently establish source or experimental correctness.
- All 316 canonical research report bodies were retrieved and inspected for their recommendations and evidence/limits. The full original 359-line Classroom reconnaissance and repository PRD/SDD/TDD, operator logs, and representative supporting evidence were examined. All file paths were inventoried; **not every auxiliary prompt or artifact file was individually executed or manually line-reviewed**.
- Beyond the 316 reports, the tree contains extensive extra material: auxiliary reports and experiment logs, **349 files under `research/artifacts`**, prototypes, fixtures and tests. Selected Python/JS prototype code, results JSON, HTML interface flows and test logs were inspected. They were *not* independently executed in the user's authorized environment as part of this audit.

## 2. Evidence actually established

**High confidence about the inspected student's observed failure modes:** `context/CLASSROOM_RECONNAISSANCE.md` documents eight enrolled courses, 48 formal cards, 14 marked Missing, an actionable Stream-only essay, uncarded milestones in PDFs, contradictory submission statuses, group/uploader asymmetry, and access mismatches between browser and Drive connector. Forty-seven archived classes were listed, with only one deeply inspected. That report does **not** prove how prevalent these issues are across schools nor whether the observed statuses are current today.

**Strong documentation evidence about access limits:** Official Classroom docs allow student-scoped reads subject to Google account/OAuth scopes and access; student submission mutation through the API has an additional same-Developer-project/add-on restriction. A signed-in browser view and an API connector have different effective permissions. School administrators may deny third-party OAuth. A generic auto-submit claim cannot rely only on a student's consent or successful OAuth scope grant. Relevant official reference: https://developers.google.com/workspace/classroom/guides/manage-coursework and https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn .

**Strong documentation, not tested access:** The user's ChatGPT Plus can legitimately access Codex CLI subject to plan availability/limits; this is not an OpenAI API credit guarantee (https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan). OpenCode documents temporary free models such as DeepSeek V4.1 Flash Free; temporary catalog presence is not a service-level guarantee (https://opencode.ai/v2/docs/console/models/). Gemini's `@Classroom` is a school/work-account feature needing eligibility and administrator controls, **not** automatically enabled by a personal Gemini Pro subscription (https://support.google.com/gemini/answer/16865250).

**Some real controlled engineering experiments:** Source extraction on synthetic fixtures (`research/artifacts/NWB02_benchmark_results.json`, 7/7), model-cost admission on synthetic cases (`research/artifacts/R28D_execution_log.json`, 14 checks), prototype browser/interface assertions (`research/artifacts/R55D_results.json`), and source coverage/identity fixtures (`research/artifacts/R49E_coverage_probe_output.txt`, 8/8). These prove narrow mechanisms and reproducible mock interactions, not actual school integration, cross-OS installation, true task completion, student preference, permitted remote submission, or full autonomous high-quality deliverables. Importantly, `research/artifacts/R27D_execution_log.json` shows **one guarded false-all-clear even in twelve deliberately constructed test cases** (versus ten for the naive approach). "No work remains" should be treated as a claim requiring qualified source coverage, not a simple green tick.

**Original UI concepts do exist:** interactive but synthetic evidence inboxes, Witness Sidecar, Quiet Dispatch, project continuity, human takeover, and proof-first onboarding are in `research/artifacts/`, `prototypes/` and `results/artifacts/`. See `results/S15.md` and `research/artifacts/NUX10_PROTOTYPES.md`. There has **not** been a completed genuine human usability trial comparing these concepts.

**Existing software:** `results/NPR01.md` and `research/artifacts/NPR01_REUSE_AUDIT.md` inspect existing GitHub/Classroom/Canvas agents and recommend reusing individual transport and OAuth components. A full Classroom-to-verified-deliverable-to-submission system was **not independently installed and tested** in the user's environment by that investigation. Treat metadata/stars/commit count as leads, not real-user proof.

## 3. Cross-research conclusion — and why it is not yet final

Across `results/S01.md` through `S50.md` and `results/X01.md` through `X16.md`, the recurrent design is a **student-owned, local-first evidence substrate**:

- Inspect authorized LMS/Stream/comments/documents with explicit **coverage receipts** (seen/complete/partial/stale/blocked/unknown), source/version links and timestamps; do not infer absence from an empty To-do list.
- Separate obligation, versioned teacher requirements, external dependencies, individual versus team obligations, student-required human facts, preparation, submission attempts and destination-verified receipts.
- Preserve project milestones, source context, decisions/rationale, artifact versions and resumable checkpoints outside any individual model chat. Escalate only real uncertainty or student authorization needs.
- Prefer low-interruption UX: `Next / Changed / Needs you`, contextual evidence-on-demand, calm errors and truthful gaps rather than overstuffed dashboard and unverified “AI completed it” progress bars.
- Compare no-build/native tools, small browser-adjacent/localhost companion and larger autonomous executor before locking a native desktop shell.

**Critical counter-reading:** The repeated recommendation to defer the fully autonomous agent is a **research hypothesis, not validated product-market or user-outcome evidence**. Many research prompts inherited similar assumptions, comparator requirements and caution around account mutation; many AI outputs were generated on the same day by similar model/harness conditions. This can produce **correlated conclusions** without true independent student experiments. The owner's goal is genuinely substantial autonomous academic work, not merely fewer false status badges or a nicer manual checklist. Do not quietly redefine the goal to “read-only sidecar.” The compact witness may be the correctness layer *under* an eventual capable agent, rather than its final feature ceiling.

## 4. Provisional architecture candidates, not a stack lock

1. **No-build/native+agent workflow:** Classroom Classwork **and Stream**, teacher docs, local source checklist, existing Codex/ChatGPT, OpenCode where free, eligible school `@Classroom` only if account permits. This is the *control*, not necessarily the final experience; track ongoing human work honestly.
2. **Small evidence witness:** Python 3 + SQLite + project folders/local receipts with a localhost UI; add a source-scoped Chrome/Brave extension or an authorized browser “witness” only for surfaces genuinely unavailable via official student APIs. The worker can run while the laptop is on, using OS scheduling or a managed local service. This is a provisional **technical prototype hypothesis** from `S31`/`S33`/`X16`, not a cross-OS benchmark winner. Some investigators favor TypeScript/Node for richer browser/UI integration. Electron/Tauri/native packaging is an outcome to test, not a starting requirement.
3. **Autonomous prepare-only vertical slice:** Reuse the same trusted evidence/project-state kernel, add a task planner and supported replaceable workers (e.g. locally available Codex CLI and OpenCode free-model harness, only after actual verification); prepare a real DOCX/slide/code/report exemplar, run artifact-native checks, checkpoint and resume across a restart. Do **not** perform unverified school-account writes or falsely represent personally performed work. This is the important *ambitious competitor* that prevents the smaller concept from winning by default.
4. **Future authorized submission:** only after separate platform/provider/academic-policy qualification, individual/group authority check, pre-submit source refresh, bounded idempotent action and external receipt. Google Classroom API mutation restrictions mean the exact method must be researched and demonstrated per destination.

## 5. Next decisive experiment (recommended)

Run a **14-day (or task-cohort-equivalent), three-arm, read-only/shadow tournament**, predefine the evaluation rubric, and actually execute it on permissioned/student-controlled sources and anonymized fault fixtures:

| Arm | What it does | Why it could win |
|---|---|---|
| **A — Native/no-build** | Existing school LMS tools + genuine Stream/material sweep + existing Codex/ChatGPT, optional school-enabled Gemini + simple source notes | Lowest complexity; may already meet need |
| **B — Evidence sidecar** | API/browser read-only coverage+change receipts, project dossier, tiny exception UX | May catch hidden/changed work and reduce checking burden |
| **C — Autonomous prepare-only** | B's source truth + real planner, Codex/OpenCode allowed workers, full draft creation, verification, persistent resume | May deliver the **actual labor savings** the student originally asked for |

**Single gold task cohort** must include: 48-card/8-course shape, hidden Stream-only essay, PDF-only multi-month milestones, conflicting To-do/detail, inaccessible Drive attachments, teacher correction, group designated uploader, Google Forms/Turnitin external handoff, handwritten/photo-only human evidence, code/doc/slide files and a crash/restart. Run real authorized read-only connectivity checks; do not use synthetic-only pass rates as live truth.

**Compare:** complete actionable-obligation discovery *with known coverage denominators*, false verified-complete/false reassurance, correctly attributed original sources/revisions, real human minutes and interruptions, rubric and artifact-native quality of prepared work, successful replay after restart, genuine usability task performance, setup/maintenance cost, platform authorization and **₱0 unplanned spend**. Record unsupported or inaccessible sources transparently. Use at least one fresh session for source interpretation, independent verification, and update handling.

If A already beats B and C on time/quality, don't build for vanity. If C meaningfully reduces work without losing source fidelity, **do not let a research preference for minimalism block it**. A/B/C may produce a hybrid superior to all three.

## 6. Unresolved product decisions (must not be declared settled)

- Student-managed OAuth capability and actual Classroom API versus browser coverage, including Stream comments and linked Drive PDFs.
- Legitimate unattended Codex/Gemini/OpenCode runtime invocation, quota/data handling, current free-model availability and same-task quality; no head-to-head live task comparison exists (`S28`).
- Cross-device access when the computer sleeps/offlines, and actual installer/permission friction.
- Real student preference for UI, accessibility, missed-notification burden and trust; no human usability experiment yet (`S15`).
- Actual student effort saved and content/rubric quality by agentic deliverable creation, not just file-format checking.
- Teacher-specific AI/academic integrity permissions, genuine participation, group-owner conditions and external destination proof.
- Which open-source component is best after **installing and running** it, including support/license/maintenance.
- Long-term reliability, handling a new teacher instruction, stale source, corrupted project folder, auth invalidation and wrong Google account.

## 7. Repository hygiene and research governance findings

- `README.md` and `research/METHODOLOGY.md` still describe *zero completed investigations*: these are **stale now**, although all output paths are populated and operator logs say done.
- `tests/test_manifest.py` has a historical test asserting **all tasks have NOT been completed**; this no longer matches the repository state and should be changed into a post-research existence/schema test. The legacy `manifest.csv` intentionally preserves original `unstarted` statuses as a reference catalog, so it should not be treated as live progress.
- `research/EMERGENT_QUESTIONS.md` has **approximately 714 dated proposed questions/directions** and is about 543 KB; it is an untriaged discovery backlog, **not 714 established new requirements or resolved doubts**. Many questions are conceptually overlapping even though their exact titles differ. Cluster, deduplicate by meaning, link back to source report, and create a small prioritized decision/action register; don't launch another gigantic research batch automatically.
- `research/QUESTION_REGISTER.md` retains its initial 16 open choices but does not show accepted decisions, rejections, evidence strength, owner approval or reopening criteria. A post-research **decision ledger with tested/untested tags** is still required.
- Operator `DONE` checks basic file/header/word presence; they do not verify source URLs, test execution, cross-report independence, privacy leaks, quality, or false claims. Independently review important evidence claims before implementation.
- The entire original student reconnaissance is in this PRIVATE repo and includes course and teacher identifiers, links and selected grade examples. Do not publish it, mirror it publicly or transmit it wholesale to unneeded model services. Future public app development should use sanitized fixtures.

## 8. What to do next (not another 250-prompt round)

1. Clean status/documentation and triage the high-impact emergent question clusters into a **decision ledger**, preserving dissent and references.
2. On the *actual device*, check school Classroom/API permission, authorized browser attachment handling, supported Codex CLI sign-in, OpenCode free-model availability and allowed data sharing; capture exact test evidence, not just documentation.
3. Implement and actually run one narrow evidence collector/coverage-receipt prototype, one **genuinely automated prepared artifact**, and one persistent-project restart scenario on the same anonymized Classroom benchmark.
4. Compare native/no-build, evidence sidecar and autonomous prepare-only vertical slice with real student task time/quality and at least a small consented usability study; use results to choose the final initial product form and stack.
5. Then approve the next PRD/SDD/TDD revision. Keep the ultimate highly autonomous assistant goal alive unless evidence shows an alternative is **genuinely better for this student**.

### High-leverage internal source index

- Real account case: [Original Classroom reconnaissance](../context/CLASSROOM_RECONNAISSANCE.md)
- First case and test harness: [R31A](../results/R31A.md), [S05](../results/S05.md), [NCL01](../results/NCL01.md)
- Independent UX/prototypes: [S15](../results/S15.md), [NUX10](../results/NUX10.md), [R55D](../results/R55D.md)
- Product/form/stack: [NPR01](../results/NPR01.md), [S16](../results/S16.md), [S31](../results/S31.md)
- Model/free access: [R66D](../results/R66D.md), [S28](../results/S28.md), [X07](../results/X07.md)
- Resumable projects and correct outcomes: [S36](../results/S36.md), [S45](../results/S45.md), [S50](../results/S50.md)
- Cross-program assessment: [X15](../results/X15.md), [X16](../results/X16.md)
- Outstanding ideas: [Emergent questions](../research/EMERGENT_QUESTIONS.md), [Decision questions](../research/QUESTION_REGISTER.md)

**Final audit position:** Valuable broad research and promising synthetic experiments. No demonstrated real student product yet. The best evidence-led next move is a **comparative working prototype that tests ambitious autonomy alongside minimalism**, while fixing the source-of-truth and decision-tracking gaps.
