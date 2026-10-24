import {readFileSync,existsSync} from "node:fs";
export function parseCSV(line){const a=[];let s="",quoted=false;for(let i=0;i<line.length;i++){const c=line[i];if(c==='"'){if(quoted&&line[i+1]==='"'){s+='"';i++;}else quoted=!quoted;}else if(c===','&&!quoted){a.push(s);s="";}else s+=c;}a.push(s);return a;}
export function tasks(){const rows=readFileSync("research/ACTIVE_MANIFEST.csv","utf8").replace(/\r/g,"").trim().split("\n");const h=parseCSV(rows[0]);return rows.slice(1).map(l=>Object.fromEntries(parseCSV(l).map((v,i)=>[h[i],v])));}
export function task(id){return tasks().find(r=>r.id===id);}
export function state(r){if(!existsSync(r.result_file))return "MISSING";const s=readFileSync(r.result_file,"utf8");const lines=s.split("\n").slice(0,18).map(s=>s.trim());const n=(s.match(/\S+/g)||[]).length;return lines.includes("status: done")&&lines.includes(`id: ${r.id}`)&&n>=125&&!s.includes("## Decision-ready finding\nNot started.")?"DONE":"INVALID";}
export function prerequisites(r,lookup){return r.depends_on.split(",").filter(Boolean).every(id=>{const parent=lookup.get(id);return parent&&state(parent)==="DONE";});}
