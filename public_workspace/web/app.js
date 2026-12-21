import {windows,parseCSV,replay,fit,bill,report} from './model.js';
import sample from './sample.js';

const $=id=>document.getElementById(id);
const el=(tag,content,cls)=>{
  const node=document.createElement(tag);
  if(content!==undefined)node.textContent=content;
  if(cls)node.className=cls;
  return node;
};
function icon(name){
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  const use=document.createElementNS(svg.namespaceURI,'use');
  use.setAttribute('href','#i-'+name);svg.setAttribute('aria-hidden','true');svg.classList.add('ico');svg.append(use);
  return svg;
}
const presets=[[255,'Full set'],[65,'Initial cut'],[99,'Additive repair'],[212,'Grid selection']];
let data,custom,mask,locked,pinned,current,options,fields;
function initialize(d,isFile){
  data=d;custom=isFile;locked=0;pinned=null;
  $('dataset').textContent=custom?'Imported · synthetic CSV':'Synthetic sample';
  $('headline').textContent=custom?'CSV replay':'Checkout replay';
  $('sub').textContent=data.rows.length+' incidents · '+data.fields.length+' signal'+(data.fields.length===1?'':'s')+' · '+data.groups.size+' collector'+(data.groups.size===1?'':'s');
  options=custom?[[data.full,'Full set']]:presets;
  $('presets').replaceChildren(...options.map(([m,name])=>{
    const b=el('button',name);b.onclick=()=>select(m|locked,(locked&~m)?'Locked signals were added to this preset.':'');return b;
  }));
  fields=data.fields.map(({name,source,weight},i)=>{
    const bit=1<<i;
    const box=el('input');box.type='checkbox';box.id='field-'+i;box.setAttribute('aria-label',name.replaceAll('_',' ')+' from '+source+' weight '+weight);
    const label=el('label');label.append(box,el('span',name.replaceAll('_',' ')));
    const lock=el('button',undefined,'lock');lock.setAttribute('aria-label','Lock '+name.replaceAll('_',' '));
    lock.onclick=()=>{locked^=bit;select(mask|locked,name+' '+(locked&bit?'locked and retained.':'unlocked.'))};
    box.onchange=()=>{const next=mask^bit;if(!next){box.checked=true;$('notice').textContent='Keep one signal selected. Choose another before removing this one.';return}select(next)};
    const row=el('div',undefined,'field'),sourceLabel=el('span',source,'source c'+([...data.groups.keys()].indexOf(source)%5));
    row.append(label,sourceLabel,el('span',weight),lock);
    return {row,box,lock,bit};
  });
  $('signals').replaceChildren(...fields.map(f=>f.row));
  select(custom?data.full:99,custom?'CSV loaded in this tab.':'');
}
function select(next,note=''){
  mask=next;current=replay(data,mask);
  $('notice').textContent=note;
  fields.forEach(({box,lock,bit})=>{
    box.checked=Boolean(mask&bit);box.disabled=Boolean(locked&bit);
    lock.setAttribute('aria-pressed',String(box.disabled));lock.title=box.disabled?'Unlock signal':'Keep signal during search';
    lock.replaceChildren(icon(box.disabled?'lock':'unlock'));
  });
  [...$('presets').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(options[i][0]===mask)));
  const title=options.find(([m])=>m===mask)?.[1]||'Custom selection';
  const n=current.conflicts.length;
  $('policy').textContent=title;
  $('verdict').textContent=n?'Blocked':'Review only';$('verdict').classList.toggle('safe',!n);
  const metric=(id,v,total)=>$(id).replaceChildren(String(v),el('small',' / '+total));
  metric('weight',current.cost,data.total);metric('conflicts',n,data.pairs.length);metric('kept',fields.filter(f=>f.box.checked).length,fields.length);
  $('live').textContent=title+'. Weight '+current.cost+'. '+n+' of '+data.pairs.length+' pairs in conflict. '+$('verdict').textContent;
  $('windows').replaceChildren(...current.scores.map(([total,failed],i)=>{
    const row=el('div',undefined,'window'),track=el('div',undefined,'track');track.setAttribute('aria-hidden','true');
    if(total>36)track.classList.add('grouped');const size=Math.min(36,total), count=failed?Math.ceil(failed*size/total):0;
    for(let j=0;j<size;j++)track.append(el('i',undefined,j>=size-count?'loss':'pass'));
    const stats=el('span',failed+' / '+total,failed?'warn':'');stats.append(el('span',' conflicts','sr'));
    row.append(el('span',windows[i]),track,stats);return row;
  }));
  document.querySelector('.legend span').textContent=current.scores.some(([total])=>total>36)?'Grouped by outcome':'Each block is a pair';
  showPin();inspect();
}
function showPin(){
  $('pin').replaceChildren(icon('pin'),pinned?'Clear comparison':'Pin comparison');
  $('pinned').hidden=!pinned;
  if(!pinned)return;
  const delta=n=>(n>0?'+':'')+n;
  $('pinned').textContent='Pinned · '+pinned.cost+' weight · '+pinned.conflicts.length+' conflicts. Current change · '+delta(current.cost-pinned.cost)+' weight · '+delta(current.conflicts.length-pinned.conflicts.length)+' conflicts.';
}
$('pin').onclick=()=>{pinned=pinned?null:current;showPin();$('notice').textContent=pinned?'Comparison pinned. Change your selection to compare.':'Comparison cleared.'};
$('reset').onclick=()=>{locked=0;pinned=null;select(custom?data.full:99,'Selection, locks and comparison reset.')};
$('fit').onclick=()=>{
  const best=fit(data,locked);
  if(best===null){$('notice').textContent='Even the full set has training or holdout conflicts. Selection unchanged.';return}
  select(best,'Lowest fitting weight found. Check the later challenge before drawing conclusions.');
};
function inspect(){
  const failures=current.conflicts;
  $('position').textContent=failures.length?failures.length+' '+(failures.length===1?'pair':'pairs'):'';
  $('pairs').replaceChildren();$('detail').replaceChildren();
  if(!failures.length){
    $('detail').append(el('h3','No conflicts observed'),el('p','All tested pairs remain distinct after one collector fails. Check independent incidents and operational requirements before making changes.'));
    return;
  }
  const picker=el('select');picker.setAttribute('aria-label','Conflicting cases');
  failures.forEach(({a,b,phase},i)=>picker.append(new Option(windows[phase]+' · '+a[0]+' vs '+b[0],i)));
  $('pairs').append(picker);
  const update=()=>{
    const {a,b,diff,lost}=failures[Number(picker.value)];
    const table=el('table'),caption=el('caption','Signals that distinguish these cases','sr');table.append(caption);
    const head=table.createTHead().insertRow();
    for(const label of ['Signal',a[0]+' · '+a[1],b[0]+' · '+b[1],'Policy']){const th=el('th',label);th.scope='col';head.append(th)}
    const body=table.createTBody();
    data.fields.forEach(({name},i)=>{
      if(!(diff&(1<<i)))return;
      const tr=body.insertRow(),th=el('th',name.replaceAll('_',' '));th.scope='row';
      tr.append(th,el('td',a[i+2]),el('td',b[i+2]),el('td',mask&(1<<i)?'Lost':'Omitted',mask&(1<<i)?'lost':''));
    });
    $('detail').replaceChildren(el('p',lost?'Losing '+lost+' hides every retained difference.':'These cases already look identical with the retained signals.'));
    $('detail').append(diff?table:el('p','No available signal distinguishes these cases.'));
  };
  picker.onchange=update;update();
}
$('export').onclick=()=>{
  let output=report(data,current,$('headline').textContent+' | '+$('policy').textContent);
  if(pinned)output+='\n\n'+report(data,pinned,'Pinned comparison');
  const url=URL.createObjectURL(new Blob([output+'\n'],{type:'text/plain;charset=utf-8'}));
  const a=el('a');a.href=url;a.download='signaltrial-replay.txt';document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
  $('notice').textContent='Report prepared. Check your browser downloads.';
};
const dialog=$('fileDialog');let generation=0;
$('import').onclick=()=>{$('fileError').textContent='';$('fileForm').reset();dialog.showModal()};
$('close').onclick=$('format').onclick=()=>dialog.close();
dialog.addEventListener('close',()=>generation++);
$('sample').onclick=()=>{dialog.close();initialize(parseCSV(sample),false);$('headline').focus()};
$('file').onchange=()=>{generation++;$('fileError').textContent=''};
$('fileForm').onsubmit=async e=>{
  e.preventDefault();
  const file=$('file').files[0],request=++generation;
  try{
    if(!file||!file.name.toLowerCase().endsWith('.csv')||file.size>200000)throw Error('Select a .csv file up to 200 KB.');
    const text=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());
    if(!dialog.open||request!==generation)return;
    const parsed=parseCSV(text);dialog.close();initialize(parsed,true);$('headline').focus();
  }catch(error){if(request===generation)$('fileError').textContent=error instanceof TypeError?'Save your CSV as UTF-8.':error.message}
};
const terms=[
  ['baseline','Current units',100],['candidate','Proposed units',73],['fixed','Fixed charge (₹)',10000],['rate','Per unit (₹)',1000],
  ['minimum','Monthly minimum (₹)',90000],['setup','Setup cost (₹)',20000],['fee','Assessment fee (₹)',30000]
];
for(const [id,label,v] of terms){
  const wrap=el('label',label),input=el('input');input.name=input.id=id;input.required=true;input.inputMode='numeric';input.maxLength=7;input.pattern='0|[1-9][0-9]{0,6}';input.title='Whole number from 0 to 9999999';input.defaultValue=v;wrap.append(input);$('inputs').append(wrap);
}
const money=new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0});
function calculate(){
  try{
    const result=bill(Object.fromEntries(new FormData($('terms'))));
    $('billError').textContent='';
    $('forecast').replaceChildren(el('h2','Year-one net difference'),el('strong',money.format(result.net),'net'),
    el('p',result.net>0?'Projected reduction after one-time costs.':result.net<0?'Projected cost increase after one-time costs.':'No net difference after one-time costs.'));
    for(const [name,v] of [['Current invoice',result.before],['Proposed invoice',result.after],['Monthly difference',result.monthly],['Payback',result.payback]]){
      const line=el('div',undefined,'line');line.append(name,el('b',name==='Payback'?(v===null?'No payback':v+' months'):money.format(v)));$('forecast').append(line);
    }
    if(result.floor)$('forecast').append(el('p','The proposed invoice is at the monthly minimum. Further unit cuts alone cannot reduce it.','floor'));
  }catch(error){$('billError').textContent=error.message}
}
$('terms').oninput=()=>{$('forecast').replaceChildren(el('p','Terms changed. Calculate the difference to refresh this estimate.'))};
$('terms').onsubmit=e=>{e.preventDefault();calculate()};
$('billReset').onclick=()=>{$('terms').reset();calculate()};
function route(initial){
  const hash=location.hash.slice(1),target=['billing','guide'].includes(hash)?hash:'replay';
  document.querySelector('.skip').href='#'+target;
  for(const page of ['replay','billing','guide'])$(page).hidden=page!==target;
  document.querySelectorAll('nav a').forEach(a=>{if(a.hash==='#'+target)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  const heading=$(target).querySelector('h1');
  document.title=(target==='replay'?'Telemetry policy replay':heading.textContent)+' | SignalTrial Workspace';
  if(hash==='findings'){$('findings').focus();$('findings').scrollIntoView();return}
  if(!initial||hash){heading.focus({preventScroll:true});window.scrollTo(0,0)}
}
initialize(parseCSV(sample),false);calculate();route(true);
window.addEventListener('hashchange',()=>route(false));
