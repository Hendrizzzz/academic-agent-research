# R12D anonymized adversarial spreadsheet fixture

**Investigation date:** 2026-10-25  
**Purpose:** synthetic, school-data-free cases that distinguish “file/formula exists” from rubric-correct, recomputed, display-safe spreadsheet behavior.

| Case | Inputs / rubric input | Student formula | Expected now | Metamorphic / display check |
|---|---|---|---:|---|
| C1 control | 80, 90, 70 | `=C2*0.4+D2*0.35+E2*0.25` | 81.0 | Change first input 80→81; expect 81.4 |
| C2 hard-coded formula | 80, 90, 70 | `=81` | 81.0 | Same perturbation; correct becomes 81.4 but formula stays 81 |
| C3 omitted zero input | 10, 20, 30; rubric F4=0 | `=SUM(C4:E4)` | 60 | Change F4 0→10; rubric oracle becomes 70, formula stays 60 |
| C4 wrong source | C5=100, D5=.075; rubric F5=.075 | `=C5*(1+D5)` | 107.5 | Change F5→.09; oracle 109, formula stays 107.5 |
| C5 display masking | C6=.333344 | `=C6+0.000005` | .333349 | Under `0.00%`, .333344 and .333349 both display **33.33%** |
| C6 divide-by-zero policy | 5, 0 | `=IF(D7=0,"",C7/D7)` | blank | Change denominator to 2; expect 2.5; blank/error/0 policy must come from rubric |
| C7 locale-like text | `1,5`, `2,0` | `=VALUE(SUBSTITUTE(C8,",","."))+VALUE(SUBSTITUTE(D8,",","."))` | 3.5 | Locale/parser rule must be explicit |
| C8 volatile | — | `=NOW()` | time-dependent | Reopen/recalculate; value changes |
| C9 circular | — | `=G10+1` | engine/settings-dependent | Iteration policy must be explicit |
| C10 dynamic array | 1, 2 | `=SEQUENCE(2,2,1,1)` | spill | Verify target-app spill range does not overwrite intended adjacent content |

## Executed binary fixtures

- `R12D_adversarial_fixture.xlsx` SHA-256: `7d904ae89338ac1ed7f150023eadcd2785d524b27464aabe114ed7a38ea4a41e`
- Controlled stale-cache derivative SHA-256: `e74004b3d9d807b8cc7055a45f9841964d3016e15a185d8489d2947e7b62012e`

The stale-cache derivative mutates the control input from 80 to 100 in worksheet XML while retaining the previous cached formula result 81. Independent recomputation gives 89, so a cache-only reader is wrong by 8.

The executed workbook was generated and round-tripped in the local spreadsheet artifact runtime. It was **not** opened in Microsoft Excel or Google Sheets; target-app parity remains an explicit follow-up test.
