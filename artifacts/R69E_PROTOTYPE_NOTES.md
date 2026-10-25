# R69E prototype trace — assignment-scoped egress firewall

Date: 2026-10-25

## What was executed

`python R69E_scope_firewall.py`

Final result: `R69E_SCOPE_FIREWALL_TESTS=10/10_PASS` on the synthetic fixture.

## Real falsification found during this run

Version 0 used only source allowlists + sensitivity ceilings. Its eight assertions passed, but the human-readable egress preview showed that `teacher_name` and a school-only `school_link` were still sent to the `school-protected-ai` worker even though a planning task did not need them. That falsifies the idea that provider trust + sensitivity labels alone are sufficient for minimization.

Version 1 adds a purpose-specific `allowed_fields` set. The same two fields are now blocked with `field_not_needed_for_purpose`; auth secrets and human-authorship/participation evidence remain blocked, derived summaries inherit the strongest source sensitivity, and mutation requires a separate action capability plus a verifiable receipt.

## What this does *not* prove

The prototype assumes labels and extracted fields are correct. It does not defeat semantic secrets hidden in ordinary text, prompt injection inside a PDF/web page, a compromised local machine, malicious model/provider behavior, or a browser extension with broader privileges than the policy process. It also does not prove that a destination receipt is semantically correct.

## Next falsification

Create 100 synthetic/de-identified assignment cases containing identifiers, group-only ownership, contradictory statuses, external forms, hidden prompt-injection strings, and approval-gated milestones. Compare a single ambient-privilege agent with this capsule firewall under packet/log capture. Reject the design if any private field reaches an unapproved worker, if an untrusted source can expand its capability set, or if a denied mutation executes. Measure useful-task recall and student repair burden so privacy does not become silent incompleteness.