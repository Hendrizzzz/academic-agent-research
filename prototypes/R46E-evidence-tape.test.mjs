// Offline, deterministic fixture tests for the R46E Evidence Tape.
// Run from repository root: node prototypes/R46E-evidence-tape.test.mjs
// No dependencies, Classroom credentials, school work or model API required.
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { strict as assert } from "node:assert";
const html=readFileSync(new URL("./R46E-evidence-tape.html",import.meta.url),"utf8");
const extract=html.match(/\/\/ BEGIN CORE:[^\n]*\n([\s\S]*?)\/\/ END CORE/);
assert(extract,"pure core markers");
const isolated={};
runInNewContext(extract[1],isolated,{timeout:1000});
const {fixtures,delta,alerts,ordinaryInbox,audit,source}=isolated.R46E;
const {before,after}=fixtures(), d=delta(before,after), a=alerts(after,d);
let count=0;
const test=(label,fn)=>{fn();count++;console.log("PASS "+label)};
test("48 formal fixtures, not real course records",()=>assert.equal(after.filter(x=>x.channel==="formal").length,48));
test("three new sources; one revised due date",()=>{assert.equal(d.filter(x=>x.change==="new").length,3);assert.equal(d.filter(x=>x.change==="revised").length,1)});
test("Stream-only essay detected and basic inbox misses it",()=>{assert(a.some(x=>x.key==="stream-essay"));assert(!ordinaryInbox(after).some(x=>x.taskKey==="stream-essay"))});
test("PDF milestone detected and basic inbox misses it",()=>{assert(a.some(x=>x.key==="pdf-final"));assert(!ordinaryInbox(after).some(x=>x.taskKey==="project-stage"))});
test("conflicting status is visible and not guessed",()=>assert.equal(a.find(x=>x.key==="status-prelim-exam").evidence.length,2));
test("undated quiz stays undated",()=>{assert(a.some(x=>x.key==="undated-f-quiz"));assert.equal(after.find(x=>x.id==="f-quiz").due,null)});
test("human-only work is gated",()=>assert(a.some(x=>x.key==="human-f-journal")));
test("group uploader is unknown, not presumed",()=>assert(a.some(x=>x.key==="group-f-group")));
test("unreadable source blocks an all-clear",()=>assert(a.some(x=>x.key==="access-blocked-file")));
test("routine announcement is not inflated into a task",()=>assert(!a.some(x=>x.key==="stream-chatter")));
test("initial scan is not called a change",()=>assert.equal(delta(before,before).length,0));
test("falsification: untagged real action is MISSED, proving a classification dependency",()=>{const adv=[...after,source("subtle","subtle","announcement","Please upload summary",{kind:"information"})];assert(!alerts(adv,delta(after,adv)).some(x=>x.key==="subtle"))});
console.log("\n"+count+" passed (curated fixtures only; not a live LMS or usability test).");
