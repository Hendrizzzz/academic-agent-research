---
id: NIN02
status: done
investigated_at: 2026-10-25
---

# NIN02 — Academic work as a reliability problem

**Bottom line.** Don't build another deadline list. Treat assignments as *unreliable handoffs*: discovery can be incomplete, time is scarce, and “uploaded” is not “accepted.” Three mechanisms may prevent mistakes without LMS credentials, paid APIs or school-side actions. These are **transfer hypotheses**, not proven student outcomes.

## Three mechanisms; simplest testable prototypes

1. **Takeoff clearance (aviation → submission).** Use *read–do* for unfamiliar work and *do–verify* for routine work, only at risky transitions. Pre-submit checks: **correct requirements, artifact, destination**. Post-submit: **confirmation evidence**. An interruption reopens the destination check. **Prototype:** paper gate or events `requirements_checked`, `artifact_ready`, `destination_checked`, `submission_claimed`, `receipt_confirmed` in `prototypes/NIN02_reliability.py`. Only the last means done. **Falsifier:** verification costs more time than the errors avoided.

2. **Black-box ledger (event sourcing → recoverable truth).** Retain ordered source-linked observations and claims (`discovered`, `due_changed`, `blocked`, `submission_claimed`, `receipt_confirmed`). Replay a corrected deadline without erasing the earlier claim. “I submitted” remains distinct from “I possess a confirmation.” **Prototype:** a local JSON event fixture replayed into the current state—no cloud or invented LMS validation. **Falsifier:** an editable note with a receipt link performs equally well with less upkeep.

3. **Workload governor (Toyota pull + SRE alerts → next action).** Cap active tasks at **two**, allowing visible deadline exceptions. Sort remaining tasks by *hours to deadline − estimated work hours − student-chosen buffer*, rather than deadline alone. Surface **actionable exceptions** (“resolve missing rubric,” “check receipt”) instead of repeated countdowns. **Prototype:** a pure-Python sorter and exception evaluator using five synthetic assignments. **Falsifier:** urgent jobs are hidden or rough effort estimates mislead.

## Evidence, rival and limitations

NASA ASRS (2015) documents checklist failures under pressure and interruptions, including mistaken confidence that work was finished [1]. Fowler (2005) explains reconstructable event histories [2]. Toyota describes pull, mistake-proofing and escalation to reduce waste and defects [3]; Google's SRE guide favors actionable alerts tied to user-facing outcomes [4]. A 2021 college-LMS controlled nudge study reported improved assignment adherence [5]; 2022 LMS research linked overlapping deadlines to perceived stress [6]. **None** establishes that industrial rituals benefit students. LMS-driven nudges also have access to submission information this prototype lacks.

**Strongest competitor:** existing LMS + phone calendar + two sticky notes + confirmation screenshot. It could be cheaper cognitively than any new interface; a plain Kanban board may also suffice. The proposed difference is preventing *false completion* and *invisible blockers*, not maximizing notifications. Do not mistake student-provided receipt text for independent server verification.

## Next falsifiable experiment

Counterbalance basic calendar/checklist and these mechanisms across **12 synthetic assignments**, injecting changed due dates, a missing rubric, interrupted upload and ambiguous receipt. Recruit eight consenting students; no real school accounts. Measure false “done,” missed risks, correct next action, administrative seconds and alerts. **Proceed only if** errors fall ≥30% without >15% more median admin time; publish raw counts. **No human study performed.** Offline prototype: **6/6 synthetic unit tests passed** on 2026-10-25 (`tests/test_nin02_reliability.py`); they are not efficacy data.

**What we didn't ask:** Can a manual receipt be forged? How do personalized extensions or verbal changes alter authority? Will checklist habituation cause checkmark theater? Could a printable handoff slip outperform software offline? Emerging tests are added to `research/EMERGENT_QUESTIONS.md`.

### Sources (public; checked 2026-10-25)

1. NASA ASRS (Sep 2015), https://asrs.arc.nasa.gov/publications/callback/cb_428.html
2. M. Fowler (12 Dec 2005), https://martinfowler.com/eaaDev/EventSourcing.html
3. Toyota Production System, https://global.toyota/en/company/plant-tours/production-system/
4. Google SRE, https://sre.google/resources/practices-and-processes/incident-management-guide/
5. IEEE *Automated Educative Nudges* (9 Mar 2021), https://doi.org/10.1109/TLT.2021.3064613
6. *Credit hours is not enough* (2022), https://doi.org/10.1016/j.iheduc.2022.100882