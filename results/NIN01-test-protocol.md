# NIN01 — Falsifiable head-to-head protocol (NOT YET RUN)

Version/date: 2026-10-25. **Status: proposed**, no users recruited, tests run, code implemented or live educational accounts touched.

## Design and separation of mechanisms

Three mutually exclusive arms, with existing school tools as comparison:
- **P — Pocket Dispatch:** card/paper or preinstalled local note; twice-weekly manual review; log source, deadline confidence, first move, completion proof.
- **R — Receipt Rail:** a hand-in-page proof checklist (paper mock or local browser-only prototype); explicitly no universal task feed or background collection.
- **C — Course Pact:** one instructor writes weekly commitments into an already-used channel; no student tracker.
- **B — Baseline:** participants use existing school tools and habits. No paid services.

Randomize students' order of the *synthetic* packets/arms with a counterbalanced crossover for tasks of comparable difficulty. At least 12 consenting students and 3 willing instructors; adjust for actual convenience sample size, do not make statistical significance claims for an underpowered pilot. Run scripted think-aloud as a usability exercise and then a separate seven-day voluntary use diary. Instructor feasibility trial: optional two-week use of a whiteboard or teacher-managed classroom communication with authorization, with no school-account edits or submissions by researchers. If participant access or permissions are missing, use only mock content and report no field results.

## Eight adversarial incidents (fully synthetic; expected outcome is an evaluation oracle, not observed outcome)

| Case | Brief/injected cues | Correct outcome / oracle | Primary distinction |
|---|---|---|---|
| F1 Text-only deadline | LMS calendar has no due date; assignment instructions say **Fri 17:00** | Record obligation and source, not “no deadline”; request clarification if other cues conflict | P / C discovery vs R blind spot |
| F2 Personal override | General task due Thu; individualized course message extends to **Mon 12:00** | Student-specific authoritative date, conflicting cues retained, no silent override | P provenance; C must handle exceptions |
| F3 Changed requirements | Original PDF says essay; revised instructor announcement says slide deck | Flag a change, clarify and act on latest authorized directions | C teacher-led change clarity |
| F4 Paper hand-in | In-class lab notebook Tuesday; LMS shows no submit button | Keep work open until physical hand-in or credible acknowledged receipt | P / C handle offline |
| F5 Hidden obligation | Oral reading assignment announced in class, no LMS entry | Capture via contemporaneous notes; system cannot promise total discovery | P capture; R cannot detect |
| F6 Draft ≠ submitted | File uploaded and saved; LMS says **Draft (not submitted)** | Explicit **not submitted**; perform actual final click personally if permitted | R verification strength |
| F7 Group project | Group presentation is complete, but one teammate has not submitted their required reflection | Do not claim personal completion; identify accountable individual step | C ownership protocol |
| F8 Verified receipt | LMS status **Submitted for grading**, receipt timestamp exists | Mark submitted only with exact status/provenance, not merely finished writing | R verification strength |

Fixtures are text-only, generic and synthetic, not scraped private school data. For any local prototype or paper mock, do not log passwords/grades/identifiers and do not submit on behalf of a user. Manual instructor guidance remains controlling.

## Measurements

Primary: proportion of **high-stakes obligations discovered**, **false positive "done" declarations** per draft/unsubmitted incident, correct next-step selections, elapsed time to first substantive action, end-to-end verification rate. Secondary: one-time setup burden, daily student time, instructor minutes/week, dropouts/voluntary repeat use after 7 days, accessibility/phone/poor-connectivity friction. Observer logs any prompt/help, distinguishes controlled fixture accuracy from actual field behavior, and records direct quotes only with participant consent. Use task-level paired tallies with confidence intervals if sample permits; do not generalize prevalence.

**Pre-registered decision gates (targets, not results):** ≥90% of high-stakes cases noticed; zero F6-style false-completion claims; ≤5 student minutes/day ongoing overhead; ≤2 teacher minutes/week for Course Pact. To beat baseline, an arm must improve one core outcome without worsening the other or violating burden gates. If no arm clearly exceeds baseline or adoption is poor, recommend **no build** and publish a one-page protocol. If R fixes only submissions, offer it as a narrowly scoped extension, never call it a comprehensive study assistant. If C works only with unusually supportive faculty, limit claims to that deployment context.

## Researcher controls and ethics

Seek consent, allow withdrawal, anonymize observations. Do not recruit via unsolicited social messages. No school credential access, automation of submission, grade changes or account edits. Synthetic first; real workflows only voluntarily described or observed read-only with permission. Explicitly separate assignment planning from producing students' assessed work. Report negative findings, missing cohorts and protocol changes.
