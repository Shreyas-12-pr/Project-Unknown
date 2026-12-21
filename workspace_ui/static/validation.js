"use strict";
// Two supervised participants use the same local browser in sequence.
// Individual answers are transient. This is not a kiosk or access boundary.
function reviewPicker(){
  return `<label>Independent diagnosis cases · JSON<input id="reviewSet" type="file" required accept=".json,application/json"><small></small></label>`;
}
function protocolForm(){
  if(!map.rows[2])return "<small>Include a later challenge window to test operator diagnoses.</small>";
  const plan=formValues.protocol;
  return `${check("blind","Add a timed diagnosis exercise for two reviewers",
    plan || (plan===undefined && meta.mode==="demo")?"checked":"")}
    <fieldset id="criteria" class="form"><legend>Agree before replay</legend>
      ${meta.mode==="local"?`<label>Proposal operator alias<input id="operatorAlias" required maxlength="160" value="${h(formValues.operator)}"></label>
      ${reviewPicker()}<small>Use a separate JSON array with new IDs, verified diagnoses and readings in signal order. Apply any mapping first. All four windows share the record limit. These cases stay outside replay.</small>`:""}
      <label>Minimum correct (%)<input type="number" id="accuracy" min="1" max="100" required value="${plan?.accuracy??100}"></label>
      <label>Maximum median time (% of baseline)<input type="number" id="timeRatio" min="1" max="100" required value="${plan?.time??100}"></label>
      <small>Correctness must also match or improve on the baseline. The defaults require all correct and no slowdown. Thresholds are fixed once saved.</small>
    </fieldset>`;
}
function updateProtocol(explore){
  if(!$("blind")){formValues.protocol=null;return;}
  $("blind").disabled=explore;
  const on=$("blind").checked&&!explore;
  $("criteria").hidden=$("criteria").disabled=!on;
  if($("operatorAlias"))formValues.operator=$("operatorAlias").value;
  formValues.protocol=on?{accuracy:Number($("accuracy").value),time:Number($("timeRatio").value)}:null;
}
function validationPanel(attached){
  const plan=record.declaration.protocol, v=record.validation;
  if(!plan)return "";
  const evidence=record.can_investigate;
  return `<section class="panel"><div class="title-row"><h2>Supervised diagnosis</h2>
    ${v?badge(v.status):"Awaiting two reviewers"}</div>
    ${record.declaration.review_set?`<p>Operator · ${h(record.declaration.operator)} · ${record.declaration.review_set.count} separate cases · ${h(record.declaration.review_set.digest.slice(0,12))}${v?" · Reviewer · "+h(v.reviewer):""}</p>`:""}
    <p>Proposal must reach ${plan.accuracy}% correct with no regression and a median time at most ${plan.time}% of baseline.</p>
    ${v?`${table("Diagnosis outcomes",["Signal set","Correct","Unsure","Median time"],
      [["Full collection",v.baseline],["Manual proposal",v.candidate]].map(([title,x])=>`<tr>
        <th scope="row">${title}</th><td>${x.correct} / ${v.count}</td><td>${x.unknown}</td><td>${x.median_ms/1000} s</td></tr>`).join(""))}
      <p>Operator attestation · ${h(when(v.created))} · Alert and audit review ${v.alerts?"confirmed":"unresolved"}.</p>
      ${v.reasons.length?`<ul class="tip warn">${v.reasons.map(x=>`<li>${h(x)}</li>`).join("")}</ul>`:"<p>Exercise thresholds met. Participant experience can affect both results.</p>"}
      <p>${evidence?"A positive scenario using confirmed terms is recorded. Reconcile actual costs separately.":"Further investigation is on hold. Review evidence, dependencies and the latest proposal economics."} No change is authorized.</p>`:
      `<p>Use two different reviewers who have not seen the challenge answers. Show each person only their round. Include a supervisor and agree on timing and access first.</p>
      ${attached&&meta.mode==="local"&&!files.review_set?reviewPicker():""}
      ${attached?btn("exercise","Prepare exercise →","primary"):"Reconnect the original files to start."}`}
    </section>`;
}
const quitExercise=()=>btn("quitExercise","Discard exercise","link");
async function beginExercise(){
  const key=meta.scope;
  if(meta.mode==="local"&&!files.review_set){
    const values=await readCaseFile($("reviewSet").files[0]);
    if(meta?.scope!==key)return;
    files.review_set=values;
  }
  let exercise;
  try{exercise=await api("exercises",{...ref(),...files});
  }catch(e){
    if(meta?.scope===key&&meta.mode==="local"){delete files.review_set;results();}
    throw e;
  }
  if(meta?.scope!==key)return;
  sessionTest={...exercise,arm:0,answers:[[],[]]};
  handoff();
}
function handoff(){
  const {rounds,arm}=sessionTest;
  paint("Reviewer handoff",heading(`Reviewer ${arm+1} of 2`,arm?"Switch to a different reviewer. Keep the first round private.":"Give the workstation to the first reviewer.")+
    `<section class="panel form"><h2>Identify the diagnosis</h2>
    <p>Review ${rounds[arm].cases.length} incidents, one at a time. Select the most likely diagnosis or choose Unsure. Quoted readings are text. Correct answers stay hidden. You cannot go back.</p>
    <p>Timing starts when you open each case and continues if you leave the tab. The supervisor must stay present. Leaving the exercise loses unsaved answers.</p>
    <div class="actions">${btn("startRound","Start timed round","primary")}${quitExercise()}</div></section>`);
}
function showCase(){
  const s=sessionTest, round=s.rounds[s.arm], i=s.answers[s.arm].length;
  const values=round.cases[i];
  paint("Timed diagnosis",`<div class="heading"><p>Reviewer ${s.arm+1} of 2 · Timed diagnosis</p><h1>Case ${i+1} of ${round.cases.length}</h1></div>
    <div class="columns"><section class="panel">
      ${table("Case evidence",["Signal","Reading"],round.fields.map((name,j)=>
        `<tr><th scope="row">${h(name)}</th><td><code>${h(values[j])}</code></td></tr>`).join(""))}
    </section><form id="diagnose" class="panel form">
    <label>Which diagnosis fits?<select name="choice" required>
      <option value="">Select a diagnosis</option>
      ${s.choices.map((name,j)=>`<option value="${j}">${h(name)}</option>`).join("")}
      <option value="-1">Unsure / outside these choices</option></select></label>
    <button class="primary">${i+1===round.cases.length?"Finish round":"Next case →"}</button>${quitExercise()}</form></div>`);
  s.started=performance.now();
}
function answerCase(choice){
  const s=sessionTest;
  const sheet=s.answers[s.arm];
  sheet.push([Number(choice),Math.max(1,Math.round(performance.now()-s.started))]);
  if(sheet.length<s.rounds[s.arm].cases.length){showCase();return;}
  if(++s.arm===1){handoff();return;}
  paint("Supervisor review",heading("Return to the supervisor","Both rounds are complete. Verify the conditions before saving.")+
    `<form id="score" class="panel form">
      ${meta.mode==="local"?`<label>Independent reviewer alias<input id="supervisor" required maxlength="160"></label>
      ${check("independent","The data owner confirmed the labels and independence of both the later window and the separate diagnosis cases. Leave unchecked if uncertain.")}`:""}
      ${check("attested",meta.mode==="demo"?"This is only a synthetic practice session. No real participant evidence is claimed.":"Two authorized reviewers independently completed one round each without seeing diagnoses or prior results. I supervised the timing.","required")}
      ${check("alerts","Service owners checked alerts, dashboards, audit and retention dependencies. No issues remain. Leave unchecked if uncertain.")}
      <p>Aggregate scores, checks and any reviewer alias stay local. Exports omit reviewer aliases. Saving closes this exercise and reopens any earlier decision. Use fresh replay and exercise cases for any new independent trial.</p>
      <div class="actions"><button class="primary">Score and save</button>${quitExercise()}</div></form>`);
}
async function submitExercise(){
  const key=meta.scope;
  const saved=await api("score",{...ref(),...files,run:record.receipt.run,answers:sessionTest.answers,
    reviewer:$("supervisor")?.value,independent:!!$("independent")?.checked,
    attested:$("attested").checked,alerts:$("alerts").checked,revision:record.reviews.length,
    billing_revision:record.billing.length});
  if(meta?.scope!==key)return;
  sessionTest=null;record=saved;results();announce("Exercise saved. Review the findings.");
}
