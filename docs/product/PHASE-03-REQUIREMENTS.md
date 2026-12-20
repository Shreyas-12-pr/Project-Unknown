# SignalTrial · Functional and non-functional requirements

[Product overview](PHASE-03-PRD.md) · [Interaction design](PHASE-03-UX.md) · [Acceptance plan](PHASE-03-ACCEPTANCE.md)

**Provisional P0 specification · 20 December 2026.** “Must” describes a proposed acceptance condition for the supervised pilot. Existing behavior is documented in [lab.py](../../lab.py), [trial.py](../../trial.py), [report.py](../../report.py) and [evaluate.py](../../evaluate.py). The research release has no guided customer workspace.

## ST-001 · Assessment setup

- **FR-01** Offer a synthetic demo and an authorized local assessment. Give each assessment a unique local ID, mode, service alias, decision owner alias, proposed cut and purpose. Isolate demo history. Label the demo on every screen and export. Never populate an assessment from the previous customer's state.
- **FR-02** Before opening customer files, record the data owner's authorization reference, local workspace, permitted export audience and retention deadline with time zone. Refuse access if absent, expired or withdrawn. Display the offline boundary and that local exports can contain sensitive aliases.
- **FR-03** During setup and import, collect the source dictionary, signal order, positive cost weights and unit description. Confirm that full collection represents the current service. Record how diagnoses were obtained, the categorical thresholds and the relative order and independence of training, holdout and challenge windows. Keep this metadata separate from signal readings. Mark unknown independence explicitly.

## ST-002 · Import contract

- **FR-04** Read UTF-8 JSON with an optional byte order mark. Accept one dataset and an optional later challenge file. Reject duplicate object keys, malformed bytes, trailing content, nonstandard numeric literals and input above 2,000,000 bytes **per file**. Enforce the laboratory limits below even when the lower-level solver accepts more.
- **FR-05** Reject violations of the following schema before fitting. Preserve JSON field order throughout. Never convert strings to integers, fill gaps, reorder keys or silently truncate data. A syntactically valid row cannot prove that the readings are in the correct order. Require the operator to confirm the displayed mapping.
- **FR-06** Identify the file role, JSON path or one-based row and field, expected format and recovery action without including raw values or full file paths. Allow replacement and revalidation. Keep the last completed run unchanged. Missing evaluation evidence is distinct from malformed input.

| Element | Contract |
|---|---|
| Dataset | Object containing exactly `signals`, `train` and `holdout`. The last two are arrays. Training must include at least two diagnoses. |
| Signals | Ordered object of 1–12 unique nonblank names. Each value is `[sourceGroup, weight]` with a nonblank string group and positive integer weight. One collector can supply several fields. |
| Challenge | Array of incident rows using the same order. Omitted or empty means no challenge evidence. No refitting from these rows. |
| Each row | `[id, diagnosis, ...readings]` in exactly the declared order. ID and diagnosis are nonblank strings. IDs are unique across all windows. Readings are categorical strings or integers. Reject nulls, booleans, fractional values, missing readings and blank strings in the pilot. Keep case and string representation. |
| Entire run | At most 100 rows across the three windows. An empty holdout is allowed for exploration. Require fresh, eligible comparisons for a complete assessment. |
| Data preparation | Use pseudonyms. Keep credentials, raw logs, names, timestamps used as identifiers and the answer label out of measurements. External review checks independence, leakage and source grouping. Format checks alone cannot do this. |

Use [sample.json](../../sample.json) and [challenge.json](../../challenge.json) for the complete example. Nonblank readings and explicit mapping confirmation are additional pilot checks. Existing research inputs keep their original semantics.

## ST-003 · Policies and search

- **FR-07** Always show full collection. Require a nonempty retained set for the buyer's proposal in a customer comparison. Show the removed set, retained total and delta from full collection. A baseline-only exploratory run is allowed and is labeled “No customer proposal.” Reject unknown or duplicate entries in a selection. Require a reason for each mandatory field and lock it in every proposed and generated set. Reject an imported proposal missing a lock.
- **FR-08** Preserve each candidate's origin, selected fields, cost, mandatory fields, fit windows and source-loss target. Match [trial.py](../../trial.py) for initial and additive results. Record when required fields were added after fitting. Do not claim these are optimal under locks. Mark a manual candidate derived from the demo grid as retrospective, even if entered manually.
- **FR-09** Enumerate permissible nonempty subsets including all locks for constrained refits on training plus holdout. For loss target `k` in 0, 1, 2, require differing signals from at least `k + 1` distinct groups for every differently labeled pair in the fit population. Choose minimum additive weight, then fewer fields, then lexicographic order of the selected names tuple in input order. Record choices tried, feasible counts by target and missing winners. Keep policy origins distinct even when two sets coincide.

| Policy | Information used | Special case |
|---|---|---|
| Full collection | Every declared signal | Cost equals the sum of all weights |
| Manual comparison | Operator-selected fields and declared origin | User discloses prior exposure to evaluation examples |
| Initial selection | Training only, target one source | Existing solver breaks equal cost and size by its input-order bit mask |
| Additive repair | Keeps initial fields and uses holdout conflicts | Available only when the initial selection fails holdout and full collection separates those pairs. Minimize extra weight, then additional mask |
| Constrained refits | Training plus holdout, separate targets 0, 1, 2 | An absent winner means infeasible for that target. Continue to show baseline and any evaluable manual candidate |

For the same freeze of inputs, changing challenge readings must never affect fitted selections or search counts. After a user revises a policy using visible challenge results, mark reuse as retrospective and request a new independent window. Record a declaration for prior exposure outside the workspace. Local file hashes can detect exact reuse, never prove independence.

## ST-004 · Independent replay and conflicts

- **FR-10** Compare unordered pairs with different diagnoses. Assign each eligible pair to the latest window that contains either incident. Training compares training against itself, holdout adds training–holdout and holdout–holdout, and challenge adds earlier–challenge and challenge–challenge. Keep denominators invariant across policies. A shared incident creates dependent comparisons.
- **FR-11** Compare ordered fingerprints of retained readings with all selected groups present and then with each selected source group removed in full. A pair fails if any fingerprint comparison yields equality. Count each failed pair once per policy and split. Report the no-loss collision first if present. Otherwise report the first colliding group in sorted order. Check the complete pair set against a separate implementation counting distinct differing groups. Any discrepancy invalidates the run and blocks normal export.
- **FR-12** Compute the sets of failed pairs for baseline and each candidate before limiting visible examples. Use the set difference for new conflicts and the intersection for inherited conflicts. Retain counts for each category. Show up to five example pairs per policy and window in stable input-pair order, flag omitted examples, and offer a local view of the first new failure when one exists. Show aliases, diagnoses, split, outage, retained differences and lost clues. Derive raw drill-down locally only while authorized inputs are available.

Today the replay returns totals and five examples and the automatic solver cross-check covers only certain initial results. The complete pair-set comparison and all-policy checks above require additional implementation. Never infer new conflict counts by subtracting totals or comparing only the first examples.

## ST-005 · Results and decision logic

- **FR-13** Pin the baseline and manual proposal. For alternatives show eligibility, cost, delta, signal names, origin, fit windows, loss target and failures over checked pairs for each window. All displayed audits use zero or one missing source, even for a two-loss fit. Rank within each status by weight, field count and stable policy name. Make the sorting rule visible.
- **FR-14** Use this decision order. Evaluate the first matching rule within each layer. Show reasons for all underlying issues. An empty denominator appears as “No eligible pairs” and never as 0% failure. Never calculate an accuracy percentage from the pairs.
- **FR-15** Separate replay outcome, evidence independence, financial scenario and human disposition. A missing proposal, synthetic mode, disputed provenance, unresolved baseline conflict or missing independent evidence prevents a favorable pilot conclusion. A blocked exploratory alternative does not invalidate a different, independently checked proposal.

| Layer | Condition in precedence order | Presentation and available action |
|---|---|---|
| Run | Bad input, cancellation, verifier disagreement or failed persistence | No usable new run. Correct inputs, retry or recover. Preserve prior history |
| Fit | No feasible subset for a target | “No feasible set for this target.” Show why and keep other results |
| Policy | One or more failed pairs in any window | **Blocked**. Inspect collisions or keep the baseline |
| Policy | No failures and at least one window has zero checked pairs | **Incomplete**. Request eligible records |
| Policy | No failures and every window has eligible comparisons | **Review only**. Inspect independence, alert dependencies and costs |
| Review | Any unresolved evidence or economic issue | Record “Needs evidence” or “Retain baseline” with reasons |
| Review | All conditions in FR-23 satisfied | Permit “Investigate further.” The service owner controls any subsequent change outside the workspace |

## ST-006 · Evidence and lifecycle

- **FR-16** Save an immutable successful run and its versioned manifest in the authorized local workspace. Associate subsequent notes, scenarios and decisions by revision. Preserve the original. A retry after an interrupted save must expose at most one committed run for that request. A deliberate rerun receives a new ID.
- **FR-17** List only runs from the selected workspace, newest first, with date, mode, service alias, input fingerprint prefix and result. Open read-only. A replay needs authorized matching source bytes and recorded configuration. Flag changed inputs or engine versions, require a new run and allow a side-by-side provenance comparison. Preserve unsupported historical schema versions without silent conversion.
- **FR-18** Preview the local package and destination, then write consistent versioned JSON and offline HTML with a manifest. Default to a summary that omits incident aliases and individual readings. Offer a separate, explicitly confirmed detailed export for permitted recipients containing selected example aliases and outage reasons. Neither export includes raw input rows, local paths, secrets or free-form private notes. No silent overwrite. Reports must disclose omissions. A failed export leaves the original run available.

### Minimum records for Phase 04

| Record | Required data and links |
|---|---|
| Assessment | Unique ID, mode, service and owner aliases, purpose, permission reference, storage and expiry, approved audience, split provenance and source dictionary |
| Run | Unique run and request IDs, assessment ID, UTC time, schema and engine versions, SHA-256 of each supplied file and relevant code, order, row counts, locks and reasons, manual policy and provenance, fit targets, exact settings, search counts, outcome and verifier result |
| Policy audit | Run and policy IDs, fit scope and target, fields and total weight, each window's checked/failed/new/inherited counts, example references and outage reasons, status and limitations |
| Billing revision | Run and policy IDs, revision, currency, horizon, mapping, unit quantities, assumptions, formula version, invoice scenarios, evidence status and reviewer alias |
| Review revision | Run, proposal and applicable billing revision, reviewer and owner aliases, UTC time, diagnostic thresholds and measurements, dependencies, gaps, disposition, reason and superseded revision if any |
| Export manifest | Schema, immutable run and revision references, generated time, redaction mode, included files and their digests, limitations and synthetic flag. Keep machine paths and permissions metadata local |

A detailed package can identify pseudonymous incidents. Limit access to its intended recipients. Digests let a reviewer compare bytes with a trusted local record. They cannot establish who approved the report. History may remain reviewable without the original files, with detailed readings unavailable. Reproduction requires source files.

## ST-007 · Billing sensitivity

- **FR-19** Require a currency, billing period, confirmed mapping from each policy to billable units, provenance and consistent units before calculating. The pilot supports a single monthly fixed charge, minimum, per-unit rate and whole-number nonnegative units. Represent money as integer minor units in one currency. Reject negative inputs, non-finite values and nonpositive or fractional month counts. Unsupported tiers, commitments, unknown mappings or mixed currencies show “Unmodeled” with the reason. No automatic conversion from solver weights.
- **FR-20** For each scenario, calculate monthly invoice as `max(minimum, fixed + units × rate)`. Compute monthly gross difference as baseline invoice less candidate invoice. Period net is `months × (gross difference − extra monthly cost) − setup − assessment fee − other one-time costs`. Use exact arithmetic. Show zero and negative differences. Highlight where a floor prevents further reduction. When the monthly gross difference exceeds extra monthly costs, divide total one-time costs by that monthly net to show simple payback in months. Otherwise show “No positive payback.”
- **FR-21** Preserve the scenario assumptions with each revision. Distinguish illustrative inputs, customer-confirmed inputs and realized billing evidence. Calculated results are always modeled. Retain technical warnings with each scenario. A cheaper bill cannot clear a replay failure. Changes to billing invalidate the prior financial review for the new revision only.

## ST-008 · Human review and retention

- **FR-22** Record an independent reviewer's alias, baseline, proposed set, alert and audit dependency checks and diagnostic evaluation. Record thresholds before the final evaluation, the eligible case count, the number correctly diagnosed and the agreed time measure for both conditions. The reviewer uses fresh examples outside fitting and replay, with the diagnoses hidden from responders. Preserve missing or disputed findings.
- **FR-23** Record an owner disposition with author alias, timestamp and reason. Always allow retaining the baseline or requesting evidence on a completed run. Allow further investigation only for an authorized customer case with both baseline and selected proposal at Review only, independently confirmed data, locked fields intact, satisfactory dependency and diagnostic checks by a separate reviewer, and positive modeled period net using confirmed terms. A revised decision references the superseded record. There is no deploy action.
- **FR-24** On expiry or withdrawal stop processing, clear transient data and prevent further reading and export. Allow the data owner to remove the selected assessment's managed history, temporary copies, derived files and reviews after a scoped preview and confirmation. Show partial failures and retry remaining items. Preserve unrelated assessments, original inputs and external copies. Tell the owner which external exports or backups require separate handling.

## Non-functional requirements

Targets are provisional. Verify on release candidates using the [acceptance plan](PHASE-03-ACCEPTANCE.md). Record measured results before revising budgets.

| ID | Property | Proposed target and measurement |
|---|---|---|
| NFR-01 | Correctness | Zero pair-set differences between replay and an independent oracle on all supported fixture families. Zero omissions of locked fields |
| NFR-02 | Reproducibility | Same input bytes, code and settings yield identical material results across three reruns. Compare policies, order, counts, costs, statuses and examples after excluding generated IDs and times |
| NFR-03 | Capacity | Accept the documented inclusive limits. Reject the first excess field, record or byte before subset enumeration. Evaluate at most 4,095 nonempty candidates for 12 fields |
| NFR-04 | Responsiveness | On the reference machine, 95th percentile file validation within 2 seconds and full analysis within 30 seconds on the defined upper-bound fixture. Progress visible within 1 second. Peak application memory ≤512 MiB |
| NFR-05 | Reliability | Acknowledge cancel within 1 second, stop work within 5 seconds, and leave no selectable partial result. After injected write failures, every previously committed report remains readable |
| NFR-06 | Local operation | Entire import-to-report flow works disconnected. Zero outbound requests, third-party resources, analytics, external upload or production writes, including when opening a report |
| NFR-07 | Data minimization | No raw readings, direct identifiers, file paths or free-form private notes in application logs or error messages. Export obeys FR-18. Display supplied content as inert text |
| NFR-08 | Retention | No reads or exports from expired or withdrawn assessments. Scoped deletion reports every unresolved managed artifact and leaves unrelated material intact |
| NFR-09 | Accessibility | All actions operable by keyboard with visible focus and accessible names. Announce errors and status changes. Text contrast ≥4.5 to 1, large text and control boundaries ≥3 to 1. Meaning always available in text |
| NFR-10 | Layout and portability | Complete core flow at 320, 768 and 1,280 CSS pixels and 200% zoom. Horizontal scrolling confined to labeled data regions. Check Windows and Linux desktop flows and offline reports |
| NFR-11 | Compatibility | Existing research commands and checked-in synthetic evidence stay reproducible. Keep historical formats readable or explicitly signal unsupported versions and preserve originals |
| NFR-12 | Usability | At least 4 of 5 representative first-time participants finish the synthetic task in 15 minutes without coaching and all five explain the human decision boundary. Log actual sample size and failures |
