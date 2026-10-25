import assert from 'node:assert/strict';
import { evaluate, scenarios } from './R68E_gate_probe.mjs';
let passes = 0;
for (const { id, expected, ...input } of scenarios) {
  const result = evaluate(input);
  assert.equal(result.decision, expected, id);
  assert.equal(result.complete, id === 'fresh-selected-only', `${id}: no false all-clear`);
  passes++;
}
console.log(`R68E: ${passes}/${scenarios.length} synthetic policy cases passed (0 false complete flags)`);
