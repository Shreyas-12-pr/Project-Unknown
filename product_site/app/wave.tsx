"use client";
import { useState } from "react";

// Both incident traces share the probe. Only the retained HTTP reading separates
// them when the gateway is present. The contours illustrate that sole distinction.
function contour(row:number, side:number, down:boolean){
  const parts=[];
  const k=row/32;
  for(let x=0;x<=570;x+=3){
    const t=x/570;
    const amp=Math.sin(t*Math.PI);
    const shift=side*(down?0:1);
    const pulse=(center:number,width:number)=>Math.exp(-(((x-center)/width)**2));
    const y=176+(k-.5)*62*(.28+amp)+
      (Math.sin(x*.035+k*3.8)*12 + Math.sin(x*.02-k*2)*8)*amp+
      shift*(15+102*pulse(315+(k-.5)*84,44+k*8)+37*pulse(141-k*37,28)-34*pulse(216+k*24,34)+24*pulse(472,29))*amp+
      (down?1:0)*amp*32*Math.sin(x*.042-k*5);
    parts.push((x?'L':'M')+x+' '+y.toFixed(1));
  }
  return parts.join('');
}
function Traces({down}:{down:boolean}){
  return <svg className="traces" viewBox="0 0 570 350" aria-hidden="true">
    <defs>
      <pattern id="finegrid" width="31" height="31" patternUnits="userSpaceOnUse"><path d="M31 0H0V31" fill="none" stroke="#74c49e" strokeWidth=".65" opacity=".38"/><circle r="1.5" fill="#8ad8b2" opacity=".45"/></pattern>
      <linearGradient id="fade"><stop stopColor="white" stopOpacity="0"/><stop offset=".11" stopColor="white"/><stop offset=".9" stopColor="white"/><stop offset="1" stopColor="white" stopOpacity="0"/></linearGradient>
      <mask id="edge"><rect width="570" height="350" fill="url(#fade)"/></mask>
    </defs>
    <g mask="url(#edge)">
      <rect width="570" height="350" fill="url(#finegrid)"/>
      <path stroke="#afdfc7" opacity=".4" d="M0 176H570M310 0V350" strokeDasharray="4 6"/>
      {[-1,1].map(side=><g key={side} fill="none" stroke={side===1?"#ffac84":"#89f5bc"}>
        {Array.from({length:33},(_,i)=><path key={i} d={contour(i,side,down)} strokeWidth={i%8===0?1.6:.83} strokeOpacity={i%8===0?.98:.38+i/100} strokeDasharray={down&&side===1?"5 5":undefined}/>)}
      </g>)}
    </g>
  </svg>
}
export function Wave(){
  const [online,setOnline]=useState(true);
  return <div className="instrument">
    <div className="legend"><span><i/>Worker · 10</span><span><i/>Gateway · 12</span></div>
    <div className="plot"><Traces down={!online}/></div>
    <div className="under">
      <div aria-live="polite"><span className="mono">HTTP status</span>
      <strong>{online?'502 vs 503':'Both unavailable'}</strong></div>
      <button className="switch" role="switch" aria-label="Gateway collector" aria-checked={online} onClick={()=>setOnline(d=>!d)}>
        <span className={'track '+(online?'on':'')}><i/></span>{online?'Gateway online':'Gateway offline'}
      </button>
    </div>
    <p className="hint">{online?"In this synthetic replay, switch off the gateway to hide the last clue.":"Both probes read “error”. The two failures now look alike."}</p>
  </div>
}
