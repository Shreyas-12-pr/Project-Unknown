import { CirclePlay, Files, GitCompareArrows, ClipboardCheck } from "lucide-react";
import { Brand } from "./brand";
import { Demo } from "./demo";
import { Wave } from "./wave";
import { Scope } from "./scope";
import {canonical,description} from "./publication";
import { contact } from "./contact";

export default function Home(){
  const schema={
    "@context":"https://schema.org","@type":"WebApplication",
    name:"SignalTrial",url:canonical,description,
    applicationCategory:"DeveloperApplication",operatingSystem:"Web browser",
    featureList:["Synthetic incident replay","Single collector outage comparison","Downloadable demo report"],
    creator:{"@type":"Organization",name:"Project UNKNOWN"}
  };
  return <>
    <script type="application/ld+json" dangerouslySetInnerHTML={{__html:JSON.stringify(schema).replace(/</g,"\\u003c")}}/>
    <a href="#content" className="skip">Skip to content</a>
    <div className="forest">
      <header className="wrap"><Brand/><nav aria-label="Main"><a href="#demo">Demo</a><a href="#method">How it works</a><a href="#questions">FAQ</a></nav><a className="button outline" href="#pilot">Discuss a pilot</a></header>
    </div>
    <main id="content" tabIndex={-1}>
    <div className="forest">
      <div className="hero wrap">
        <div>
          <div className="eyebrow">Project UNKNOWN <span>/</span> SignalTrial</div>
          <h1>What could a <br/>telemetry cut <br/><em>hide?</em></h1>
          <p>Replay past incidents before you drop a monitoring signal. See which failures your on-call team could struggle to tell apart.</p>
          <div className="actions"><a className="button mint" href="#demo"><CirclePlay aria-hidden="true" size={20}/>Try the demo</a><a href="#method" className="plain">How it works</a></div>
        </div>
        <Wave/>
      </div>
    </div>
    <Demo/>
    <section className="method" id="method" tabIndex={-1} aria-labelledby="method-title"><div className="wrap">
      <div className="eyebrow">How it works</div>
      <h2 id="method-title">How incident replay tests a telemetry cut.</h2>
      <div className="three">
      <article><Files aria-hidden="true"/><h3>Map the evidence</h3><p>Choose one service. Group readings by collector and mark signals that must stay. Use labeled records from separate time periods.</p></article>
      <article><GitCompareArrows aria-hidden="true"/><h3>Test each outage</h3><p>Compare full collection with the proposal and lower-weight alternatives. Remove one collector at a time to expose conflicting pairs.</p></article>
      <article><ClipboardCheck aria-hidden="true"/><h3>Review the trade-offs</h3><p>Inspect conflicts on later incidents. Check alert coverage, diagnosis time and actual billing terms with your team. Keeping all signals is a valid outcome.</p></article>
      </div>
    </div></section>
    <section id="pilot" className="forest" tabIndex={-1} aria-labelledby="pilot-title"><div className="wrap pilot">
      <div><div className="eyebrow">Supervised pilot</div>
      <h2 id="pilot-title">Review one service <br/>before renewal.</h2>
      <p>Start with a synthetic walkthrough. With an agreed scope, the assessment runs offline on a customer-controlled computer.</p>
      <dl>
        <div><dt>Proposed fee</dt><dd>₹30,000 INR</dd></div>
        <div><dt>Target duration</dt><dd>5 working days</dd></div>
        <div><dt>Sample size</dt><dd>Up to 100 incidents</dd></div>
        <div><dt>Coverage</dt><dd>Up to 12 signals</dd></div>
      </dl>
      <p className="hint">Indicative fee before applicable taxes. Scope, dates, data handling and payment terms require written agreement. No automatic renewal.</p></div>
      <Scope/>
    </div></section>
    <section id="questions" className="wrap faq" tabIndex={-1} aria-labelledby="faq-title">
      <div><div className="eyebrow">FAQ</div><h2 id="faq-title">Before you start.</h2></div>
      <div>
        <details><summary>How can I reduce observability costs without losing visibility?</summary><p>Start with one proposed cut. Check which alerts and dashboards need those signals, then <a href="#demo">replay the same incidents with fewer signals</a>. In the checkout example, losing the gateway makes a worker fault and a gateway fault look alike. Check the remaining clues with your on-call team and compare the change against your actual invoice.</p></details>
        <details><summary>What does a conflict mean?</summary><p>Two incidents with different diagnoses have identical retained readings, either immediately or when one source fails. Two clues from the same collector can disappear together.</p></details>
        <details><summary>Why do the sample policies disagree?</summary><p>The initial cut used six training records. The repair also used three holdout records. It passed those 30 comparisons but failed 3 of the 33 comparisons involving four later records. The grid selection came from a separate synthetic stress test and has no independent customer validation.</p></details>
        <details><summary>Does SignalTrial simulate OpenTelemetry sampling?</summary><p>No. Trace sampling chooses which traces to keep. SignalTrial compares sets of monitoring signals in prepared incident records. It tests what happens when all readings from one collector disappear together.</p></details>
        <details><summary>Can I upload my own logs here?</summary><p>This page uses fixed synthetic data. The offline workspace accepts prepared JSON, mapped incident CSV and supported OpenTelemetry JSONL snapshots. Agree on permissions and removal dates first. Never email raw logs, credentials or incident identifiers.</p></details>
        <details><summary>Does a passing replay guarantee savings?</summary><p>No. It measures whether the supplied incidents still look different. Contract minimums can erase savings, and future incidents can behave differently. SignalTrial makes no changes to production.</p></details>
        <details><summary>What do I receive in a pilot?</summary><p>A comparison report, permitted conflict examples, billing scenarios where supported, limitations, a written decision record and a findings review. Your team controls any implementation. <a href="#pilot">Review the pilot scope and proposed fee</a>.</p></details>
        <details id="privacy"><summary>Privacy and support</summary><p>Demo choices and draft selections stay in the page. The site uses no analytics or upload form. Hosting and sign-in providers may process access data. Sending an email shares your address and message with the project contact for follow-up. Contact <a href={'mailto:'+contact}>{contact}</a> for support or a deletion request.</p></details>
      </div>
    </section>
    </main>
    <footer className="forest"><div className="wrap row"><Brand/><span>Project UNKNOWN · Research preview</span><a href={'mailto:'+contact+'?subject=SignalTrial%20support'}>Contact support</a></div></footer>
  </>
}
