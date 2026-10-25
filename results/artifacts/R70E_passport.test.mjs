import assert from 'node:assert/strict';
import {fixtures,classify,naive} from './R70E_passport.mjs';
const n=fixtures.length;
let pass=0, old=0;
for(const f of fixtures){
  const got=classify(f), prior=naive(f);
  const accurate=got===f.oracle;
  pass += Number(accurate); old += Number(prior===f.oracle);
  console.log(f.id.padEnd(10)+' oracle='+f.oracle.padEnd(10)+' passport='+got.padEnd(10)+' baseline='+prior.padEnd(10)+' '+(accurate?'OK':'KNOWN FALSE POSITIVE'));
}
assert.equal(n,12);
assert.equal(pass,11);
assert.equal(old,4);
assert.equal(classify(fixtures.find(x=>x.id==='blocked')),'COVERAGE');
assert.equal(classify(fixtures.find(x=>x.id==='team')),'RECEIPT');
assert.notEqual(classify(fixtures.find(x=>x.id==='falselead')),'INFO');
console.log('SYNTHETIC CONFORMANCE '+pass+'/'+n+'; naive '+old+'/'+n+'. Known upstream truth-labeling miss: 1/12. Not real-world recall.');
