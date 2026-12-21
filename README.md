# Project UNKNOWN · SignalTrial

**[Launch the public workspace](https://signaltrial-workspace.sagepony4096.chatgpt.site/) · [Open the public SignalTrial demo](https://signaltrial.bonnyflounder128.chatgpt.site/) · Offline workspace 0.3.0-rc3 · Private evaluation** · [Quick start](START-HERE.md) · [Launch and support](docs/product/RELEASE-REVIEW.md) · [Website sources](product_site) · [Accessibility, search and performance review](docs/product/WEB-QUALITY.md)

SignalTrial helps engineering teams test a proposed monitoring cut before a renewal. Replay past incidents, see which failures could look identical during a collector outage and check the economics under the actual billing model. Project UNKNOWN also contains the separate ShadowSearch geometry experiment.

[Open the workspace](#open-the-workspace) · [Run the demo](#run-the-demo) · [Inspect the evidence](#what-the-experiment-found) · [Review your own data](#review-your-own-data) · [Operating guide](docs/OPERATIONS.md) · [Prior work](RESEARCH.md)

![Two synthetic incidents share an HTTP 502 and a failed checkout probe. Queue depth and trace category still distinguish them.](docs/replay.svg)

A gateway failure and a stalled worker can look identical to a customer. Both return HTTP 502. Both fail the checkout probe. If those are the only signals you retain, how will the on-call engineer tell which service to investigate?

SignalTrial searches for lower-cost combinations of signals, simulates the loss of each collector, and identifies the exact pairs of incidents that become indistinguishable. It runs offline and never changes a monitoring configuration.

> **Research release 0.2** · Python 3.10+ with SQLite · Standard library only  
> All included incidents and costs are synthetic. A passing replay is a reason to investigate a policy further. It does not authorize a production change.

## Launch in a browser

Visit [SignalTrial Workspace](https://signaltrial-workspace.sagepony4096.chatgpt.site/) without signing in. Choose **Initial cut**, pin the result and select **Grid selection**. Inspect **Additive repair** and compare cases 10 and 12. Export the report before reloading. **Load CSV** offers a synthetic template for the browser-only format. **Cost model** uses illustrative metered quantities in INR. Keep real data out of both public sites.

The [workspace source](public_workspace/) mirrors the separate hosted project. Git pushes run tests. Publishing requires an explicit Site release. The public availability workflow checks both URLs every six hours. Run **Workspace quality** on demand to evaluate the live workspace with Lighthouse and axe.

## Show the public demo

Open **Try the demo** without signing in. **Additive repair** exposes three conflicts across 63 eligible pairs. Compare **Grid selection** for a retrospective comparison with zero observed conflicts. The website uses synthetic data and opens a draft in the visitor's email client. It cannot accept logs or take payment. Use the [public launch runbook](docs/product/PUBLIC-LAUNCH.md) for verification and recovery.

## Open the workspace

**Windows** — Double-click [Open-SignalTrial.cmd](Open-SignalTrial.cmd) in the extracted project, or run `py -3 -m workspace_ui` from PowerShell in this folder. **Linux** — Run `python3 -m workspace_ui`. Use Python 3.10+ with SQLite. Keep the terminal open while working. Press Ctrl+C to stop the local service.

Choose **Explore sample → Confirm mapping → Run comparison**. Inspect **Additive repair** and choose incidents **10 / 12** to see the clue that disappears during a gateway outage. Export a summary ZIP or reopen the comparison in History.

The [Phase 05 guide](docs/product/PHASE-05-WORKSPACE.md) covers JSON imports, required fields, report privacy, storage and removal. This preview uses a private browser session on the same computer. Use synthetic test data until customer security controls have been reviewed.

### Test the proposal with two responders

Choose **Prepare exercise** in the sample results for a practice comparison of diagnosis accuracy and time. A local exercise uses [separate, independently labeled cases](docs/product/RELEASE-REVIEW.md#fourth-file). The app omits exercise results from exports unless explicitly approved. A positive review can only open further investigation.

### Prepare a first pilot

Open **Commercial** to test the proposed ₹30,000 fee against delivery time and overhead. Download the five editable drafts or choose **Start checklist → Rehearsal** to simulate a pilot from qualification to settlement and closure. In a saved comparison, choose **Check billing** to model a monthly invoice and see whether extra cuts still save money. Billing amounts stay out of report exports unless you approve sharing them.

The [operating guide](docs/product/PHASE-07-COMMERCIAL.md) includes a worked rehearsal, [offer](docs/product/pilot/Offer.md), [unsigned pilot agreement](docs/product/pilot/Pilot-Agreement.md) and [payment checklist](docs/product/pilot/Payment-Checklist.md). Pricing is provisional. The workspace does not collect payments or verify customer evidence.

### Read-only telemetry imports

Choose **Use local records**, then **Incident CSV** or **OpenTelemetry logs · JSONL**. Try the [example CSV](examples/telemetry/incidents.csv) or [OTLP snapshot](examples/telemetry/incidents.jsonl) with the [field mapping](examples/telemetry/mapping.json). Both describe the same ten synthetic incidents. The original JSON workflow remains available.

Choose **Indexed** for an exact search with up to 16 signals and 256 records. Standard stays at 12 signals and 100 records. A weight ceiling is optional. A policy can be affordable and still fail the incident replay.

See the [Phase 06 guide](docs/product/PHASE-06-TELEMETRY.md) for the import contract, read-only CLI, measured performance and limits.

## Run the demo

From a checkout of the repository, run these commands in the root directory.

```bash
python reproduce.py
python verify.py
```

On Windows, use `py -3` in place of `python` or double-click [Run-Windows.cmd](Run-Windows.cmd) to reproduce the demo. The first run creates `runs/run-0001.html`. Open it locally and expand **Additive repair** to inspect the failed comparisons. Later runs receive new numbers.

| Task | Command |
| --- | --- |
| List recorded runs | `python lab.py --history` |
| Run the research and foundation tests, including randomized solver checks | `python -m unittest -v` |
| Inspect the synthetic stress grid | `python stress.py` |
| Evaluate the example billing assumptions | `python evaluate.py` |
| Reproduce the geometry experiment separately | `python ShadowSearch.py` |

### SignalTrial console preview

Run `python -m signaltrial` from the repository root, or `py -3 -m signaltrial` on Windows, for an offline comparison of seven policies using bundled synthetic files. The command checks a temporary local ledger and removes the demo records on completion. This separate console check does not create graphical workspace history. Use synthetic data only with the preview.

[Phase 04 architecture](docs/product/PHASE-04-ARCHITECTURE.md) · [Security and retention](docs/product/PHASE-04-SECURITY.md) · [Verification and benchmarks](docs/product/PHASE-04-DELIVERY.md) · [Product roadmap](docs/product/ROADMAP.md)

## What the experiment found

The first repair appeared to work on all 30 comparisons used to fit it. Four additional incident records exposed three more conflicts. That reversal is the most useful result of the experiment.

| Policy | Cost units | Training failures | Holdout failures | Later challenge failures |
| --- | ---: | ---: | ---: | ---: |
| Full collection | 100 | 0 / 13 | 0 / 17 | 0 / 33 |
| Initial selection | 20 | 0 / 13 | 2 / 17 | 10 / 33 |
| Additive repair | 29 | 0 / 13 | 0 / 17 | 3 / 33 |
| Grid-derived comparator | 73 | 0 / 13 | 0 / 17 | 0 / 33 |

The [replay record](evidence/run-0001.json) contains the selected signals and examples of each conflict. Only the initial selection was fitted on training alone. The repair uses the holdout too. The comparator was selected retrospectively using a separate synthetic grid.

### Stress test

The [scenario generator](stress.py) creates 78 combinations of symptoms. Of 255 nonempty signal sets, 24 distinguished all 1,592 differently labelled pairs after any one source disappeared. The cheapest used four signals at a modeled cost of 73 units.

**The result depends on trace quality.** Giving every trace the same category caused even the full set to fail 16 comparisons. Pairs share records, so these counts cannot be interpreted as independent observations or a production accuracy rate. See the [stress results](evidence/stress.json).

### Cost is a separate question

The [billing example](business.json) has a ₹90,000 monthly minimum. At both 80 and 73 units, the modeled bill is ₹90,000. Dropping the final seven units buys no additional savings. The [commercial evaluation](evidence/commercial.json) therefore needs actual contract terms and independent replay evidence before anyone can estimate realized value.

## How the replay works

1. **Group signals by shared failure source.** Two readings from one collector disappear together.
2. **Compare different diagnoses.** For each pair, find the sources whose readings differ. At least two such sources are necessary and sufficient to survive the loss of any one source.
3. **Search candidate sets.** The solver minimizes additive cost. The lab also compares policies designed for zero, one and two source losses.
4. **Replay independently.** A second implementation removes each source and compares the remaining readings directly. The report always scores a single-source outage, regardless of the fitting target.
5. **Preserve evidence.** The lab records input and code hashes, selected fields, conflict examples and timestamps in a local SQLite database. Each run exports HTML and JSON.

| Result | Meaning |
| --- | --- |
| **Blocked** | At least one pair becomes indistinguishable. Inspect the example IDs and missing source. |
| **Incomplete** | At least one split has no eligible comparisons. Supply independent examples. |
| **Review only** | All supplied comparisons passed. Check real alerts, unseen incidents, diagnosis time and actual pricing. |

## Review your own data

Prepare copies of [sample.json](sample.json) and [challenge.json](challenge.json) outside tracked paths. Put incident IDs, diagnoses and readings in the same order as the sample. Preserve the order of each signal definition. Group dependent readings under the same source.

```bash
python lab.py cases.json --challenge later.json --keep http_status --manual http_status checkout_probe --out local-review
```

Repeat `--keep` for mandatory fields. The optional manual policy must include every required field. Limits are 12 signals, 100 total records and 2 MB per input file. Search grows exponentially with signal count.

Keep customer inputs and reports private. The reports can contain incident IDs. Do not commit customer data, serve the output directory publicly or use a successful command exit as a policy approval. See [data handling and limitations](docs/OPERATIONS.md).

## Repository guide

| Area | Entry points |
| --- | --- |
| Guided workspace | [Launch and usage](docs/product/PHASE-05-WORKSPACE.md) · [Local client](workspace_ui) · [Browser journey](test_workspace_browser.py) |
| Optimization and replay | [Solver](trial.py) · [Lab](lab.py) · [HTML renderer](report.py) |
| Reproduction | [Runner](reproduce.py) · [Reference checks](verify.py) · [CI](.github/workflows/verify.yml) |
| Tests | [Solver tests](test_trial.py) · [Lab tests](test_lab.py) |
| Research | [Prior work](RESEARCH.md) · [Geometry search](ShadowSearch.py) · [Geometry results](evidence/shadows.txt) |
| Pilot planning | [Pilot scope and release criteria](LAUNCH.md) · [Billing model](evaluate.py) |
| Commercial operations | [First pilot guide](docs/product/PHASE-07-COMMERCIAL.md) · [Pilot kit](docs/product/pilot) · [Economics](signaltrial/commercial.py) · [Checks](test_commercial.py) |
| Offline reports | [Project review](UNKNOWN-Review.html) · [Replay report](evidence/run-0001.html) |

The separate geometry experiment searches for connected cube assemblies with identical silhouettes and different balance outcomes. Its seven-cube result applies to the specified grid and idealized physical model. Both experiments illustrate the same research question — which distinctions disappear when observations are reduced?

### Reproducibility

Run the demo with the original inputs before changing the assumptions. The verifier compares generated results with the committed reference, ignores the run timestamp and checks the latest SQLite entry against its JSON export. It is expected to flag changes to inputs, model code or outputs. Review a discrepancy before updating any reference data.
