# R36E prototype artifacts

## Reproduce

```bash
cd artifacts/R36E
python test_project_twin.py
```

Expected result on the checked investigation run (2026-10-25):

```text
PASS 6/6 adversarial fixtures
```

The **first** run surfaced a design flaw: `receipt()` assumed a task node already existed and raised `KeyError` when group-submission evidence arrived first. The implementation was changed so out-of-order receipts create/attach to a durable node, then the six fixtures passed.

These tests validate only the toy state model. They do **not** validate LMS extraction accuracy, semantic merge quality, user experience, authorization, or real submission behavior.

- `project_twin.py` — minimal versioned evidence/gate model.
- `test_project_twin.py` — adversarial fixtures.
- `prototype.html` — static Now / Changed / Blocked / Proof UI sketch using synthetic data only.
