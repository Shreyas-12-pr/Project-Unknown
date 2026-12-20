# SignalTrial — Phase 01: Commercial Product Foundation

**Parent initiative:** Project UNKNOWN  
**Working product name:** SignalTrial  
**Document status:** Proposed product charter for founder review  
**Version:** 0.1 · 20 December 2026  
**Baseline:** Research release 0.2; no commercial launch, production deployment or paid customer is asserted.

## 1. Executive product decision

Build SignalTrial as a B2B telemetry-reduction evaluation product, initially delivered as a supervised, offline assessment for a single service. The product will help a team decide whether a proposed monitoring reduction deserves further investigation by testing how it affects distinguishability of historical incidents, including the loss of a monitoring source.

The first commercial deliverable is an evidence package, not an automated production policy change. A hosted or private-deployment product is a later milestone conditional on customer discovery, security engineering, independent validation and repeatability.

Project UNKNOWN remains the parent research initiative; SignalTrial is its infrastructure product track. Preserve ShadowSearch as a separate computational-geometry research track, the existing Python research modules, sample data, tests and committed reference evidence. No source-code change is required for Phase 01.

## 2. Product identity and positioning

- **Product:** SignalTrial
- **Parent:** Project UNKNOWN
- **Category:** Observability optimization, diagnostic-risk evaluation and engineering decision support.
- **Tagline:** Know what you can remove before you remove it.
- **Promise:** See the diagnostic consequences of a proposed monitoring reduction before changing production.
- **Positioning statement:** For infrastructure teams reviewing monitoring expenditure, SignalTrial compares proposed telemetry policies using replay of approved historical incidents, simulated collector outages, cost assumptions and inspectable conflicts. Unlike a recommendation based only on volume or usage, the proposed workflow evaluates a specific diagnostic-risk question. It complements existing monitoring, not replaces it.
- **Vision:** Make infrastructure optimization more reliable by revealing the consequences of information loss before operational decisions are made.
- **Mission:** Give engineering teams reproducible experiments, transparent assumptions and concrete evidence with which to evaluate telemetry changes.
- **Principles:** Evidence before change; read-only by default; explicit uncertainty; least privilege; reproduce before release; human approval; customer control of data.

Name and visual identity are provisional. Do not claim trademark clearance, domain ownership, patentability, exclusivity or established market preference. Check these separately before public publication.

## 3. Customer problem

Cloud and platform teams may face pressure to reduce the ingestion, retention or collection of telemetry. Removing a field may make two distinct failure modes look identical, especially if a shared collector fails. Billing floors, commitments and fixed charges can also make a nominal volume reduction produce little or no actual benefit.

Today's research engine answers a **bounded** question: for recorded, differently diagnosed incidents, how many pairs become indistinguishable under a chosen set of categorized signals, immediately or after any single named source disappears? It does not infer real diagnoses, measure production diagnosis accuracy, predict all future incident types, guarantee uptime, estimate savings without customer billing assumptions, or prove a policy safe.

## 4. Initial ideal customer profile (ICP)

Focus on an engineering manager responsible for one checkout or other business-critical service with an upcoming monitoring contract review and an explicit telemetry-reduction proposal.

Entry requirements:
- At least two distinct diagnosed incident types, approved categorized historical observations, independent later incidents and clear source groups.
- An available engineer who understands alert dependencies, shared collectors and mandatory signals.
- Authority to prepare pseudonymous data locally; no production credentials or raw customer logs required by the first assessment.
- A budget owner willing to share applicable billing terms for a modeled comparison.

Exclusions: teams without meaningful incident labels or later data; requests to auto-disable collectors; raw secret/PII dumps; workloads whose mandatory audit or alert dependencies cannot be reviewed; teams expecting guaranteed savings or complete fault coverage.

| Role | Job to be done | Product value |
|---|---|---|
| Engineering manager / buyer | Decide whether a proposed cut deserves engineering effort | Evidence, explicit blockers, cost comparison |
| SRE / operator | Find the exact records and outage that create ambiguity | Replay and counterexamples |
| Platform engineer | Define required fields and collector failure groups | Policy constraints and repeatable runs |
| FinOps reviewer | Reconcile modeled signal costs with actual billing terms | Billing floors, commitments and net benefit |
| Security or data owner | Determine whether an assessment is authorized | Local preparation, minimum data, documented retention |

These personas and the trigger are hypotheses to test in Phase 02, not validated customer demand.

## 5. Customer journey and product workflow

1. Scope one service and record the proposed reduction, mandatory telemetry, incident categories, billing assumptions and decision owner.
2. Prepare pseudonymous categorized incident records with ordered signals, source groups and positive cost weights; create independent training, holdout and later challenge windows before fitting.
3. Validate schema, source groups, cost definitions and split quality. Block malformed, missing or disallowed data; flag insufficient evidence.
4. Run full collection, manual proposal, initial selection and constrained refits. Preserve required fields; use challenge only for evaluation.
5. Independently replay with each selected source removed, compare differently labeled pairs, and display failure examples plus denominators. An already ambiguous pair is also a failure.
6. Review the cost model separately using actual contract structure where available. Stop if invoice floors or delivery costs eliminate the modeled benefit.
7. Export a versioned evidence package: assumptions, inputs/code hashes, policy, costs, conflict counts/examples, limitations, supplementary checks and reviewer sign-off record.
8. A customer-appointed engineer checks alert dependencies, diagnostic correctness and resolution time with genuinely unseen incidents. Any approved rollout must be designed and executed by the customer outside SignalTrial.

The operational outcome can legitimately be **retain full collection**. A successful command or report generation is not a production policy approval.

## 6. Existing capability versus commercial MVP

| Capability | Research release 0.2 | MVP target |
|---|---|---|
| Input | Prepared JSON; fixed schema | Guided import, validation and data dictionary; first format JSON |
| Optimizer | Exact finite subset search | Preserve exact solver for bounded input; expose constraints and fit provenance |
| Independent audit | Source-group-deletion replay | Retain independent audit; structured conflict explorer |
| Candidate policy | Full, manual, initial, repair, refits | Explicit baseline and user-proposed policy; mandatory fields and cost assumptions |
| Evidence | JSON/HTML + SQLite local ledger | Versioned export with full provenance, review status and no-loss-of-data boundary |
| Economics | Illustrative calculator | Contract-aware scenario comparison with model limitations and sensitivity |
| UX | CLI/offline HTML | Guided local or private pilot workflow; no public customer-data endpoint |
| Security | Local reports not encrypted or authenticated | Threat model; approved encrypted storage; data minimization; retention and deletion |
| Scale | Lab: 12 signals, 100 total rows, 2 MB/file | Benchmark current limits first; clearly communicate limits; no untested scale claims |
| Integrations | None | Start with approved exported data; read-only vendor adapters only after validation |
| Delivery | Research release | Supervised pilot, followed by hosted/private deployment only after gates |

### MVP requirements (P0)

- ST-001 Scope and dataset metadata: service, source groups, mandatory fields, labels, cost units and data split provenance.
- ST-002 Strict import validation with meaningful errors; reject repeated IDs, malformed records and unsupported data.
- ST-003 Baseline and proposed policy evaluation; mandatory-field preservation and explicit candidate fit scope.
- ST-004 Independent source-loss replay, distinct pair counts and actionable conflict examples.
- ST-005 Transparent ranking by modeled cost under stated constraints; explicit blocked/incomplete/review-only semantics.
- ST-006 Evidence package, report history and reproducibility including input and code hashes.
- ST-007 Billing assumption calculator with minimum invoice and sensitivity; separate volume from invoice savings.
- ST-008 Local/private operating workflow, authorization, pseudonymization, documented retention and human decision record.

### Later scope (P1/P2; not current functionality)

- Guided private UI and batch import formats, secure workspace access and tenant isolation if hosted.
- Read-only integrations, larger-data algorithms with benchmarked correctness, change approvals external to SignalTrial.
- Collaboration, scheduled reevaluation, subscription handling, API and enterprise private deployment after repeatability.
- AI-assisted explanations only if useful, with deterministic evidence as the authoritative source. No LLM is required to deliver the primary product.

### Non-goals

Do not build a general monitoring platform, live alerting system, automated incident classifier, cloud billing provider, production configuration editor, general AI agent, or geometry product within the initial SignalTrial MVP. No silent deletion, automatic policy application, guaranteed savings, or production-safe status.

## 7. Evidence and truthful claims

Evidence references: [README](../../README.md), [replay](../../evidence/run-0001.json), [stress study](../../evidence/stress.json), [commercial model](../../evidence/commercial.json), [operations](../OPERATIONS.md), [launch drafts](../../LAUNCH.md).

| Checked-in finding | Interpretation |
|---|---|
| 8 example signals; 255 nonempty choices | Finite synthetic search |
| Initial 20-unit selection: 0/13 training, 2/17 holdout, 10/33 challenge failures | Cheap training fit failed on additional data |
| 29-unit additive repair: 0/13 training, 0/17 holdout, 3/33 challenge failures | Retrospective repair also failed later |
| 73-unit retrospective grid comparator: 0 failures in the supplied 13 + 17 + 33 comparisons | 27% modeled cost-weight reduction versus 100; not real savings or a guarantee |
| 78 synthetic scenarios; 24 passing subsets; comparator 0/1,592 failures on selection grid; negative control 16 failures even with full collection | Retrospective evaluation on same generated grid; idealized labels; no independent accuracy estimate |
| ₹90,000 invoice floor; modeled invoice ₹1,10,000 at 100 units and ₹90,000 at 73 or 80 | Fictional billing scenario, not a customer case study; cost and invoice reduction are distinct |

All included incident records, costs and prices are synthetic or hypothetical. Pair comparisons reuse incident records and must not be treated as independent observations or a production accuracy rate. No real customer outcome, deployment, paid transaction, patent clearance or product-market fit is established. Use "modeled," "synthetic," "offline," "on supplied records" and "review only" in relevant descriptions. Never state that SignalTrial guarantees reliability or savings.

## 8. Business model and initial offer

**Proposed first offer:** one supervised offline assessment of a single service, up to current lab limits (12 categorized signals, 100 combined records, 2 MB per file), approved data split and written evidence report. No production credentials, deployment or ongoing monitoring.

The existing draft quote is ₹30,000 for a five-working-day assessment; this is an untested pricing hypothesis, not a sales claim or binding quote. Validate scope, customer authority, contract, payment mechanism, actual invoice and delivery cost before accepting work. No customer contact, payment collection or publication is authorized by this document.

Illustrative economics already recorded: ₹30,000 pilot fee less ₹18,000 labor, ₹4,000 support and ₹3,000 sales allocation = ₹5,000 contribution before overhead/tax/development. Customer benefit depends on independently validated diagnostics and actual commercial terms; a nonpositive benefit is a stop condition. Investigate recurring assessments only if buyers repeat this work. SaaS tiers have no committed price before Phase 02 validation.

## 9. Pilot success and evidence gates

| Metric | Definition / proposed gate |
|---|---|
| Data eligibility | Consent and authorization, complete schema, >=2 training diagnoses, genuinely independent later examples; no empty audit windows |
| Reproducibility | Same input + version gives same material result; independent verifier agrees; source and input hashes present |
| Diagnostic ambiguity | Zero newly ambiguous eligible pairs for a proposal in independent replay under agreed conditions; count denominator and failure examples, never market as accuracy |
| Mandatory signals | All required and alert/audit dependencies accounted for and retained; human verification outside replay |
| Human diagnosis | Customer engineer independently checks diagnostic correctness and identification time vs agreed full baseline; no material degradation against preregistered decision thresholds |
| Billing impact | Reconcile with actual applicable contract (floors, commitments, variable and fixed costs); modeled net benefit > 0 before any expansion |
| Customer discovery | Five unrelated team interviews; two willing design partners; one completed paid pilot and verified transaction as proposed learning gates, not current metrics |
| Repeatability | Three unrelated service assessments with consistent workflow, positive measured delivery economics and explicit reviewer acceptance |
| Safety | No production-write capability or unapproved data transfer; no high-severity unresolved release blockers |

A pass is permission to investigate further, not to remove telemetry. Failure or inconclusive evidence means hold or retain baseline. Define the pilot baseline, eligibility and acceptable clinical-free engineering thresholds in writing before viewing later data; never adjust held-out labels or fit to the final window.

## 10. Design and brand direction

Proposed palette (WCAG contrast testing required at actual typography and component sizes):
- Deep forest #122925 — flagship brand surfaces.
- Mint #83DFB2 — clear accent on dark surfaces.
- Ink #1C322F — primary light-mode text.
- Warm off-white #F4F3EC — light surfaces.
- Status green #167647 / amber #946200 / red #B42318 — text plus icons/labels; never color alone.

Visual identity: original abstract waveform with a small separated pair of points; avoid resembling vendor logos. Typography: clear system sans for dense data, restrained monospaced labels for technical evidence. Use functional charts and signal comparisons; avoid decorative visual clutter, inflated claims, invented customer logos and vanity counters. Brand name/domain/legal clearance and actual logo assets remain future work.

Draft hero headline: **Know what you can remove before you remove it.**

Draft subhead: Compare proposed telemetry reductions against historical incidents, simulate monitoring-source loss and review the diagnostic conflicts before changing infrastructure.

Draft CTA: **Request an assessment** (activate only when an authorized, monitored intake flow exists). Until then, use **Explore the synthetic demo**.

Draft 30-second pitch: SignalTrial helps infrastructure teams evaluate whether a planned telemetry reduction hides clues to past incidents. It compares a baseline and proposed signal configuration, simulates collector failures and records concrete conflicts and modeled costs. The initial assessment runs offline, leaves production untouched and gives engineers evidence for a human-reviewed decision.

## 11. Risks and decisions

| Risk | Mitigation / stop condition |
|---|---|
| Synthetic overfit / biased labels | Independent later dataset; preserve data provenance; test real diagnostics |
| Collector outages incorrectly grouped | Customer data dictionary and engineer review; reject unsupported assumptions |
| Fault model too narrow | Explicit single-source loss limit; evaluate correlated failures separately later |
| Missing alert and compliance dependencies | Mandatory fields plus external reviewer sign-off; no removal if uncertain |
| Poor billing mapping | Validate actual contracts, cost units and sensitivity; stop on nonpositive value |
| Sensitive evidence | Local customer-controlled processing, approved encrypted storage, pseudonyms, retention/deletion; no credentials or raw PII |
| Scale and latency | Benchmark before expanding lab limits; exact solver bound; avoid performance marketing |
| Sales or buyer mismatch | Conduct interviews before adding integrations or subscriptions |
| Misleading research/AI/novelty claims | Claims register, preliminary research review, no novelty or accuracy assurance |
| Name/contract/IP readiness | Founder obtains appropriate specialist review, name clearance and authorized contracting before public launch |

## 12. Phase 01 completion criteria

- [x] Proposed product identity, value proposition, vision and mission documented.
- [x] Initial customer, buyer/user roles, use case and exclusions defined.
- [x] Existing capabilities separated from prioritized future MVP and non-goals.
- [x] Product journey, pilot scope, honest evidence and business hypotheses documented.
- [x] Trust boundaries, stop conditions, success measures and risk register documented.
- [x] Brand direction, sample messaging and Phase 02 inputs defined.
- [ ] Founder approval of product charter and brand direction (pending).
- [ ] Market research, actual customer validation and legal/name review (later phases).
- [ ] Production implementation, security review and public launch (later phases).

Phase 01 proposed deliverables are complete for review; commercial readiness is not. Do not update validation milestones until evidence exists. Next: Phase 02 — market research, competitor comparison and structured buyer discovery. See [roadmap](ROADMAP.md).
