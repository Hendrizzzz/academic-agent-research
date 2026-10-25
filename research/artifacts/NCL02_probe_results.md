# NCL02 synthetic missing-event recovery probe — execution record

- **Executed:** 2026-10-25, local Python 3 standard library (unittest), no network and no real LMS access.
- **Command:** python NCL02_milestone_probe.py -v
- **Result:** **15/15 tests passed** in 0.002 seconds on the local execution; see runnable source for all assertions.

| Tested invariant | Result |
| --- | --- |
| Eight guideline-derived milestones never become formal assignment cards automatically | PASS |
| No matching event preserves document provenance, date and unknown submission target | PASS |
| Blocked or partial scan cannot assert absence | PASS |
| Same title is a candidate rather than a verified link | PASS |
| Confirmed same-course match links only its target milestone | PASS |
| New LMS due date conflicting with PDF retains both and flags mismatch | PASS |
| PDF revision adds version/date history and leaves old ledger unchanged | PASS |
| Same-title/same-day item in another course never matches | PASS |
| Repeated reconciliation does not multiply milestones | PASS |
| Linked formal work never equals verified submission | PASS |
| Undated approval gate blocks gated stages without creating a due date | PASS |
| Unknown hour stays unknown | PASS |
| Overlapping consultation period is not a forced finish-before-draft dependency | PASS |
| Dependency edges reference valid nodes and form an acyclic graph | PASS |
| Previously linked but now unseen LMS item remains traceable, not automatically deleted | PASS |

**Bounds:** This tests deterministic synthetic reconciliation logic only. No private PDF was re-parsed, no real assignment was recovered, no provider authentication was exercised, no student/teacher usability research was conducted, and no actual submission or approval was tested. The fixture's dates come from the October 25 reconnaissance transcription, not a new inspection of the teacher document.
