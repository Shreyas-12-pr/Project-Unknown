import sample from './sample.json';

export const fields = Object.entries(sample.signals).map(([key,[source,cost]])=>({
  name: key.replaceAll('_',' ').replace('http','HTTP').replace('db ', 'DB '),
  source:String(source),cost:Number(cost)
}));
export const presets = [
  {name:'Full collection',mask:255},
  {name:'Initial cut',mask:65},
  {name:'Additive repair',mask:99},
  {name:'Grid selection',mask:212}
];
export const windows = ['Training','Holdout','Later challenge'];
const rows=[...sample.train,...sample.holdout,...sample.challenge];
export const selected = (mask:number,i:number)=>Boolean(mask & (1<<i));
export function replay(mask:number) {
  if(!Number.isInteger(mask)||mask<1||mask>255) throw Error('Choose at least one signal.');
  const scores=windows.map(name=>({name,checked:0,failed:0}));
  const conflicts=[];
  for(let i=0;i<rows.length;i++){
    for(let j=i+1;j<rows.length;j++){
      const a=rows[i],b=rows[j];
      if(a[1]===b[1])continue;
      const score=scores[j<sample.train.length?0:j<sample.train.length+sample.holdout.length?1:2];
      score.checked++;
      const clues=fields.filter((f,k)=>selected(mask,k)&&a[k+2]!==b[k+2]);
      const sources=new Set(clues.map(f=>f.source));
      if(sources.size<2){
        score.failed++;
        conflicts.push({a,b,lost:clues[0]?.source??null,window:score.name});
      }
    }
  }
  const cost=fields.reduce((s,f,i)=>s+(selected(mask,i)?f.cost:0),0);
  return {cost,scores,conflicts};
}

export function brief(mask:number, result=replay(mask)) {
  const {cost,scores,conflicts}=result;
  return ['SignalTrial   /   Project UNKNOWN','SYNTHETIC CHECKOUT REPLAY',
    '13 records, 8 available signals, 5 sources. Each pair counts once.',
    'Retained: '+fields.filter((_,i)=>selected(mask,i)).map(f=>f.name).join(', '),
    'Weight: '+cost+' of 100 modeled units. These weights do not predict invoice amounts.',
    'Outcome: '+(conflicts.length?'Blocked':'Review only'),
    ...scores.map(s=>s.name+': '+s.failed+' of '+s.checked+' pairs conflict.'),
    '', 'Conflicts with no outage or one collector offline',
    ...conflicts.map(c=>c.window+' | '+c.a[0]+' ('+c.a[1]+') and '+c.b[0]+' ('+c.b[1]+') | '+
       (c.lost?'lost '+c.lost:'already identical')),
    conflicts.length?'':'None found in this sample.',
    '', 'This retrospective example cannot establish diagnostic accuracy, actual savings or safety on new incidents.',
    'Review alert dependencies, independent cases, diagnosis time and billing before any decision.',
    'No production changes are authorized.'].join('\n');
}
