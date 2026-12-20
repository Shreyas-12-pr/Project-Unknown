# SignalTrial · Experience and workflows

[Product overview](PHASE-03-PRD.md) · [Requirements](PHASE-03-REQUIREMENTS.md) · [Acceptance plan](PHASE-03-ACCEPTANCE.md)

**Provisional UX specification · 20 December 2026.** These are design layouts for the local pilot. The examples use the repository's synthetic records. The operator should be able to answer three questions in sequence.

1. Which records and sources does this assessment cover?
2. Which incidents become harder to distinguish after the change?
3. What does the evidence allow the service owner to conclude?

## Navigation and state

The workspace has two entry points, **New assessment** and **History**. A new assessment offers **Explore sample** or **Use local records**. Keep demo and customer workspaces visibly separate. In a run, show service alias, mode, run identifier where available, custody deadline and the step list. Actions for viewing, saving and exporting must state what happens locally.

| Step | Main task | Forward action | Back or alternate path |
|---|---|---|---|
| S1 · Scope | Identify the decision and permitted data | Continue to data | Explore sample or discard draft |
| S2 · Data | Validate files, sources and evaluation windows | Confirm mapping | Replace a file or edit scope |
| S3 · Policy | Lock required fields and define the proposed retained set | Run comparison | Edit mapping or run a baseline exploration |
| S4 · Run | Follow validation, search, replay and save | Open results after durable save | Cancel or recover |
| S5 · Results | Compare baseline with the proposed cut | Inspect conflicts or review evidence | Open optional billing or fork a new run |
| S6 · Conflict | Explain an individual collision | Return to comparison | Open another example or prepare a revision |
| S7 · Billing | Check invoice effects and assumptions | Save scenario | Skip with an explicit reason |
| S8 · Review | Record what was checked and what remains unknown | Save decision | Request more evidence or retain baseline |
| S9 · History and export | Reopen, compare, export or remove records | Preview export | Return to a named run or manage retention |

**Draft → Validated → Ready → Running → Saved → Reviewed** describes assessment progress. A saved run can contain blocked or incomplete policies. A completed review can ask for more data. Report export does not change evidence status. Deletion and expiry restrict access independently of progress.

- Before running, edits to files, order or grouping clear the mapping confirmation and dependent policy checks. Preserve still-valid user entries and explain any fields that need re-entry.
- After saving, edits to scope, input or policy start a linked draft. Keep the original accessible until its retention deadline. New billing or decision revisions keep the same run with an explicit revision trail.
- Returning from details restores the prior filter, selected policy, scroll and keyboard focus. Leaving a dirty draft prompts to stay or discard. Clear unsaved input on confirmed discard.
- Reuse of an inspected challenge window requires a prominent “Retrospective” marker. Ask for fresh records before treating the comparison as independent.

## Screen specifications

### S1 · Scope and first use

Give first-time users the task “Compare a checkout monitoring cut and find the clue that disappears.” Show the sample source and fixed example outcome only after the run. A demo does not need an account or customer authorization.

In local mode request service and owner aliases, purpose, baseline description, data owner reference, storage destination, audience and retention deadline. Show the statement “Files stay on this workstation. A detailed report may contain incident aliases.” Block the file chooser until the authorization information is valid. Offer **Return to sample** without transferring files or values.

### S2 · Files, checks and split provenance

Use separate labeled file controls for the dataset and later challenge, each with a keyboard-accessible browse action. Show file role and size. Group errors by file and link each summary entry to the affected field. Expand the first error on validation, keeping valid sections intact. Avoid file contents in error text.

Sample layout after validation

```text
Checkout                                         Synthetic example
8 signals     5 collector groups     13 records

Window       Records    Eligible pairs      How the data is used
Training           6                13      Initial fit and refits
Holdout            3                17      Check initial fit, then repair
Challenge          4                33      Evaluation only

Column   Signal             Source         Weight
1        http_status        gateway            12
2        edge_latency       gateway             5
3        queue_depth        worker              9
…        Show all 8 fields

[ ] The field order and collector groups match the source records.
[Replace dataset]                              [Confirm mapping]
```

The operator can inspect the complete ordered dictionary and grouped failure sources. Explain that HTTP status and edge latency disappear together. Collect split provenance separately, including whether any later cases influenced manual choices. Empty later windows allow exploration with a visible evidence warning. Do not place a zero in an empty failure-rate display.

### S3 · Retained signals

Pin the baseline total and show the live retained count and cost beside it. Group controls by source. Each row has a retained checkbox, weight, required indicator and an editable reason for making it mandatory. Keep locked fields selected. “Remove optional fields” preserves every lock. A separate action resets the proposal to full collection.

For a customer run, ask where the proposal came from and whether it has already been evaluated on these cases. Show removed fields before running. Changing a weight or source returns to mapping confirmation. Show the three fit targets as advanced information with the explanation “Every result below is checked against one source loss.” Keep customer proposals separate from suggestions fitted by the engine.

### S4 · Run progress

Show the current stage as text. Present actual candidate counts when known. Use an indeterminate progress indicator during stages without a known total. Keep the interface responsive, suppress double submissions and provide **Cancel run**. After cancellation return to the prepared policy. Show a new history entry only after the successful save. No automatic retry of a failed comparison.

### S5 · Results and policy comparison

The primary view compares the current baseline with the customer's proposal. Keep both visible while sorting other candidates. Show fit provenance, retained fields, required locks, counts by split, and inherited versus new conflicts on expansion. Label the demonstration comparator's origin. Explain that pair counts can share records.

Sample layout using the bundled demonstration

```text
Checkout  /  Synthetic example                          Run 0001
Failed incident pairs / eligible pairs · one source loss

Policy                   Units    Train   Holdout   Challenge    Result
Full collection            100     0/13      0/17        0/33    Review only
Manual · synthetic grid     73     0/13      0/17        0/33    Review only

Other candidates                                  [Show all 5]
Additive repair             29     0/13      0/17        3/33    Blocked
Initial selection           20     0/13      2/17       10/33    Blocked

Additive repair used training and holdout. All 3 later conflicts
are new relative to full collection.
[Inspect 3 conflicts]    [Check billing]    [Review evidence]
```

Show the selected candidate's fit windows beside the results. For the retrospective comparator display “Selected on synthetic scenarios. Independent evidence is still needed.” For a policy with no conflicts include “Review only. Passing these examples does not authorize a change.” A zero-loss or two-loss fit carries its own target label even though the score uses a one-source outage.

### S6 · Conflict detail

Start with the first new conflict, when one exists. Allow navigation by split, new or inherited status, and incident alias among the displayed examples. Show both records, the missing group and the decisive lost differences. For a collision before any outage, explain that the readings already coincide. List how many examples are shown out of the total. Keep the detailed reading view local and available only when the matching authorized inputs are present.

Example from the 29-unit additive repair

```text
Challenge · New conflict · Lost source: gateway
Incident                    10 · worker      12 · gateway
http_status                 502              503           Removed by outage
edge_latency                  0                0           Removed by outage
pool_full                     0                0           Retained
checkout_probe            error            error           Retained

Only HTTP status separated these records in the selected policy.
The two remaining readings match when the gateway disappears.
[Compare to full collection]                     [Back to results]
```

Full collection has extra differences in queue depth, worker retries and trace detail. They survive this gateway outage. Display such differences as clues for the reviewer. A field that separates this pair may still fail for another pair. A revised proposal requires another run.

### S7 · Optional billing

Show weight totals and billable quantities in separately labeled sections. Default customer billing to **Unmodeled**. Confirm currency, service, unit mapping, price provenance, fixed charge, rate, minimum, months and extra costs. Show the calculation beside each scenario. Unsupported contracts retain the reason without displaying a monetary benefit.

For the fictional example show the same ₹90,000 invoice at 80 and 73 units. Explain “The minimum invoice applies at both volumes. Cutting seven more units saves ₹0 per month here.” Show the selected policy's diagnostic status beside its modeled benefit. A saved scenario updates neither field selection nor replay outcomes.

### S8 · Human review

Show a read-only evidence summary followed by a checklist for provenance, required signals, alert and audit dependencies, independent cases, correctness, response time and bill mapping. Each check supports **Verified**, **Failed** or **Unknown** with an explanation. Record customer-defined diagnostic criteria before opening the independent results section. Keep the separate evaluation outside the fitting dataset.

The reviewer supplies evidence and the service owner records one of the following.

| Disposition | When available | What happens |
|---|---|---|
| Retain baseline | Any completed run | Record why the proposed cut will be set aside |
| Needs evidence | Any completed run | List the missing evidence, responsible role and next review |
| Investigate further | All FR-23 checks satisfied | Save the owner's reason and identify the external decision process |

Expose the exact reasons why further investigation is unavailable. A sample may demonstrate a review without asserting customer sign-off. No confirmation changes production. Revising a decision creates a new record and preserves previous timestamps and reasons.

### S9 · History, reports and retention

History lists the newest saved runs in the active workspace. Select two runs to compare input fingerprints, versions, retained fields, assumptions and outcome. If inputs, field order or eligible pairs differ, show “Different evidence sets” and withhold aggregate improvement claims. A missing source file leaves the stored summary readable while authorization is valid.

Export is available after any valid saved comparison, including a blocked one. A report without a decision states “Review pending.” Preview the exact sections, redaction option, audience, destination and expiry guidance. Default to summary. Detailed export needs explicit confirmation of permitted recipients and inclusion of incident aliases. Confirm completion with the written filenames. A failure reopens the preview and leaves the existing run intact.

For deletion, list managed items for that assessment and explain exclusions. Confirm by assessment alias. If permission expires mid-session, clear visible data, stop the run or export, and allow only the scoped cleanup path for the data owner. Show recovery instructions for any items that could not be removed.

## End-to-end journeys

| Journey | Path | End condition |
|---|---|---|
| First demonstration | Sample → confirm mapping → run built-in comparison → expand additive repair → inspect 10/12 → export summary | Participant can explain the lost clue and the limits of a successful replay |
| Customer proposal | Scope → validate → lock mandatory fields → enter retained set → run → compare → model bill → independent review → disposition | Owner can retrieve a versioned assessment with assumptions and risks |
| Reject or revise | Open blocked result → inspect baseline and new conflicts → retain baseline or fork proposal | Original persists. Reused evaluation records carry a retrospective warning |
| Missing evidence | Run without challenge → inspect incomplete policy → request records → start a new run with fresh cases | The first run remains incomplete. The second has distinct provenance |
| Access ends | Withdraw or reach deadline → block reading and export → preview cleanup → confirm → verify | Managed copies removed or residual items explicitly identified |

## Failure and empty states

| Condition | Message | Recovery |
|---|---|---|
| No history | “No saved assessments in this workspace.” | Explore sample or start a review |
| Permission missing | “Record the data owner's permission before selecting files.” | Return to scope |
| Malformed row | “Training row 4 needs 8 readings. Found 7.” | Repair source and replace file |
| Too many signals | “This assessment supports 12 signals. The file declares 13.” | Prepare a separately justified scope |
| Mandatory field missing | “Your proposal excludes a required field.” | Show the field and restore it |
| Missing challenge | “Later records are missing. This run can only support exploration.” | Add records or continue with warning |
| Baseline collision | “Full collection already leaves some incidents indistinguishable.” | Inspect baseline evidence and review the data map |
| Verifier disagreement | “The two checks disagree. No report was issued.” | Give a local diagnostic reference and allow retry |
| Save or export error | “The write failed. Your last saved comparison is unchanged.” | Choose an authorized writable location or retry |
| Expired access | “Access has ended. The data owner can manage remaining local copies.” | Restrict to the cleanup view |

## Accessibility and responsive behavior

Use progressive disclosure with a descriptive page title and one primary next action. Provide visible text for all statuses, focusable help for unavailable actions and non-color cues for every difference. Retain logical keyboard order, focus the first validation error on submission and return focus to the triggering control after closing a panel. Announce stage and completion changes without reading every candidate count.

On wide views put the comparison and detail side by side. On narrow views open detail as a named screen with a back action. Stack form controls and keep table headers associated with their cells. Only the labeled comparison region can scroll horizontally. Provide an equivalent per-policy list and a linear printable report. Use the charter's proposed palette subject to measured contrast. No remote assets are needed.
