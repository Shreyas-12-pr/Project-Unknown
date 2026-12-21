"use strict";
const $ = id => document.getElementById(id);
const main = $("main"), dialog = $("dialog");
const h = x => String(x ?? "").replace(/[&<>"']/g, c =>
  ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"}[c]));
let token=location.hash.slice(1);
history.replaceState(null, "", "/");
try {
  if(token)sessionStorage.setItem("launch",token);
  else token=sessionStorage.getItem("launch")||"";
} catch { /* Storage may be disabled. The initial private link still works. */ }
const windows = ["Training", "Holdout", "Challenge"];
const when = s => new Date(s).toLocaleString(undefined,{dateStyle:"medium", timeStyle:"short"});
const num = x => BigInt(x).toLocaleString();
const sum = xs => xs.reduce((total, x) => total + BigInt(x.weight), 0n);
const sample = ["queue_depth","db_wait","checkout_probe","trace_detail"];
let sessionTest=null;
let directory, meta, files, map, record, proposal, focused, examples, expiry, busy=false;
let historyMode="demo", rows=[], formValues={}, ordering="status", previous="";
const errors = {
  review_file:"Use a fresh JSON array of independently labeled cases outside all three replay windows.",
  same_reviewer:"The independent reviewer and proposal operator must use different aliases.",
  used_cases:"These exercise cases were used before. Obtain a new independent set.",
  investigation:"Check the replay, independent exercise, dependencies and latest proposal billing.",
  no_protocol:"Declare a manual policy and thresholds with challenge cases before running.",
  thresholds:"Choose a whole percentage between 1 and 100 for each threshold.",
  already_scored:"One exercise is already recorded. Reopen this assessment in History.",
  reading_too_long:"Use a new assessment with shorter readings for a supervised exercise.",
  answers:"A response or elapsed time is invalid. Cancel and start the exercise again.",
  exercise_attest:"Both rounds must be supervised and belong to this run.",
  source_format:"Choose the matching source format. Supply the export and its mapping together.",
  unknown_profile:"Select Standard or Indexed search.",
  weight_limit:"Use a whole number of weight units, zero or more.",
  mapping_schema:"Check mapping version 1, unique columns, types, groups, weights and ascending decimal cut points.",
  missing_lock:"Restore every field marked required in the mapping.",
  mapping_value:"A reading does not match its declared type. Check the indicated source row and signal.",
  window_name:"Use train, holdout or challenge for every exported incident.",
  invalid_csv:"Check CSV quoting, encoding and field size.",
  column_mismatch:"Include each mapped column exactly once. Remove unapproved extra columns or attributes.",
  otlp_shape:"Use one OTLP resourceLogs JSON object per line with incident attributes only. Omit bodies and incomplete records.",
  otlp_value:"Use one stringValue, intValue or numeric doubleValue per attribute.",
  session:"The launch link is missing or expired. Open the private link in your terminal.",
  invalid_scope:"Choose a future deadline and enter the permission reference.",
  access_ended:"Access ended. Only removal is available in History.",
  too_large:"Each file must be at most 2,000,000 bytes. Choose a smaller JSON file.",
  invalid_json:"Check UTF-8 JSON, duplicate keys and numeric values. Use integers or text for readings.",
  invalid_file:"Select a valid local file.", dataset_shape:"Use exactly signals, train and holdout in the dataset.",
  signal_count:"Check the signal count. Standard allows 1–12 and Indexed allows 1–16.", signal_definition:"Supply a source group and a positive integer weight.",
  row_limit:"Across all windows use at most 100 records with Standard or 256 with Indexed.", duplicate_id:"Incident IDs must be unique across all windows.",
  row_width:"Use one ID, one diagnosis and one reading for every declared signal in order.",
  identity_or_label:"Supply nonblank text for the incident ID and diagnosis.", label_length:"Use names, groups, IDs and diagnoses up to 128 characters.",
  window_shape:"Each incident window must be a JSON array.", training_labels:"Training requires at least two different diagnoses.",
  invalid_reading:"Use a nonblank text or integer reading. Remove nulls, booleans and fractions.",
  mapping:"Confirm the mapping before running.", permission:"Confirm data owner permission and the intended audience.",
  missing_information:"Complete the required fields using printable text.",
  changed:"The files or analysis code differ from this run. Restore the originals or start a new assessment.",
  request_conflict:"This assessment already has a saved result. Reopen History or start a new assessment.",
  cancelled:"Comparison cancelled. No new result was saved.", busy:"A comparison is already running.",
  verification_failed:"The verification checks disagree. Stop and review the inputs. No new report was issued.",
  confirmation:"Type the exact eight-character reference shown.", revision:"The assessment changed. Reopen the run before continuing.",
  storage_error:"Storage is unavailable. Check the local directory, then reopen History before retrying.",
  receipt_corrupt:"History could not be verified. Stop and check the private ledger.",
  invalid_selection:"Select valid signals once each.", empty_or_missing_lock:"Keep at least one signal and every required field."
};
async function api(action, fields={}) {
  let response;
  try {
    response = await fetch("/api", {method:"POST", headers:{"Content-Type":"application/json","X-SignalTrial":token},
      body:JSON.stringify({action,validation_revision:record?.validation?1:0,...fields}), cache:"no-store"});
  } catch {throw Error("The local workspace is unavailable. Check the terminal and reopen History.");}
  if (!response.ok) {
    const {error,location} = await response.json();
    const message = (location ? location+" · " : "") + (errors[error] || "Unable to finish this task. Check the inputs and retry.");
    throw Object.assign(Error(message), {code:error});
  }
  return ["export","kit"].includes(action) ? response.blob() : response.json();
}
const ref = () => ({mode:meta.mode, scope:meta.scope});
const btn = (id, text, style="soft", more="") => `<button type="button" data-do="${id}" class="${style}" ${more}>${text}</button>`;
const input = (name,label,value="",attrs="") => `<label>${label}<input name="${name}" required maxlength="160" value="${h(value)}" ${attrs}></label>`;
const check = (id, text, attrs="") => `<label class="check"><input type="checkbox" id="${id}" ${attrs}> <span>${text}</span></label>`;
const badge = s => `<span class="badge ${s==="Blocked"?"bad":["Incomplete","Hold"].includes(s)?"warn":""}">${h(s)}</span>`;
const table = (name, headers, content) => `<div class="scroll" tabindex="0" role="region" aria-label="${h(name)}"><table><caption class="sr">${h(name)}</caption><thead><tr>${headers.map(s=>`<th scope="col">${s}</th>`).join("")}</tr></thead><tbody>${content}</tbody></table></div>`;
function announce(message) { $("live").textContent=message; }
function alertUser(message) {
  const box=dialog.open ? $("modalError") : $("notice");
  box.textContent=message; box.hidden=false; box.focus();
}
function modal(title, content) {
  dialog.innerHTML=`<h2 id="dialog-title" tabindex="-1" autofocus>${title}</h2><div role="alert" id="modalError" tabindex="-1" hidden></div>${content}`;
  dialog.showModal();
  $("dialog-title").focus();
}
function paint(title, html, hist=false, commerce=false) {
  $("notice").hidden=true;
  document.title=title+" · SignalTrial";
  $("history").setAttribute("aria-current",hist?"page":"false");
  $("commercial").setAttribute("aria-current",commerce?"page":"false");
  $("new").setAttribute("aria-current",hist||commerce?"false":"page");
  main.innerHTML=html;
  const titleElement=main.querySelector("h1")||main;
  titleElement.tabIndex=-1;
  titleElement.focus({preventScroll:true});
  window.scrollTo(0,0);
}
function reset() {
  sessionTest=null;
  clearTimeout(expiry);
  meta=files=map=record=proposal=focused=examples=null;
  formValues={}; rows=[]; previous="";
  dialog.close(); dialog.replaceChildren();
}
function watchdog(time) {
  clearTimeout(expiry);
  const left=Date.parse(time)-Date.now();
  if(left<=0){ reset(); home(); alertUser(errors.access_ended); return; }
  expiry=setTimeout(()=>watchdog(time),Math.min(left,60000));
}
function heading(title,desc,step=0) {
  const steps=["Scope","Data","Policy","Results"];
  return `<div class="crumb"><div>${badge(meta.mode==="demo"?"Synthetic example":"Local records")} <strong>${h(meta.context.service)}</strong></div>
  <span>Access ends ${h(when(meta.expires))} · local time</span></div>
  ${step?`<ol class="steps" aria-label="Assessment steps">${steps.map((s,i)=>`<li ${i+1===step?'aria-current="step"':""} class="${i+1===step?"active":i+1<step?"done":""}"><span aria-hidden="true">${i+1<step?"✓":i+1}</span>${s}</li>`).join("")}</ol>`:""}
  <div class="heading"><h1>${title}</h1><p>${desc}</p></div>`;
}
function graphic(){
  return `<svg class="art" viewBox="0 0 480 290" aria-hidden="true">
  <defs><pattern id="dots" width="17" height="17" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#417467"/></pattern></defs>
  <rect width="480" height="290" fill="url(#dots)"/>
  <g fill="none" stroke-width="2" stroke="#6eb597">
  ${[51,95,139,183,227].map((y,i)=>`<path d="M42 ${y} H97 C166 ${y} 154 139 228 139" ${i===1?'stroke="#edbf74" stroke-dasharray="5 6"':''}/><circle cx="38" cy="${y}" r="5" fill="${i===1?'#edbf74':'#93edc0'}"/>`).join("")}
  <path d="M255 139 C334 139 309 80 371 80 h49 M255 139 C334 139 309 198 371 198 h49"/>
  <circle cx="242" cy="139" r="55" stroke="#396052"/><circle cx="242" cy="139" r="38" fill="#193f34"/>
  <path stroke="#a5f5ca" stroke-width="3" d="M219 139h12l6-13 8 27 7-14h12"/>
  <g fill="#93edc0"><circle cx="420" cy="80" r="6"/><circle cx="420" cy="198" r="6"/></g>
  <g stroke="#729886"><circle cx="420" cy="80" r="13"/><circle cx="420" cy="198" r="13"/></g></g>
  <g font-family="monospace" font-size="12" fill="#ccebdd"><text x="27" y="265">SIGNALS</text><text x="217" y="224">REPLAY</text><text x="360" y="54">INCIDENT A</text><text x="360" y="232">INCIDENT B</text></g></svg>`;
}
function home(){
  paint("New assessment",`<section class="hero"><div><div class="kicker">Telemetry assessment</div>
  <h1>Which signals<br>can you drop?</h1>
  <p>Replay past incidents with fewer signals. See which diagnoses become hard to tell apart when a collector goes offline.</p>
  <div class="actions">${btn("sample","Explore sample →","mint")}${btn("local","Use local records","outline")}</div>
  </div>${graphic()}</section>
  <section class="intro"><div class="title-row"><h2>How an assessment works</h2>${btn("history","View history →","link")}</div>
  <div class="cards">${[
    ["Check the data","Map signals to collectors and confirm which incidents belong to each window."],
    ["Compare policies","Keep essential signals, then compare your proposed cut with the full collection."],
    ["Trace the conflicts","Find the missing clue behind a collision and export the evidence for review."]
  ].map(([a,b],i)=>`<article><div class="num">0${i+1}</div><h3>${a}</h3><p>${b}</p></article>`).join("")}</div></section>
  <div class="tip"><b>First time here?</b> Explore the synthetic checkout example. No files or account needed.</div>`);
}
function scope(){
  paint("Local scope",`<div class="heading"><div class="kicker">01 / Scope</div><h1>Define the assessment</h1>
  <p>Files stay on this workstation. A detailed report may contain incident aliases. Use synthetic test data in this preview.</p></div>
  <form id="scope" class="panel form"><h2>Decision and access</h2>
  <div class="grid2">${input("service","Service alias")}${input("owner","Decision owner alias")}
  ${input("purpose","Purpose and proposed change")}${input("baseline","Current collection")}
  ${input("permission","Data owner permission reference","","placeholder='Reference only, never a password'")}
  ${input("audience","Permitted report audience")}
  ${input("expires","Retention deadline · local time","","type='datetime-local'")}
  <div class="tip"><b>Local storage</b><br>${h(directory)} / local<br>Use the launcher's --directory option to change it.</div></div>
  ${check("authorized","I can process these pseudonymous test records on this device until the deadline. This preview has no sign-in or built-in encryption.","required")}
  <div class="actions">${btn("home","Back")}<button class="primary">Continue to files →</button></div></form>`);
}
function fileFields(){
  const source=record?.declaration.source||"native", profile=record?.receipt.profile||"standard";
  const options=(items,value)=>Object.entries(items).map(([k,v])=>`<option value="${k}" ${k===value?"selected":""}>${v}</option>`).join("");
  return `<div class="grid2"><label>Input format<select id="format" ${record?"disabled":""}>
  ${options({native:"SignalTrial JSON",csv:"Incident CSV",otlp:"OpenTelemetry logs · JSONL"},source)}</select></label>
  <label>Exact search<select id="profile" ${record?"disabled":""}>
  ${options({standard:"Standard · 12 signals / 100 records",indexed:"Indexed · 16 signals / 256 records"},profile)}</select></label></div>
  <div id="sourceFiles">${pickers(source)}</div>
  <p class="hint">Files are read locally. Up to 2,000,000 bytes per file. Changing the format clears file selection.</p>`;
}
function pickers(source){
  const native=source==="native",csv=source==="csv";
  return `<div class="grid2"><label>${native?"Dataset · JSON":csv?"Incident export · CSV":"OTLP export · JSONL"}
  <input id="dataset" type="file" accept="${native?".json,application/json":csv?".csv,text/csv":".jsonl,.ndjson,.json"}" required><small></small></label>
  <label>${native?"Later challenge · optional JSON":"Field mapping · JSON"}
  <input id="challenge" type="file" accept=".json,application/json" ${native?"":"required"}><small></small></label></div>
  ${native?`<details><summary>Expected file format</summary><p>Each signal maps to [source, weight]. Use a unique ID, a diagnosis and one reading per signal in order.</p>
  <pre>{"signals":{"a":["gateway",2],"b":["worker",1]},
 "train":[["01","ok",0,0],["02","fault",1,1]],
 "holdout":[]}</pre><p>Supply the challenge as an array of later rows.</p></details>`:
  `<div class="tip"><b>Read-only import</b><br>Use one prepared incident per ${csv?"CSV row":"log record"}. Include the split in the export. Declare columns, types, collector groups, weights and any thresholds in a version 1 mapping. See examples/telemetry in the checkout. Never include raw logs or secrets.</div>`}`;
}
async function readCaseFile(file){
  if(!file)throw Error(errors.review_file);
  if(file.size>2000000)throw Error(errors.too_large);
  return new Promise((resolve,reject)=>{
    const reader=new FileReader();
    reader.onload=()=>resolve(reader.result.split(",")[1]);
    reader.onerror=()=>reject(Error(errors.invalid_file));
    reader.readAsDataURL(file);
  });
}
async function getFiles(){
  const obj={source:$("format").value,profile:$("profile").value};
  for(const role of ["dataset","challenge"]){
    const file=$(role).files[0]; if(!file)continue;
    const key=role==="challenge"&&obj.source!=="native"?"mapping":role;
    obj[key]=await readCaseFile(file);
  }
  return obj;
}
function upload(attach=false){
  paint("Select records",heading(attach?"Reconnect original records":"Select incident records",
    attach?"Exact file matches are required to inspect incidents. Your saved result stays unchanged.":"Use pseudonyms. Leave personal details, credentials and raw logs out of these files.",attach?0:2)+
    `<form id="${attach?"attach":"upload"}" class="panel form">${fileFields()}<div class="actions">${btn(attach?"results":"home","Back")}<button class="primary">${attach?"Check fingerprints":"Validate files"} →</button></div></form>`);
}
function mapping(){
  const demo=meta.mode==="demo";
  const fields=map.fields;
  const mapped=map.specs.length>0;
  const groups=new Set(fields.map(f=>f.group)).size;
  paint("Confirm mapping",heading("Check the data",`${h(files.source||"native")} / ${h(files.profile||"standard")} · ${fields.length} signals · ${groups} collector groups · ${map.rows.reduce((a,b)=>a+b)} incident records`,2)+
  `<form id="mapping"><div class="columns"><section class="panel"><div class="title-row"><h2>Signal order</h2>
  ${!demo?btn("replace","Replace files","link"):""}</div><p>Signals in the same collector group disappear together.</p>
  ${table("Signal order",["#","Signal","Collector","Weight"],fields.map((f,i)=>`<tr><td>${i+1}</td><th scope="row">${h(f.name)}${mapped?`<small>${h(map.specs[i].column)} · ${h(map.specs[i].type)}${map.specs[i].required?" · Required":""}</small>`:""}</th><td>${h(f.group)}</td><td>${num(f.weight)}</td></tr>`).join(""))}
  ${mapped?map.specs.filter(f=>f.type==="bucket").map(f=>`<p class="hint"><b>${h(f.name)}</b> · Cut points ${f.cuts.map(h).join(", ")}. A value equal to a cut enters the higher band.</p>`).join(""):""}</section>
  <aside class="panel form"><h2>Evidence windows</h2>
  ${windows.map((w,i)=>`<div class="window"><strong>${w}</strong><span>${map.rows[i]} records · ${map.pairs[i]?map.pairs[i]+" pairs":"No eligible pairs"}</span><small>${["Initial fit and refits","Check, repair and refit","Evaluation only"][i]}</small></div>`).join("")}
  ${map.pairs.includes(0)?'<div class="tip warn">A window has no eligible pairs. Use this run for exploration only.</div>':""}
  ${demo?'<div class="tip">Synthetic checkout incidents. The manual proposal uses a retrospective scenario grid.</div>':`${input("units","Weight unit",formValues.units)}${input("labels","Diagnosis source and reading thresholds",formValues.labels)}
  <label>Later window independence<select name="evidence">${["Unknown","Independent","Retrospective"].map(x=>`<option ${formValues.evidence===x?"selected":""}>${x}</option>`).join("")}</select></label>`}</aside></div>
  <div class="panel actionbar">${check("confirm","The column order, collector groups and sequence of windows match the source records.","required")}
  <button class="primary">Confirm mapping →</button></div></form>`);
}

function initPolicy() {
  proposal=map.fields.map((f,i)=>({keep:meta.mode!=="demo"||sample.includes(f.name),lock:!!map.specs[i]?.required,reason:""}));
}
function policy(){
  if(!proposal)initPolicy();
  const groups=[...new Set(map.fields.map(f=>f.group))];
  paint("Select signals",heading("Choose what to keep","Lock essential fields to include them in every policy. Explain why each lock matters.",3)+
  `<form id="policy"><div class="columns"><section class="panel"><div class="title-row"><h2>Retained signals</h2><div class="actions">
  ${btn("all","Keep all","link")}${btn("none","Remove optional","link")}</div></div>
  ${groups.map(g=>`<fieldset><legend>${h(g)}</legend>${map.fields.map((f,i)=>f.group!==g?"":`<div class="choice">
  ${check("k"+i,h(f.name),proposal[i].keep?"checked":"")}<span>${num(f.weight)} units</span>
  ${check("l"+i,"Required <span class=sr>for "+h(f.name)+"</span>",proposal[i].lock?"checked":"")}
  <label id="reason${i}" class="reason">Reason for requiring ${h(f.name)}<input id="r${i}" maxlength="160" value="${h(proposal[i].reason)}"></label></div>`).join("")}</fieldset>`).join("")}</section>
  <aside class="panel form sticky"><div class="kicker">Your proposal</div><div id="totals"></div><div class="sr" id="policySummary" role="status" aria-atomic="true"></div>
  ${meta.mode==="demo"?"<p>Synthetic proposal · retrospective comparison</p>":input("origin","Source of the proposal",formValues.origin)}
  <label>Maximum weight · optional<input id="limit" aria-describedby="weight-help" inputmode="numeric" pattern="[0-9]+" maxlength="128" placeholder="No ceiling" value="${h(formValues.limit)}"></label>
  <small id="weight-help">Compare each policy with this ceiling. A lower weight never clears a failed replay.</small>
  ${check("explore","Explore without a manual proposal",formValues.explore?"checked":"")}
  ${protocolForm()}
  <details><summary>How fitting works</summary><p>The refits target zero, one or two lost sources. Every audit checks no loss and one lost source. Weights are separate from pricing.</p></details>
  <button class="primary" id="run">Run comparison →</button>${btn("mapping","Back to mapping","link")}</aside></div></form>`);
  updatePolicy();
}
function updatePolicy() {
  const removed=[], kept=[], explore=$("explore").checked;
  proposal.forEach((p,i)=>{
    const mandatory=!!map.specs[i]?.required;
    $("l"+i).disabled=mandatory;
    if(mandatory)$("l"+i).checked=true;
    p.lock=$("l"+i).checked;
    if(p.lock)$("k"+i).checked=true;
    $("k"+i).disabled=p.lock||explore;
    p.keep=$("k"+i).checked;
    $("reason"+i).hidden=!p.lock; $("r"+i).required=p.lock; p.reason=$("r"+i).value.trim();
    (p.keep?kept:removed).push(map.fields[i]);
  });
  const origin=$("policy").elements.origin;
  if(origin){origin.disabled=explore;formValues.origin=origin.value;}
  updateProtocol(explore);
  formValues.explore=explore;
  formValues.limit=$("limit").value;
  const cap=/^[0-9]+$/.test(formValues.limit)?BigInt(formValues.limit):null;
  $("run").disabled=!explore&&!kept.length;
  const summary=explore?"Exploring without a manual proposal.":kept.length?
    `${kept.length} signals, ${num(sum(kept))} units. ${cap===null?"":sum(kept)>cap?"Over limit.":"Within limit."}`:
    "Keep at least one signal before running.";
  if($("policySummary").textContent!==summary)$("policySummary").textContent=summary;
  $("totals").innerHTML=explore?"<h2>No manual proposal</h2><p>Compare the full collection and fitted alternatives with all locks applied.</p>":
    `<div class="big">${num(sum(kept))}<small> / ${num(sum(map.fields))} units</small></div>
    <meter min="0" max="${map.fields.length}" value="${kept.length}" aria-label="Retained count"></meter><p>${kept.length} of ${map.fields.length} signals retained</p>
    ${cap===null?"":`<p>${sum(kept)>cap?"Over limit by "+num(sum(kept)-cap):"Within limit · "+num(cap-sum(kept))+" units left"}</p>`}
    <p><b>Removed</b><br>${removed.map(f=>h(f.name)).join(", ")||"None"}</p>${kept.length?"":"<strong>Keep at least one signal.</strong>"}`;
}
async function run() {
  updatePolicy();
  if(meta.mode==="local"){
    delete files.review_set;
    if(formValues.protocol)files.review_set=await readCaseFile($("reviewSet").files[0]);
  }
  const reasons=Object.fromEntries(proposal.flatMap((p,i)=>p.lock?[[map.fields[i].name,p.reason]]:[]));
  const manual=formValues.explore?null:map.fields.filter((f,i)=>proposal[i].keep).map(f=>f.name);
  const body={...ref(),...files,...formValues,confirmed:true,inputs:map.inputs,manual,reasons};
  paint("Running",heading("Comparing policies","Validating selections, fitting candidates and verifying the replay.",3)+
    `<section class="panel form"><progress aria-label="Comparison in progress"></progress><p id="progress" role="status">Checking all eligible incident pairs. Only verified results are saved.</p>${btn("cancel","Cancel run","soft",'id="cancel"')}</section>`);
  announce("Running comparison");
  try{
    const value=await api("run",body);
    if(meta?.scope!==body.scope)return;
    record=value; results(); announce("Comparison verified and saved");
  } catch(e){if(meta?.scope===body.scope)policy();throw e;}
}
function policyName(p){return p.id==="manual"?(meta.mode==="demo"?"Manual · demo":"Your proposal"):p.title;}
function fieldsOf(p){return p.fields.map(i=>map?map.fields[i-1].name:"#"+i);}
function results() {
  const r=record.receipt, a=r.analysis, b=a.policies[0], m=a.policies.find(p=>p.id==="manual");
  const capped=r.max_weight!=null;
  const pinned=m?2:1, alternatives=a.policies.slice(pinned);
  const rank={"Review only":0,"Incomplete":1,"Blocked":2};
  alternatives.sort((x,y)=>(ordering==="status"?rank[x.status]-rank[y.status]:0)||
    Number(BigInt(x.cost)-BigInt(y.cost))||x.fields.length-y.fields.length||x.title.localeCompare(y.title));
  const title=m?"Policy comparison":"Exploratory comparison";
  const firstConflict=a.policies.find(p=>p.id==="repair" && p.status==="Blocked") || a.policies.find(p=>p.status==="Blocked");
  const missing=a.coverage.flatMap((v,i)=>v?[]:[i]).join(", ");
  const attached=!!map;
  paint(title,heading(title,`Saved ${h(when(r.created))} · Run ${r.run.slice(0,8)} · ${a.tried.toLocaleString()} subsets checked · ${h(record.declaration.source||"native")} / ${h(r.profile||"standard")}`,4)+
  `<div class="cards metrics">
  <article><div class="kicker">Full collection</div><div class="big">${num(b.cost)} <small>units</small></div>${badge(b.status)}</article>
  <article><div class="kicker">Manual proposal</div>${m?`<div class="big">${num(m.cost)} <small>units</small></div>${badge(m.status)}`:'<p class="metric-value">No proposal</p>'}</article>
  <article><div class="kicker">Evidence</div><p class="metric-value">${h(record.declaration.evidence)}</p><p>${a.rows.join(" / ")} records · train / holdout / later</p></article></div>
  <div class="tip ${b.status==="Blocked"?"warn":""}">${b.status==="Blocked"?"Full collection already has conflicts. Review the source mapping. ":""}${meta.mode==="demo"?"The demo selection uses synthetic scenarios. ":""}Passing these examples never authorizes a production change. Weights are not invoices.</div>
  ${!attached?`<div class="tip warn">${record.compatible?"This summary uses field numbers. Reconnect matching files for names and conflict details.":"The analysis build changed. Start a fresh assessment to inspect evidence."} ${record.compatible?btn("reconnect","Reconnect files","link"):""}</div>`:""}
  <section class="panel"><div class="title-row"><h2>Failed pairs / eligible pairs</h2>
  <label class="inline">Sort alternatives<select id="order"><option value="status">Status, then weight</option><option value="cost" ${ordering==="cost"?"selected":""}>Weight</option></select></label></div>
  <p>One source outage · Each pair counts once. Pairs can share incidents.</p>
  ${capped?`<p><b>Weight ceiling · ${num(r.max_weight)} units</b> · All policies remain visible. A positive balance is unused capacity.</p>`:""}
  ${table("Policy comparison",["Policy","Units","Δ units",...(capped?["Weight limit"]:[]),"Training","Holdout","Challenge","Outcome","Evidence"],
    [...a.policies.slice(0,pinned),...alternatives].map(p=>`<tr class="${["baseline","manual"].includes(p.id)?"pinned":""}"><th scope="row">
    <details><summary>${h(policyName(p))}</summary><div class="sub">Fit · ${h(p.fit)}${p.target===null?"":" · Target "+p.target+" lost"}<br>Retained · ${fieldsOf(p).map(h).join(", ")}
    ${p.id==="manual"?"<br>Origin · "+h(record.declaration.origin):""}<br>
    ${p.audits.map((v,i)=>`${windows[i]} · ${v.new} new, ${v.inherited} inherited`).join("<br>")}</div></details></th>
    <td>${num(p.cost)}</td><td>${num(BigInt(p.cost)-BigInt(b.cost))}</td>
    ${capped?`<td>${p.within_limit?"Within · "+num(p.headroom)+" left":"Over by "+num(-BigInt(p.headroom))}</td>`:""}
    ${p.audits.map(v=>`<td class="${v.failures?"red":""}">${v.checked?v.failures+" / "+v.checked:"No eligible pairs"}</td>`).join("")}
    <td>${badge(p.status)}</td><td>${p.status==="Blocked"&&attached?btn("inspect","Inspect →","link",`data-id="${p.id}" aria-label="Inspect ${h(policyName(p))}"`):"—"}</td></tr>`).join(""))}
  <p class="hint">Feasible refits for 0 / 1 / 2 lost sources · ${a.coverage.join(" / ")}. ${missing?"No feasible set for targets "+missing+".":""} Required · ${r.required.map(i=>h(map?.fields[i-1].name||"#"+i)).join(", ")||"None"}.</p>
  <div class="actions">${firstConflict&&attached?btn("inspect","Trace a conflict →","soft",`data-id="${firstConflict.id}"`):""}
  ${btn("billing","Check billing")}${btn("review","Review decision")}${btn("export","Export report ↓","primary")}</div></section>
  ${validationPanel(attached)}
  <section class="panel"><div class="title-row"><h2>Assessment record</h2>${badge(record.decision||"Review pending")}</div>
  <p>Billing · ${record.billing.length?"Revision "+record.billing.length+" · "+h(record.billing.at(-1).state):"Unmodeled"} ${record.billing.length&&!record.decision?"· Review the latest assumptions.":""}</p>
  <details><summary>Scope, provenance and previous decisions</summary>
  <p>Owner · ${h(meta.context.owner)}<br>Purpose · ${h(meta.context.purpose)}<br>Baseline · ${h(meta.context.baseline)}<br>Labels · ${h(record.declaration.labels)}<br>Unit · ${h(record.declaration.units)}<br>Engine · ${r.engine} · API v${r.version}<br>Input fingerprints · ${r.inputs.map(s=>s||"None").join(" / ")}</p>
  ${Object.entries(record.declaration.reasons).map(([i,s])=>`<p>Lock #${i} · ${h(s)}</p>`).join("")}
  ${record.reviews.map(v=>`<p>Revision ${v.revision} · Billing ${v.billing_revision||"none"} · ${h(v.owner)} · ${h(when(v.created))} · ${h(v.decision)}<br>${h(v.reason)}</p>`).join("")}</details>
  <div class="actions">${attached?btn("revise","Revise in new run"):""}${btn("history","History","link")}${btn("manage","Manage access","danger")}</div></section>`);
  historyMode=meta.mode;
  if(previous){const el=main.querySelector('button[data-id="'+previous+'"]');if(el)el.focus();previous="";}
}
function conflicts(){
  const total=focused.audits.reduce((n,x)=>n+x.failures,0);
  paint("Conflict detail",heading(h(policyName(focused)),`${examples.length} of ${total} conflicts shown · Up to five per window, new conflicts first.`)+
  `<div class="actions">${btn("results","← Back to results","link")}</div>
  <div class="columns reverse"><aside class="panel form"><h2>Conflicts</h2>
  <label>Window<select id="win"><option>All windows</option>${windows.map(w=>`<option>${w}</option>`).join("")}</select></label>
  <label>Compared with full collection<select id="kind"><option>All conflicts</option><option>New</option><option>Inherited</option></select></label>
  <label>Incident alias<input id="alias" type="search" placeholder="Filter pairs"></label><p class="sr" role="status" id="pairSummary"></p><div id="pairs"></div></aside>
  <section class="panel" id="detail" aria-labelledby="detailHeading"></section></div>`);
  filterPairs();
}
function filterPairs(){
  const q=$("alias").value.trim().toLowerCase();
  const shown=examples.map((e,i)=>i).filter(i=>{
    const x=examples[i];
    return (!$("win").selectedIndex||$("win").value===x.window)&&(!$("kind").selectedIndex||$("kind").value===x.kind)&&x.pair.some(a=>a.toLowerCase().includes(q));
  });
  $("pairs").innerHTML=shown.map(i=>btn("pair",`<strong>${examples[i].pair.map(h).join(" / ")}</strong><br>${examples[i].window} · ${examples[i].kind}`,"pair",`data-index="${i}"`)).join("");
  showPair(shown.find(i=>examples[i].kind==="New")??shown[0]);
}
function showPair(i){
  const x=examples[i];
  document.querySelectorAll(".pair").forEach(b=>b.setAttribute("aria-pressed",String(+b.dataset.index===i)));
  if(!x){
    $("detail").innerHTML='<h2 id="detailHeading">No matching examples</h2><p>Clear a filter to see other conflicts.</p>';
    $("pairSummary").textContent="No matching examples. Clear a filter to see other conflicts.";return;
  }
  $("pairSummary").textContent=`${$("pairs").childElementCount} matching examples. Showing ${x.pair.join(" and ")}. ${x.outage?"Lost source "+x.outage:"Already identical"}.`;
  const clues=x.signals.filter(s=>s.kept&&s.differs);
  const extra=x.signals.filter(s=>!s.kept&&s.differs&&!s.lost);
  $("detail").innerHTML=`<div class="kicker">${x.window} · ${x.kind} conflict</div><h2 id="detailHeading">${x.pair.map(h).join(" / ")}</h2>
  <div class="tip warn">${x.outage?`<b>Lost source · ${h(x.outage)}</b><br>${clues.map(s=>h(s.name)).join(", ")} separated these incidents. Without that collector, every remaining signal matches.`:"The retained readings already match before any outage."}</div>
  ${table("Incident readings",["Signal",...x.pair.map((a,j)=>h(a)+" · "+h(x.diagnoses[j])),"Effect"],
    x.signals.map(s=>`<tr class="${s.kept&&s.lost&&s.differs?"lost":""}"><th scope="row">${h(s.name)}<small>${h(s.group)}</small></th>
    ${s.values.map((v,j)=>`<td>${h(v)}<small>${s.types[j]}${s.clipped?" · preview":""}</small></td>`).join("")}
    <td>${!s.kept?"Excluded":s.lost?s.differs?"Lost difference":"Lost with source":"Retained"}</td></tr>`).join(""))}
  <h3>Compare to full collection</h3><p>${extra.length?`Surviving differences · ${extra.map(s=>h(s.name)).join(", ")}. These distinguish this pair under this outage.`:"No additional difference survives this scenario."}</p>
  <p>${x.kind==="New"?"This failure was introduced by the cut.":"Full collection also fails for this pair."}</p>
  ${btn("results","Back to results") }`;
}

function review(){
  modal("Record a decision",`<form id="review" class="form"><p>Owner · ${h(meta.context.owner)}. ${record.can_investigate?"The recorded evidence permits further investigation only. Identity and inputs are operator-attested.":"Further investigation needs independent evidence, a passing exercise, resolved dependencies and positive confirmed proposal economics."}</p>
  <p>Applies to billing revision ${record.billing.length||"none"}. Model outputs cannot establish realized savings.</p>
  <label>Disposition<select name="decision"><option>Needs evidence</option><option>Retain baseline</option>${record.can_investigate?"<option>Investigate further</option>":""}</select></label>
  <label>Reason or next evidence needed<input name="reason" maxlength="400" required></label>
  <p>Saved as a new revision. This never changes production.</p>
  <div class="actions">${btn("close","Cancel")}<button class="primary">Save decision</button></div></form>`);
}
function exportModal(){
  modal("Export report",`<form id="export" class="form">
  <p>${h(meta.context.service)} · ${meta.mode==="demo"?"Synthetic example":"Local records"} · Run ${record.receipt.run.slice(0,8)}</p>
  <div class="tip"><b>Summary</b><br>All policy weights, field numbers, evidence status, pair counts, latest disposition and input fingerprints. No readings, incident aliases or private notes.</div>
  ${record.validation?check("shareScores","I approve sharing aggregate exercise results, thresholds, timings and dependency checks with this audience."):""}
  ${record.billing.length?check("shareTerms","I approve sharing the latest billing scenario with this audience, including amounts and contract rates where modeled. Private references and earlier scenarios stay local."):""}
  ${map?check("detailExport","Include incident aliases and outage examples in a detailed report."):"<p>Reconnect the original files to allow detailed export.</p>"}
  <div id="permission" hidden>${check("approved","I confirm that the permitted audience may see these incident aliases. Only share with "+h(meta.context.audience)+".")}</div>
  <p>Destination · Browser downloads. The ZIP contains report.html, report.json and manifest.json with file checksums. Manage downloaded copies separately before ${h(when(meta.expires))}.</p>
  <div class="actions">${btn("close","Cancel")}<button class="primary">Download ZIP ↓</button></div></form>`);
}
async function timeline(mode=historyMode){
  reset(); historyMode=mode;
  const result=await api("history",{mode});
  rows=result.rows;
  const items=rows.map((r,i)=>`<article class="row">
    ${check("compare"+i,"Compare <span class=sr>"+h(r.service)+" "+h(r.run.slice(0,8))+"</span>","class='compare'")}
    <div><button class="link" aria-label="${h(r.service)} · Open run ${r.run.slice(0,8)}" data-do="open" data-index="${i}">${h(r.service)} →</button><small>${r.run.slice(0,8)} · ${h(when(r.created))} · ${h(r.source)} / ${h(r.profile)}</small></div>
    <div>${badge(r.status)}<small>${r.manual?"Proposal":"Baseline"} · ${num(r.cost)} units</small></div>
    <div>${h(r.decision||"Review pending")}<small>${r.inputs[0].slice(0,10)} · ${r.compatible?"Matching code":"Build changed"}</small></div>
    ${btn("manage","Manage","link",`data-index="${i}" aria-label="Manage ${h(r.service)} run ${r.run.slice(0,8)}"`)}</article>`).join("");
  paint("History",`<div class="heading"><div class="kicker">Local ledger</div><h1>Assessment history</h1><p>Reopen a saved result or compare two runs. Original incident records stay outside the ledger.</p></div>
  <div class="title-row"><div class="actions">${["demo","local"].map(m=>btn(m+"History",m==="demo"?"Synthetic examples":"Local records",mode===m?"primary":"soft",`aria-pressed="${mode===m}"`)).join("")}</div>
  ${btn("home","New assessment →","link")}</div><div id="historyCompare"></div>
  <section class="panel">${items||'<h2>No saved assessments in this workspace.</h2><p>Start a comparison to create the first entry.</p>'}</section>
  ${result.cleanup.length?`<section class="panel"><h2>Expired or withdrawn</h2>
  ${result.cleanup.map(s=>btn("cleanup","Remove "+s.slice(0,8),"danger",`data-key="${s}"`)).join(" ")}</section>`:""}`,true);
  if(rows.length)watchdog(rows.map(r=>r.expires).sort()[0]);
}
function compare(){
  const selected=rows.filter((r,i)=>$("compare"+i).checked);
  announce(selected.length===2?"Comparison is ready above the history list.":selected.length===1?"One run selected. Choose a second run.":"Selection cleared.");
  rows.forEach((r,i)=>{$("compare"+i).disabled=selected.length===2&&!$("compare"+i).checked;});
  if(selected.length!==2){$("historyCompare").textContent="";return;}
  const [a,b]=selected;
  const same=(k)=>JSON.stringify(a[k])===JSON.stringify(b[k]);
  $("historyCompare").innerHTML=`<section class="panel"><h2>${same("inputs")?"Same input files":"Different evidence sets"}</h2>
  <p>${same("code")?"Matching engine and adapter code":"Different engine or adapter code"}. Compare the assumptions before drawing conclusions.</p>
  ${table("Compare saved runs",["Run","Input digests","Evidence","Proposal fields","Locks","Result"],selected.map(r=>`<tr><th>${r.run.slice(0,8)}</th><td>${r.inputs.map(s=>s?.slice(0,10)||"None").join(" / ")}</td><td>${r.evidence}</td><td>${r.manual?.join(", ")||"None"}</td><td>${r.required.join(", ")||"None"}</td><td>${r.status} · ${num(r.cost)}</td></tr>`).join(""))}</section>`;
}
let target;
function manage(scope,cleanup=false){
  target={scope,mode:meta?.mode||historyMode};
  modal("Manage local access",`<form id="manage" class="form"><p>Assessment <b>${scope.slice(0,8)}</b>. ${cleanup?"Access has ended.":"Withdrawing blocks future access."} Removal deletes only this scope, its saved result, exercise, billing and review revisions.</p>
  <div class="tip warn">Original files, downloaded reports and backups are separate. Removal cannot be undone.</div>
  ${input("confirm","Type "+scope.slice(0,8)+" to confirm","","autocomplete='off'")}
  <div class="actions">${btn("close","Cancel")}${cleanup?"":'<button name="action" value="withdraw" class="soft">Withdraw only</button>'}<button name="action" value="remove" class="danger">Remove assessment</button></div></form>`);
}
async function begin(mode, options={}){
  meta=await api("begin",{mode,...options});
  watchdog(meta.expires);
  if(mode==="demo"){
    files={};map=await api("preview",ref());
    formValues={units:"Synthetic units",labels:"Synthetic checkout diagnoses",origin:"Retrospective demo grid",evidence:"Retrospective"};
    mapping();
  } else upload();
}
async function leave(){
  if(meta&&!record){
    if(!confirm("Discard this unfinished assessment?"))return false;
    await api("discard",ref());
  }
  reset();return true;
}
async function openRun(i){
  const value=await api("open",{mode:historyMode,scope:rows[i].scope});
  reset(); meta=value;record=value;watchdog(meta.expires);
  if(meta.mode==="demo"&&record.compatible){
    try{files={};map=await api("attach",ref());}catch{map=null;record.compatible=false;}
  }
  results();
}
async function revise(){
  const old=record;
  if(meta.mode==="local"){reset();scope();return;}
  const before=map;
  reset();await begin("demo");
  if(JSON.stringify(before.inputs)===JSON.stringify(map.inputs)){
    proposal=map.fields.map((f,i)=>({keep:old.receipt.manual?.includes(i+1)??true,lock:old.receipt.required.includes(i+1),
      reason:old.declaration.reasons[i+1]||""}));
    formValues.explore=old.receipt.manual===null;
    formValues.limit=old.receipt.max_weight??"";
  }
}
async function click(b) {
  switch(b.dataset.do) {
    case "home": if(await leave())home(); break;
    case "history": if(await leave())await timeline();break;
    case "local": reset();scope();break;
    case "sample": reset();await begin("demo");break;
    case "replace": files=map=proposal=null;formValues={};upload();break;
    case "mapping": updatePolicy();mapping();break;
    case "all": case "none":
      proposal.forEach((p,i)=>{$("k"+i).checked=b.dataset.do==="all";});updatePolicy();break;
    case "inspect": {
      const id=b.dataset.id;
      focused=record.receipt.analysis.policies.find(p=>p.id===id);
      examples=await api("inspect",{...ref(),...files,policy:id});
      previous=id;conflicts();break;
    }
    case "pair": showPair(+b.dataset.index);break;
    case "exercise": await beginExercise();break;
    case "startRound": showCase();break;
    case "quitExercise": sessionTest=null;results();break;
    case "results": results();break;
    case "review": review();break;
    case "export": exportModal();break;
    case "close": dialog.close();break;
    case "demoHistory":await timeline("demo");break;
    case "localHistory":await timeline("local");break;
    case "open": await openRun(+b.dataset.index);break;
    case "reconnect": upload(true);break;
    case "revise":await revise();break;
    case "manage":manage(meta?.scope||rows[+b.dataset.index].scope);break;
    case "cleanup":manage(b.dataset.key,true);break;
    default:await commerceClick(b);
  }
}
async function submit(form, button){
  const data=Object.fromEntries(new FormData(form));
  switch(form.id){
    case "scope":
      data.expires=new Date(data.expires).toISOString();data.authorized=$("authorized").checked;
      await begin("local",data);break;
    case "upload":case "attach":{
      const chosen=await getFiles();
      map=await api(form.id==="upload"?"preview":"attach",{...ref(),...chosen});
      files=chosen;
      if(form.id==="attach")results();else mapping();
      break;
    }
    case "mapping":formValues={...formValues,...data};policy();break;
    case "policy":await run();break;
    case "diagnose": answerCase(data.choice);break;
    case "score": await submitExercise();break;
    case "review":
      record=await api("review",{...ref(),...data,revision:record.reviews.length,billing_revision:record.billing.length});
      dialog.close();results();announce("Decision saved");break;
    case "export":{
      const detail=!!$("detailExport")?.checked;
      const share=!!$("shareTerms")?.checked;
      const scores=!!$("shareScores")?.checked;
      const blob=await api("export",{...ref(),include_scores:scores,scores_approved:scores,include_billing:share,finance_approved:share,...(detail?files:{}),detail,authorized:$("approved").checked,revision:record.reviews.length,billing_revision:record.billing.length});
      if(!record||Date.now()>=Date.parse(meta.expires))throw Error(errors.access_ended);
      const a=document.createElement("a");
      const url=URL.createObjectURL(blob);
      a.href=url;a.download=`SignalTrial-${record.receipt.run.slice(0,8)}-${detail?"detail":"summary"}-${Date.now()}.zip`;
      document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
      dialog.close();alertUser("Report prepared. Check your browser downloads for "+a.download+".");break;
    }
    case "manage":
      await api(button.value,{...target,confirm:data.confirm});
      dialog.close();await timeline(target.mode);break;
    default:await commerceSubmit(form,data);
  }
}
async function perform(fn){
  if(busy)return;
  busy=true;$("notice").hidden=true;
  if($("modalError"))$("modalError").hidden=true;
  try{await fn();}
  catch(e){if(e.code==="access_ended"){reset();home();}alertUser(e.message);}
  finally{busy=false;}
}
document.addEventListener("click",async e=>{
  const b=e.target.closest("button[data-do]");if(!b)return;
  if(b.dataset.do==="cancel"){
    b.disabled=true;
    try{
      const res=await api("cancel",ref());
      if(!res.cancelled && $("cancel"))$("cancel").disabled=false;
      if($("progress"))$("progress").textContent=res.cancelled?"Stopping comparison…":"Finishing save. Check History before retrying.";
    }catch(err){alertUser(err.message);}
  }else perform(()=>click(b));
});
// Keep native validation and focus. Retain each correction next to its control.
let feedbackNumber=0;
document.addEventListener("invalid",e=>{
  const field=e.target, label=field.closest("label");
  if(!label)return;
  field.setAttribute("aria-invalid","true");
  let message=label.querySelector(".field-error");
  if(!message){
    message=document.createElement("small");
    message.className="field-error";
    message.id="field-error-"+(++feedbackNumber);
    field.setAttribute("aria-describedby",[(field.getAttribute("aria-describedby")||""),message.id].filter(Boolean).join(" "));
    label.append(message);
  }
  message.textContent=field.validationMessage;
},true);
document.addEventListener("submit",e=>{e.preventDefault();perform(()=>submit(e.target,e.submitter));});
document.addEventListener("input",e=>{
  if(e.target.hasAttribute("aria-invalid")){
    e.target.removeAttribute("aria-invalid");
    const feedback=e.target.closest("label")?.querySelector(".field-error");
    if(feedback){
      const ids=(e.target.getAttribute("aria-describedby")||"").split(" ").filter(id=>id&&id!==feedback.id);
      if(ids.length)e.target.setAttribute("aria-describedby",ids.join(" "));
      else e.target.removeAttribute("aria-describedby");
      feedback.remove();
    }
  }
  if(e.target.closest("#policy"))updatePolicy();
  if(e.target.id==="alias")filterPairs();
});
document.addEventListener("change",e=>{
  if(e.target.id==="format")$("sourceFiles").innerHTML=pickers(e.target.value);
  if(e.target.type==="file")e.target.nextElementSibling.textContent=e.target.files[0]?num(e.target.files[0].size)+" bytes":"";
  if(e.target.id==="order"){ordering=e.target.value;results();$("order").focus();}
  if(["win","kind"].includes(e.target.id))filterPairs();
  if(e.target.classList.contains("compare"))compare();
  if(e.target.id==="detailExport"){
    $("permission").hidden=!e.target.checked;$("approved").checked=false;$("approved").required=e.target.checked;
  }
});
// The previous close event can arrive after a new milestone has opened.
dialog.addEventListener("close",()=>{if(!dialog.open)dialog.replaceChildren();});
document.addEventListener("visibilitychange",()=>{
  if(!document.hidden&&meta?.expires&&Date.now()>=Date.parse(meta.expires))watchdog(meta.expires);
});
async function checkActive(){
  if(!meta || busy || document.hidden)return;
  const key=meta.scope;
  try{await api("active",ref());}
  catch(e){
    if(meta?.scope===key){reset();home();alertUser(e.message);}
  }
}
setInterval(checkActive,5000);
window.addEventListener("focus",checkActive);
perform(async()=>{directory=(await api("info")).directory;home();});
