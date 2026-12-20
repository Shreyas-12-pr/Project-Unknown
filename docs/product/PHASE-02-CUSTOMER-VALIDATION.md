# SignalTrial — Phase 02: Customer Discovery & Commercial Validation

**Date:** 20 December 2026  
**Status:** Discovery protocol, pilot design and financial sensitivity complete. Field validation pending.  
**Evidence:** [market research and competitor matrix](PHASE-02-MARKET-RESEARCH.md) · [product charter](PHASE-01-PRODUCT-FOUNDATION.md) · [existing pilot draft](../../LAUNCH.md) · [business assumptions](../../business.json) · [commercial evidence](../../evidence/commercial.json)

## 1. Current validation dashboard

| Milestone | Proposed target | Verified actual | Status |
|---|---:|---:|---|
| Industry desk research | 1 coherent review | 1 | Complete |
| Competitor/substitute analysis | 10 documented products/projects + manual baseline | 10 + manual baseline | Complete |
| Structured discovery interviews with distinct qualified organizations | 5 | 0 recorded | Pending |
| Willing design partners with named data approver and eligible data | 2 | 0 recorded | Pending |
| Written, commercially scoped pilot | 1 | 0 recorded | Pending |
| Completed paid pilot and verified transaction | 1 | 0 recorded | Pending |
| Genuine independent customer replay and agreed diagnostic measures | 1 or more | 0 recorded | Pending |
| Repeatable assessments on unrelated services | 3 | 0 recorded | Later expansion gate |

The repository's business.json explicitly has zero interviews, partners and payments and independent_replay=false. No evidence of external outreach, customer interviews, purchases, invoices or approval was supplied or obtained. “Zero recorded” is not a claim that no such event could have occurred outside available evidence.

## 2. Customer hypotheses and falsification criteria

Pre-register these tests before interviewing. Five interviews are directional learning, not statistically representative.

| ID | Hypothesis | Evidence / proposed directional threshold | What disproves or weakens it |
|---|---|---|---|
| H1 | Near-term telemetry-reduction decisions cause meaningful diagnostic uncertainty | At least 3 of 5 distinct organizations describe a recent specific reduction decision and a concrete unresolved concern before hearing the pitch | Respondents report generic concern only or no actual decision |
| H2 | Existing processes leave an actionable gap | At least 3 of 5 can describe their actual workflow; at least 2 identify a decision/evidence gap not adequately addressed by existing preview/manual checks | Existing tooling already supplies the same evidence quickly |
| H3 | Eligible incident records can be prepared without excessive friction | At least 2 design partners can identify a data approver, source groups, independently labeled incidents and a plausible independent later window within current lab limits | Missing labels, privacy objections, unavailable independent examples, or preparation dominates benefit |
| H4 | Conflict examples drive useful engineering action | Independent pilot reviewer can interpret examples, make a documented decision, and identify additional conditions/dependencies; compare actual review effort vs their current workflow | Examples are irrelevant, untrustworthy or require more effort than existing checks |
| H5 | There is measurable willingness to pay | An authorized buyer accepts a written scope and fee, then pays through an approved channel; capture actual fee and terms | Verbal enthusiasm only, lack of budget, or paid value below sustainable cost |
| H6 | Cost reduction translates into value | Actual contract comparison yields positive modeled client benefit; diagnostics and mandatory dependencies pass agreed independent gates | Billing floor, no reliable bill mapping, diagnostic degradation, or excessive setup reduces net value to <=0 |
| H7 | Delivery is repeatable | Three unrelated service assessments complete with traceable inputs, consistent workflow and positive actual contribution before expansion | Bespoke work, scope creep, insufficient independent data or negative contribution |

If H1/H2 fail, revisit positioning or stop; if H3 fails, prioritize research on data preparation only if demand is credible; if H4–H6 fail, reject the proposed policy or commercial offer. A no-cut report can be a technically valuable result, but its paid value still needs customer evidence.

## 3. Recruiting the first cohort

Target 30 distinct organizations as a **planning target**, not an existing prospect list.

| Cohort | Planned organizations | Profile |
|---|---:|---|
| Indian SaaS / e-commerce / digital services | 12 | One business-critical service; upcoming monitoring renewal or cost concern |
| Platform / SRE teams | 10 | Own telemetry policy and incident reviews |
| FinOps / infrastructure consultancies | 5 | Cost review work; explore channel incentives separately |
| Other qualifying technology teams | 3 | Compare alternative workflows and gather counterevidence |

Sources of introductions: existing professional network, relevant opt-in conversations at developer-community events (including Bengaluru), vendor-neutral DevOps/SRE/FinOps communities, and warm introductions. Ask organizers before any community promotion; no bulk scraping, mass unsolicited email, invented contacts, or misleading claim of an official partnership. Do not contact customers until the founder authorizes a channel and supplies or approves recipients. Prefer unrelated organizations, not friends who are likely to flatter the founder.

**Qualification checklist (all required for pilot; not required for learning interviews):**
- Named authorized buyer and data approver; a concrete planned telemetry change and its objective.
- Current baseline, mandatory telemetry and relevant alert dependencies can be described.
- Two or more incident diagnoses in training; distinct IDs, categorized signals and named source groups; independent later examples and clean split manifest.
- Current lab limits (12 signals, 100 combined records, 2 MB per input file). Oversized inputs cannot be represented as supported; select a justified case or defer.
- Permission to run locally on approved encrypted storage; no raw secrets, logs, customer identifiers or production credentials.
- Ability to reconcile actual billing terms; engineer available for independent review; no request for automated changes.

## 4. Outreach drafts — not sent

### Warm introduction

> Hi [first name], I am exploring how infrastructure teams review planned telemetry reductions before changing production. I am not asking for logs or credentials. Would you be open to a 20-minute conversation about the last monitoring-cost or sampling decision your team made, including how you evaluated diagnostic risk? I can show a synthetic example afterward if it is relevant.

### Follow-up after permission

> Thanks for the conversation. You mentioned [their specific issue, confirmed by them]. We are testing a read-only, local assessment that compares a proposed reduction with historical incidents and simulates the loss of a collector. If your data owner approves a small pseudonymous case set and an independent review window, would it be worth scoping one service together? No production changes are made.

### Post-interview next step

Offer a synthetic demonstration only after obtaining an unprompted description of the actual workflow. Record exact buyer words only with permission; ask whether they would put an engineer, time and budget behind evaluating a specific change. Avoid presenting cost savings or a passing replay as a safety guarantee.

## 5. Interview protocol (25 minutes)

**0–3 min: permission and context**
1. What service do you support, and what is your role in observability or cost decisions?
2. May I take private, non-identifying notes? No recording unless separately authorized.

**3–12 min: problem evidence (do not pitch)**
3. Tell me about the last actual reduction, sampling or retention change you considered. What triggered it?
4. What did you keep, change or decide not to change, and why? What did you use to evaluate the decision?
5. How did you check alerts, dashboards, traces and diagnostic dependencies? What happens if a collector disappears?
6. Have different incidents appeared similar due to missing information? How did you resolve them?
7. How many people/hours did the review consume? What alternatives were evaluated? What evidence was adequate?
8. Who approved the change and budget? Were any cost savings actually observed on a bill?

**12–18 min: data and feasibility**
9. Which historical incidents have reliable diagnoses and categorized observations? Can you obtain a later independent window?
10. Can a data owner approve pseudonymous local analysis, and which sources fail together?
11. What billing units, minimums, fixed charges, retention, commitments or compliance rules apply? No raw invoices or sensitive details requested at this stage.

**18–25 min: concept, alternatives and willingness to pay**
12. Show the synthetic gateway-vs-worker conflict example, explain scope and limitations.
13. What is useful or not useful? Does an incumbent tool or internal script already provide this evidence?
14. Would this change a decision? What would make an independent reviewer trust the report?
15. Who would own an assessment and budget? What is the actual procurement process?
16. If you had an eligible proposed cut, would you commit a named engineer and data approver to scope a one-service assessment? What would prevent that?
17. Only after the answer, ask for a reaction to a clearly defined ₹30,000 trial offer, or ask what the authorized budget covers. Do not imply a quote is binding.
18. Ask permission for one follow-up; end if declined.

Do not count enthusiasm, referrals, demo attendance, waitlist signups or hypothetical interest as paid demand. Ask for evidence from the most recent real event rather than promising/future behavior.

## 6. Interview evidence template — keep private and empty until completed

- Account alias and sector; role; date; authorized note-taking status.
- Interview recruitment channel and relationship; independent organization yes/no.
- Actual decision description; timing/urgency; precipitating event.
- Current workflow, incumbents, time/people, problem evidence and counterevidence.
- Evidence gap (or no gap); exact permissioned note; what result changed the decision.
- Eligibility: source dictionary, data approver, independent incidents, current data limits, local storage approval.
- Buyer and procurement; budget process; actual price response; approved next step.
- Status: not contacted / contacted with authorization / interviewed / disqualified / design partner agreed / scope signed / paid / delivery accepted / stopped.
- Record payment only on verified receipt; record independent test only on actual documented result.
- Evidence type: public research / participant-reported / artifact-confirmed / independently measured; confidence and unresolved questions.
- Retention/deletion date; do not put identifiable notes or client artifacts into Git.

The repository [pipeline.csv](../../pipeline.csv) is a blank schema. Copy it into approved private storage for real entries; never commit responses, personal details, incident IDs, invoice screenshots, hashes or customer artifacts to the repository. Add a separate private qualification notes file if needed. Do not mark interview milestones without records.

## 7. Proposed four-week discovery sprint (relative schedule)

| Week | Work | Owner | Decision evidence |
|---|---|---|---|
| 1 | Approve outreach, build qualifying organization list, schedule conversations | Founder | Permissioned introductions and actual schedule |
| 2 | Conduct 5 independent interviews and synthesize both positive and negative findings | Founder + research lead | Private records and H1–H3 score |
| 3 | Synthetic demonstrations and data feasibility with up to 2 willing design partners; agree proposal, data split and reviewer | Founder + technical lead + customer data owner | Written scope, data approval, buyer and engineer |
| 4 | Seek one priced pilot agreement; run a supervised pilot only when authorized and eligible | Founder + reviewer | Verified acceptance, transaction if paid, independent evaluation (or explicit blockers) |

These are target activities, not bookings or deadlines already agreed. Customer recruitment, contracting, payment setup and reviews need real people. If evidence is insufficient, extend discovery or stop instead of fabricating completion.

## 8. Commercial offer and pricing experiment

**Research demo:** free, synthetic, no real customer data, no production integration.

**Proposed paid pilot:** ₹30,000 fixed-scope supervised evaluation for one service, up to 12 categorized signals and 100 combined records, two input files up to 2 MB each, approved data map and split, baseline/manual proposal and alternative policies, conflict evidence, modeled costs and one final review. Existing LAUNCH.md proposes five working days. It is a draft scope, not a guaranteed turnaround or binding offer.

Before taking payment: authorized contracting party, written scope and exclusions, approved customer-controlled data handling, agreed billing/payment mechanism, ownership of delivery, cancellation/refund terms and support. Seek appropriate local legal/accounting review. A pilot may conclude that the full baseline should be retained; assessment fee pays for analysis, not guaranteed savings.

**Pricing test:** ask the buyer how they purchase similar assessments before revealing a standard draft price. Test the ₹30,000 scope consistently; log accepted, rejected or counteroffer and reason. Never create fake scarcity, invented discounts or unauthorized quotes. If scope/effort changes, calculate a new explicit offer. Do not advertise a subscription price yet. Recurring price discovery requires genuine repeat use across unrelated services.

### Seller unit economics (illustrative, from current business assumptions)

- Labor rate = ₹900/hour. Support = ₹4,000. Sales allocation = ₹3,000.
- Delivery contribution = pilot fee − labor hours × rate − support − sales allocation.
- Contribution excludes overhead, tax, legal costs, infrastructure, product development, refunds and founder risk; it is not net profit.
- With 20 hours of labor, direct modeled cost = ₹25,000. At ₹30,000, contribution = ₹5,000 (16.7% of fee).
- At the ₹30,000 fee and same support/sales assumptions, break-even labor time = (₹30,000 − ₹7,000) / ₹900 ≈ 25.56 hours. Additional unmodeled costs lower this threshold.

| Fee | 15 h labor | 20 h labor | 30 h labor |
|---:|---:|---:|---:|
| ₹25,000 | ₹4,500 | ₹0 | −₹9,000 |
| ₹30,000 | ₹9,500 | ₹5,000 | −₹4,000 |
| ₹40,000 | ₹19,500 | ₹15,000 | ₹6,000 |

These are direct contribution scenarios, not observed sales or suggested validated price tiers. Hold if contribution is nonpositive or if the fee is unattractive to the buyer for the value delivered. Track actual hours and costs, including data preparation, review and support, throughout each assessment.

### Client economics and invoice sensitivity

Current fictional model: bill = max(invoice minimum, fixed cost + unit volume × per-unit price); starting bill ₹1,10,000 at 100 modeled units; minimum invoice ₹90,000; ₹10,000 fixed monthly, ₹1,000/unit. Setup ₹20,000 and pilot ₹30,000. Period 12 months.

| Retained cost units | Modeled monthly invoice | Monthly difference | 12-month net benefit before extra costs |
|---:|---:|---:|---:|
| 100 | ₹1,10,000 | ₹0 | −₹50,000 |
| 90 | ₹1,00,000 | ₹10,000 | ₹70,000 |
| 80 | ₹90,000 | ₹20,000 | ₹1,90,000 |
| 73 | ₹90,000 | ₹20,000 | ₹1,90,000 |

Source: [business.json](../../business.json) and [commercial.json](../../evidence/commercial.json). The 73-unit subset was selected retrospectively on synthetic data. The invoice floors mean removing more from 80 to 73 has no modeled invoice benefit. Do not reduce further merely because the solver weights decrease. If no telemetry cut is approved, no modeled savings should be represented as realized. A price-volume model is only appropriate when units and contract dimension match.

General formula: client net over N months = N × (baseline bill − proposed bill − incremental recurring costs) − client setup − pilot fee − other one-time costs. At the fictional ₹50,000 total one-time cost, ignoring other costs, break-even over 12 months requires more than ₹4,166.67/month of bill reduction for a positive result. At ₹20,000/month, simple payback is 2.5 months; not guaranteed or measured.

For a real assessment, account for applicable invoice minima, tiers, volume commitments, region, processed/written/retained dimensions, retention duration, migration cost, continued observability costs, incident response labor and uncertainty. Reconcile with the customer budget owner using actual contract terms, and separate both gross and net benefit from modeled signal-weight reduction. Safety, alerts and diagnostic checks override economics.

### Capacity model

One founder with 80 available delivery hours/month and the hypothetical 20 hours per pilot could theoretically deliver four assessments/month, before support, sales, overhead, preparation variability and other work. This is a capacity illustration only, not a forecast. Measure actual duration and constraints before promising schedules. Do not project annual recurring revenue from one-time assessment fees.

## 9. Pilot protocol and acceptance

1. Obtain written authorization, scope, review owner and data handling agreement. If absent, stop.
2. Define service, cost unit, baseline, proposed policy, mandatory fields, source failure groups, exclusions, alert/audit dependencies and concrete business decision.
3. Freeze labels and categorize observations before splitting. Hold out independent later records, and keep a final evaluation window unavailable to the optimizer.
4. Evaluate baseline, buyer's proposed cut and candidate constrained refits using current engine; simulate the agreed single-source omission; count unique ambiguities and show denominators and examples.
5. Independently verify using separate replay. A conflict at baseline, empty evaluation window, invalid source grouping, or any new conflict is a blocker, not something to discard from the report.
6. Have a separate customer engineer compare diagnostic correctness and time against baseline on genuinely unseen examples using preregistered thresholds; check alert/retention/audit dependencies not modeled by the engine. Do not infer diagnosis accuracy from pair distinguishability.
7. Reconcile bill impacts; conduct sensitivity to commitments/floors and customer effort. Give the customer the option to retain full collection.
8. Deliver a traceable evidence package with policy fit scope, failure conditions, costs and qualifications; require reviewer acknowledgment for report acceptance, never for automated production changes.
9. Delete derived local artifacts according to authorized retention policy. If no customer benefit, no independent evidence or no approval, stop expansion.

A successful pilot is not authorization to change production. SignalTrial never makes the change. Customer-controlled implementation, if any, requires separate authorization, staging, rollback, change control and monitoring.

## 10. Decision gate for Phase 03 and launch

| Gate | Status today |
|---|---|
| Sourced market and alternative workflow research | Pass — desk research |
| Credible positioning and counterevidence documented | Pass — hypothesis documented |
| Interview protocol and commercial experiment designed | Pass — documentation |
| At least 5 independent interviews completed | Pending |
| At least 2 qualified design partners identified with data approval path | Pending |
| Validated authorized willingness to pay | Pending |
| Independent pilot and verified payment | Pending (later commercial/beta phases) |
| Name/IP, contracting and security clearance | Pending |

**Decision:** HOLD commercial expansion; continue customer discovery. Phase 03 may prepare a clearly provisional PRD using current hypotheses, but do not label requirements market-validated or freeze expensive integrations before discovery. Revisit decision with actual records, not new speculative feature lists.

## 11. Phase 02 deliverable completion

- [x] Industry evidence and limitations.
- [x] Ten competitor/project comparisons and manual baseline.
- [x] Proposed beachhead, stakeholder map, differentiation and counterevidence.
- [x] Customer qualification, outreach drafts, interview protocol and evidence template.
- [x] Pilot scope, price experiment, sensitivity and go/no-go criteria.
- [x] Honest current milestone register.
- [ ] Actual customer discovery sessions, design partnerships and commercial proof.
- [ ] Founder acceptance of positioning and field research plan.

No actual customer has been contacted, no price has been agreed, no payment collected, and no commercial product has been launched by this work.
