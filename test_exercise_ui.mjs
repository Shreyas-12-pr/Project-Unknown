// Run with node test_exercise_ui.mjs. Isolated view tests with synthetic inputs.
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import assert from "node:assert/strict";

let page="", saved=null;
const elements={
  blind:{checked:true},criteria:{},accuracy:{value:"95"},timeRatio:{value:"100"},
  attested:{checked:true},alerts:{checked:false}
};
const demo={rounds:[0,1].map(()=>({fields:["<reading>"],cases:[["<script>"],["value"]]})),
  choices:["<label>", "other"]};
const record={declaration:{protocol:{accuracy:95,time:100}},billing:[],reviews:[],receipt:{run:"test"}};
const context={
  sessionTest:null,record,meta:{scope:"practice",mode:"demo"},files:{},
  map:{rows:[3,2,2]},formValues:{},ref:()=>({scope:"practice"}),announce:()=>{},
  $:key=>elements[key], heading:title=>title, badge:text=>text, check:id=>id,
  btn:(id,text)=>text, when:()=>"",table:(title,head,rows)=>rows,
  h:value=>String(value).replaceAll("<","&lt;").replaceAll(">","&gt;"),
  paint:(_,html)=>{page=html;},performance:{now:()=>500},
  api:async (action,input)=>{
    if(action==="exercises")return demo;
    assert.equal(action,"score");
    saved=input;
    return record;
  },
  results:()=>{page="results";}
};
runInNewContext(readFileSync(new URL("workspace_ui/static/validation.js",import.meta.url),"utf8"),context);
assert.match(context.protocolForm(),/Minimum correct/);
context.updateProtocol(true);
assert.equal(context.formValues.protocol,null);
assert.ok(elements.criteria.disabled);
context.updateProtocol(false);
assert.equal(context.formValues.protocol.accuracy,95);
assert.match(context.validationPanel(false),/Reconnect/);
assert.match(context.validationPanel(true),/Prepare exercise/);
await context.beginExercise();
for (let n=1;n<=2;n++) {
  assert.ok(page.includes("Reviewer "+n+" of 2"));
  context.showCase();
  assert.match(page,/&lt;script&gt;/);
  assert.doesNotMatch(page,/<script>|<reading>|<label>\s*<label>/);
  assert.match(page,/&lt;label&gt;/);
  context.answerCase("-1");
  assert.match(page,/Finish round/);
  context.answerCase("1");
}
assert.match(page,/supervisor/);
assert.equal(saved,null);
await context.submitExercise();
assert.equal(page,"results");
assert.equal(context.sessionTest,null);
assert.equal(saved.run,"test");
assert.equal(saved.alerts,false);
assert.equal(JSON.stringify(saved.answers),"[[[-1,1],[1,1]],[[-1,1],[1,1]]]");
const summary={correct:1,unknown:1,median_ms:1000};
record.validation={status:"Hold",count:2,baseline:summary,candidate:summary,reasons:["Synthetic"]};
const panel=context.validationPanel(true);
assert.match(panel,/Hold/);
assert.match(panel,/1 \/ 2/);
assert.doesNotMatch(panel,/Prepare exercise/);
console.log("Exercise views, case handoff, escaping, timing, submission and aggregate display passed.");
context.meta.mode="local";
context.files={};
record.validation=null;
record.declaration.review_set={digest:"123456789abc",count:2};
assert.match(context.protocolForm(),/Independent diagnosis cases/);
assert.match(context.validationPanel(true),/reviewSet/);
context.files.review_set="fixture";
assert.doesNotMatch(context.validationPanel(true),/reviewSet/);
await context.beginExercise();
for(let arm=0;arm<2;arm++){
  context.showCase();
  context.answerCase("1");
  context.answerCase("0");
}
assert.match(page,/Independent reviewer alias/);
elements.supervisor={value:"reviewer"};
elements.independent={checked:true};
await context.submitExercise();
assert.equal(saved.reviewer,"reviewer");
assert.equal(saved.independent,true);
assert.equal(saved.review_set,"fixture");
console.log("Independent exercise picker, reattachment and reviewer form passed.");
