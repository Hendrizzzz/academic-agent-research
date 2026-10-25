// R21E: local-only, deterministic synthetic change-preflight demonstrator.
// No login, network requests, school mutations, or AI calls.
const copy = x => JSON.parse(JSON.stringify(x));
function seed() {
  return {channels:Object.fromEntries(['coursework','stream','comments','pdf'].map(x=>[x,{ok:true,complete:true,at:100,rev:1,parsed:true}])),
    obligations:['task-1'],claims:[{task:'task-1',field:'due',value:'Nov 3',source:'coursework'},
    {task:'task-1',field:'format',value:'PDF',source:'pdf'}]};
}
function gate(old,now,dep={task:'task-1',fields:['due','format'],channels:['coursework','stream','comments','pdf']},clock=100) {
  let unknown=[],changed=[],found=[];
  for(const s of dep.channels) {
    const a=old.channels[s],b=now.channels[s];
    if(!b||!b.ok) {unknown.push(s+':unavailable');continue;}
    if(!b.complete||clock-b.at>60||b.at>clock) unknown.push(s+':scan_incomplete_or_stale');
    if(a&&a.rev!==b.rev&&!b.parsed) changed.push(s+':unparsed_revision');
  }
  for(const f of dep.fields) {
    const val=x=>x.claims.filter(z=>z.task===dep.task&&z.field===f).map(z=>JSON.stringify(z.value));
    const a=val(old),b=val(now),distinct=[...new Set(b)];
    if(!b.length) unknown.push(f+':unobserved');
    else if(distinct.length>1) changed.push(f+':conflict');
    else if(!a.length||a.some(x=>x!==distinct[0])) changed.push(f+':different');
  }
  for(const id of now.obligations) if(!old.obligations.includes(id)) found.push(id);
  return {status:changed.length?'REVIEW':unknown.length?'UNCERTAIN':found.length?'DISCOVERY':'NO_DETECTED_EDIT',
    changed,unknown,found,disclaimer:'No detected edit is not evidence of a fully current requirement'};
}
function test() {
  const checks=[
    ['unchanged','NO_DETECTED_EDIT',x=>{}],
    ['due amended','REVIEW',x=>{x.claims[0].value='Nov 4'}],
    ['format amended','REVIEW',x=>{x.claims[1].value='DOCX'}],
    ['pdf edit unparsed','REVIEW',x=>{x.channels.pdf.rev++;x.channels.pdf.parsed=false}],
    ['comment edit unparsed','REVIEW',x=>{x.channels.comments.rev++;x.channels.comments.parsed=false}],
    ['permission denied','UNCERTAIN',x=>{x.channels.pdf.ok=false}],
    ['stream pagination lost','UNCERTAIN',x=>{x.channels.stream.complete=false}],
    ['stale after restart','UNCERTAIN',x=>{x.channels.stream.at=0}],
    ['conflicting deadline','REVIEW',x=>{x.claims.push({task:'task-1',field:'due',value:'Nov 2',source:'stream'})}],
    ['same rule echoed','NO_DETECTED_EDIT',x=>{x.claims.push({task:'task-1',field:'due',value:'Nov 3',source:'stream'})}],
    ['disappeared post','UNCERTAIN',x=>{x.channels.stream.ok=false}],
    ['Stream only essay','DISCOVERY',x=>{x.obligations.push('stream-essay')}],
    ['PDF only milestone','DISCOVERY',x=>{x.obligations.push('pdf-milestone')}],
    ['unrelated notice','NO_DETECTED_EDIT',x=>{x.channels.stream.rev++;x.claims.push({task:'other',field:'info',value:'n/a'})}],
    ['changed pdf but no tracked change','NO_DETECTED_EDIT',x=>{x.channels.pdf.rev++}],
    ['fact disappeared','UNCERTAIN',x=>{x.claims.pop()}],
    ['null due retained','NO_DETECTED_EDIT',x=>{x.claims[0].value=null},x=>{x.claims[0].value=null}],
    ['submitted draft has new rule','REVIEW',x=>{x.claims[1].value='DOCX'}],
    ['checkpoint survives serialize','NO_DETECTED_EDIT',x=>{}]
  ];
  const runs=checks.map(([name,expected,mutate,mutateOld])=>{
    const a=seed(),b=copy(a);if(mutateOld){mutateOld(a);mutateOld(b)}mutate(b);
    const actual=gate(copy(a),copy(b)).status;
    if(actual!==expected) throw Error(name+' expected '+expected+' got '+actual);
    return {name,expected,actual};
  });
  const hidden=gate(seed(),seed());
  if(hidden.status!=='NO_DETECTED_EDIT') throw Error('latent-change witness invalid');
  return {tests:runs.length,passes:runs.length,runs,
    counterexample:{truth:'Teacher changed requirement verbally without captured source',gate: hidden.status},
    caveat:'Offline hand-selected fixtures, not user-tested and not an LMS integration'};
}
console.log(JSON.stringify(test(),null,2));
