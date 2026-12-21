// Pass a Python-generated reference on stdin. No browser, credentials or server required.
import {build} from 'esbuild';
import {readFileSync} from 'node:fs';
import {deepStrictEqual as equal,throws} from 'node:assert';
async function load(entry) {
  const result=await build({entryPoints:[entry],bundle:true,format:'esm',write:false});
  return import('data:text/javascript;base64,'+Buffer.from(result.outputFiles[0].contents).toString('base64'));
}
const {replay,brief,presets}=await load('app/replay.ts');
const {draft,contact,topics,aims}=await load('app/contact.ts');
const ref=JSON.parse(readFileSync(0,'utf8'));
equal(ref.length,255);
for(const [i,r] of ref.entries()){
  const {cost,conflicts,scores}=replay(i+1);
  equal([cost,scores.map(s=>[s.checked,s.failed]),conflicts.map(c=>[c.a[0],c.b[0],c.lost]).sort()],r);
  equal(brief(i+1).includes('Outcome: Blocked'),conflicts.length>0);
}
throws(()=>replay(0));
throws(()=>replay(256));
equal(presets.map(p=>replay(p.mask).cost),[100,20,29,73]);
for (let t of topics) {
  const {body,href}=draft(t,aims[0],'26–100');
  const uri=new URL(href);
  equal(uri.protocol,'mailto:');
  equal(uri.pathname,contact);
  equal(uri.searchParams.get('body'),body);
  equal(uri.searchParams.get('subject'),'SignalTrial | '+t);
}
console.log("All 255 policies match Python costs, counts and conflict identities. Report and mailto checks passed.");
