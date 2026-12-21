# SignalTrial · Telemetry imports and exact optimization

[Workspace](PHASE-05-WORKSPACE.md) · [Roadmap](ROADMAP.md) · [Scale observations](phase-06-scaling.json) · [Measured workload](phase-06-measurement.json)

**21 December 2026 · Local preview · Phase 06**

Use SignalTrial to compare the monitoring signals you collect with a smaller proposal. Phase 06 adds two file-based, read-only integrations, an optional larger exact search and a weight ceiling. The [original lab](../../lab.py), [solver](../../trial.py), release evidence and native JSON format remain available. No cloud credentials or connection to a monitoring service are needed.

## Try a complete comparison

1. Start [Open-SignalTrial.cmd](../../Open-SignalTrial.cmd) on Windows or run `python3 -m workspace_ui` on Linux from the repository root. Use **Use local records** and fill in the scope with test aliases, a synthetic permission reference and a future deadline.
2. Choose **Incident CSV** and **Indexed**, then select [incidents.csv](../../examples/telemetry/incidents.csv) and [mapping.json](../../examples/telemetry/mapping.json). For OpenTelemetry choose **OpenTelemetry logs · JSONL** and [incidents.jsonl](../../examples/telemetry/incidents.jsonl) with the same mapping.
3. Check the five signals, four collector groups and 4 / 3 / 3 records across the windows. Review the cut points. Enter a unit such as test points and describe the synthetic labels. Mark this bundled exercise retrospective. Confirm the mapping.
4. Choose **Remove optional**, keep **queue** alongside the mandatory **probe**, and enter a lock reason such as checkout alert. Enter the proposal source and set maximum weight to **12**.
5. Run the comparison. The proposal costs **10** units, leaves two units available and is **Blocked**. Select **Inspect** to locate the missing differences. The full collection costs 21 units and passes the observed replay. A 12-unit one-loss refit also fails the later window.
6. Export a summary and reopen it from History. Reconnect the exact export and mapping to inspect examples. Importing the equivalent fixture from the second format exercises the retrospective reuse warning.

### Command line

From PowerShell, each command prints a JSON assessment to the terminal. Use `python3` on Linux. These commands never create a ledger entry or change the input files.

```powershell
py -3 -m signaltrial.telemetry csv examples/telemetry/incidents.csv examples/telemetry/mapping.json --profile indexed --manual queue probe --max-weight 12
py -3 -m signaltrial.telemetry otlp examples/telemetry/incidents.jsonl examples/telemetry/mapping.json --profile indexed --manual queue probe --max-weight 12
```

Omit `--manual` for exploration. Repeat `--keep NAME` to add mandatory fields. Mapping locks apply whether or not the flag is present. The command prints ordinal field positions, digests and aggregate audits. Keep terminal output private. Never pass a token or a raw incident to these flags.

## Input contract

Work with one approved, pseudonymous incident projection at a time. Prepare one row or structured log record per incident. Supply its alias, confirmed diagnosis, evidence window and readings. Establish labels, thresholds, grouping and window membership before evaluation. The importer performs no incident correlation, sampling, time alignment or automatic diagnosis.

| Format | First file | Second file |
|---|---|---|
| SignalTrial JSON | Ordered signals, training and holdout | Optional later challenge array |
| Incident CSV | UTF-8 comma-separated table with a single header | Required version 1 mapping |
| OTLP JSON Lines | One compact structured log export request per line | Required version 1 mapping |

Both files are bounded to 2,000,000 bytes each. The workspace limits IDs, diagnoses, signal names and group names to 128 characters. Each window uses the literal value `train`, `holdout` or `challenge`. The adapter preserves input order within each window. IDs must be unique across windows. Training requires two or more diagnoses. Missing windows allow exploration and may result in **Incomplete**. A collision takes precedence and results in **Blocked**.

### Mapping version 1

The [example mapping](../../examples/telemetry/mapping.json) is shared by the two adapters. Change the mapping in a separate authorized copy. Input exports stay untouched.

| Property | Contract |
|---|---|
| `version` | Integer 1 |
| `id`, `label`, `window` | Distinct source column or attribute names. Values are strings. IDs preserve leading zeros. |
| `signals` | Ordered field definitions. The order fixes the positions used in receipts, histories and reports. |
| `column` and `name` | Unique source field and unique SignalTrial display name. A mapped source cannot also supply ID, label, window or another reading. |
| `group` | Collector failure domain. One outage removes all fields in that group. Group assignment needs independent operational review. |
| `weight` | A positive integer in one common unit. Keep billing and contract assumptions separate. |
| `required` | Optional boolean. True locks the field in the workspace and CLI. The operator records a reason in the workspace. |
| `type` | One of `text`, `integer` and `bucket`. Each column uses one declared conversion. |
| `cuts` | Only for `bucket`. Supply 1–32 finite, strictly increasing decimal strings. Each reading becomes the count of thresholds less than or equal to it. |

With `["100","400"]`, a reading below 100 maps to 0, 100 through just below 400 maps to 1, and 400 or higher maps to 2. Classification uses decimal comparisons. The application does not learn thresholds from challenge data. Enter integer values in canonical decimal form. Use text for codes where leading zeros matter. Missing cells, duplicate mappings, extra columns, wrong numeric types, nonfinite numbers and ambiguous splits are rejected. The adapter never fills missing cells or silently drops incidents.

### CSV and OpenTelemetry compatibility

CSV accepts a UTF-8 BOM, standard double-quoted fields and reordered headers. The header must match the mapped column set exactly. Text remains text. Decimal readings require explicit bucket definitions. Individual CSV fields are also subject to the Python CSV parser's field-size limit.

The OTLP adapter reads the `resourceLogs → scopeLogs → logRecords → attributes` structure. Each record must have exactly the mapped attributes. Consolidate multiple records into an approved incident projection upstream. Use `stringValue` for aliases, labels, splits and text, `intValue` for signed 64-bit integers, and numeric `doubleValue` or `intValue` for buckets. Both numeric and decimal-string encodings of `intValue` are accepted. The reader ignores resource and scope context for fitting. Keep all context free of secrets. Bodies, dropped record attributes, duplicate keys, missing fields, raw streams, binary protobuf, metrics, spans, arrays and arbitrary nested values are outside this adapter.

The file shape follows the [OpenTelemetry file export specification](https://opentelemetry.io/docs/specs/otel/protocol/file-exporter/) and the [OTLP JSON encoding rules](https://opentelemetry.io/docs/specs/otlp/#json-protobuf-encoding). The reader implements a restricted projection of these formats. Its tests use constructed fixtures. No vendor certification or live collector interoperability is claimed.

## Search and decision logic

| Profile | Signal limit | Combined row limit | Maximum nonempty subsets |
|---|---:|---:|---:|
| Standard, default | 12 | 100 | 4,095 |
| Indexed, explicit choice | 16 | 256 | 65,535 |

The two profiles apply the same selection rules. Indexed search is available in the workspace for local inputs, in the telemetry CLI and through `Request(..., profile="indexed", max_weight=12)`. The bundled demo continues using Standard. An excess row or field is an error. Neither profile samples nor silently switches algorithms.

**How the index works.** The [indexed solver](../../signaltrial/optimizer.py) builds one table for training and one for training plus holdout. The fitting function never receives challenge rows.

1. For each pair of incidents with different labels, mark the set of fields whose readings differ. Propagate marks to supersets. A proposed set has an immediate collision if its complement contains a marked difference set.
2. For any other set, remove one represented collector at a time. Its minimum separation is one plus the smallest separation among those smaller sets. This holds because deleting one group can remove at most one distinguishing group from a pair, and deleting a distinguishing group of a least-separated pair attains that bound. Cap at three, sufficient for targets of zero, one and two losses.
3. Score nonempty subsets using the tables. Keep the original training cost, size and input-mask tie break. Repair only adds fields and minimizes extra weight, then the additional mask. Apply mandatory additions to these two legacy origins after fitting. Only constrained refits optimize jointly with the locks. Ties there use field count, then the selected name tuple in input order.
4. Replay each winner, baseline and proposal with all sources present and with one whole source removed. The [independent auditor](../../signaltrial/engine.py) checks complete pair sets and compares totals and visible examples against the original replay. Any disagreement prevents a normal result.

For `n` fields and `r` records, collecting differences takes at most order `n × r²` work. The subset tables use order `2^n` space and order `n × 2^n` preprocessing. Audit time and memory also grow with the number of eligible pairs. The search remains exponential in fields. The limits bound both work and memory.

A **maximum weight** is a separate feasibility check against each policy's exact additive cost. Headroom equals the ceiling less the policy weight. A negative value means over budget. The cheapest constrained refit for a target establishes whether that target can fit the ceiling on its fitting rows. The result does not find the best challenge outcome or model invoice savings. Changing the ceiling never hides a policy, changes the mandatory set, fits to later incidents or clears a failure.

## Evidence handling and operating limits

- Imports read approved snapshots only. No endpoint, collector credentials, agent, polling, production configuration change or write-back is included. The workspace still uses its protected loopback service and saves local summaries. Use the [Phase 05 operating guide](PHASE-05-WORKSPACE.md) for custody, expiry and removal.
- An adapted receipt fingerprints the original export and mapping, in that order. A native receipt fingerprints the dataset and optional later file. A receipt also records profile, weight limit, field positions, lock positions, evaluation settings and code fingerprints. Reconnecting requires matching bytes, profile, adapter and compatible code. Older summaries remain readable. To inspect earlier detailed results, use the original trusted build.
- The local workspace fingerprints the ordered readings of later incidents after sorting rows by alias. Equivalent CSV and OTLP projections can trigger the reuse warning despite different file bytes. A change in IDs, values or column order, earlier work outside this root, deleted records or a prior build can defeat this check. Treat independence as a separately verified declaration.
- Summary reports omit raw readings and private notes. Detailed examples require matching inputs and audience confirmation. Handle hashes and aggregates as sensitive metadata. The ledger still relies on local OS custody. Use synthetic exercises until security, permissions and customer participation are reviewed.

## Engineering evidence

Reproduce from a clean checkout with the following commands.

```powershell
py -3 -m unittest -v test_telemetry test_workspace_browser
py -3 reproduce.py
py -3 verify.py
py -3 -m signaltrial.scaling --trials 5
py -3 -m signaltrial.measurement
```

[Tests](../../test_telemetry.py) compare 200 seeded small problems against Standard and an independent outage enumerator. They include duplicate groups, ties, mixed string and integer readings, locks and missing candidates. A separate full-width case with eight groups of two and one mandatory field has 32,768 permitted sets. Exactly 32,766 tolerate one loss and 32,724 tolerate two. The oracle checks the minimum retained fields for all three targets. Additional checks cover input preservation, invalid schemas, exact boundary values, challenge isolation, retry conflicts, cross-format reuse and detailed reports.

### Scale observations

The [benchmark](../../signaltrial/scaling.py) measures validation, selection and independent audit in memory. Each case has one excluded warm-up and five timed trials. The fixed seed is 41. Four categorical values, alternating labels, two fields per group, a four-field manual proposal and no locks match the varied-workload design. Result digests and all timings appear in [the recorded measurements](phase-06-scaling.json).

| Signals / records | Subsets | Standard median | Indexed median | Ratio of medians |
|---|---:|---:|---:|---:|
| 6 / 32 | 63 | 3.726 ms | 2.619 ms | 1.42× |
| 10 / 80 | 1,023 | 125.908 ms | 25.254 ms | 4.99× |
| 12 / 100 | 4,095 | 1,085.833 ms | 52.865 ms | 20.54× |
| 14 / 160 | 16,383 | Outside profile | 170.885 ms | — |
| 16 / 256 | 65,535 | Outside profile | 554.175 ms | — |

All overlapping cases returned identical material results on Linux with Python 3.12.16 and nine visible CPUs. Process high-water memory across the benchmark was 19.37 MiB. The timings exclude disk import, worker startup, browser rendering, exports and ledger commits. This is a small single-host measurement. Worst-case latency, combined client memory, Windows timing and production throughput remain unverified.

### Fresh measurement exercise

The [controlled workload](../../signaltrial/measurement.py) reads elapsed time and this process's CPU time for timed computations and waits. It fixes thresholds of 16 ms and 3 ms before collecting 12 training and six holdout observations. Only after fitting does it collect 12 fresh challenge observations including previously unseen mixed work. It sends the measured CSV through the same converter in memory and checks unchanged selections and reference agreement.

The [recorded run](phase-06-measurement.json) had zero baseline failures in 36 training and 45 holdout pairs, then **104 failures in 192 later pairs**. Even full collection was **Blocked**. Mixed work can share one timing band with computation and the other with waiting. Losing one measurement can erase the remaining distinction. Reported failures count pairs, which share observations. Timings and outcomes can vary by machine. The two clocks share a host, and the workload uses known test labels. This exercise establishes no operational independence or customer diagnostic accuracy.

**Gate remaining.** Recheck mappings on an authorized real service with separately collected, independently labeled later incidents, validate actual failure domains and alert dependencies, and repeat performance checks on the target device. Customer validation, contract economics and production authorization remain open.
