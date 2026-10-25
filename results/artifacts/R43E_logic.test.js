// Synthetic reproducibility: node results/artifacts/R43E_logic.test.js
"use strict";const assessWorld=function assessWorld(w){
  const counts={verified:0,disputed:0,verify:0,human:0,undated:0,action:0};
  const tasks=w.tasks.map(t=>{
    const s=new Set(t.nativeStates||[]);
    const conflicting=s.has("turned_in")&&(s.has("assigned")||s.has("missing"));
    const remote=(t.receipts||[]).some(r=>r.remote===true&&r.accountMatch===true&&r.objectMatch===true&&!!r.submissionId);
    const status=conflicting?"disputed":remote?"verified":t.humanEvidence?"human":(s.has("turned_in")||s.has("complete")||s.has("submitted")||t.externalHandoff)?"verify":!t.due?"undated":"action";
    counts[status]++;return {...t,status};
  });
  const missingLanes=w.lanes.filter(l=>l.state!=="checked").length;
  return {tasks,counts,missingLanes,allClear:missingLanes===0&&tasks.length===counts.verified};
};const fixture={"lanes":[{"id":"canvas","name":"Canvas · Planner and modules","state":"partial","why":"Module notes and undated work may be absent from Planner."},{"id":"moodle","name":"Moodle · Timeline and course","state":"partial","why":"Timeline has a five-item-per-course display limit and access rules."},{"id":"teams","name":"Teams · Assignment lane","state":"checked","why":"Only the defined synthetic task lane was checked."},{"id":"blackboard","name":"Blackboard · Activity and content","state":"partial","why":"Dismissed alerts and release conditions affect visibility."},{"id":"schoology","name":"Schoology · Overdue and materials","state":"partial","why":"External-tool activities may have no overdue signal."},{"id":"external","name":"Off-platform tools · LTI/forms","state":"unavailable","why":"No external submission system connected."}],"tasks":[{"id":"C1","label":"Lab report","system":"Canvas","due":"Oct 28","nativeStates":["turned_in","missing"],"evidence":"Planner and assignment detail contradict each other."},{"id":"M1","label":"Course quiz","system":"Moodle","due":null,"nativeStates":["assigned"],"evidence":"Missing due date; do not invent one."},{"id":"T1","label":"Group poster","system":"Teams","due":"Oct 30","nativeStates":["turned_in"],"evidence":"Synthetic remote receipt bound to same task and account.","receipts":[{"remote":true,"accountMatch":true,"objectMatch":true,"submissionId":"DEMO-R1"}]},{"id":"B1","label":"Personal reflection","system":"Blackboard","due":"Nov 01","nativeStates":["assigned"],"humanEvidence":true,"evidence":"Student's actual experience required."},{"id":"S1","label":"External assessment","system":"Schoology","due":"Nov 02","nativeStates":["complete"],"externalHandoff":true,"evidence":"LMS status is not an LTI receipt."},{"id":"C2","label":"Syllabus-only presentation","system":"Canvas","due":"Nov 04","nativeStates":["assigned"],"evidence":"Synthetic syllabus reminder not in Planner."},{"id":"TS1","label":"Linked Teams + Schoology work","system":"Teams ↔ Schoology","due":"Nov 05","nativeStates":["assigned"],"evidence":"One explicit linked identity, distinct submission and grade status."}]};const clone=x=>JSON.parse(JSON.stringify(x));const tests=[["baseline no all-clear",w=>!assessWorld(w).allClear],
["contradiction overrides implied turn-in",w=>assessWorld(w).tasks[0].status==="disputed"],
["bound receipt verifies",w=>assessWorld(w).tasks[2].status==="verified"],
["wrong-account cannot verify",w=>{w.tasks[2].receipts[0].accountMatch=false;return assessWorld(w).tasks[2].status==="verify"}],
["wrong-object cannot verify",w=>{w.tasks[2].receipts[0].objectMatch=false;return assessWorld(w).tasks[2].status==="verify"}],
["human evidence stays human",w=>assessWorld(w).tasks[3].status==="human"],
["external status not receipt",w=>assessWorld(w).tasks[4].status==="verify"],
["missing due date not fabricated",w=>assessWorld(w).tasks[1].status==="undated"],
["one verified task with degraded lane not all-clear",w=>{w.tasks=[w.tasks[2]];return !assessWorld(w).allClear}],
["no tasks with degraded lane not all-clear",w=>{w.tasks=[];return !assessWorld(w).allClear}],
["empty checked scope does clear",w=>{w.tasks=[];w.lanes.forEach(l=>l.state="checked");return assessWorld(w).allClear}],
["disappearing calendar event not submission proof",w=>{w.tasks=[{id:"X",due:"Nov 01",nativeStates:["submitted"]}];return assessWorld(w).tasks[0].status==="verify"}]];let fails=0;for(const [name,test] of tests){let ok=test(clone(fixture));console.log((ok?"PASS":"FAIL")+" "+name);if(!ok)fails++}console.log((tests.length-fails)+"/"+tests.length+" passed");if(fails)process.exitCode=1;
