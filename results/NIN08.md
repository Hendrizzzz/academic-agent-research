---
id: NIN08
status: done
investigated_at: 2026-10-25
---

# NIN08 — Cross-industry invention transfer

## Bottom line

The strongest transfer is **not a better school to-do list**. Treat each responsibility as a journey that can be disrupted, reconciled, verified, and explicitly closed. Airlines, medicine, accounting, and DevOps all separate “planned,” “in progress,” “apparently done,” and “confirmed done,” routing uncertainty into exceptions instead of silently guessing.

## Five analogies → coursework mechanisms

1. **Airline IROPS → responsibility re-accommodation.** IATA defines irregular operations around an itinerary becoming unusable, including missed connections; Amadeus recovery compares alternative itineraries and preserves journey purpose. Transfer: when one assignment slips or a deadline changes, recalculate downstream work and protect the real objective, not the original schedule.
2. **Medical closed-loop referral → “submitted” is not “closed.”** ONC’s 360X referral model closes only after a decline/cancellation confirmation or returned result. Transfer: distinguish submitted_unconfirmed from acknowledged/closed; a missing receipt becomes follow-up, not automatic resubmission.
3. **Accounting three-way match → evidence reconciliation.** Accounts-payable systems match purchase order, receipt, and invoice, routing excess variance for review. Transfer: reconcile (a) obligation/instructions, (b) student artifact/checklist, and (c) LMS/teacher receipt. Conflicts become an exception queue with tolerances, provenance, and manual override.
4. **SRE error budgets → stop optimizing when reliability is burning.** Google freezes ordinary change when reliability exceeds budget. Transfer: when deadline exposure becomes high, suspend optional enrichment/replanning and protect required work, verification, and recovery.
5. **DevOps required checks → submission gates.** GitHub can block merge until required checks pass. Transfer: before marking ready-to-submit, run only teacher/rubric-derived checks (attachment, format, required sections), never generic perfectionism.

## Two concrete prototypes

- research/artifacts/NIN08_recovery_planner.py: local IROPS-style prioritization from deadline, effort, confidence, importance, and optionality; negative slack triggers recovery and freezes optional work.
- research/artifacts/NIN08_completion_gate.py: three-way evidence + closed-loop states. research/artifacts/NIN08_test.py exercises both; **5/5 local unit tests passed** on 2026-10-25. No network or school-account actions occurred.

## Failure analysis / competing hypothesis

A plain calendar/task list may win if source data is accurate and students mainly need reminders. This system fails if estimates are wrong (thrashing), receipts are unavailable (items never close), gates become process theater, or “importance” encodes bad priorities. Mitigate with source confidence, course-specific tolerances, manual override reasons, and never auto-submit work. The target impact is fewer missed handoffs and false “done” states, not more dashboards.

**Limitations:** no student study or live LMS test; vendor case studies are operational evidence, not proof of student benefit. **What we didn’t ask:** group-work ownership, accommodations, offline work, teacher corrections after submission, and course-specific closure rules. **Overlooked opportunity:** exceptions may be the product—quiet automation should disappear when evidence agrees.

**What would change the recommendation:** if a no-build calendar + manual receipt habit matches or beats these prototypes on missed obligations and correction time, prefer it.

**Next falsifiable test:** with consenting students and synthetic/authorized read-only data, randomize responsibilities to baseline task-list handling vs. recovery+closure handling; measure missed obligations, false-closed items, correction time, and interventions per responsibility.

## Evidence anchors

- IATA, *Interline Considerations on Irregular Operations* (2020-06-25): https://www.iata.org/contentassets/e7a533819be440edbb1e49da96e0f2a8/guidance-document-interline-irops_25june2020.pdf
- Amadeus, *Passenger Recovery* (accessed 2026-10-25): https://amadeus.com/en/airlines/products/passenger-recovery
- ONC 360X closed-loop referral guide (updated 2026-10-13): https://oncprojectracking.healthit.gov/wiki/spaces/TechLab360X/pages/18776122/360X%2BImplementation%2BGuide
- Microsoft Learn, AP invoice matching (accessed 2026-10-25): https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/accounts-payable-invoice-matching
- Google SRE, *Example Error Budget Policy* (2018-02-19): https://sre.google/workbook/error-budget-policy/
- GitHub Docs, *Status checks* (accessed 2026-10-25): https://docs.github.com/en/pull-requests/reference/status-checks
