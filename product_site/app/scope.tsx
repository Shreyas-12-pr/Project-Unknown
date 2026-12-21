"use client";
import {useState} from 'react';
import {Mail, Copy} from 'lucide-react';
import {contact,topics,aims,draft} from './contact';

export function Scope(){
  const [topic,setTopic]=useState(topics[0]);
  const [goal,setGoal]=useState(aims[0]);
  const [count,setCount]=useState("Unsure");
  const [notice,notify]=useState("");
  const {body,href}=draft(topic,goal,count);
  return <div className="scope" role="group" aria-labelledby="contact-title" aria-describedby="email-notice">
    <h3 id="contact-title">Start a conversation</h3>
    <p id="email-notice">Prepare a short email to <a href={'mailto:'+contact}>{contact}</a>. Leave customer details, logs and attachments out.</p>
    <div className="choices" onChange={()=>notify("")}>
      <label>Topic<select name="topic" value={topic} onChange={e=>setTopic(e.target.value)}>{topics.map(t=><option key={t}>{t}</option>)}</select></label>
      <label>Goal<select name="goal" value={goal} onChange={e=>setGoal(e.target.value)}>{aims.map(t=><option key={t}>{t}</option>)}</select></label>
      <label>Prepared incidents<select name="count" aria-describedby="sample-warning" value={count} onChange={e=>setCount(e.target.value)}>{['Unsure','None yet','1–25','26–100','Over 100'].map(t=><option key={t}>{t}</option>)}</select></label>
    </div>
    <div id="sample-warning" role="status">{count==='Over 100'&&<p>We can discuss a smaller representative sample or separate scope.</p>}</div>
    <details><summary>Preview email</summary><pre>{body}</pre></details>
    <div className="actions"><a className="button mint" href={href} onClick={()=>notify("Send from your email app. If it didn’t open, copy the draft.")}><Mail aria-hidden="true" size={18}/>Open email draft</a>
      <button type="button" className="button outline" onClick={async()=>{try{await navigator.clipboard.writeText("To: "+contact+"\r\nSubject: SignalTrial | "+topic+"\r\n\r\n"+body);notify("Copied. Paste the draft into your email app.")}catch{notify("Open Preview email and select the text to copy it manually.")}}}><Copy aria-hidden="true" size={17}/>Copy draft</button></div>
    <p role="status" aria-atomic="true" className="hint">{notice||"You choose when to send. No booking or payment is made here."}</p>
  </div>
}
