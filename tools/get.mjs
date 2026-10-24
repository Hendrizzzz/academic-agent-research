// Usage: node tools/get.mjs R31A
// Assembles the research mission, context and GitHub write instructions for exact pasting.
import {readFileSync} from "node:fs";
import {task,state} from "./research_manifest.mjs";
const id=process.argv[2],r=task(id),repo="Hendrizzzz/academic-agent-research";
if(!r){console.error("Unknown active research ID");process.exit(1);}
if(state(r)!=="MISSING"){console.error("Result exists: "+id+" "+state(r));process.exit(1);}
const blind=id.startsWith("NIN");
const legacy=/^R\d\d[A-E]$/.test(id);
const core=readFileSync(r.prompt_file,"utf8");
let msg=`# Independent web research ${id}\n\nRepository: ${repo} (private). Task: ${r.title}. Save to: ${r.result_file}.\n\n`;
if(blind){
 msg+="**BLIND FIRST PASS:** Do not read the PRD, proposed architecture, initial app plans, prior worker reports or original Classroom report before completing your independent first design. The following mission is your entire concept context. Discover alternatives freely, use external public evidence and invent original solutions.\n\n";
}else{
 msg+="## Research context — hypotheses, NOT a solution to defend\n\n"+readFileSync("context/RESEARCH_BRIEF.md","utf8")+"\n\n";
 if(["classroom","experience","ux","product","web"].includes(r.track))msg+=`**Read original real student context when relevant:** `context/CLASSROOM_RECONNAISSANCE.md` at https://github.com/${repo}/blob/main/context/CLASSROOM_RECONNAISSANCE.md . It contains the original, full 359-line student Classroom evidence. Cite specific observational patterns without leaking account-specific URLs, student grades or teacher identities into public sources or results. The shorter `docs/RECONNAISSANCE_FINDINGS.md` is an index, NOT a substitute for direct reading when this is a Classroom/UX/source task. Do not pretend you accessed the original if GitHub is unavailable.\n\n`;
}
msg+="## Exact investigative mission\n\n"+core+"\n\n";
if(legacy)msg+="## Distinctive active-program requirement\n\n"+readFileSync(`research/active/run-cards/${id}.md`,"utf8")+"\n\n";
if(r.depends_on){
 msg+="## Mandatory source reports before synthesis (actual completed evidence)\n\n";
 for(const dep of r.depends_on.split(",").filter(Boolean))msg+=`- https://github.com/${repo}/blob/main/results/${dep}.md\n`;
 msg+="\nRead the reports and their underlying evidence; resolve or preserve disagreement honestly. Never invent missing source results.\n\n";
}
msg+=`## Research and completion rules\n\nThe original prompt is a STARTING POINT, NOT a scope ceiling. Be bold, empirical, creative and nondefensive. Explore unfamiliar solutions, legitimate public web scraping, students/teachers, competing LMS, GitHub issues, Reddit/X when accessible, unusual UX and architecture; compare no-build and radical options where useful. Avoid excessive defensive boilerplate and overengineering, but never fabricate sources, tests, consent, or actual tool access. Research responsibly: public or authorized read-only sources only; no paid services, social interactions or school submissions.\n\n**Concise but complete:** aim for ~250–600 words of findings, backed by dated sources and separate comprehensive code/tests/prototypes when relevant. Include: bottom line, verified evidence, strongest competing solutions, impact on real student work, limitations, **what we didn't ask**, overlooked opportunities, **what would change the recommendation**, and next test. New ideas are more important than repeating our PRD.\n\nUse the GitHub connector to CREATE \`${r.result_file}\` on branch \`main\` in \`${repo}\`, commit \`${id} research completed\`. **Never overwrite an existing result.** The file must START with the exact metadata shape (with a real investigation date):\n\n\`\`\`yaml\n---\nid: ${id}\nstatus: done\ninvestigated_at: YYYY-MM-DD\n---\n\`\`\`\n\nOnly mark done after actually conducting the research; no empty placeholders. If you cannot write through GitHub, put the full report in your chat response and END with exactly \`GITHUB WRITE FAILED\`. The two Luna operators copy/paste and verify files; they do not rewrite or evaluate your findings.\n`;
process.stdout.write(msg);
