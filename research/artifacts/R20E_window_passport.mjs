// R20E read-only scheduler core, 2026-10-25; synthetic; zero dependencies.
// node R20E_window_passport.mjs --test
// node R20E_window_passport.mjs --json
// A test asserting 'UNBLOCK' for a dependency cycle documents a KNOWN FAILURE.
function classify(tasks, nowISO="2026-10-25T08:09:00+08:00"){
  const now=Date.parse(nowISO), byId=Object.fromEntries(tasks.map(t=>[t.id,t]));
  return tasks.map(t=>{
    const due=t.due?Date.parse(t.due):null, close=t.close?Date.parse(t.close):null;
    const start=t.window_start?Date.parse(t.window_start):null, end=t.window_end?Date.parse(t.window_end):null;
    const dependencies=(t.deps||[]).filter(id=>byId[id]?.state!=="verified_done");
    let status,why;
    if(t.state==="verified_done"&&!t.status_conflict&&!t.source_blocked&&!t.source_stale){status="ARCHIVE";why="Verified completed"}
    else if(t.status_conflict||t.source_blocked||t.source_stale){status="CHECK_SOURCE";why="Status conflict or unreadable/stale source"}
    else if(close!==null&&close<=now){status="CLOSED";why="Submission window closed"}
    else if(end!==null&&end<=now){status="MISSED_WINDOW";why="Class opportunity has ended"}
    else if(dependencies.length){status="UNBLOCK";why="Await prerequisite: "+dependencies.join(", ")}
    else if(start!==null&&end!==null&&Number(t.minutes||0)*60000>end-start){status="WINDOW_TOO_SHORT";why="Requested action exceeds live window"}
    else if(start!==null&&end!==null){status=now<start?"CLASS_HOLD":"IN_CLASS_NOW";why="Class-only opportunity, human action required"}
    else if(due===null){status="DISCOVER_DATE";why="No verified due date"}
    else if(due<now){status="LATE_CHECK";why="Overdue; check whether still accepted"}
    else {status="WORK_BLOCK";why="Prepare before due time"}
    const limit=(start!==null&&end!==null)?end:Math.min(...[due,close].filter(x=>x!==null));
    const actualLimit=Number.isFinite(limit)?limit:null;
    const latestStart=(actualLimit!==null&&dependencies.length===0&&!["ARCHIVE","CHECK_SOURCE","CLOSED","MISSED_WINDOW"].includes(status))?new Date(actualLimit-Number(t.minutes||0)*60000).toISOString():null;
    return {id:t.id,status,why,due:t.due||null,close:t.close||null,window_start:t.window_start||null,window_end:t.window_end||null,latestStart,source:t.source||"unknown",humanOnly:!!t.humanOnly};
  })
}

function testR20E(){
 const A=(x,y,label)=>{if(x!==y)throw Error(label+" got "+x+" expected "+y);count++};let count=0;
 const entries=[
 {id:"stream",due:"2026-10-30T23:59:00+08:00",source:"Stream",minutes:80},
 {id:"undated",source:"external Form"},
 {id:"class",window_start:"2026-10-26T09:00:00+08:00",window_end:"2026-10-26T09:20:00+08:00",minutes:10,humanOnly:true},
 {id:"approval",humanOnly:true},
 {id:"draft",deps:["approval"],due:"2026-11-16T17:00:00+08:00",minutes:120},
 {id:"closed",due:"2026-10-22T23:59:00+08:00",close:"2026-10-23T00:00:00+08:00"},
 {id:"unreadable",source_blocked:true},{id:"contradiction",status_conflict:true},
 {id:"due_close",due:"2026-10-25T10:00:00+08:00",close:"2026-10-27T10:00:00+08:00",minutes:40},
 {id:"weekly",due:"2026-10-26T23:59:00+08:00"}];
 const d=(ts="2026-10-25T08:09:00+08:00",arr=entries)=>Object.fromEntries(classify(arr,ts).map(v=>[v.id,v]));
 A(d().stream.status,"WORK_BLOCK","stream");
 A(d().undated.status,"DISCOVER_DATE","undated");
 A(d().class.status,"CLASS_HOLD","preclass");
 A(d("2026-10-26T09:08:00+08:00").class.status,"IN_CLASS_NOW","during class");
 A(d("2026-10-26T09:21:00+08:00").class.status,"MISSED_WINDOW","after class");
 A(d().draft.status,"UNBLOCK","prerequisite");
 A(d().closed.status,"CLOSED","hard close");
 A(d().unreadable.status,"CHECK_SOURCE","unreadable");
 A(d().contradiction.status,"CHECK_SOURCE","status conflict");
 A(d().due_close.close,"2026-10-27T10:00:00+08:00","distinct later close");
 A(d("2026-10-27T08:09:00+08:00").weekly.status,"LATE_CHECK","overdue but not necessarily closed");
 A(d().class.latestStart,"2026-10-26T01:10:00.000Z","correct 09:10+08 class latest-start");
 A(d(undefined,[{id:"short",minutes:10,window_start:"2026-10-26T09:00:00+08:00",window_end:"2026-10-26T09:05:00+08:00"}]).short.status,"WINDOW_TOO_SHORT","too short");
 A(d(undefined,[{id:"tz",due:"2026-10-25T02:09:00Z"}]).tz.status,"WORK_BLOCK","UTC offset");
 A(d(undefined,[{id:"a",deps:["b"]},{id:"b",deps:["a"]}]).a.status,"UNBLOCK","KNOWN FAILURE: cycle not detected");
 return count;
}
if (process.argv.includes("--test")) {
  process.stdout.write("R20E: "+testR20E()+" synthetic checks passed (one known cycle limitation asserted)\n");
} else if (process.argv.includes("--json")) {
  process.stdout.write(JSON.stringify(classify([
    {id:"undated",source:"Classroom external Form"},
    {id:"in_class",window_start:"2026-10-26T09:00:00+08:00",window_end:"2026-10-26T09:20:00+08:00",minutes:10,humanOnly:true},
    {id:"stream_essay",due:"2026-10-30T23:59:00+08:00",source:"Stream"}
  ]),null,2)+"\n");
} else {
  process.stdout.write("Use --test or --json; offline fixtures only.\n");
}
