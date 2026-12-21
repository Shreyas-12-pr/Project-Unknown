"use client";
import {useState} from "react";

export function Wave(){
  const [online,setOnline]=useState(true);
  return <div className="instrument">
    <div className="legend"><span><i/>Worker · 10</span><span><i/>Gateway · 12</span></div>
    <div className="plot">
      {/* Adjacent text gives the full comparison in either state. */}
      <img className="traces" width="570" height="350" alt="" fetchPriority="high"
        src={online?"/trace-online.svg":"/trace-offline.svg"}/>
    </div>
    <div className="under">
      <div><span className="mono">HTTP status</span>
        <strong>{online?"502 vs 503":"Both unavailable"}</strong></div>
      <button type="button" className="switch" role="switch" aria-checked={online}
        aria-describedby="trace-result" onClick={()=>setOnline(d=>!d)}>
        <span className={"track "+(online?"on":"")} aria-hidden="true"><i/></span>
        Gateway <span aria-hidden="true">{online?"online":"offline"}</span>
      </button>
    </div>
    <p className="hint" id="trace-result" role="status" aria-atomic="true">
      {online?"HTTP 502 and 503 separate the two incidents. Switch off the gateway to hide the last clue.":"Both HTTP readings disappear. Both probes read “error”. The two failures now look alike."}
    </p>
  </div>
}
