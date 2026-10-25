---
id: NIN12
status: done
investigated_at: 2026-10-25
---

# NIN12 — Challenge the chosen metrics

## Bottom line

**Completion is a useful operational measure but an unsafe north star.** A system can “win” by giving away answers, auto-closing ambiguous work, prioritizing cheap tasks over important learning, or creating deadline pressure that displaces higher-value work. The better unit is **beneficial resolution**: a real obligation is correctly identified, legitimately completed, accepted by the authoritative destination, and leaves the student no worse at doing the underlying work independently.

## Verified evidence

The clearest warning is causal. In a preregistered field experiment with nearly 1,000 high-school math students, a ChatGPT-like GPT-4 tool raised assisted practice performance **48%**, yet after access was removed its students scored **17% worse** than controls; a guardrailed tutor raised practice performance 127% but produced no significant exam gain. Assisted performance can therefore move opposite to learning ([Bastani et al., PNAS, 2025](https://doi.org/10.1073/pnas.2422633122)). A 53-study/166-comparison meta-analysis found problem-solving-before-instruction favored later learning over instruction-first (Hedges’ g=0.36), showing that early struggle can be productive rather than a failure state ([Sinha & Kapur, 2021](https://doi.org/10.3102/00346543211019105)). Completion is not worthless: targeted LMS deadline nudges increased assignment submission in two pilots, supporting it for **clerical/prospective-memory failures** rather than as a universal learning objective ([Automated Educative Nudges, IEEE TLT, 2021](https://doi.org/10.1109/TLT.2021.3064613)). Adjacent accountability research also shows metric gaming: after public school-score reporting, lower-performing Australian schools disproportionately withdrew low-performing students from testing ([Coelli & Foster, 2024](https://doi.org/10.1016/j.econedurev.2024.102523)).

## Adversarial evaluation matrix

| Metric to maximize | Easy way to score high | Student can become worse off | Better criterion |
|---|---|---|---|
| Completion rate | Solve/submit for student | Skill loss; integrity risk | Verified completion **plus** learning-preservation gate |
| On-time / time-to-done | Rush easy/short work first | Hard/high-value work displaced | Stakes-weighted lateness + quality + burden |
| “All tasks handled” | Close uncertain items; ignore unknown sources | False reassurance | Precision/recall + explicit `unknown` state |
| Engagement / clicks | Notification spam | Interruption and dependence | Prevented misses per intervention; ignore/opt-out rate |
| Grades | Optimize grade-friendly artifacts | Narrow learning/transfer | Delayed transfer + correction/rework rate |

## Human-benefit test

Count a responsibility as **beneficially resolved** only when: (1) it is real/current; (2) authoritative destination confirms the state; (3) the method obeys course/school rules; (4) for skill-bearing work, a delayed unaided explain/solve/transfer probe is **not worse** than baseline; (5) the student can accurately state what is done and what remains; and (6) intervention burden did not materially crowd out higher-priority work. **Veto rule:** integrity failure, false “all clear,” or degraded unaided capability earns zero benefit credit regardless of completion.

## Competing solution, consequence, next test

Use a **two-lane metric router**: clerical obligations (upload, form, deadline acknowledgement) may optimize verified on-time completion; learning obligations optimize **learning-preserving completion**, favoring hints, retrieval, and student-generated attempts. Radical no-build control: reminders + receipts only, no answer generation.

**Impact:** fewer forgotten submissions without turning the assistant into a dependency machine. **Limitations:** cited studies span different institutions/tasks; no deployment here was measured. **What we didn’t ask:** whether reduced administrative load itself improves learning, which students are harmed most by offloading, and how accommodations/group work change the test. **What would change the recommendation:** a randomized trial showing a completion-maximizing design improves accepted work *and* delayed unaided performance without more rework or burden.

**Next falsifiable experiment:** compare completion-maximizer vs benefit-gated assistance on consented/synthetic school tasks; predeclare accepted on-time resolution, 48-hour unaided transfer, teacher correction/rework, student minutes, and intervention count. Fail the completion metric if it rises while any red-line outcome worsens.
