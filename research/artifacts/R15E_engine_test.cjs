// Repro: node research/artifacts/R15E_engine_test.cjs (no network, synthetic fixtures).
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/R15E_proof_gate.html','utf8');
const src=html.match(/<script id="core">([\s\S]*?)<\/script>/)?.[1];
assert.ok(src,'Core script exists');
const ctx=vm.createContext({});
vm.runInContext(src+'\n;globalThis.TEST={CASES,evaluate};',ctx);
const {CASES,evaluate}=ctx.TEST;
const J=CASES.find(x=>x.id==='journal'),A=CASES.find(x=>x.id==='attendance'),L=CASES.find(x=>x.id==='live'),T=CASES.find(x=>x.id==='team');
const cases=[
 ['Unknown claim cannot be fabricated',J,'unknown','yes','confirmed','Human answer missing'],
 ['Unperformed journal is not done',J,'no','yes','confirmed','Not performed'],
 ['Journal without handwriting photo has capture gap',J,'yes','no','confirmed','Capture gap'],
 ['Photo without receipt is not submitted',J,'yes','yes','none','Ready for handoff'],
 ['Confirmed platform receipt only confirms delivery',J,'yes','yes','confirmed','Delivery verified'],
 ['Nonattendance is truthful permitted path',A,'no','no','none','Honest absence path'],
 ['Teammate upload not personal turn-in',T,'yes','yes','partner','Team handoff unresolved'],
 ['Contradiction remains unresolved',T,'yes','yes','conflict','Conflicting records'],
 ['Live Q&A never inferred from receipt alone',L,'unknown','no','confirmed','Human answer missing'],
 ['Live performance still needs instructor handoff',L,'yes','no','none','Ready for handoff']
];
for(const [name,t,h,c,r,expected] of cases){assert.equal(evaluate(t,h,c,r).status,expected,name);console.log('PASS '+name)}
console.log(cases.length+' synthetic tests passed; no real student, attendance or LMS integration tested.');
