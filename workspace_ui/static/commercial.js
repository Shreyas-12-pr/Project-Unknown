"use strict";
// Uses the same launch token, form helpers and error presentation as the workspace.
Object.assign(errors,{
  commercial_input:"Check all entries. Use nonnegative INR with up to two decimals. Counts and hours must be whole numbers. Months, delivery hours, labor rate and seller price must be positive.",
  demo_terms:"Sample runs only accept illustrative inputs.",
  pilot_changed:"This pilot changed or the step is out of order. Reopen Commercial to reload it.",
  evidence_code:"Use a 6–48 character internal code starting with a letter. Only letters, numbers, hyphens and underscores are allowed.",
  duplicate_record:"That record has already been used at this stage. Check the private register before proceeding.",
  invoice_total:"Use INR. The invoice must equal the agreed fee plus the reviewed tax amount.",
  wrong_invoice:"The receipt refers to a different invoice. Check the invoice alias in the private register.",
  settlement_mismatch:"Hold reconciliation. Match the channel, environment, invoice total and credited amount. Keep exceptions with finance.",
  attest:"Confirm the milestone against the record held outside SignalTrial."
});

function rupees(value) {
  const [integer,part]=value.split(".");
  return (integer.startsWith("-")?"−":"")+"₹"+BigInt(integer.replace("-","")).toLocaleString("en-IN")+
    (part&&part!=="00"?"."+part:"");
}
const choice = (name,label,options,selected) => `<label>${label}<select name="${name}" required>${
  options.map(v=>`<option ${selected===v?"selected":""}>${h(v)}</option>`).join("")}</select></label>`;
const quantities = (pairs,values) => pairs.map(([key,label,kind])=>
  input(key,label,values[key],kind==="units"?'inputmode="numeric" pattern="[0-9]{1,9}"':
    'inputmode="decimal" pattern="[0-9]{1,10}([.][0-9]{1,2})?"')).join("");
const demoTerms={shape:"Monthly",baseline:"100",candidate:"73",fixed:"10000",minimum:"90000",rate:"1000",
  months:"12",fee:"30000",monthly:"0",setup:"20000",other:"0",meter:"Example volume units",
  provenance:"Synthetic F4 contract",reviewer:"Demo finance",mapping:"Assumed volumes for both policies"};
const billInputs=[
  ["baseline","Baseline units / month","units"],["candidate","Candidate units / month","units"],
  ["fixed","Fixed charge / month"],["minimum","Minimum invoice / month"],["rate","Rate / unit"],
  ["months","Months","units"],["monthly","Extra cost / month"],["setup","Setup cost"],
  ["fee","Assessment fee"],["other","Other one-time cost"]
];

function scenario(model) {
  const policy=record.receipt.analysis.policies.find(p=>p.id===model.policy);
  const title=`<div class="title-row"><h3>Revision ${model.revision} · ${h(policyName(policy))}</h3>
    <span>Baseline ${badge(model.baseline_status)} Candidate ${badge(model.status)}</span></div>
    <p>${h(when(model.created))} · ${model.state}</p>`;
  if(!model.terms)return title+`<p>${h(model.reason)}</p>`;
  const t=model.terms;
  return title+`<p>${h(t.source)} inputs · ${h(t.meter)} · ${h(t.baseline)} → ${h(t.candidate)} per month</p>
    <div class="cards">
    ${[["Monthly bill",rupees(model.before)+" → "+rupees(model.after)],
       [t.months+" months · net",rupees(model.net)],["Simple payback",model.payback?model.payback+" months":"No positive payback"]]
       .map(([label,value])=>`<div><span class="kicker">${h(label)}</span><h3>${h(value)}</h3></div>`).join("")}</div>
    ${model.floor?'<p class="tip warn">Invoice minimum reached. Removing more units adds no further savings.</p>':""}
    <p>Monthly gross difference ${rupees(model.gross)} less ${rupees(t.monthly)} extra = ${rupees(model.recurring)}.
    Subtract ${rupees(model.upfront)} once over the period. Realized savings remain unknown.</p>
    <details><summary>Assumptions and provenance</summary>
    <p>Greater of ${rupees(t.minimum)} or ${rupees(t.fixed)} + units × ${rupees(t.rate)}.
    Setup ${rupees(t.setup)} · Fee ${rupees(t.fee)} · Other ${rupees(t.other)}.</p>
    <p>${h(t.mapping)} · ${h(t.provenance)} · Reviewer ${h(t.reviewer)}</p></details>`;
}

function sensitivity() {
  if(record.billing.length<2)return "";
  const policies=record.receipt.analysis.policies;
  const rows=record.billing.slice().reverse().map(m=>{
    const t=m.terms, policy=policies.find(p=>p.id===m.policy);
    return `<tr><th scope="row">#${m.revision} · ${h(policyName(policy))}</th><td>${badge(m.status)}</td>
      ${t?`<td>${h(t.source)}</td><td>${h(t.baseline)} → ${h(t.candidate)}</td>
      <td>${rupees(m.after)}${m.floor?" · floor":""}</td><td>${rupees(m.recurring)}</td>
      <td>${rupees(m.net)} / ${t.months} mo</td>`:`<td colspan="5">Unmodeled · ${h(m.shape)}</td>`}</tr>`;
  }).join("");
  return `<section class="panel" id="billHistory"><h2>Compare revisions</h2>
    <p>All results are modeled. Check that the meter, time period and assumptions match before comparing.</p>
    ${table("Billing revisions",["Revision","Replay","Inputs","Units","Monthly bill","Monthly net","Period net"],rows)}
    <details><summary>Earlier assumptions and results</summary>
    ${record.billing.slice(0,-1).reverse().map(m=>`<section class="panel">${scenario(m)}</section>`).join("")}</details></section>`;
}

function billPage() {
  const last=record.billing.at(-1), demo=record.mode==="demo";
  const v=last?.terms||(demo?demoTerms:{});
  const [base,...options]=record.receipt.analysis.policies;
  const selected=last?.policy||(demo?"repair":options[0].id);
  const shape=last?.shape||v.shape||"Unknown";
  paint("Billing",heading("Billing and savings","Compare two volumes on one monthly INR contract. Policy weights never fill in billable quantities.")+
    `<div class="actions">${btn("results","← Policy comparison")}${btn("export","Export report")}</div>
    <div class="tip warn">${demo?"Hypothetical sample. ":""}A lower bill cannot resolve a replay failure. ${record.decision?h(record.decision):"Review pending."}</div>
    ${last?`<section class="panel" id="latestBill"><h2 class="sr">Latest scenario</h2>${scenario(last)}</section>`:""}
    ${sensitivity()}
    <form id="billForm" class="panel form">
      <h2>${last?"Revise assumptions":"New scenario"}</h2>
      <p>Full collection · ${num(base.cost)} weight units · ${badge(base.status)}</p>
      <div class="grid2"><label>Compare with<select name="policy">${options.map(p=>
        `<option value="${h(p.id)}" ${selected===p.id?"selected":""}>${h(policyName(p))} · ${num(p.cost)} weight units · ${h(p.status)}</option>`).join("")}</select></label>
      ${choice("shape","Contract",["Unknown","Monthly","Tiered","Commitment","Mixed currencies","Different units","Other"],shape)}</div>
      <p id="noTerms">Unmodeled · Only one confirmed INR meter with a fixed charge, minimum and single rate is supported. You can record this limitation.</p>
      <fieldset id="terms" class="form">
        <legend>Monthly contract · INR</legend>
        <p>Enter amounts without separators. Use aliases for reviewers and evidence. Never paste invoices or account details.</p>
        <div class="grid2">
        ${choice("source","Source",demo?["Illustrative"]:["Illustrative","Customer-confirmed","Invoice evidence"],v.source)}
        ${input("meter","Billable unit",v.meter)}${input("provenance","Terms reference",v.provenance)}
        ${input("reviewer","Reviewer alias",v.reviewer)}${input("mapping","How were both volumes derived?",v.mapping)}
        ${quantities(billInputs,v)}</div>
        ${check("mapped","I checked the two monthly volumes, common meter, service, currency and terms for this policy. The result is a model.","required")}
      </fieldset>
      <p>Each save keeps earlier versions and requires a fresh decision. The assessment’s access deadline applies.</p>
      <div class="actions"><button class="primary">Save billing revision</button>${btn("results","Cancel")}</div>
    </form>`);
  const toggle=()=>{
    const monthly=$("billForm").elements.shape.value==="Monthly";
    $("terms").disabled=$("terms").hidden=!monthly;
    $("noTerms").hidden=monthly;
    $("mapped").checked=false;
  };
  $("billForm").elements.shape.addEventListener("change",toggle);
  $("billForm").addEventListener("input",e=>{if(e.target.id!=="mapped")$("mapped").checked=false;});
  toggle();
}

const unitDefaults={fee:"30000",hours:"20",hourly:"900",support:"4000",sales:"3000",
  charges:"0",available:"80",demand:"1",overhead:"0"};
let pilotList, pendingPilot;
function forecast(r) {
  const loss=r.contribution.startsWith("-")||r.contribution==="0.00";
  return `<div class="kicker">Monthly scenario · INR</div>
    <div class="big">${rupees(r.profit)}</div><h3>Modeled pre-tax result</h3>
    <p>${r.delivered} delivered · ${rupees(r.revenue)} fee revenue − ${rupees(r.costs)} costs</p>
    <div class="tip ${loss?"warn":""}"><b>${rupees(r.contribution)} per pilot · ${r.margin}%</b>
    <br>${rupees(r.direct)} direct cost including ${rupees(r.labor)} labor. ${loss?"Hold the offer. Review scope or price.":""}</div>
    <p>Break-even labor · ${r.breakHours===null?"No feasible hours":r.breakHours+" h"}<br>
    Delivery capacity · ${r.capacity} pilots<br>Outside capacity · ${r.unscheduled}<br>
    To cover overhead · ${r.breakCount===null?"No positive contribution":r.breakCount+" pilots"+(r.breakCount>r.capacity?" · beyond capacity":"")}</p>
    <p>Planning only. Excludes unentered expenses. No cash or subscription revenue is recorded.</p>`;
}

function pilotCard(p, index) {
  const n=p.events.length, last=p.events.at(-1), hold=last?.stage==="hold", next=pilotList.steps[n];
  const active=next&&!hold;
  const detail=e=>e.stage==="invoice"?` · Invoice ${rupees(e.due)} (tax ${rupees(e.tax)})`:
    e.stage==="settlement"?` · ${h(e.environment)} · Gross ${rupees(e.gross)} less ${rupees(e.charges)} = ${rupees(e.bank)} credited · ${h(e.bank_fingerprint)}`:
    e.stage==="closed"?` · Delivery cost ${rupees(e.delivery_cost)} · Contribution after payment fees ${rupees(e.contribution)} (${e.margin}%)`:
    e.stage==="hold"?` · ${h(e.reason)}`:"";
  const attrs=action=>`data-pilot="${index}" aria-label="${action} for pilot ${h(p.id.slice(0,8))}"`;
  return `<article id="pilot-${p.id}" class="panel" tabindex="-1">
    <div class="title-row"><h3>${h(p.id.slice(0,8))} · ${rupees(p.fee)}</h3>${badge(p.track)}</div>
    <p>${p.track==="Rehearsal"?"Simulation only":"Operator attestations only · no independent verification"}</p>
    <progress aria-label="Milestones recorded" value="${n-Number(hold)}" max="${pilotList.steps.length}"></progress>
    ${active?`<h3>${n+1} / ${pilotList.steps.length} · ${h(next[1])}</h3><p>${h(next[2])}</p>`:
      `<div class="tip ${hold?"warn":""}">${hold?"On hold · "+h(last.reason)+". Resolve externally and retain the exception.":"Checklist complete. Confirm the evidence independently."}</div>`}
    ${last?.stage==="closed"?`<p>Contribution before overhead · ${rupees(last.contribution)} (${last.margin}%). ${last.contribution.startsWith("-")||last.contribution==="0.00"?"Review pricing before repeating.":""}</p>`:""}
    ${n?`<details><summary>Local history · ${n} entries</summary>
    <ol>${p.events.map((e,i)=>`<li>${h(e.stage==="hold"?"Hold":pilotList.steps[i][1])} · ${h(when(e.created))} · ${h(e.fingerprint)}${detail(e)}</li>`).join("")}</ol></details>`:""}
    <div class="actions">${active?btn("advance","Record step","primary",attrs("Record step")):""}
    ${!hold&&n?btn("hold","Flag an exception","soft",attrs("Flag an exception")):""}${btn("forget_pilot","Remove","danger",attrs("Remove"))}</div></article>`;
}

function showPilots(list,id) {
  pilotList=list;
  $("pilotCards").innerHTML=list.pilots.map(pilotCard).join("")||"<p>No pilot records on this device. Start with a synthetic rehearsal.</p>";
  if(id)$("pilot-"+id)?.focus();
}

async function commercialPage() {
  const [list,estimate]=await Promise.all([api("pilots"),api("economics",unitDefaults)]);
  paint("Commercial",`<div class="title-row"><div class="heading"><span class="kicker">Commercial operations</span>
    <h1>Plan a pilot</h1><p>Check the price, rehearse onboarding and reconcile an external receipt.</p></div>
    ${btn("kit","Download pilot kit ↓","primary")}</div>
    <div class="cards">
    <article><span class="kicker">Discovery</span><h2>Free demo</h2><p>Use synthetic incidents. Identify the actual decision, cost owner and review deadline before quoting.</p>${btn("sample","Explore sample →","link")}</article>
    <article class="featured"><span class="kicker">Proposed fixed fee</span><h2>₹30,000</h2><p>One service · 12 signals · 100 incidents. Five working days after approved inputs. One report and review, even if all signals stay.</p></article>
    <article><span class="kicker">Beyond scope</span><h2>Separate quote</h2><p>Re-estimate larger exports, additional services and repeat reviews. No automatic renewal or guaranteed savings.</p></article></div>
    <div class="tip">The kit contains an offer, unsigned agreement, data schedule, delivery review and payment checklist. For customer savings, open a comparison and choose <b>Check billing</b>.</div>
    <section class="columns">
    <form class="panel form" id="economics"><h2>Delivery economics</h2>
    <p>Use whole hours and INR excluding customer tax. Changes are temporary and never change an agreed fee.</p>
    <div class="grid2">${quantities([
      ["fee","Fee per pilot"],["hours","Hours per pilot","units"],["hourly","Labor per hour"],
      ["support","Support per pilot"],["sales","Sales per pilot"],["charges","Other cost incl. payment fees / pilot"],
      ["demand","Requested pilots / month","units"],["available","Delivery hours / month","units"],
      ["overhead","Fixed overhead / month"]],unitDefaults)}</div>
    <div class="actions"><button class="primary">Recalculate</button>${btn("newPilot","Start pilot checklist")}</div></form>
    <section class="panel" aria-label="Monthly forecast" id="forecast" tabindex="-1" aria-live="polite">${forecast(estimate)}</section></section>
    <section class="panel"><div class="title-row"><h2>Pilot checklists</h2>${btn("newPilot","Start checklist","primary")}</div>
    <p>Use internal codes only. This separate local register keeps amounts and fingerprints until removed. No documents, identities, card data or secrets. No signing, sending or processing payments.</p>
    <details><summary>All milestones</summary><ol>${list.steps.map(s=>`<li>${h(s[1])}</li>`).join("")}</ol></details>
    <div id="pilotCards"></div></section>`,false,true);
  showPilots(list);
  $("economics").addEventListener("input",()=>{if($("forecast").querySelector(".big"))$("forecast").innerHTML="<h3>Inputs changed</h3><p>Recalculate before reviewing the margin.</p>";});
}

function milestone(action,index) {
  const p=pendingPilot=pilotList.pilots[index], n=p.events.length;
  const [stage,title,description]=action==="hold"?["hold","Flag an exception",
    "This freezes the checklist, including after closure. Resolve the issue with the accountable owner outside SignalTrial."]:pilotList.steps[n];
  const invoice=stage==="invoice", paid=stage==="settlement", test=p.track==="Rehearsal";
  modal(title,`<form class="form" id="advance"><input type="hidden" name="stage" value="${stage}">
    <p>${h(p.track)} · ${p.id.slice(0,8)} · ${rupees(p.fee)} fee</p><p>${h(description)}</p>
    ${stage==="hold"?choice("reason","Exception",["Cancellation","Refund","Dispute","Reversal","Access withdrawn","Other exception"]):""}
    ${invoice||paid?choice("currency","Currency",["INR","Other"]):""}
    ${invoice?quantities([["tax","Externally reviewed tax"],["due","Issued total including tax"]],{}):""}
    ${paid?`<p>Invoice total · ${rupees(p.events.at(-1).due)}</p>
      ${input("invoice","Invoice alias from the prior step")}
      ${choice("environment","Evidence environment",["Test","Live"])}
      ${choice("status","Payment status",["Pending","Partial","Settled","Disputed","Refunded"])}
      ${quantities([["gross","Gross received"],["charges","Settlement fees"],["bank","Bank credit"]],{})}
      ${input("credit","Bank entry alias") }`:""}
    ${stage==="closed"?quantities([["delivery_cost","Labor, sales, support and other direct costs in INR, excluding settlement fees"]],{}):""}
    ${input("reference",paid?"Payment entry alias":invoice?"Invoice alias":"Evidence alias","","aria-describedby='alias-help'")}
    <small id="alias-help">Use a unique private register code such as EVID-001. Only its fingerprint is stored. Use 6–48 letters, digits, underscores or hyphens and start with a letter.</small>
    ${check("attested",test?"This step is a simulation.":"I checked this step against the external records.","required")}
    <div class="actions">${btn("close","Cancel")}<button class="primary">${stage==="hold"?"Place on hold":"Record milestone"}</button></div></form>`);
}

async function commerceClick(b) {
  const action=b.dataset.do;
  switch(action) {
    case "commercial": if(await leave())await commercialPage(); break;
    case "billing": billPage(); break;
    case "kit":{
      const a=document.createElement("a"), url=URL.createObjectURL(await api("kit"));
      a.href=url;a.download="SignalTrial-pilot-kit.zip";
      document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
      announce("Pilot kit prepared. Check browser downloads.");break;
    }
    case "newPilot":
      modal("New pilot checklist",`<form class="form" id="start_pilot">
        ${choice("track","Record type",["Rehearsal","Operator record"])}
        ${input("fee","Proposed fixed fee in INR before tax",$("economics").elements.fee.value)}
        <p>The fee and record type are fixed for this checklist. A rehearsal can never count as a payment.</p>
        <div class="actions">${btn("close","Cancel")}<button class="primary">Create checklist</button></div></form>`);break;
    case "advance":case "hold":milestone(action,+b.dataset.pilot);break;
    case "forget_pilot":
      pendingPilot=pilotList.pilots[+b.dataset.pilot];
      modal("Remove local checklist",`<form id="forget_pilot" class="form">
        <p>This deletes the local history and duplicate checks for this pilot. Keep required records in the approved register. External records and assessments are unaffected.</p>
        ${input("confirm","Type "+pendingPilot.id.slice(0,8)+" to remove")}
        <div class="actions">${btn("close","Cancel")}<button class="danger">Remove permanently</button></div></form>`);break;
  }
}

async function commerceSubmit(form,data) {
  switch(form.id) {
    case "billForm":
      record=await api("billing",{...ref(),...data,currency:"INR",confirmed:$("mapped").checked,
        revision:record.reviews.length,billing_revision:record.billing.length});
      billPage();announce("Billing revision saved. Review pending.");break;
    case "economics":{
      const result=await api("economics",data);
      $("forecast").innerHTML=forecast(result);$("forecast").focus();break;
    }
    case "advance":case "forget_pilot":case "start_pilot":{
      const p=form.id==="start_pilot"?null:pendingPilot;
      const list=await api(form.id,{...data,id:p?.id,revision:p?.events.length,attested:$("attested")?.checked});
      dialog.close();showPilots(list,p?.id||list.pilots[0]?.id);announce("Pilot checklists updated.");break;
    }
  }
}
