# SignalTrial · Product requirements for the supervised pilot

**Project UNKNOWN · Phase 03 · Draft 0.1 · 20 December 2026**

**Decision under review.** Give a service owner a way to answer “If we stop collecting these signals, which past incidents will start looking the same when a collector fails?” The first release covers one service, one proposed change and one customer-controlled workspace at a time. Its deliverable is a reproducible comparison and a recorded engineering decision.

**Status.** Provisional. The research software is at release 0.2. Customer interviews, data access, willingness to pay and independent pilot outcomes remain open in the [Phase 02 discovery plan](PHASE-02-CUSTOMER-VALIDATION.md). Every proposed screen, workflow, quality target and role below is a design decision for review. The existing CLI remains available.

| Read this | For |
|---|---|
| [Requirements and data contracts](PHASE-03-REQUIREMENTS.md) | Functional rules, fit and replay semantics, cost model, evidence, quality targets |
| [Experience and workflows](PHASE-03-UX.md) | Screen layouts, navigation, copy, recovery and operator handoffs |
| [Acceptance and traceability](PHASE-03-ACCEPTANCE.md) | Requirement coverage, fixtures, expected results and release evidence |
| [Commercial roadmap](ROADMAP.md) | Dependencies and next milestones |

## What changes for the customer

An on-call engineer is asked to drop several checkout measurements before renewal. The proposed retained set costs 29 units in the bundled example. It separates the first 30 comparisons. Four later records expose three conflicts. One pair, worker incident `10` and gateway incident `12`, has a different HTTP status. Once the gateway disappears, both have the same remaining readings. The report shows why the proposal fails, even if the projected bill looks attractive.

An engineer should be able to exhibit that pair, explain the information loss, and send a reviewable decision to the service owner. A decision to keep all signals is a useful outcome. Budget impact is a separate question. The [synthetic replay](../../evidence/run-0001.json) supplies this example. It establishes no production savings or diagnostic accuracy.

## Who uses it

| Participant | Decision or task | Boundary |
|---|---|---|
| Service owner or engineering manager | Names the service, proposed cut, business reason and final disposition | May keep the baseline, request evidence or authorize further investigation outside SignalTrial |
| SRE or platform engineer | Prepares records, maps shared collectors, runs comparisons and explains conflicts | Cannot silently change fit history, remove required fields or waive a conflict |
| Customer data owner | Authorizes local scope, storage, recipients and retention | May withdraw permission and request removal of managed copies |
| Independent incident reviewer | Compares real diagnostic outcomes and time against an agreed baseline on fresh cases | Uses a separate evaluation window and should be different from the operator who chose the candidate |
| FinOps or budget owner | Verifies bill units, fixed costs, minimums and expected net impact | May leave economics unknown. Cannot override the technical result |

These roles describe work and handoffs in a supervised session. The pilot relies on customer-controlled workstation access. Role entries record attestations and provide no authenticated identity or enforcement. A hosted, shared workspace would need a separate access design.

## Product boundaries

**P0** covers the eight modules below. A guided local workflow builds on the current Python engine. The default demonstration uses synthetic files and can run without credentials. An authorized customer review uses different storage and preserves the baseline.

**P1 candidates** include guided conversion from existing exports, additional billing models and reusable service templates. Prioritize only when multiple eligible teams identify a measurable bottleneck.

**Later options** include read-only vendor adapters, hosted collaboration, subscriptions, a larger-scale solver and scheduled reviews. Revisit these after measuring repeat use, data handling needs, delivery cost and buyer commitment.

**Excluded from the pilot** are production writes, live fault injection, raw log ingestion, automatic incident diagnosis, random trace sampling or retention simulation, multi-collector reliability guarantees and automated buying decisions. A sampling-rate or retention change needs an independently justified mapping to retained fields before this model applies. Leave unsupported cases unmodeled. ShadowSearch continues as a separate research track.

## Modules and delivery gaps

Each row inherits a Phase 01 requirement. All P0 functions, stories and quality targets have acceptance cases in the [test plan](PHASE-03-ACCEPTANCE.md).

| Module | Available in release 0.2 | Proposed pilot change | Rules |
|---|---|---|---|
| ST-001 · Assessment setup | Signal names, groups, costs and split arrays in JSON | Declare purpose, current scope, provenance and owner before a run | FR-01–03 |
| ST-002 · Data import | Local JSON checks and laboratory limits | Guided repair with safe error locations and explicit column confirmation | FR-04–06 |
| ST-003 · Policy comparison | Full, manual, initial, additive and refit policies | Lock required fields and preserve the origin of every candidate | FR-07–09 |
| ST-004 · Replay | Source deletion and up to five failure examples per split | Explain what changed for a specific pair and distinguish baseline conflicts | FR-10–12 |
| ST-005 · Results | Per-policy status, fit data and additive costs | Comparable results, explanation of missing evidence and next action | FR-13–15 |
| ST-006 · Evidence | SQLite run ledger and local JSON/HTML reports | Versioned report package, reproducible history and failure recovery | FR-16–18 |
| ST-007 · Billing | Separate illustrative calculator | Optional, customer-reviewed mapping between units and billing scenarios | FR-19–21 |
| ST-008 · Review and retention | Operating instructions for human handling | Versioned review record, withdrawal and scoped deletion workflow | FR-22–24 |

### User stories

| ID | As a participant, I need to… | So that… |
|---|---|---|
| US-01 | As service owner, describe the concrete reduction and current service boundary | The report answers the decision we actually face |
| US-02 | As data owner, set the allowed location, deadline and permitted recipients | The operator can tell which material can be used |
| US-03 | As operator, validate files and locate errors without echoing record contents | I can repair the source copy without exposing it |
| US-04 | As operator, confirm column order, grouped sources, units and evaluation windows | The replay represents how our collectors fail |
| US-05 | As platform engineer, lock required fields and define a manual proposal | An alert dependency cannot disappear unnoticed |
| US-06 | As operator, compare the proposal with generated alternatives and their fit data | I can explain why a lower-cost candidate was selected |
| US-07 | As responder, inspect the exact incidents and the missing collector | I can explain which clue would disappear |
| US-08 | As reviewer, separate inherited conflicts from new ones and check independent replay | I can challenge misleading comparisons |
| US-09 | As service owner, see cost and failures together across all three windows | A cheap fit cannot hide later failures |
| US-10 | As reviewer, see why a result is incomplete, infeasible or invalid | I know what to collect or correct next |
| US-11 | As operator, reopen a specific run and compare its provenance | I can reproduce the same result and spot changes |
| US-12 | As data owner, preview report contents and choose a permitted local destination | I know which fields leave the workspace |
| US-13 | As finance reviewer, enter actual bill dimensions or leave them unknown | The report distinguishes model weights from money |
| US-14 | As buyer, test invoice floors and setup costs | I can tell where further reductions stop saving money |
| US-15 | As independent reviewer, record diagnostic evidence and a reasoned disposition | The service owner can see what remains unresolved |
| US-16 | As data owner, withdraw authorization or remove one assessment | Other assessments and original customer files remain intact |

## Measures for the first pilot

Measure privately with consent. Record denominators, exclusions, the software version and the comparison workflow. All thresholds are proposals. The team has yet to measure them in a real pilot.

| Question | Measurement and proposed decision rule |
|---|---|
| Does the evidence change the review? | Have the reviewer state a decision using their usual workflow first. Record whether a conflict or missing assumption changes the decision or adds an actionable check. Document cases where existing tools already suffice. |
| Can people use the report? | At least 4 of 5 representative participants complete the synthetic comparison unassisted within 15 minutes and explain a conflict. All five must understand that no policy is applied. |
| Is the evidence defensible? | For every reviewed run compare independent checks, mandatory fields, eligible pairs and evidence hashes. Any mismatch blocks reliance on that run. |
| Are diagnostic outcomes acceptable? | Before seeing final cases, record the customer's minimum correctness and maximum identification time relative to full collection. Measure both on fresh cases with labels withheld from responders. Missing thresholds or samples leave the review open. |
| Does the work pay for itself? | Track preparation and reviewer hours, current process time, modeled net bill benefit, fee and actual delivery costs separately. Use [Phase 02](PHASE-02-CUSTOMER-VALIDATION.md) for price tests. Treat realized savings as unknown without comparable actual invoices. |

## Scope decisions before implementation

| Open question | Working choice | Evidence or owner for revision |
|---|---|---|
| Can a customer provide suitable cases? | Ordered, categorized JSON with existing lab limits | Two design partners and a data owner test preparation effort and independence of later incidents |
| Does this add value to existing tools? | Focus on a pair of diagnoses that collide under a named outage | Five discovery interviews and a comparison with current review tools, including a manual check |
| What if current collection is a subset of available signals? | Prepare the dataset with exactly the current baseline fields | Operator confirms the baseline or prepares a new version. Arbitrary baseline selection is deferred |
| How should the local UI run? | Customer-controlled, offline, single operator | Phase 04 compares a packaged client and loopback-only delivery, defines storage and access controls, and measures resource use |
| Can pricing map to telemetry? | One fixed-plus-variable invoice with a floor, or an explicit unknown | Budget owner supplies unit mapping and relevant contract structure |
| What if no alternative works? | Keep the baseline, document gaps and request fresh evidence | Reviewer identifies whether better source diversity or missing cases could resolve the ambiguity |

## Handoff and change control

The [charter](PHASE-01-PRODUCT-FOUNDATION.md) sets scope. [Market research](PHASE-02-MARKET-RESEARCH.md) motivates the focus on pre-change diagnostic risk. The [operating guide](../OPERATIONS.md) describes today's product. For future implementation use the requirements document for behavior, the UX document for interactions and the acceptance document for observable tests. Resolve discrepancies by updating the linked IDs together.

Phase 04 can investigate architecture and benchmarks against this draft. Keep scope provisional until discovery evidence and owner decisions are recorded. Before any pilot, review the acceptance evidence, customer permissions, support path and unresolved risks. No gate here authorizes a production change.
