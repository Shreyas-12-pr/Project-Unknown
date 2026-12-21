"use client";
import {useState} from 'react';
import {Download, CircleAlert, CheckCircle2, RotateCcw} from 'lucide-react';
import {fields,presets,replay,selected,brief} from './replay';

export function Demo(){
  const [mask,choose]=useState(99);
  const [index,inspect]=useState(0);
  const {cost,scores,conflicts}=replay(mask);
  const ordered=[...conflicts].reverse();
  const pair=ordered[index];
  const name=presets.find(p=>p.mask===mask)?.name||"Custom selection";
  const set=(m:number)=>{choose(m);inspect(0)};
  return <section className="demo wrap" id="demo">
    <div className="eyebrow">Interactive demo · Synthetic data</div>
    <h2>Replay a checkout outage.</h2>
    <p className="intro">Choose which signals to keep. See where two different diagnoses would look identical if a collector went offline.</p>
    <div className="presets" role="group" aria-label="Signal presets">
      {presets.map(p=><button key={p.name} aria-pressed={p.mask===mask} onClick={()=>set(p.mask)}>{p.name}</button>)}
    </div>
    <div className="console">
      <div className="fields">
        <div className="row"><h3>Retained signals</h3><button className="link" onClick={()=>set(99)}><RotateCcw size={15}/>Reset</button></div>
        <div className="fieldhead"><span>Signal</span><span>Source</span><span>Units</span></div>
        {fields.map((f,i)=><label className="field" key={f.name}><span><input type="checkbox" checked={selected(mask,i)} disabled={mask===(1<<i)} onChange={()=>set(mask^(1<<i))}/>{f.name}</span><span>{f.source}</span><b>{f.cost}</b></label>)}
        <p className="hint">Signals from one source go offline together. Keep at least one signal.</p>
      </div>
      <div className="findings">
        <div className="row" role="status"><h3>{name}</h3><span className={'status '+(pair?'bad':'')}>{pair?<CircleAlert size={16}/>:<CheckCircle2 size={16}/>}{pair?'Blocked':'Review only'}</span></div>
        <div className="metrics" aria-live="polite">
          <div><span>Modeled weight</span><strong>{cost}<small> / 100 units</small></strong></div>
          <div><span>Pairs in conflict</span><strong>{conflicts.length}<small> / 63 pairs</small></strong></div>
        </div>
        <div className="scores">{scores.map(s=><div key={s.name}><span>{s.name}</span><strong className={s.failed?'rust':''}>{s.failed} / {s.checked}</strong></div>)}</div>
        {pair?<div className="example">
          <label>Inspect a conflict<select value={index} onChange={e=>inspect(+e.target.value)}>
            {ordered.map(({a,b,window},i)=><option key={i} value={i}>{a[0]} · {a[1]} vs {b[0]} · {b[1]} — {window}</option>)}
          </select></label>
          <p><b>{pair.lost?'Lost source · '+pair.lost:'Identical even with all selected sources online.'}</b> {pair.lost?'Every remaining reading matches. ':''}
            {fields.filter((f,i)=>!selected(mask,i)&&f.source!==pair.lost&&pair.a[2+i]!==pair.b[2+i]).length>0&&'The highlighted readings could help separate these incidents.'}</p>
          <details open><summary>Compare readings</summary>
            <table><thead><tr><th>Signal</th><th>{pair.a[0]}</th><th>{pair.b[0]}</th><th>State</th></tr></thead>
              <tbody>{fields.map((f,i)=>{const kept=selected(mask,i),lost=f.source===pair.lost;
                return <tr key={i} className={!lost&&!kept&&pair.a[i+2]!==pair.b[i+2]?'clue':''}>
                  <th>{f.name}</th><td>{pair.a[i+2]}</td><td>{pair.b[i+2]}</td><td>{!kept?'Omitted':lost?'Lost':'Kept'}</td></tr>})}</tbody>
            </table>
          </details>
        </div>:<div className="clear"><h3>All sample pairs stay distinct.</h3><p>Each pair differs across at least two collectors. Repeat on independent incidents and verify alert dependencies before considering a change.</p></div>}
      </div>
    </div>
    <div className="row report"><p className="hint">Synthetic, retrospective data · 13 incidents · 5 sources<br/>Each pair counts once. Weight units are separate from billing.</p>
      <a className="button dark" href={'data:text/plain;charset=utf-8,'+encodeURIComponent(brief(mask))} download="SignalTrial-synthetic-replay.txt"><Download size={17}/>Download demo report</a></div>
  </section>
}
