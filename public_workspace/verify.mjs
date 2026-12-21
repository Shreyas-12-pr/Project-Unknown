import assert from 'node:assert/strict';
import fs from 'node:fs';
import sample from './web/sample.js';
import {parseCSV,replay,fit,bill,report} from './web/model.js';
const d=parseCSV(sample);
assert.equal(sample,fs.readFileSync('./web/checkout.csv','utf-8'));
if(process.argv[2]){
  const [refs,masks,examples]=JSON.parse(fs.readFileSync(process.argv[2]));
  for(const [i,expected] of refs.entries()){
    const r=replay(d,i+1);
    assert.deepEqual([r.cost,r.scores,r.conflicts.map(p=>[p.a[0],p.b[0],p.lost]).sort()],expected);
  }
  for(const [i,m] of masks.entries())assert.equal(fit(d,i),m);
  for(const [input,expected] of examples)assert.deepEqual(bill(input),expected);
  console.log(refs.length+' replays, '+masks.length+' constrained fits, '+examples.length+' INR invoices agree with Python.');
}
for (const [m,weight,n] of [[65,20,12],[99,29,3],[212,73,0],[255,100,0]]) {
  const r=replay(d,m);assert.equal(r.cost,weight);assert.equal(r.conflicts.length,n);
}
for(const bad of [sample.repeat(400),sample.replace('01,normal','02,normal'),sample.replace('normal','<hi>'),sample.replace('http_status','DB_WAIT'),sample.replace('gateway@12','gateway@0'),sample.replace('http_status','=f'),sample.replaceAll('challenge','train'),sample.replace('normal','"normal"'),sample.replace('normal',''),sample.replace('normal','+1'),sample.replace('normal','one,two'),sample.replace('train','all'),sample.replace('200','a'.repeat(49))])assert.throws(()=>parseCSV(bad));
assert.throws(()=>replay(d,0));assert.throws(()=>replay(d,256));assert.throws(()=>fit(d,256));
assert.equal(fit(d,0),99);assert.equal(fit(parseCSV(sample.replace('10,worker','10,normal')),0),99);
const blocked=parseCSV('id,diagnosis,window,a@x@1\r\nalpha,one,train,xx\r\nbravo,two,train,yy\r\ncharlie,one,holdout,yy\r\ndelta,two,challenge,xy');
assert.equal(fit(blocked,0),null);
const note=report(blocked,replay(blocked,1),'Test');assert.doesNotMatch(note,/alpha|bravo|charlie|delta|xx|yy|xy|one,|two,/);assert.match(note,/already identical/);
for(const v of ['',' 1','0.3','99999999','-2','1e3'])assert.throws(()=>bill({baseline:v,candidate:'0',rate:'1',minimum:'0',fixed:'0',fee:'0',setup:'0'}));
const big=parseCSV(['id,diagnosis,window,'+Array.from({length:12},(_,i)=>'a'+i+'@source'+i+'@999999').join(','),...Array.from({length:100},(_,i)=>[i,'d'+i,i<50?'train':i<80?'holdout':'challenge',...Array(12).fill(String(i))].join(','))].join('\n'));
assert.equal(big.pairs.length,4950);assert.equal(replay(big,1).conflicts.length,4950);assert.equal(replay(big,3).conflicts.length,0);assert.ok(fit(big,0));
console.log('Policy presets, validation, group loss, report exclusions, challenge exclusion and 100 × 12 input boundaries passed.');
// Confirm that the static first paint matches the hydrated checkout calculation.
const html=fs.readFileSync('web/index.html','utf8');
const initial=replay(d,99);
for(const [id,v,total] of [['conflicts',initial.conflicts.length,d.pairs.length],['kept',4,d.fields.length],['weight',initial.cost,d.total]]){
  assert.ok(html.includes('id="'+id+'">'+v+'<small> / '+total+'</small>'));
}
for(const [n,f] of initial.scores)assert.ok(html.includes('<span>'+f+' / '+n+'</span>'));
