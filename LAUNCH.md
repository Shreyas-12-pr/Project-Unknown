# Pilot and launch kit • drafts, unsent

See the [private launch decision and runbook](docs/product/RELEASE-REVIEW.md) for the current release. Keep this kit internal until the relevant approvals are recorded.

## Buyer and offer

Start with the engineering manager responsible for a single checkout service approaching a monitoring renewal. A pilot is useful when a specific reduction is under consideration and separate incident records already exist.

**Customer-facing pitch**

Before dropping a monitoring signal, find out which past outages would start looking the same. SignalTrial replays an approved incident sample offline, removes one source at a time and lists concrete conflicts. Take away a comparison of your current policy, your proposed cut and other options to investigate. Nothing changes in production.

**Outreach draft**

Subject — Could your next monitoring cut hide a past incident?

Hi [Name], how does your team check that a proposed monitoring cut preserves the clues needed during an outage? I’m testing an offline replay that shows specific incident pairs that become indistinguishable if a collector disappears. Would you be open to a 20-minute review using synthetic examples? No logs or credentials needed for the conversation.

## Paid evaluation draft

Proposed test fee ₹30,000 for one service, up to 12 categorized signals and 100 pseudonymous incidents. This is an untested quote. A real engagement requires agreed scope, authorized contracting, a payment channel and customer approval of data handling.

| Day | Activity | Deliverable |
|---|---|---|
| 1 | Agree on mandatory signals, outages, existing baseline and budget | Approved scope and exclusions |
| 2 | Customer prepares local training, holdout and later records | Data dictionary and split manifest |
| 3 | Compare proposed cut with full baseline and refits | Cost and conflict report with examples |
| 4 | Independent engineer replays later incidents without seeing labels and checks alert dependencies | Review notes and stop conditions |
| 5 | Reconcile invoice effects and present findings | Written decision and remaining risks |

Accept the report if every policy has traceable inputs, cost assumptions and failure examples or a documented absence of conflicts. A recommendation to retain all signals is a valid outcome. No change is authorized by this report. Reject reduced policies with new conflicts, impaired alerts, degraded diagnostic accuracy or nonpositive customer benefit. Retest any repair on a fresh window.

## Scorecard and pricing experiment

Ask five unrelated teams what their most recent proposed cut was, how it was reviewed, the cost of an incorrect decision, who signs off and whether the sample can be prepared. Use a private copy of pipeline.csv outside Git and record responses with aliases. Two willing teams and one paid pilot are proposed learning milestones. A signed offer alone is not revenue received.

The fictional example uses 100 units, ₹10,000 monthly fixed cost, ₹1,000 per unit and a ₹90,000 invoice floor. At 73 and 80 units the same invoice results. Avoid discarding further diagnostic information once the bill stops falling. A ₹30,000 fee less ₹18,000 labour, ₹4,000 support and ₹3,000 sales effort leaves ₹5,000 contribution before overhead, tax and product development. Break-even fee is ₹25,000 at those assumptions. No earnings have been realized.

## Production and expansion gates

1. Release engineering — independently review the source, test target operating systems and representative data volumes, benchmark memory and latency, verify artifact signatures and test rollback. Assign a support owner. Preserve the read-only boundary.
2. Customer proof — obtain written approval, a real invoice comparison, independent replay and engineer sign-off. Record conflicts per pair, diagnostic correctness, time to identify failures and retained signal coverage. Verify a paid transaction before marking the first customer.
3. Repeatability — test three unrelated services. Stop if the workflow requires extensive custom preparation or buyer value disappears after invoice floors and staffing. Test recurring review only if teams repeat the work.
4. International launch — select a second market from inbound demand. Validate local contracts, currency, tax, data location, language, support hours and payment arrangements before accepting orders. Start with offline delivery. No international sales or deployment have occurred.
5. Division gates — maintain a reliability product track and a computational geometry research track. For geometry, build the seven-cube pair from evidence/shadows.txt, use identical bonded cubes and compare real silhouettes and stability. Interview educators about a spatial reasoning kit. Allocate a separate team only if there are paying buyers, measured delivery margins and an accountable operator. Both tracks currently share this local research package.
