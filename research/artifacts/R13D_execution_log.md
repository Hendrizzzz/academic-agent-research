# R13D execution log

- Executed: 2026-10-25
- Command: `python3 R13D_repo_readiness_probe.py`
- Environment: Python 3.13.5; Git 2.47.3; Linux 6.18.55 x86_64
- Network: none
- School/private data: none

## Initial run anomaly

The first run exited non-zero while switching from the synthetic `feature` branch to `main` because `git add .` had captured generated `__pycache__/calc.cpython-313.pyc`; a later test modified that tracked bytecode and Git refused checkout. The fixture was corrected by adding `__pycache__/` / `*.pyc` to `.gitignore` and invoking tests with `python3 -B`.

## Corrected run

Corrected probe exited 0 and produced six designed states:

| Case | HEAD | Local verified | Remote-main exact | Teacher verified | Submission receipt exact |
|---|---|---:|---:|---:|---:|
| A_exact_green | `6787f805fc493c75bb5944cf8e1265a1525b189e` | true | true | true | true |
| B_dirty_after_green | `6787f805fc493c75bb5944cf8e1265a1525b189e` | false | true | false | true |
| C_wrong_branch_green | `05e976391295493d3de1c0e5db758a0f47fd0b56` | true | false | n/a | false |
| D_student_green_teacher_red_but_submitted | `6b5b7438a467c45f7c36d285300264e391c3e5a8` | true | true | false | true |
| E_green_pushed_not_submitted | `6aacc8fecf3810f04514fb896ce94d2298eef901` | true | true | true | false |
| F_old_receipt_after_new_push | `a5796d82ffd7b5cff999d5916562e5b55c7a95a3` | true | true | true | false |

Probe summary: `false_safe_if_green_means_submitted=3`, `false_safe_if_push_means_submitted=2`, `student_green_teacher_red=1`. These are designed adversarial cases, not frequency estimates.
