# SignalTrial | Phase 07 commercial operations

**Decision · Rehearse the first pilot. Keep selling, collection and customer data processing subject to the approvals below.**

The offline workspace can price a supervised assessment, compare the buyer's bills, record milestones and check receipt arithmetic. The proposed price is unvalidated. The [research assumptions](../../business.json) still record zero interviews, partners and paid pilots. No signed customer scope, processing approval, settled payment, measured customer savings or validated delivery margin accompanies this release.

[Offer](pilot/Offer.md) · [Pilot agreement](pilot/Pilot-Agreement.md) · [Data schedule](pilot/Data-Schedule.md) · [Delivery review](pilot/Delivery-Acceptance.md) · [Payment checklist](pilot/Payment-Checklist.md)

## Run a rehearsal

1. Extract the project. On Windows open [Open-SignalTrial.cmd](../../Open-SignalTrial.cmd) or run `py -3 -m workspace_ui`. On Linux run `python3 -m workspace_ui`. Keep the terminal open. Use Python 3.10+ with SQLite.
2. Choose **Commercial → Download pilot kit**. The ZIP contains the five blank Markdown drafts above. Copy drafts to an approved private location for review. Never fill in the tracked source files. Keep the preview on synthetic records while security and handling approvals are outstanding.
3. In **Delivery economics**, change hours from 20 to 30 and recalculate. Contribution falls from ₹5,000 to −₹4,000. Change back to 20. Check the support cost, available hours and overhead assumptions with the delivery owner.
4. Choose **Start checklist → Rehearsal**. Record each simulated milestone with a different stable alias such as `DEMO-001` through `DEMO-008`. Keep a private cross-reference. Use a new series for a second rehearsal.
5. At invoice, enter the synthetic tax amount `0`, total `30000` and invoice alias `DEMO-006`. Zero is a fixture, never a tax decision. At reconciliation, re-enter `DEMO-006`, select **Test** and **Settled**, use gross `30000`, fees `100`, credit `29900`, bank alias `CREDIT-001` and payment alias `DEMO-007`. Try a one-paise mismatch first to see the rejection.
6. At closure, enter `25000` direct costs excluding payment fees. The resulting ₹4,900 contribution is 16.33% of the fee. Test **Flag an exception** to freeze a checklist after a simulated refund. **Remove** deletes the selected local checklist after reference confirmation.
7. Choose **New assessment → Explore sample**, confirm the mapping and run the comparison. Choose **Check billing**, verify the hypothetical inputs and save. Change the candidate from 73 to 80, confirm again and save a new revision. Both reach the invoice minimum. Return to the policy comparison and inspect the blocked repair. No price can resolve its three challenge conflicts.

## Offer and validation

| Package | Buyer receives | Commercial decision |
|---|---|---|
| Synthetic walkthrough | A replay of the bundled example with no buyer files | Free discovery. Confirm the upcoming decision and responsible buyer |
| Supervised pilot | One service, up to 12 categorized signals, 100 combined records, two files up to 2,000,000 bytes each. One baseline, one manual proposal, available alternatives, a report and a review | Proposed ₹30,000 once, before separately reviewed taxes. Target five working days after approved inputs |
| Scope change | Larger exports, more services, additional reviews, adapters or custom analysis | Estimate separately, test capacity, document the variance and sign an amendment before work. Technical indexed limits of 16 signals and 256 records do not expand the offer |

First approach an engineering manager facing a specific monitoring cut before renewal. Ask how their last cut was reviewed, what could go wrong, who approves spend, how they procure this service and whether independent incident evidence exists. Use the [Phase 02 discovery protocol](PHASE-02-CUSTOMER-VALIDATION.md) before presenting the standard scope. Record the dated offer version, price, buyer role, budget process, accepted / rejected / countered / no response, reason and next decision privately. A counteroffer requires a new margin check.

The learning targets remain five independent interviews, two willing design partners and one independently reconciled paid pilot. Report counts with evidence and dates. Revisit recurring pricing only after genuine repeat demand across unrelated services. One pilot produces no recurring revenue metric.

## From qualification to closure

The checklist starts with a proposed fee and a random local identifier. The **Operator record** track records the user's attestations about external documents. It cannot authenticate a person, sign an agreement, approve a system, read a bank account or provide independent proof. Rehearsals and operator records are separate. Neither updates research counters. An abandoned first draft may be removed. Use a hold for exceptions after the first milestone.

| Step | Accountable owner | Evidence required before advancing |
|---|---|---|
| 1 · Qualify | Commercial lead | Decision, service alias, owner, sample feasibility, positive contribution estimate, offer ID and expiry |
| 2 · Sign | Both authorized parties | Reviewed order, fee, authority, purchase approval, acceptance, dates, liability, cancellation, refund and dispute terms |
| 3 · Approve access | Customer data owner and security lead | Signed schedule, approved build and device, permitted fields, recipients, access deadline, incident contacts and deletion plan |
| 4 · Approve channel | Finance lead | Entity, invoice and tax review, approved payout route, successful test, named checker and support owner |
| 5 · Deliver and accept | Customer acceptor | Agreed report, review meeting, corrections resolved and written acceptance. A retain-all finding can qualify |
| 6 · Reconcile invoice | Finance lead | External issued invoice reference and due date. This flow assumes invoice on acceptance and fee plus reviewed tax. Use a separate process if timing or terms differ |
| 7 · Match receipt | Finance and independent checker | Same invoice alias, full settled INR payment, unique payment and bank aliases, gross less fees equals credit. Operator records require Live, rehearsals require Test |
| 8 · Close | Delivery and finance owners | Cost log, service acceptance, independent reconciliation, support closure, evidence of authorized deletion and lessons for the next quote |

The software enforces step order, explicit confirmations, revision checks, matching amounts and duplicate alias checks within each track. A person must check whether each underlying record is genuine, current and complete. Access and data removal deadlines take priority over payment or project delays. The checklist cannot grant access to an assessment.

**Delivery cadence** · Day 1 confirm scope, mandatory signals, outages and success criteria. Day 2 validate pseudonyms, split and dictionary. Day 3 compare the approved proposal, baseline and alternatives. Day 4 have an independent engineer check alerts, audit dependencies and blind diagnostic performance against agreed thresholds. Day 5 review limitations, economics, disposition and any corrections. Record missing evidence explicitly. Keep production change control with the customer.

### Payment exceptions

Use the [payment checklist](pilot/Payment-Checklist.md) for setup, invoice handoff, refund handling and evidence review. No gateway or production merchant is configured. The operator must check authoritative provider and bank records outside SignalTrial. For bank transfers, use zero settlement fees only if confirmed. No tax rate is inferred. Verify current invoicing obligations with the supplier's adviser and applicable privacy duties with counsel, including relevant [MeitY publications](https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa) for India.

The automated check covers one exact payment against one invoice and one credit. Reject pending, partial, wrong currency, duplicate or mismatched records. Withholding, instalments, foreign exchange, batch settlements and credits require manual reconciliation. Never adjust a field to force agreement. Flag a refund, dispute, reversal, cancellation or withdrawal even after closure. A hold is terminal in this preview. Retain the event, correct the authoritative register, suspend claims and obtain a new approval before any subsequent work.

## Buyer economics

Contract terms remain independent of solver weights. The workspace models one monthly INR rate with nonnegative whole quantities. Enter each volume, a shared unit, source, reviewer alias, mapping and all charges. Select **Unknown** for missing terms. Tiers, commitments, mixed currencies and incompatible units stay **Unmodeled**. A solver reduction alone supplies no invoice estimate.

Amounts accept up to ten whole digits and two fractional digits. All money arithmetic uses integer paise. Counts use up to nine digits. Displayed ratios round to two decimal places. Payback is simple and undiscounted.

- Monthly invoice = greater of minimum and fixed charge + units × rate.
- Monthly net = baseline invoice − candidate invoice − incremental monthly cost.
- Period net = months × monthly net − setup − assessment fee − other one-time cost.
- Payback in months = total one-time cost ÷ monthly net when monthly net is positive. Otherwise the result is **No positive payback**.

### Synthetic invoice sensitivity

Using the [F4 acceptance example](PHASE-03-ACCEPTANCE.md#f4--billing-example), assume ₹10,000 fixed, ₹1,000 per unit, ₹90,000 minimum, baseline 100, ₹20,000 setup, ₹30,000 assessment fee and 12 months. These example quantities are independent of a policy's displayed weight.

| Candidate units | Monthly invoice | Gross difference | Net over 12 months | Payback |
|---:|---:|---:|---:|---:|
| 100 | ₹1,10,000 | ₹0 | −₹50,000 | None |
| 90 | ₹1,00,000 | ₹10,000 | ₹70,000 | 5 months |
| 80 | ₹90,000 | ₹20,000 | ₹1,90,000 | 2.50 months |
| 73 | ₹90,000 | ₹20,000 | ₹1,90,000 | 2.50 months |
| 73 with ₹1,000 extra monthly and ₹2,000 extra once | ₹90,000 | ₹20,000 | ₹1,76,000 | 2.74 months |

At the floor, retain diagnostic clues unless a separate reason supports removal. A blocked replay remains blocked. Illustrative, customer-confirmed and invoice evidence describe the source of inputs. Every calculated result remains modeled. Establish realized savings separately with comparable actual invoices, volume and rate adjustments, observed implementation costs, independent review and the customer's permission. A fee receipt cannot prove customer savings.

Each revision belongs to its run and carries both technical statuses. Saving a new revision marks the latest decision pending and preserves earlier decisions with their original billing revision. Reports omit the financial scenario by default. Explicit approval adds the latest amounts and source category to HTML and JSON. Private mapping notes, meter text, reviewer aliases, evidence codes, earlier terms and pilot records stay out of the package. Check permissions for incident examples separately.

## Seller economics and quote decision

The editable planner starts from the [original assumptions](../../business.json) plus one requested pilot, 80 available delivery hours, zero added fees and zero overhead. The planner runs in memory. Changing a scenario never edits source files or existing checklists. The following amounts are hypothetical.

Direct cost = labor hours × loaded hourly cost + support + sales allocation + payment fees and other direct costs. Contribution = fee excluding pass-through taxes − direct cost. Margin = contribution ÷ fee. At ₹900/hour, ₹4,000 support and ₹3,000 sales, a 20-hour delivery costs ₹25,000. The proposed fee leaves ₹5,000 or 16.67% before overhead. The labor break-even point is about 25.56 hours. Even one additional unpriced day could turn this into a loss.

| Fee | Contribution at 15 hours | At 20 hours | At 30 hours |
|---:|---:|---:|---:|
| ₹25,000 | ₹4,500 | ₹0 | −₹9,000 |
| ₹30,000 | ₹9,500 | ₹5,000 | −₹4,000 |
| ₹40,000 | ₹19,500 | ₹15,000 | ₹6,000 |

**Hold or re-scope** if contribution is nonpositive, the buyer cannot defend the fee, the service lacks usable evidence or delivery conflicts with another commitment. Document effort for cleaning, independent review, reporting, support and sales without double counting. The calculator accepts a positive labor rate and whole delivery hours. Round planning hours up if necessary. Use the external cost log for actual fractional time and enter its total cost at closure.

Monthly delivery count is the smaller of requested work and whole pilots fitting available hours. This assumes identical pilots completed in the month. Fee revenue equals delivered count × fee. Modeled pre-tax result equals delivered count × contribution − monthly overhead. With a positive contribution, round overhead ÷ contribution up to find the minimum whole count covering overhead. A capacity ceiling is a limit, never a sales forecast.

| Requested | Delivery hours available | Delivered | Fee revenue | Direct costs | Overhead | Modeled pre-tax result |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 80 | 0 | ₹0 | ₹0 | ₹10,000 | −₹10,000 |
| 1 | 80 | 1 | ₹30,000 | ₹25,000 | ₹10,000 | −₹5,000 |
| 2 | 80 | 2 | ₹60,000 | ₹50,000 | ₹10,000 | ₹0 |
| 7 | 80 | 4 | ₹1,20,000 | ₹1,02,000 | ₹10,000 | ₹8,000 |

Only the final row includes ₹500 additional payment cost per delivery. Three requests remain unscheduled there. Covering overhead requires three deliveries in that scenario. Include legal, infrastructure, insurance, non-billable time, product development and a risk allowance where applicable. Actual bookings, accepted work, revenue recognized by finance, invoices, gross receipts, settlement fees, refunds, net bank cash and profit belong in separate columns of the approved accounting system.

## Storage and verification

- [Calculation code](../../signaltrial/commercial.py) uses decimal strings at the interface and integer minor units internally. [Milestones](../../workspace_ui/pilots.py) use local transactions with ordered revisions and track-specific evidence fingerprints. [Assessment history](../../workspace_ui/service.py) checks both review and billing counters. Existing runs without billing use revision zero.
- Assessment data remains in the demo or local workspace. Its access expiry and withdrawal apply to scenarios. Remove the scope to remove its saved decisions and billing history. Downloads require separate handling.
- Commercial records live separately under `~/.signaltrial/commercial` or the chosen workspace root. They contain random IDs, track, timestamps, amounts, event types, exception categories and hashed aliases. No automatic expiry is applied to this separate register. Use random, non-identifying codes, never actual credentials, payment instrument numbers, names or bank references. Fingerprints do not anonymize guessable codes. Follow the approved retention plan and remove records explicitly.
- The application provides no built-in sign-in, encrypted vault, independent audit log, payment webhook, document signing, invoice issuance or outbound messaging. Anyone with sufficient local access could change the ledger. Reusing a different alias, deleting a checklist or changing the workspace can defeat duplicate checks. The finance register remains authoritative.
- Reproduce with `python -m unittest -v test_commercial`, `python reproduce.py` and `python verify.py`. The [commercial tests](../../test_commercial.py) cover F4, input validation, rounding, capacity, concurrent revisions, access withdrawal, export permissions, alias duplication, cross-environment rejection, holds and closure. The [browser journey](../../test_workspace_browser.py) exercises the sample, default report, margin change, eight rehearsal stages and width checks where Chrome and ChromeDriver are present.
- Preserve [the research evaluation](../../evidence/commercial.json) and its **Hold expansion** decision. Opening a paid pilot requires a real counterparty, approved security and legal terms, finance setup and an authorized start. Claim a first paying customer only after independent reconciliation and exception review. Evaluate actual effort and outcomes before expanding.
