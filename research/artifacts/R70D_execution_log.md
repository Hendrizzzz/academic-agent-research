# R70D executable synthetic fixture — execution record

- Date: 2026-10-25, Asia/Manila; execution environment: available isolated local Python runtime.
- Read-only repo context: original private `context/CLASSROOM_RECONNAISSANCE.md` fetched directly; no sibling reports inspected.
- Test input: twelve hand-labeled, fabricated scenarios (S1–S12) in `R70D_fixture.py`. Cases include formal card, Stream-only requirement, PDF milestone, permission-denied attachment, team upload without student read-back, To-do/detail disagreement, external form, Canvas due override, optional announcement, expired login, duplicate alert, untrusted instruction text.
- Command executed: `python3 /mnt/data/r70d/R70D_fixture.py > /mnt/data/r70d/R70D_run.json`; no internet/API calls or school mutations.
- Re-ran after correcting a miscount in the printed assertion label. The final source contains nine assert statements; test output says `9 invariants passed`.
- Final local file SHA-256: `f710741a3c5cc4b32b973ee679eed04737cc37fc9ceac313f342a10352782131`. (This is the local executed script after the label-only correction; compare source after checkout to catch transport changes.)
- Final output summary:

```json
{
  "fixture": "R70D synthetic v1",
  "tests": "9 invariants passed",
  "scores": {
    "formal_only": {
      "observed_unique_truth": 5, "truth_total": 8, "recall": "5/8",
      "false_all_clears": 5, "unknown_scenarios": 0, "duplicate_exposures": 0
    },
    "coverage_postcard": {
      "observed_unique_truth": 8, "truth_total": 8, "recall": "8/8",
      "false_all_clears": 0, "unknown_scenarios": 2, "duplicate_exposures": 0
    }
  }
}
```

### Critical interpretation

This is a **deterministic unit/smoke test of an intentionally minimal policy**. It assumes perfect recognition of obligations in accessible sources and uses synthetic `truth` labels. It does not run an LLM, browser automation, LMS adapter, OCR, university user study, or native-Gemini comparison. Therefore none of its ratios represent deployed task-extraction recall, field reliability, performance, resource usage or usability. The weak formal-only comparator is intentionally restricted to formally listed cards; real no-build Gemini/native solutions can access additional sources and must be measured independently.

### Proposed NOT-RUN falsification test

Run consented shadow-mode A/B/C against *one independent human-labeled task set*, randomizing ordering and masking system names. Use course cards, Stream, teacher comments, PDFs, undated assignments, student-specific overrides, inaccessible URLs, group submission, and later corrections. Record per-source timestamp, right/account, missing permissions, contradiction, evidence of real destination status, interaction minutes, retries, missed tasks, spurious tasks, false-green rate, interruptions, and restart durability. Require **zero** false-green when a required channel is inaccessible. No posting, grades access beyond permission, purchases or external scraping of the student's private LMS.
