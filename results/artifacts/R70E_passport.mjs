// R70E: synthetic decision-rule prototype, not an LMS connector or AI classifier.
// Input facts must be collected by an authorized read-only adapter and checked for provenance.
export const fixtures = [
  {id:'card',title:'Formal lab',kind:'formal',binding:'yes',submission:'none',sources:['Classwork card'],oracle:'PLAN'},
  {id:'stream',title:'Essay announced in Stream',kind:'stream',binding:'yes',submission:'none',sources:['Stream post'],oracle:'VERIFY'},
  {id:'pdf',title:'Future project milestone in guide',kind:'pdf',binding:'yes',submission:'none',sources:['Project PDF'],oracle:'VERIFY'},
  {id:'team',title:'Group upload marked done',kind:'formal',binding:'yes',submission:'claimed',sources:['Classwork card','Team upload claimed'],oracle:'RECEIPT'},
  {id:'split',title:'To-do and detail disagree',kind:'formal',binding:'yes',conflict:true,submission:'none',sources:['To-do','Assignment detail'],oracle:'RECONCILE'},
  {id:'blocked',title:'Restricted linked source',kind:'pdf',binding:'unknown',access:'blocked',sources:['Unopened attachment'],oracle:'COVERAGE'},
  {id:'human',title:'Personal handwritten reflection',kind:'formal',binding:'yes',ai_rule:'personal_only',sources:['Teacher instructions'],oracle:'HUMAN'},
  {id:'form',title:'External form submitted (unconfirmed)',kind:'external',binding:'yes',submission:'claimed',sources:['Form link','Student recollection'],oracle:'RECEIPT'},
  {id:'proof',title:'Submitted with observed receipt',kind:'formal',binding:'yes',submission:'confirmed',sources:['Assignment detail','Visible receipt'],oracle:'VERIFIED'},
  {id:'optional',title:'Optional seminar reading',kind:'stream',binding:'no',sources:['Stream announcement'],oracle:'INFO'},
  {id:'edited',title:'New instruction contradicts old draft',kind:'formal',binding:'yes',conflict:true,revision:2,sources:['Old rubric','Edited post'],oracle:'RECONCILE'},
  // Deliberate upstream labeling failure: optional reminder was mis-tagged as binding.
  {id:'falselead',title:'Ambiguous "try this" announcement',kind:'stream',binding:'yes',sources:['Stream announcement'],oracle:'INFO',adversarial:true}
];
export const descriptions = {
  PLAN:'Ready to plan from known instructions',
  VERIFY:'Possible obligation: confirm source meaning',
  RECEIPT:'Submission claimed, independently verify the receipt',
  RECONCILE:'Conflicting instructions or states: reconcile before action',
  COVERAGE:'Source inaccessible: scan is incomplete',
  HUMAN:'Student-owned evidence or personal writing required',
  VERIFIED:'Submission evidence checked for this revision',
  INFO:'Information only; no new obligation'
};
export function classify(x){
  if(x.access==='blocked') return 'COVERAGE';
  if(x.conflict) return 'RECONCILE';
  if(x.ai_rule==='personal_only') return 'HUMAN';
  if(x.binding==='no') return 'INFO';
  if(x.binding!=='yes') return 'VERIFY';
  if(x.submission==='claimed') return 'RECEIPT';
  if(x.submission==='confirmed') return 'VERIFIED';
  if(x.kind!=='formal') return 'VERIFY';
  return 'PLAN';
}
// Naive "formal-card-only" product baseline for this synthetic tournament.
export function naive(x){
  if(x.kind!=='formal') return 'INFO';
  if(x.submission==='claimed'||x.submission==='confirmed')return 'VERIFIED';
  return 'PLAN';
}
