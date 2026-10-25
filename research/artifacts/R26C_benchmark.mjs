#!/usr/bin/env node
'use strict';
// R26C 2026-10-25: deterministic synthetic capability tournament, not product performance.
// Run: node research/artifacts/R26C_benchmark.mjs
function tournament() {
  const checks=[];
  const ok=(name,condition)=>{checks.push({name,pass:!!condition}); if(!condition) throw Error('FAIL '+name);};
  const formal=Array.from({length:48},(_,i)=>({id:`A${String(i+1).padStart(2,'0')}`,channel:'formal',status:i<14?'MISSING':'OTHER'}));
  const other=[{id:'S01',channel:'announcement',status:'ACTION'},
    {id:'P01',channel:'pdf',status:'FUTURE'}, {id:'P02',channel:'pdf',status:'FUTURE'}, {id:'P03',channel:'pdf',status:'FUTURE'},
    {id:'C01',channel:'comment',status:'ACTION'}];
  const truth=[...formal,...other];
  ok('48 formal cards',formal.length===48);
  ok('14 displayed missing',formal.filter(t=>t.status==='MISSING').length===14);
  ok('53 tasks/milestones in expanded synthetic truth',truth.length===53);
  const required=['formal','announcement','pdf','comment'];
  const designs=[
    {name:'Manual Classroom To-do/card review (no build)',channels:['formal'],extra:'none'},
    {name:'Gemini @Classroom + checklist (no build; eligible accounts)',channels:['formal','announcement'],extra:'none'},
    {name:'ClassroomScout-style OSS reuse (advertised API feeds)',channels:['formal','announcement'],extra:'none'},
    {name:'Thin Python API poller + text ledger',channels:['formal','announcement'],extra:'none'},
    {name:'ClassFetch + local PDF extraction (user opens/downloads)',channels:['formal','pdf'],extra:'user-driven'},
    {name:'Browser overlay (every page opened & loaded)',channels:required,extra:'all-pages-opened'},
    {name:'Local clipboard receipt inbox + native calendar',channels:required,extra:'user-clips-all'},
    {name:'Hybrid API + targeted browser/clip exceptions',channels:required,extra:'fallback-access'}
  ];
  const scores=designs.map(d=>({design:d.name,condition:d.extra,detected:truth.filter(t=>d.channels.includes(t.channel)).length,truth:truth.length,recallUpperBound:+(100*truth.filter(t=>d.channels.includes(t.channel)).length/truth.length).toFixed(1),unprovenChannels:required.filter(c=>!d.channels.includes(c))}));
  ok('manual does not find Stream-only task',scores[0].detected===48);
  ok('API+announcements cannot imply PDF/comment coverage',scores[3].detected===49);
  ok('full visibility is conditional',scores[5].detected===53&&scores[5].condition==='all-pages-opened');
  const fetchPages=(pages,fetch)=>{let p='first',seen=[],visited=new Set();while(p){if(visited.has(p)) throw Error('pagination loop');visited.add(p);const r=fetch(p);if(r.error) return {items:seen,complete:false,error:r.error};seen.push(...r.items);p=r.next||null;}return {items:seen,complete:true};};
  const pages={first:{items:formal.slice(0,38),next:'second'},second:{items:formal.slice(38)}};
  const full=fetchPages(pages,p=>pages[p]);
  const partial=fetchPages(pages,p=>p==='second'?{error:'PERMISSION_DENIED'}:pages[p]);
  ok('pagination retrieves all 48',full.complete&&full.items.length===48);
  ok('pagination failure retains 38 and marks incomplete',!partial.complete&&partial.items.length===38);
  const safeAllClear=({openTasks,completeSources,conflicts})=>openTasks===0&&completeSources&&conflicts===0;
  ok('zero findings with denied source is NOT all-clear',!safeAllClear({openTasks:0,completeSources:false,conflicts:0}));
  ok('all-clear only after complete empty and consistent scan',safeAllClear({openTasks:0,completeSources:true,conflicts:0}));
  const status=(list,detail)=>list===detail?list:'CONFLICT';
  ok('To-do Missing vs detail Graded unresolved',status('MISSING','GRADED')==='CONFLICT');
  const proof=(s)=>s.remoteState==='TURNED_IN'&&s.studentId===s.receiptStudentId&&!!s.readbackId;
  ok('groupmate upload is not personal proof',!proof({remoteState:'TURNED_IN',studentId:'student-1',receiptStudentId:'student-2',readbackId:'r1'}));
  ok('personal remote readback constitutes proof',proof({remoteState:'TURNED_IN',studentId:'student-1',receiptStudentId:'student-1',readbackId:'r1'}));
  const record=(store,item)=>{const key=item.course+'/'+item.id;const hash=JSON.stringify([item.title,item.due,item.policy]);if(store[key]===hash)return false;store[key]=hash;return true;};
  let db={},item={course:'course-A',id:'S01',title:'Essay',due:'2026-10-30',policy:'human-only'};
  ok('first event triggers one alert',record(db,item));
  ok('re-poll unchanged event triggers none',!record(db,item));
  db=JSON.parse(JSON.stringify(db));
  ok('restart remains idempotent',!record(db,item));
  ok('changed policy triggers an alert',record(db,{...item,policy:'human-only+signed'}));
  const effectiveDue=({individual,group,section,base})=>individual??group??section??base??null;
  ok('student override beats class-wide due',effectiveDue({individual:'2026-11-03',base:'2026-10-30'})==='2026-11-03');
  ok('undated stays unknown',effectiveDue({})===null);
  const restrictedGeneration=(policy)=>policy==='NO_AI_WORK'?'HUMAN_ACTION_ONLY':'REVIEW_DRAFT';
  ok('explicit no-AI directive prevents generated essay',restrictedGeneration('NO_AI_WORK')==='HUMAN_ACTION_ONLY');
  return {investigated_at:'2026-10-25',benchmark:'deterministic simulation; no real LMS/model/OSS connection',fixture:{courses:8,formal:48,displayedMissing:14,streamOnly:1,pdfMilestones:3,commentOnly:1,truthItems:53},scores,checksPassed:checks.length,checksFailed:checks.filter(x=>!x.pass).length,checks};
}
console.log(JSON.stringify(tournament(), null, 2));
