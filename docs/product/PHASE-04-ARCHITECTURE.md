# SignalTrial · Phase 04 architecture

[Roadmap](ROADMAP.md) · [Requirements](PHASE-03-REQUIREMENTS.md) · [Security and retention](PHASE-04-SECURITY.md) · [Delivery and measurements](PHASE-04-DELIVERY.md)

**20 December 2026 · API v1 · Research engine 0.2 · Proposed for review**

SignalTrial helps an operator test a proposed cut in telemetry. It asks which incidents with different diagnoses would look the same if a collector disappeared. A run compares the full set, an optional proposal and fitted alternatives against the same incidents. It never changes a collector. Costs are relative weights. A lower weight alone says nothing about the invoice.

Phase 04 adds an executable offline Python boundary and a local record of each successful run. Use synthetic data for this foundation. The guided customer workspace, independent review and controlled exports remain subsequent work.

## Try it in a checkout

Use Python 3.10 or later with SQLite from the repository root. There is no package install, server or account setup.

```powershell
py -3 -m signaltrial
```

On Linux use `python3 -m signaltrial`. The command uses [sample.json](../../sample.json) and [challenge.json](../../challenge.json), creates a temporary workspace, saves and reads back one result, prints seven policies, withdraws the scope and removes its managed records. It leaves the research run history alone.

Look at **Additive repair** first. It costs 29 units and has zero failures among the 13 training and 17 holdout comparisons used to fit it. In the later window, 3 of 33 comparisons fail. The 73-unit manual row passes this replay but was chosen retrospectively. Neither result establishes that a customer can safely remove telemetry.

## Architecture decisions

| Decision | Selected for this increment | Alternative and reason to revisit |
|---|---|---|
| AD-01 · Runtime | One local operator, one trusted OS account, in-process Python calls and no listening socket. A command exercises the same service a desktop client can call. | A loopback HTTP UI needs origin checks, session protection and port lifecycle management. A hosted service adds identity, tenant isolation and data transfer. Reconsider only with a demonstrated need and separate review. |
| AD-02 · Engine | Keep the input contract and persistence outside the [existing lab](../../lab.py). Delegate fitting to the original [solver](../../trial.py) through `lab.study`. Check replay independently. | A rewrite risks changing which policies win ties. An optimized solver needs agreement with the reference and independent enumeration before adoption. |
| AD-03 · Persistence | One SQLite file per private workspace. Only aggregate receipts and minimal scope records persist. Keep customer and demonstration workspaces physically separate during any future pilot. | A set of mutable report files complicates retries and partial writes. A shared database would require a new access model. |
| AD-04 · Execution | Run synchronously for now. Hold no database write lock during search. Commit only after verification and a fresh scope check. | Before interactive use, move pure computation into a cancellable child process. Keep permission checks, result validation and the only writer in the parent. |
| AD-05 · Evidence | Preserve a digest of each original file and store field positions. Reopen matching inputs under live authorization to derive detailed views in Phase 05. | Persisting raw rows or diagnoses would increase exposure and retention scope. Digests alone cannot reproduce missing inputs or prove independence. |

## Data flow and trust boundaries

```mermaid
flowchart TD
    A["Local caller"] --> B{"Scope active?"}
    B -->|No| X["Refuse without a new receipt"]
    B -->|Yes| C["Read bounded files and check schema"]
    C -->|Invalid| X
    C -->|Valid| D{"Matching retry?"}
    D -->|Exact| R["Return checked receipt"]
    D -->|Changed| X
    D -->|New| E["Fit on training and holdout as applicable"]
    E --> F["Replay each policy across three windows"]
    F --> G{"Pair sets and totals agree?"}
    G -->|No| X
    G -->|Yes| H["Lock, recheck scope and retry key"]
    H -->|Denied or failed| X
    H -->|Existing| R
    H -->|New| I["Commit aggregate receipt"]
    I --> R
```

The caller chooses files inside a trusted local environment. File contents are untrusted. The engine receives validated structures in memory and has no storage responsibilities. The ledger sees only the reduced result. No request is sent to a remote API. The research CLI and its HTML renderer remain a separate path with different retention behavior.

## API v1

Import `Request`, `Workspace`, `API_VERSION` and `AssessmentError` from [signaltrial](../../signaltrial/__init__.py). See the [working example](../../signaltrial/__main__.py). The following operations are Python calls, with UUID objects as inputs and hexadecimal IDs in serialized records.

| Operation | Contract and outcome |
|---|---|
| `Workspace(root)` | Supply a dedicated local `Path` with a trusted existing parent. Initialize an absent ledger or check an existing v1 ledger. Refuse incompatible versions. |
| `create_scope(mode=…, authorization=…, expires=…)` | Accept `demo` or `local`, a nonblank opaque authorization reference and a future timezone-aware deadline. Return a new scope UUID. Demo mode restricts paths to the two bundled files in a trusted checkout. |
| `run(scope, request)` | Return a committed receipt or the matching original on retry. A failure gives no usable new result. Reuse the original request UUID only for the same inputs, configuration and code. |
| `history(scope)` | Recheck active scope, read only that scope in reverse insertion order and validate each receipt. Returns a list, possibly empty. No update operation exists for committed receipts. |
| `withdraw(scope)` | Mark the scope withdrawn, including after expiry. Reject further runs and history access. |
| `remove_withdrawn(scope)` | Require withdrawal. Remove this scope and its receipts in a single transaction. Original files, other scopes and external copies are outside this operation. |

### Request and file contract

[Request](../../signaltrial/contracts.py) accepts `dataset: Path`, optional `challenge: Path`, `required` as a tuple of locked field names, optional `manual` as a nonempty tuple of retained field names, a generated or caller-supplied `request_id` UUID and `version=1`. All names must exist and occur once per selection. A manual selection must contain every lock. With no manual selection, the run is exploratory.

- Each regular file is bounded to 2,000,000 bytes before parsing. Ordered UTF-8 JSON allows a BOM. Duplicate keys, trailing data, floats and non-finite values fail. Integer tokens are limited to 128 digits as a provisional resource guard across interpreters. Review that additional constraint before freezing the file format.
- The dataset has exactly `signals`, `train` and `holdout`. Each of 1–12 ordered signals maps to a source and a positive integer weight. A challenge file contains an array of later rows. Each row supplies a unique ID, a diagnosis and one reading per signal in declared order.
- Supply at most 100 rows total, at least two training diagnoses, nonblank text for names, groups, IDs and diagnoses, and nonblank strings or integers for readings. No implicit conversion occurs. The caller must check field alignment, independence, labeling and chronology separately.
- An omitted challenge is represented by an empty window and a null digest. An empty file is invalid JSON. A supplied `[]` is a valid empty window with its own digest.

### Fitting and verification

The [adapter](../../signaltrial/engine.py) retains the original full, manual, initial, additive repair and constrained refit origins, even when they choose identical fields. Initial selection uses training. Repair and refits may also use holdout. Locks are added to the original initial and repair sets after fitting. Only the constrained refits optimize with locks. Challenge rows contribute solely to evaluation.

For `n` fields and `r` locks, count `2^(n-r)` allowed subsets when `r > 0`, otherwise `2^n - 1`. For each target of 0, 1 or 2 lost groups, keep the cheapest feasible refit, breaking ties by field count then by the selected names tuple in input order. A zero feasible count means there is no winning row for that target.

Every displayed audit tests zero and one missing group, including the two-loss fit. Assign each differently labeled pair to the latest window containing either member. Compute two complete mappings of pairs to the first failing outage.

1. Count distinct groups supplying different retained values. Zero groups means an immediate collision. One means that group's loss creates the collision.
2. Separately compare retained fingerprints with all groups present, then remove each group in sorted order and compare again.

Require equal mappings before truncation. Compare the original lab's totals and up to five examples as an additional check. The original interface exposes only these examples. Derive new conflicts by set difference against full collection and inherited conflicts by intersection. Reject any loss of a baseline conflict, missing lock, invalid policy origin, inconsistent status, cost or search count. **Blocked** takes precedence over **Incomplete**, which takes precedence over **Review only**. None authorizes deployment.

## Data model and evolution

The [workspace implementation](../../signaltrial/workspace.py) owns `signaltrial-v1.sqlite3`. A scope has one row in `scopes` with its ID, mode, authorization reference digest, UTC expiration and withdrawal flag. Zero or more `receipts` reference it with cascading deletion. The primary key is `(scope, request)`. Each row holds a configuration fingerprint, serialized JSON and a SHA-256 checksum.

| Receipt group | v1 meaning |
|---|---|
| Identity | `version`, `engine`, `mode`, `scope`, `request`, unique `run` and UTC `created`. A policy is addressed by run ID and stable policy `id`. |
| Provenance | `inputs` lists the dataset and challenge SHA-256 digests. `code` maps the lab, solver, contracts, engine adapter and workspace filenames to source digests. `required` and `manual` use one-based field positions. `targets`, `audit_losses` and `verifier` record the evaluation contract. |
| Analysis | `rows` and each policy's `audits` follow training, holdout, challenge order. `source_count`, `tried` and `coverage` describe the search. Coverage follows loss targets 0, 1, 2. |
| Policy | `id`, `title`, `fit`, `target`, `fields`, `cost`, `status` and three audits. Each audit records `checked`, `failures`, `new` and `inherited`. Only verified results can commit. |

The configuration fingerprint covers the version, mode, code, input digests, ordered selections and evaluation settings. Racing identical requests can compute twice. The writer rechecks their key under `BEGIN IMMEDIATE` so only one receipt commits. A changed request under the same key fails. Deliberate reruns receive fresh IDs. The ledger uses foreign keys, a rollback journal, `synchronous=EXTRA`, a two-second lock timeout and disabled trusted schema. File and storage guarantees still depend on the host.

Use separate schema and API version checks. Refuse unknown database or receipt versions without converting them. A future incompatible change needs a new file, an explicit copy and validation procedure, preserved originals within authorization, a rollback rehearsal and a reader for the old format. The research `runs/memory.sqlite` is never migrated by this API.

### Remaining records from the Phase 03 specification

The following contracts reserve the links required by the [minimum records](PHASE-03-REQUIREMENTS.md#minimum-records-for-phase-04). These additional records are **design only**. The current receipt is a technical result and cannot serve as a signed customer assessment.

| Record and key | Required additions before its workflow is enabled |
|---|---|
| Assessment details keyed by scope | Service and owner aliases, purpose, approved location and audience, permission reference held by custodian, ordered source dictionary, units, mapping confirmation, label provenance and split independence. Require before customer import. |
| Run declarations keyed by run | Lock reasons, proposal provenance, earlier exposure, evidence independence and post-fit additions. Freeze with the input digests. A changed declaration needs a new run. |
| Conflict view keyed by run, policy, window and pair positions | Reconstruct examples and outage reasons from authorized matching bytes. Include first new failure and omitted count. Drop the view on close or withdrawal. |
| Billing revision keyed by run, policy and revision | Currency, horizon, unit mapping, quantities, contract assumptions, formula version, invoices, evidence status and reviewer. Append and reference the superseded revision. |
| Review revision keyed by run, proposal and revision | Link exact billing revision, owner and independent reviewer aliases, thresholds, diagnosis results, alert dependencies, unresolved issues, disposition, reason, time and previous revision. A new billing revision needs fresh review. |
| Export manifest keyed by package ID | Frozen run and revision references, schema, UTC time, synthetic flag, redaction mode, limitations, file names and digests. Check authorized audience and destination before writing. Keep permissions and local paths out of the package. |

## Failure handling

Use `AssessmentError.code` and its optional safe `location`. For a failed import, point to the file role or one-based position, explain the expected value and offer replacement. Never display a stack trace or the original value in the customer UI.

| Typical code | Next action |
|---|---|
| `invalid_scope`, `access_ended`, `demo_files_only` | Stop. Check authorization with the data owner or reopen the bundled demo. |
| `too_large`, `invalid_json`, `row_width`, `invalid_reading`, `invalid_selection` | Correct a local copy and revalidate. Keep the previous completed run visible only while authorized. |
| `request_conflict` | Check the frozen inputs and settings. Create a new request only for a deliberate new run. |
| `engine_rejected`, `verification_failed` | Block downstream use. Capture a synthetic reproducer and escalate for investigation. |
| `storage_error`, `receipt_corrupt`, `ledger_version`, `receipt_version` | Stop writes and follow the [recovery procedure](PHASE-04-DELIVERY.md#recovery-and-rollback). Never silently reset a ledger. |
