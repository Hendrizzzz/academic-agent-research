---
id: NIN10
status: done
investigated_at: 2026-10-25
---
# NIN10 — Design for never trusting completion claims

## Bottom line

Replace “done” with a **Receipt Ladder**: `attempted → received → reconciled`. The agent may initiate actions but can never satisfy its own completion claim. A responsibility leaves the active queue only when an authoritative readback creates an evidence capsule: witness/source, assignment ID, timestamp, attempt/state, attachment identity or fingerprint when available, and verification freshness. If readback fails, say **“attempted; not verified”** and keep the task visible.

Use a **proof budget**: near-deadline submissions require `received` immediately and a later `reconciled` re-read; low-stakes progress can use cheaper evidence. This avoids turning safety into constant friction.

## Verified evidence

Lyell & Coiera’s systematic review links automation bias to verification complexity/cognitive load, implying verification should be automatic and one-tap rather than another checklist. Canvas exposes `submitted_at`, attempt, and workflow state, yet Virginia Tech warns that even finding an uploaded file in Canvas’s Submissions folder does **not** prove successful submission. A Google Classroom support case records a teacher seeing “missing” while the student saw “handed in late” (anecdotal, useful as a fault model).

Adjacent integrity systems converge on the same idea: SLSA says provenance matters only when actually verified; Certificate Transparency separates an acceptance receipt from later append-only inclusion; E2E-verifiable voting separates “cast as intended,” “recorded as cast,” and “tallied as recorded” and explicitly designs for dispute resolution.

## Strongest competing solutions

The strongest no-build option is **never automate final submission**: prepare everything, then hand the student to the authoritative LMS page for the last click plus refresh. A second option is one automated post-action refresh. Both are simpler, but neither should treat the click itself as proof.

## Benchmark: Confidently Wrong Completion (CWC)

Create 20–30 scripted fixtures: lost response after server success, optimistic UI/server failure, stale GET, wrong assignment, wrong/old attachment, duplicate retry, disconnect mid-upload, later unsubmit/reclaim, permission change, due-date mutation, and partial multi-file upload. Compare (A) click-success boolean, (B) human final click + refresh, and (C) Receipt Ladder.

Primary metric: **CWC rate**—system says complete while authoritative state disagrees. Target for C: **0**. Secondary metrics: time-to-proof, extra interactions, verified-completion rate, and discrepancy-detection time. A design fails if it hides ambiguity.

## Impact, limits, and next test

Student impact: due work never silently disappears after an unverified action; disputes gain exportable evidence. Limits: some LMSs expose only one same-origin view; teacher-side truth may be inaccessible; community reports do not establish incidence.

**What we didn’t ask / overlooked:** proving submitted *content* rather than state, group ownership, email/offline submissions, clock skew, privacy/retention, and teacher-visible witnesses without added permissions.

**What would change the recommendation:** if fault tests and usability testing show manual click + refresh reaches zero CWC with materially lower friction, prefer that no-build path. If authoritative APIs reliably return durable state plus artifact identity, implement Receipt Ladder.

**Next test:** prototype all three variants against the fault matrix, then run a zero-money think-aloud study with 6–8 students using mocked/demo assignments only. Test whether they correctly distinguish “attempted,” “received,” and “reconciled” without training.

## Sources

- Lyell & Coiera (2017): https://pubmed.ncbi.nlm.nih.gov/27516495/
- Canvas API: https://www.canvas.instructure.com/doc/api/submissions
- Virginia Tech Canvas KB: https://4help.vt.edu/sp?id=kb_article&sysparm_article=KB0013863
- Google Classroom support case: https://support.google.com/edu/classroom/thread/114775727/student-sees-assignment-turned-in-teacher-does-not?hl=en
- SLSA v1.2: https://slsa.dev/spec/v1.2/verifying-artifacts
- RFC 9162: https://www.rfc-editor.org/rfc/rfc9162.html
- EAC/NIST E2E process (2025): https://www.eac.gov/voting-equipment/end-end-e2e-protocol-evaluation-process
