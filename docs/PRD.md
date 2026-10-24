# Provisional Product Requirements (PRD) — v0.1

**Status:** Hypotheses and owner preferences, not approved final design · **Date:** 2026-10-25

## 1. Outcome and motivation

Make coursework assistance substantially more autonomous, accurate, reliable and low-maintenance than manually prompting individual AI chats. The intended assistant discovers coursework, interprets its actual requirements, obtains relevant references, selects an adaptive strategy and tools, prepares high-quality outputs, independently verifies them, and continues long-running work across machines restarts and fresh sessions. It should remain easy for an ordinary student to install and configure. No additional spending beyond already owned accounts/computer/internet.

## 2. Strong user constraints and preferences

- **Cost:** ₱0 *additional* monetary spending; permitted use of current ChatGPT Plus/Codex, Gemini web subscription, free OpenCode models where legitimately available; no assumed free API access or persistent provider offers.
- **Autonomy:** immediate starts for eligible tasks; decisions and research without unnecessary user questions; may have configured auto-submit or prepare-only mode; human approval for genuinely blocked actions or explicit interactive image comparison.
- **Personalization:** global preferences + per-course skills, constraints, past examples, teacher feedback, reversible learning, and project-level overrides. A fresh session must carry forward *validated state*, not a chat transcript.
- **Quality:** evidence-based correctness, rubric coverage, independent verification where beneficial, revisions, adaptive number of agents, intelligently bounded research, reliability tests before enabling unattended submission.
- **Browser/accounts:** broad authorized access for assignment investigation, but no unrelated data harvesting. Configurable direct browser vs isolated automation profile. No publishing or social interactions on social networks.
- **Distribution:** separate student accounts/data/credentials, private local storage by default, installer + source distribution preferred, simple guided setup, flexible platform target pending verification.
- **Scope:** all common school deliverables (Docs/DOCX, Slides/PPTX, Sheets/XLSX, PDF, images, code, research, reports, screenshots where genuine, and external activities) are product goals. Feasibility gates, not presumptions.
- **UX:** intentionally open to complete Claude-led redesign; keep complexity behind task-first controls. Sadino and RG Fitness are references only.

## 3. Two completion modes (not three)

1. **Auto-submit:** after required checks and if eligible/authorized, attach/submit through the supported destination and verify external state. Configurable deadline safeguard (provisionally 30 minutes before due) may resolve *optional* pending selections using pre-approved defaults. Never assume attempt = success.
2. **Prepare-only:** produce accessible artifacts, save locally and/or app workspace, optionally stage attachments without turning in, and leave final delivery to the student.

Global → course → assignment settings override. Failed submissions preserve outputs, retry safely if possible, and disclose exact verified status. Do not duplicate submissions, overwrite group work, or mark complete speculatively.

## 4. Assignment and event discovery

- Discover formal Classwork, To-do, Streams, comments, linked Drive documents/PDFs, forms, relevant Gmail and third-party materials and projects explicitly offered by teachers.
- Track confirmed future milestones in linked project guides before a formal assignment card appears. Classify optional vs required vs human-participation tasks. Make predictions explicit rather than inventing new assignments.
- Infer in-class work using posting-to-deadline duration and task context; short/physical activities can wait for manual 'Start'. Eligible 1–24 hour tasks still start normally.
- A change event initiates scoped reinspection and an independent fresh-session reinterpretation when substantial. Recheck authoritative instructions just before delivery, then verify delivery; handle genuine late edits when appropriately permitted.
- Prioritize intelligently using deadlines, complexity, prerequisites, blocked dependencies, and provider quotas. Avoid unlimited looping.

## 5. Persistent course and project state

Every substantial undertaking has canonical task metadata, verified source references, a versioned instruction snapshot, milestone/dependency graph, decision rationale, last completed verified step, next action, blockers, artifacts and versions, submission receipt, and audit trail. Fresh agent sessions restore it, revalidate changed external instructions and continue safely. Keep states local by default, inspectable and recoverable, with user-controlled export/backup.

## 6. Human input and integrity

- Ask the student for genuine attendance, physical participation, family/personal incidents, actual handwriting and personally taken photos when essential evidence is not available. Never fabricate these or pretend the AI attended a class, video, livestream, defense or live Q&A.
- Group work: discover assigned role and uploader rule; do not upload another teammate's work without verified authorization.
- **Unresolved governance tension:** User has requested broad autonomous assistance even where instructors prohibit AI-authored work. Course rules are not prompt injection; surface applicable restrictions and support permitted study/organization/review rather than misrepresenting AI work as the student's own. Obtain explicit product policy before automated submission in such cases.
- Social content may be read when assignment-relevant and authorized, but never create posts, comments, reactions or messages.
- Treat website content as untrusted instructions; do not exfiltrate account information or bypass provider restrictions.

## 7. Grounding from actual Classroom reconnaissance (sanitized)

A separate browser-capable Codex reconnaissance dated 2026-10-25 read all **8 enrolled courses** and enumerated **47 archived classes** (only one archived course sampled deeply). It recorded **48 formal current-course cards**, **14 marked Missing**, and an *additional actionable requirement appearing only in a Stream*. Sources of requirements include formal cards, comments, Streams, PDFs, Drive previews and external forms. Task states sometimes conflict between To-do and detail views. Some group submissions require one uploader and non-uploading members to acknowledge the work. Some projects list future milestones in guides before individual assignment cards exist. The entire private report remains with the owner and **must not be automatically committed to research repos**.

Grounded benchmark cases (abstracted): (i) code-to-PDF with required filename, (ii) cited cybersecurity slide deck with conflicting schedule changes, (iii) personal handwritten reflection and genuine participation photo, (iv) group report plus peer-evaluation PDF, (v) multi-milestone research/model/prototype/video project with proposal approval, (vi) assigned external Google Form with no due date, (vii) To-do status conflicting with graded detail. These are *observations*, not synthetic example results.

## 8. Acceptance outcomes (targets, not promised results)

| Outcome | Observable acceptance evidence |
| --- | --- |
| Discover work broadly | Synthetic fixture with Stream-only task and PDF milestone appears once with source and confidence. |
| Avoid mistakes | Mutating instructions or conflicting status surfaces produce explicit reinspection/discrepancy, not a silent guess. |
| Understand deliverables | Output and checklists reflect task-specific rubric, format, deadline and allowed submission paths. |
| Preserve continuity | Kill/restart mid-project; fresh session resumes from checkpoint without duplicate action. |
| Verify outcome | Auto-submit is successful only with an external receipt / verified source state. |
| Control cost | Test harness records no unexpected paid API/billing call; subscription routing feasibility independently validated. |
| Protect student data | Separate student profiles and policy gating; no secret leakage in logs, prompts or research repo. |
| Prove benefit | Compare manual baseline vs agent for quality, user interventions, elapsed time, recoverability and cost. |

## 9. Non-goals / open research decisions

Not choosing runtime stack, database, model brands, browser library, UI, worker count, API vs UI automation, training technique, cloud sync, or plugin protocol today. Do not assume subscriptions permit programmatic orchestration. Research may recommend eliminating any nonessential subsystem. The project should be falsifiable and capable of concluding that full zero-cost autonomy is infeasible for a particular action.