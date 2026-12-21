# SignalTrial · MVP customer workspace

[Roadmap](ROADMAP.md) · [User journeys](PHASE-03-UX.md) · [Architecture](PHASE-04-ARCHITECTURE.md) · [Security](PHASE-04-SECURITY.md)

**20 December 2026 · Local engineering preview · Use synthetic records**

SignalTrial compares the signals you collect today with a proposed reduction. It shows which incidents with different diagnoses could look identical if a collector disappeared. Use it to decide what evidence to gather or which signals to retain. No button changes a monitoring system.

## Launch

Use a checkout containing this phase, Python 3.10 or later with SQLite, and a modern desktop browser with JavaScript enabled. The workspace has no third-party Python or JavaScript dependency. No cloud account or internet connection is needed for analysis.

**Windows** — Double-click [Open-SignalTrial.cmd](../../Open-SignalTrial.cmd) in the extracted repository. Alternatively open PowerShell in that folder and run

```powershell
py -3 -m workspace_ui
```

**Linux** — From the repository root run

```bash
python3 -m workspace_ui
```

A browser tab opens. If it does not, copy the full private launch link from the terminal into a browser on that same machine. Keep the terminal open. Close the tab and press Ctrl+C in the terminal to stop the local service. Never forward the launch link or include it in screenshots, issue reports or logs.

The default workspace is `.signaltrial` under your user home. To keep separate work in a different private location, start with an existing trusted parent directory and a new folder outside Git. For example, in PowerShell run

```powershell
py -3 -m workspace_ui --directory "$HOME\SignalTrial-Lab" --no-browser
```

Use the same root when reopening history. Avoid cloud-synced drives, shared folders, network mounts and untrusted browser extensions. A browser profile and OS account with access to that root can see the saved work. The launch token protects one running server. It does not authenticate the owner or encrypt files.

## First assessment in six steps

1. Choose **Explore sample**. The checkout example has eight signals, five collector groups and 13 synthetic incidents. The demo has its own seven-day access window.
2. Review the column order and groups. HTTP status and edge latency both use the gateway. A single outage removes them together. Confirm the mapping.
3. Leave the four preselected signals in place and choose **Run comparison**. The proposal retains 73 of 100 weight units. This retrospective example cannot establish savings or independent validation.
4. Expand a policy name to see its fit, selected fields and new versus inherited failures. Full collection and the manual proposal stay first when sorting alternatives. The 29-unit additive repair passes training and holdout, then fails 3 of 33 later comparisons.
5. Choose **Inspect** on **Additive repair**, select **Challenge**, then **10 / 12**. The worker and gateway incidents differ on HTTP status, 502 versus 503. That distinction disappears with the gateway. The retained pool and checkout readings agree. Compare the extra clues full collection would have retained.
6. Return to results. Optionally choose **Review decision** and save **Needs evidence** with a reason. Choose **Export report** and download the summary ZIP. Reopen the run from **History → Synthetic examples**.

A pair can occur under multiple policies. Counting pairs as independent accuracy observations would overstate the evidence.

## Try your own synthetic JSON

Choose **Use local records**. Specify a service alias, decision owner alias, current collection, purpose, permission reference, permitted audience and future local deadline. Use a test reference, never a secret. Confirm permission and the displayed storage location before selecting either file. This form records a declaration. It cannot verify permission.

Use [sample.json](../../sample.json) and [challenge.json](../../challenge.json) for an import exercise, or prepare a dataset in this form.

```json
{
  "signals": {
    "latency": ["edge", 2],
    "backlog": ["queue", 3],
    "probe": ["external", 5]
  },
  "train": [
    ["A", "normal", 0, 0, "ok"],
    ["B", "worker", 1, 1, "slow"]
  ],
  "holdout": [["C", "normal", 0, 0, "ok"]]
}
```

An optional separate later challenge file uses the same column order.

```json
[["D", "worker", 1, 1, "slow"]]
```

- Each UTF-8 JSON file is limited to 2,000,000 bytes. Supply 1–12 signals, positive integer weights, up to 100 records overall, unique string IDs and at least two training diagnoses. Use integers or nonblank strings for readings. Numeric tokens allow at most 128 digits. This UI additionally limits names, groups, IDs and diagnosis labels to 128 characters.
- Declare the unit, label source, reading thresholds and later-window independence. If later cases influenced the proposal, choose **Retrospective**. Exact reuse of a saved local challenge digest within this root is marked retrospective. Edited, deleted or previously viewed material may escape that check. Unknown provenance remains unknown.
- Mark alerts or other essential signals **Required** and give each a reason. **Remove optional** preserves required fields. Enter the proposal source, or choose **Explore without a manual proposal**. A missing challenge is allowed and limits the conclusion.
- Choose **Cancel run** during analysis to stop the worker. A result that has already entered its final commit may finish. Check history before retrying if the response is lost.
- To revise a sample, open a new run from results. A local revision requires a fresh scope and file selection. The original stays unchanged.

## Read the results

| Label | Meaning |
|---|---|
| Blocked | At least one eligible pair collides. Inspect the outage and compare against full collection. |
| Incomplete | No observed failure, but at least one window has no eligible pairs. Obtain later evidence. |
| Review only | The observed pairs pass this replay. Diagnosis, alert dependencies, data independence and actual contract cost still require human review. |
| New | The reduced set creates a collision that full collection avoided. |
| Inherited | The pair already failed under full collection. Investigate the baseline too. |

Every audit checks no outage and one missing source. A refit target of two is a fitting constraint. Zero feasible candidates means that target has no winner. The detail panel prioritizes new failures and shows up to five examples per policy and window. The filters search this displayed subset. Counts cover all pairs. Values longer than 160 characters show a marked preview.

## History, review and removal

History uses separate sample and local ledgers. Compare two runs to see their digests, version relationship, retained positions, mandatory fields and outcomes. Different input digests trigger a different-evidence warning. Field numbers start at one in declared order. History is ordered by saved UTC time and displayed in local time.

Stored summaries can reopen without files. For local conflict details select **Reconnect files** and supply the original bytes. Any byte change, including whitespace, changes a fingerprint. Reconnecting never replaces the old result. A changed engine build also blocks detailed replay. Use the original trusted build or create a new assessment.

Decisions are append-only revisions. Phase 05 supports **Retain baseline** and **Needs evidence**. The [private release candidate](RELEASE-REVIEW.md) adds a separate exercise and a conditional **Investigate further** decision. The original [billing experiment](../../evaluate.py) remains separate.

In **Manage access** confirm the displayed eight-character scope reference. **Withdraw only** blocks future use. **Remove assessment** also deletes that scope's receipts, context and review rows. Expired or withdrawn IDs stay available for removal in History. If cleanup fails, retry for that same reference. This is logical SQLite deletion. External copies, downloads, original inputs, backups, browser state and disk remnants require separate handling. A draft interrupted by closing a tab has no saved result and is listed for cleanup after expiry.

## Export a review package

The default summary includes aggregate counts, ordinal selections, costs, evidence status, latest disposition, input and engine fingerprints. The optional detailed package additionally contains pseudonymous pairs and outage names. It requires matching files and explicit confirmation of the intended audience. Both omit raw readings, private scope details, reasons and local paths.

| ZIP entry | How to use it |
|---|---|
| `report.html` | Open locally after extraction for a printable, script-free comparison. |
| `report.json` | Read the versioned summary, policy audits and any confirmed examples. |
| `manifest.json` | Compare run, revision, timestamp, synthetic flag, redaction mode and SHA-256 of the other two files. |

The browser handles the destination and any save prompts. Check the downloaded ZIP before sharing. A completed HTTP response cannot confirm that the browser wrote the file successfully. Protect all packages, including summaries. Previously downloaded packages remain usable after workspace access ends.

## Engineering decisions and checks

The browser option revises the Phase 04 in-process-only UI choice to make the responsive interface available on Windows and Linux without an installed GUI framework. The underlying Python API and the existing console commands remain available.

- [Transport](../../workspace_ui/server.py) binds an ephemeral IPv4 loopback port. Only the packaged HTML, CSS and JavaScript are served. The launch capability travels in a URL fragment, is removed from the address bar and kept in tab session storage. Requests require the exact host, origin, JSON content type and capability header. Responses disallow caching and restrict assets to the local origin. No CORS permission or customer directory is exposed.
- [Service](../../workspace_ui/service.py) passes bounded browser-selected bytes through the [shared parser](../../signaltrial/contracts.py). The browser holds selected bytes in memory during a run and sends them over loopback for operations requiring the source. No arbitrary client path is opened. The [view logic](../../workspace_ui/analysis.py) rechecks aggregate conflict counts against the authorized inputs.
- The solver runs in a spawned process. The parent handles cancellation, checks deadlines and commits through the [v1 workspace](../../signaltrial/workspace.py). One request key is used for retries of the same assessment. The UI limits each scope to one committed run. A changed proposal requires a new run.
- The UI adds `ui_scopes` and `ui_reviews` tables in separate `demo` and `local` workspace folders. Context, unit and label declarations, reasons and decision notes persist privately in addition to the v1 aggregate receipt. Raw rows remain outside the ledger. Keep all free text pseudonymous. The active screen uses an expiry timer and rechecks access while visible. Previously displayed information cannot be recalled from a different device or browser process.
- [Report code](../../workspace_ui/reports.py) creates the ZIP in memory. The browser receives bytes only after a final scope check. Input digests reveal equality and checksums detect changed bytes. Neither establishes ownership.
- To roll back, stop the server, retain authorized ledgers separately and use an earlier verified checkout for the original console flows. Never downgrade a workspace in place. Restore the matching build for access to its saved summaries. See [recovery procedures](PHASE-04-DELIVERY.md#recovery-and-rollback).

### Verification

Run from the repository root. On Windows use `py -3` in place of `python3`.

```bash
python3 -m unittest -v test_workspace_ui test_workspace_browser
python3 reproduce.py
python3 verify.py
```

[Service tests](../../test_workspace_ui.py) cover the checkout collision, authorization, bounds, retry, expiry, cancellation, deletion, reattachment, review revisions, redaction, inert markup, package digests and HTTP access checks. [Browser acceptance](../../test_workspace_browser.py) runs when Chrome and ChromeDriver are on PATH. It exercises the sample, ZIP download, results widths, local import and history. It skips explicitly when these optional test tools are unavailable. The application itself requires neither driver nor browser automation.

Before customer use, independently review loopback and browser custody, Windows ACLs, encryption and operator authentication. Verify screen reader behavior, keyboard navigation, color contrast, 200% zoom, disconnected operation and cancellation timing on target devices. Run the planned first-time participant study and continue [customer validation](PHASE-02-CUSTOMER-VALIDATION.md). No pilot, installation, launch or production change is authorized by a successful test.
