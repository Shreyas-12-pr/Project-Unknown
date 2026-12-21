"use client";
import {useMemo,useState} from 'react';
import {Download, CircleAlert, CheckCircle2, RotateCcw} from 'lucide-react';
import {fields,presets,replay,selected,brief} from './replay';

export function Demo(){
  const [mask,choose]=useState(99);
  const [index,inspect]=useState(0);
  const model=useMemo(()=>{
    const result=replay(mask);
    return {...result,ordered:[...result.conflicts].reverse(),
      download:'data:text/plain;charset=utf-8,'+encodeURIComponent(brief(mask,result))};
  },[mask]);
  const {cost,scores,conflicts,ordered,download}=model;
  const pair=ordered[index];
  const name=presets.find(p=>p.mask===mask)?.name||"Custom selection";
  const set=(m:number)=>{choose(m);inspect(0)};
  const state=pair?"Blocked":"Review only";
  const clue=(i:number)=>!selected(mask,i)&&fields[i].source!==pair.lost&&pair.a[2+i]!==pair.b[2+i];
  return <section className="demo wrap" id="demo" tabIndex={-1} aria-labelledby="demo-title">
    <div className="eyebrow">Interactive demo · Synthetic data</div>
    <h2 id="demo-title">Replay a checkout outage.</h2>
    <p className="intro">Choose which signals to keep. See where two different diagnoses would look identical if a collector went offline.</p>
    <div className="presets" role="group" aria-label="Signal presets">
      {presets.map(p=><button type="button" key={p.name} aria-pressed={p.mask===mask} onClick={()=>set(p.mask)}>{p.name}</button>)}
    </div>
    <div className="console">
      <div className="fields" role="group" aria-labelledby="signals-title" aria-describedby="signal-help">
        <div className="row"><h3 id="signals-title">Retained signals</h3>
          <button type="button" className="link" aria-label="Reset to Additive repair" onClick={()=>set(99)}><RotateCcw aria-hidden="true" size={15}/>Reset</button>
        </div>
        <div className="fieldhead" aria-hidden="true"><span>Signal</span><span>Source</span><span>Units</span></div>
        {fields.map((f,i)=><label className="field" key={f.name}>
          <span><input type="checkbox" name="signal" value={f.name} checked={selected(mask,i)} disabled={mask===(1<<i)} onChange={()=>set(mask^(1<<i))}/>{f.name}</span>
          <span><span className="sr-only">Source </span>{f.source}</span><b>{f.cost}<span className="sr-only"> units</span></b>
        </label>)}
        <p className="hint" id="signal-help">Signals from one source go offline together. Keep at least one signal. Select another signal to unlock the last one.</p>
        <a className="jump" href="#findings">Skip to replay results</a>
      </div>
      <div className="findings" id="findings" tabIndex={-1} role="region" aria-labelledby="result-title">
        <p role="status" aria-atomic="true" className="sr-only">{name}. {state}. Weight {cost} of 100 units. {conflicts.length} of 63 pairs in conflict.</p>
        <div className="row"><h3 id="result-title">{name}</h3><span className={'status '+(pair?'bad':'')}>{pair?<CircleAlert aria-hidden="true" size={16}/>:<CheckCircle2 aria-hidden="true" size={16}/>}{state}</span></div>
        <div className="metrics">
          <div><span>Modeled weight</span><strong>{cost}<small> / 100 units</small></strong></div>
          <div><span>Pairs in conflict</span><strong>{conflicts.length}<small> / 63 pairs</small></strong></div>
        </div>
        <div className="scores">{scores.map(s=><div key={s.name}><span>{s.name}</span><strong className={s.failed?'rust':''}>{s.failed} / {s.checked}<span className="sr-only"> pairs in conflict</span></strong></div>)}</div>
        {pair?<div className="example">
          <label>Inspect a conflict<select name="pair" value={index} onChange={e=>inspect(+e.target.value)}>
            {ordered.map(({a,b,window},i)=><option key={i} value={i}>{a[0]} · {a[1]} vs {b[0]} · {b[1]} — {window}</option>)}
          </select></label>
          <p role="status" aria-atomic="true"><span className="sr-only">Incidents {pair.a[0]} and {pair.b[0]}. </span>
            <b>{pair.lost?'Lost source · '+pair.lost+'.':'Identical even with all selected sources online.'}</b> {pair.lost?'Every remaining reading matches. ':''}
            {fields.some((_,i)=>clue(i))&&'Rows marked “Clue” show omitted readings that could separate these incidents.'}</p>
          <details open><summary>Compare readings</summary>
            <table><caption className="sr-only">Signal readings and retention for incidents {pair.a[0]} and {pair.b[0]}</caption>
              <thead><tr><th scope="col">Signal</th><th scope="col">{pair.a[0]}<span className="sr-only"> {pair.a[1]}</span></th><th scope="col">{pair.b[0]}<span className="sr-only"> {pair.b[1]}</span></th><th scope="col">State</th></tr></thead>
              <tbody>{fields.map((f,i)=>{const kept=selected(mask,i),lost=f.source===pair.lost;
                return <tr key={i} className={clue(i)?'clue':''}>
                  <th scope="row">{f.name}</th><td>{pair.a[i+2]}</td><td>{pair.b[i+2]}</td><td>{!kept?'Omitted':lost?'Lost':'Kept'}{clue(i)&&<b className="clue-label">Clue</b>}</td></tr>})}</tbody>
            </table>
          </details>
        </div>:<div className="clear"><h4>All sample pairs stay distinct.</h4><p>Each pair differs across at least two collectors. Repeat on independent incidents and verify alert dependencies before considering a change.</p></div>}
      </div>
    </div>
    <div className="row report"><p className="hint">Synthetic, retrospective data · 13 incidents · 5 sources<br/>Each pair counts once. Weight units are separate from billing.</p>
      <a className="button dark" href={download} download="SignalTrial-synthetic-replay.txt"><Download aria-hidden="true" size={17}/>Download demo report<span className="sr-only"> as a text file</span></a></div>
  </section>
}
