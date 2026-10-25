// R24E: synthetic capability/source-receipt witness. No LMS access, no credentials, no external dependencies.
function chooseLane(c){
  if(!c.authorized) return {mode:"native-lms-only",reason:"No permission to import. Use the original LMS."};
  if(c.officialAPI && c.schoolGrant) return {mode:"scoped-api",reason:"Authorized API reads only; Stream, PDFs, comments and external tools still require coverage checks."};
  if(c.extensionAllowed && c.browserActive) return {mode:"gesture-witness",reason:"User-invoked capture in the active, logged-in browser tab; no background guarantee."};
  if(c.shareAvailable) return {mode:"file-postcard",reason:"Use browser Print to PDF or OS share into a local inbox; manual refresh required."};
  return {mode:"native-lms-only",reason:"Read source directly; do not pretend background scanning is available."};
}
function receiptAudit(receipts, channels, now, maxAgeMs=86400000){
  const seen=new Set(), stale=[], blocked=[];
  for(const r of receipts){
    if(r.coverage==="blocked") blocked.push(r.channel);
    else if(r.coverage==="checked"&&Number.isFinite(r.checkedAt)&&r.checkedAt<=now){
      seen.add(r.channel);
      if(now-r.checkedAt>maxAgeMs) stale.push(r.channel);
    }
  }
  const missing=channels.filter(x=>!seen.has(x));
  return {missing,stale,blocked,allClear:missing.length===0&&stale.length===0&&blocked.length===0};
}
function submissionClaim(s){
  if(s.remote && s.remote.assignmentId===s.assignmentId && s.remote.receiptId && s.remote.readBack===true && s.remote.fresh===true && s.remote.ownerMatches===true) return "verified-submitted";
  if(s.teamUploaded) return "team-evidence-needs-own-state-check";
  if(s.uiState && s.todoState && s.uiState!==s.todoState) return "conflict-needs-reconciliation";
  return "not-verified";
}
function runTests(){
  let count=0;const test=(name,result)=>{if(!result)throw Error("FAIL "+name);count++;};
  test("managed no extension but share",chooseLane({authorized:true,extensionAllowed:false,browserActive:true,shareAvailable:true}).mode==="file-postcard");
  test("Brave active user gesture",chooseLane({authorized:true,extensionAllowed:true,browserActive:true,shareAvailable:true}).mode==="gesture-witness");
  test("extension not active -> share",chooseLane({authorized:true,extensionAllowed:true,browserActive:false,shareAvailable:true}).mode==="file-postcard");
  test("permission denied",chooseLane({authorized:false,officialAPI:true,schoolGrant:true}).mode==="native-lms-only");
  test("API without grant not selected",chooseLane({authorized:true,officialAPI:true,schoolGrant:false,shareAvailable:true}).mode==="file-postcard");
  test("API with grant scoped",chooseLane({authorized:true,officialAPI:true,schoolGrant:true}).mode==="scoped-api");
  const now=Date.parse("2026-10-25T08:00:00+08:00"), recent=now-1000, old=now-90000000;
  const channels=["formal","stream","pdf","comments","external"];
  test("formal only is not comprehensive",receiptAudit([{channel:"formal",checkedAt:recent,coverage:"checked"}],channels,now).missing.length===4);
  test("hidden stream task not erased",receiptAudit([{channel:"formal",checkedAt:recent,coverage:"checked"}],["formal","stream"],now).allClear===false);
  test("stale stream blocks all clear",receiptAudit([{channel:"formal",checkedAt:recent,coverage:"checked"},{channel:"stream",checkedAt:old,coverage:"checked"}],["formal","stream"],now).stale.includes("stream"));
  test("blocked PDF not checked",receiptAudit([{channel:"pdf",coverage:"blocked"}],["pdf"],now).blocked.includes("pdf"));
  test("future timestamp rejected",receiptAudit([{channel:"stream",checkedAt:now+1000,coverage:"checked"}],["stream"],now).allClear===false);
  test("all truly checked synthetic",receiptAudit(channels.map(channel=>({channel,checkedAt:recent,coverage:"checked"})),channels,now).allClear===true);
  test("team upload not verified submission",submissionClaim({assignmentId:"x",teamUploaded:true})==="team-evidence-needs-own-state-check");
  test("To-do versus detail conflicts",submissionClaim({assignmentId:"x",uiState:"turned-in",todoState:"missing"})==="conflict-needs-reconciliation");
  test("success toast is not remote receipt",submissionClaim({assignmentId:"x",remote:{receiptId:"toast",readBack:false}})==="not-verified");
  test("wrong assignment receipt rejected",submissionClaim({assignmentId:"x",remote:{assignmentId:"y",receiptId:"1",readBack:true,fresh:true,ownerMatches:true}})==="not-verified");
  test("fresh matching read-back",submissionClaim({assignmentId:"x",remote:{assignmentId:"x",receiptId:"1",readBack:true,fresh:true,ownerMatches:true}})==="verified-submitted");
  test("expired read-back rejected",submissionClaim({assignmentId:"x",remote:{assignmentId:"x",receiptId:"1",readBack:true,fresh:false,ownerMatches:true}})==="not-verified");
  return {passed:count,failed:0,kind:"deterministic synthetic logic only",date:"2026-10-25"};
}
console.log(JSON.stringify(runTests(),null,2));
