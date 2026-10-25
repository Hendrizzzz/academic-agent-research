// R45D deterministic synthetic methodological stress test. No humans or real LMS queried.
// Run: node research/artifacts/R45D_probe.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';
const cases=JSON.parse(fs.readFileSync(new URL('./R45D_fixture.json',import.meta.url),'utf8'));
function interview(r){return r.self_report==='missed'?'act':'none'}
function calendar(r){return r.channel==='formal'&&r.dated&&r.submission==='pending'?'act':'none'}
function gate(r){if(r.directive==='disputed'||['unknown','group_claim','conflict'].includes(r.submission))return 'verify';if(r.lifecycle==='superseded'||r.directive!=='required'||r.submission==='submitted')return 'none';return 'act'}
function score(fn){const out={match:0,false_reassurance:0,false_alarm:0,unresolved_suppressed:0};for(const r of cases){const p=fn(r);if(p===r.expected)out.match++;if(r.expected==='act'&&p==='none')out.false_reassurance++;if(r.expected==='none'&&p==='act')out.false_alarm++;if(r.expected==='verify'&&p!=='verify')out.unresolved_suppressed++}return out}
assert.equal(new Set(cases.map(x=>x.id)).size,cases.length);
assert.equal(cases.length,18);
const result={cases:cases.length,gold_counts:{act:cases.filter(c=>c.expected==='act').length,none:cases.filter(c=>c.expected==='none').length,verify:cases.filter(c=>c.expected==='verify').length},interview:score(interview),calendar:score(calendar),gate:score(gate)};
assert.equal(result.gate.match,cases.length,'gate invariant (by construction)');
assert.ok(result.interview.false_reassurance>=2);
assert.ok(result.calendar.false_reassurance>=2);
console.log(JSON.stringify(result,null,2));
console.log('NOTE: all cases, gold labels and decision rules are authored; this is fixture integrity/sensitivity, NOT real model, student, instructor or UI performance.');
