// Usage: node tools/check.mjs R31A
import {task,state} from "./research_manifest.mjs";
const r=task(process.argv[2]);if(!r){console.error("UNKNOWN ID");process.exit(2);}
const s=state(r);console.log(s,r.id,r.result_file);if(s==="INVALID")process.exitCode=1;
