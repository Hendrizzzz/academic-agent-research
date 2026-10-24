// Usage: node tools/next.mjs <lane 1|2> [count] [running IDs comma-separated]
// Never hand out unfinished synthesis or repeat an existing result. Max 5 tabs.
import {tasks,state,prerequisites} from "./research_manifest.mjs";
const lane=process.argv[2];if(!["1","2"].includes(lane)){console.error("Usage: node tools/next.mjs <1|2> [count up to 5] [running IDs]");process.exit(1);}
const amount=Math.max(1,Math.min(5,Number(process.argv[3]||5)));
const skip=new Set((process.argv[4]||"").split(",").filter(Boolean));
const all=tasks(),index=new Map(all.map(r=>[r.id,r])),mine=all.filter(r=>r.lane===lane);
const done=mine.filter(r=>state(r)==="DONE");
const invalid=mine.filter(r=>state(r)==="INVALID");
const ready=mine.filter(r=>state(r)==="MISSING"&&!skip.has(r.id)&&prerequisites(r,index));
const first=["R31A","R31E","R02D","R03D","R41B","R42B","R43B","R46E","R52E","R55D","R56A","R59D","R63C","R01A","R66D","NIN01"];
const front=new Map(first.map((x,i)=>[x,i]));
const order={investigation:0,synthesis:1,cross_audit:2};
ready.sort((a,b)=>(order[a.kind]??9)-(order[b.kind]??9)||(a.priority===b.priority?0:a.priority==="P0"?-1:b.priority==="P0"?1:0)||a.id.localeCompare(b.id));
const groups=new Map();for(const r of ready){const k=r.kind==="investigation"?r.track:r.kind;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(r);}
for(const list of groups.values())list.sort((a,b)=>(front.get(a.id)??999)-(front.get(b.id)??999)||a.id.localeCompare(b.id));
const round=[...groups].sort((a,b)=>Math.min(...a[1].map(x=>front.get(x.id)??999))-Math.min(...b[1].map(x=>front.get(x.id)??999))||a[0].localeCompare(b[0]));
const picks=[];while(picks.length<amount&&round.some(([,v])=>v.length)){for(const [,v] of round){if(!v.length)continue;picks.push(v.shift().id);if(picks.length>=amount)break;}}
console.log(picks.join(" ")||"NONE");
console.error(`lane ${lane}: ${done.length}/${mine.length} DONE; ${invalid.length} INVALID; ${skip.size} running; ${ready.length} ready`);
if(invalid.length)console.error("INVALID results to flag, do not overwrite: "+invalid.map(r=>r.id).join(","));
