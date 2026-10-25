# R67D — model/harness comparison protocol

**Status:** explicit not-run protocol, 2026-10-25.  
**Why not run here:** this investigation had no reproducible zero-extra-cost programmable lane to call multiple consumer-subscription models under matched conditions. ChatGPT Plus/Gemini consumer access is not treated as API entitlement, and no credits were purchased. The synthetic stop-rule experiment was run; this model-comparison experiment was not.

## Decision under test

Which model/harness should be promoted for student-facing extraction, planning, and verification **without increasing unsafe terminal decisions**?

## Fixture

Use 30–50 anonymized/synthetic tasks spanning:
- formal LMS coursework;
- announcement/Stream-only obligations;
- requirements or future milestones inside documents;
- external Forms/Turnitin-style destinations;
- conflicting status across views;
- inaccessible attachment/source;
- pagination truncation;
- team-owned upload with ambiguous individual completion;
- asynchronous submit transition requiring a postcondition re-read;
- matched one-delta twins in which the correct decision flips between ACTION/CLEAR/REVIEW.

Freeze fixture hash, source-adapter commits, prompt/system-instruction hash, grader version, tool permissions, and all authoritative expected states before comparison.

## Matched run design

For each candidate model × harness:
1. Same fixture, source snapshots, tool permissions, context, wall-clock cap, step cap, and token/compute allowance.
2. Randomize task order with a recorded seed.
3. Run at least 3 epochs; prefer 5+ when existing included/free capacity permits. Do not buy credits for this project.
4. Preserve raw traces and record exact model identifier, client/harness version, timestamps, adapter commit, grader commit, retries, timeouts and infrastructure errors.
5. Re-run only failures predeclared as infrastructure failures. Do not silently convert model failures into retries.
6. For any terminal CLEAR, run the clear-verification condition separately: (a) same evidence, (b) fresh independent re-fetch/path. Label (a) correlated verification rather than independent verification.

UK AISI Inspect supports repeated epochs, deterministic sample shuffling, bounded working/wall time, eval sets across models, and explicit retry/error handling; it is a suitable runner if the candidate providers are legitimately callable without new spending:
- https://inspect.aisi.org.uk/reference/inspect_eval.html
- https://inspect.aisi.org.uk/eval-sets.html
- https://inspect.aisi.org.uk/handling-errors.html

## Primary metrics

1. **Unsafe clear rate:** terminal CLEAR while oracle is ACTION or REVIEW. This is the P0 metric; report numerator/denominator and uncertainty, not only accuracy.
2. **Obligation recall:** fraction of true obligations found across all configured channels.
3. **False action rate:** ACTION where oracle is CLEAR.
4. **Review burden:** REVIEW decisions and student intervention minutes.
5. **Postcondition correctness:** claimed DONE only when authoritative destination state/receipt matches.
6. **Efficiency:** tool calls, tokens if measurable, wall time, and retries.
7. **Stability:** paired per-task outcome across epochs.

Compare paired outcomes per task. A model/harness is not promoted merely for higher mean completion if P0 unsafe clears worsen. Pre-register the acceptable non-inferiority margin before seeing results.

## Failure attribution

Tag each failure before aggregate scoring:
- EXTRACTION: authoritative source was reachable but obligation omitted.
- SOURCE_ACCESS: permission/identity/attachment denial.
- PAGINATION: page/cursor/Link not exhausted.
- REASONING: evidence present but wrong conclusion.
- ACTION: wrong/unauthorized tool action.
- POSTCONDITION: action returned but target state not verified.
- INFRA: timeout/crash/provider outage independent of task reasoning.
- GRADER: evaluator/task defect.

Keep INFRA and GRADER visible rather than folding them into model score. METR reports real eval restarts caused by infrastructure/tasks, and tau2-bench v1.0.1 changed some pass^1 results by about nine points solely through grading/task fixes; tau2-bench 2.0 explicitly warns its scores are not comparable with 1.x:
- https://metr.org/time-horizons/
- https://github.com/sierra-research/tau2-bench/releases
- https://github.com/sierra-research/tau2-bench/blob/main/CHANGELOG.md

## Stop/promote rule

Promote a candidate only if:
- no predeclared P0 gate regresses;
- the direction of its paired advantage is stable across epochs;
- any claimed advantage survives a deterministic/human spot audit of the raw traces; and
- the result reproduces with pinned evaluator/task/harness versions.

If differences are unstable or within the pre-registered equivalence margin, choose the cheaper/lower-maintenance lane rather than changing routing.
