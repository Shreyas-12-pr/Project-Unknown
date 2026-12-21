// SignalTrial. One source may be lost, and every cross-diagnosis pair counts once.
export const windows=['Training','Holdout','Later challenge'];
const need=(ok,message)=>{if(!ok) throw Error(message)};
export function parseCSV(text){
  need(typeof text==='string' && text.length<=200000,'Choose a CSV under 200 KB.');
  const lines=text.replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
  need(lines.length>=5 && lines.length<=101,'Use 4 to 100 incidents plus one header row.');
  const [id,diag,split,...columns]=lines.shift().split(',');
  need(id==='id'&&diag==='diagnosis'&&split==='window','Start the header with id,diagnosis,window. Use the example template.');
  need(columns.length>=1 && columns.length<=12,'Use 1 to 12 signal columns.');
  const fields=columns.map((c,i)=>{
    const m=/^([A-Za-z][A-Za-z0-9_.-]{0,30})@([A-Za-z][A-Za-z0-9_.-]{0,30})@([1-9][0-9]{0,5})$/.exec(c);
    need(m,'Signal '+(i+1)+' needs name@collector@weight with a positive integer up to 999999.');
    return {name:m[1],source:m[2],weight:Number(m[3])};
  });
  need(new Set(fields.map(f=>f.name.toLowerCase())).size===fields.length,'Give each signal a distinct name.');
  const sets=[[],[],[]], seen=new Set();
  for(const [index,line] of lines.entries()){
    const [key,label,phase,...items]=line.split(','),i=['train','holdout','challenge'].indexOf(phase);
    const note='Row '+(index+2)+'. ';
    need(items.length===fields.length,note+'Enter one reading for every signal. No embedded commas or quotes.');
    need(i!==-1,note+'Window must be train, holdout or challenge.');
    need([key,label,...items].every(v=>/^[a-zA-Z0-9_][a-zA-Z0-9_. -]{0,47}$/.test(v)&&v===v.trim()),note+'Use short category labels, numbers or aliases. No blank cells, quoted fields or formulas.');
    need(!seen.has(key),note+'Use a unique incident ID.');seen.add(key);sets[i].push([key,label,...items]);
  }
  need(new Set(sets[0].map(a=>a[1])).size>=2,'Include two or more diagnoses in training.');
  need(sets[1].length&&sets[2].length,'Include at least one holdout and one challenge incident.');
  const rows=sets.flat(),pairs=[];
  for(let j=1;j<rows.length;j++)for(let i=0;i<j;i++){
    const a=rows[i],b=rows[j];if(a[1]===b[1])continue;
    let diff=0;for(let k=0;k<fields.length;k++)if(a[k+2]!==b[k+2])diff|=1<<k;
    pairs.push({a,b,diff,phase:j<sets[0].length?0:j<sets[0].length+sets[1].length?1:2});
  }
  const full=(1<<fields.length)-1,groups=new Map();
  fields.forEach((f,i)=>groups.set(f.source,(groups.get(f.source)||0)|(1<<i)));
  return {fields,rows,full,pairs,groups,total:cost(fields,full)};
}
const cost=(fields,mask)=>fields.reduce((sum,f,i)=>sum+((mask>>i)&1)*f.weight,0);
export function replay(data,mask){
  need(Number.isInteger(mask)&&mask>0&&mask<=data.full,'Choose at least one signal.');
  const scores=windows.map(()=>[0,0]),conflicts=[];
  for(const p of data.pairs){
    const kept=p.diff&mask;
    scores[p.phase][0]++;
    let lost=null;
    if(kept){
      const bit=31-Math.clz32(kept&-kept);
      lost=data.fields[bit].source;
      if(kept&~data.groups.get(lost))continue;
    }
    scores[p.phase][1]++;
    conflicts.push({...p,lost});
  }
  return {mask,cost:cost(data.fields,mask),scores,conflicts:conflicts.reverse()};
}
export function fit(data,lock){
  need(Number.isInteger(lock)&&lock>=0&&lock<=data.full,'Invalid lock selection.');
  // Mark every mask whose complement contains a complete set of differing fields.
  // Challenge rows are deliberately excluded from all fitting decisions.
  const covered=new Uint8Array(data.full+1);
  for(const p of data.pairs)if(p.phase<2)covered[p.diff]=1;
  for(let b=1;b<=data.full;b<<=1)for(let m=0;m<=data.full;m++)if(m&b)covered[m]|=covered[m^b];
  let best=null;
  for(let m=1;m<=data.full;m++){
    if((m&lock)!==lock)continue;
    if([...data.groups.values()].some(group=>covered[(data.full^m)|group]))continue;
    const labels=data.fields.filter((_,i)=>m&(1<<i)).map(f=>f.name);
    const w=cost(data.fields,m), key=labels.join('\0');
    if(!best||w<best.w||(w===best.w&&(labels.length<best.n||(labels.length===best.n&&key<best.key))))
      best={mask:m,w,n:labels.length,key};
  }
  return best?.mask??null;
}
export function bill(values){
  const number=k=>{
    const v=values[k];
    need(typeof v==='string'&&/^(0|[1-9]\d{0,6})$/.test(v),'Enter whole numbers from 0 to 9,999,999.');
    return Number(v);
  };
  const baseline=number('baseline'),candidate=number('candidate'),fixed=number('fixed'),rate=number('rate'),minimum=number('minimum'),setup=number('setup'),fee=number('fee');
  const before=Math.max(minimum,fixed+baseline*rate),after=Math.max(minimum,fixed+candidate*rate),monthly=before-after,net=12*monthly-setup-fee;
  const payback=monthly>0?Number((200n*BigInt(setup+fee)+BigInt(monthly))/(2n*BigInt(monthly)))/100:null;
  return {before,after,monthly,net,payback,floor:after===minimum};
}
export function report(data,result,title){
  return ['SignalTrial | Single-collector replay',title,'Synthetic inputs. No production changes are authorized.',
    'Incidents: '+data.rows.length+' | Eligible pairs: '+data.pairs.length,
    'Retained: '+data.fields.filter((_,i)=>result.mask&(1<<i)).map(f=>f.name).join(', '),
    'Weight: '+result.cost+' of '+data.total+' units. Weights are not invoice amounts.',
    'Outcome: '+(result.conflicts.length?'Blocked':'Review only'),
    ...result.scores.map(([n,f],i)=>windows[i]+': '+f+' of '+n+' pairs conflict.'),
    '', 'Conflicts by window and row position (IDs, diagnoses and readings excluded)',
    ...result.conflicts.map(p=>windows[p.phase]+' | cases '+(data.rows.indexOf(p.a)+1)+' and '+(data.rows.indexOf(p.b)+1)+' | '+(p.lost?'lost '+p.lost:'already identical')),
    result.conflicts.length?'':'No conflicts observed in this dataset.',
    'Case positions follow training, holdout, then challenge order. Review dependencies, independent incidents and billing before any change.'].join('\n');
}
