# SignalTrial · Acceptance tests and traceability

[Product overview](PHASE-03-PRD.md) · [Requirements](PHASE-03-REQUIREMENTS.md) · [UX and workflows](PHASE-03-UX.md)

**Provisional test specification · 20 December 2026.** This document distinguishes reproducible research observations from tests for the proposed pilot. Passing an engine test supplies no evidence that an unbuilt screen, permission check or recovery flow works.

## Coverage map

Each row links both user stories for a module to functional requirements, relevant screens and primary acceptance cases. The quality table maps every NFR to a separate test. Cross-cutting cases also exercise other modules.

| Module | Stories | Functional requirements | Screens | Tests |
|---|---|---|---|---|
| ST-001 | US-01, US-02 | FR-01, FR-02, FR-03 | S1, S2 | A01–A03 |
| ST-002 | US-03, US-04 | FR-04, FR-05, FR-06 | S2 | A04–A06 |
| ST-003 | US-05, US-06 | FR-07, FR-08, FR-09 | S3, S4 | A07–A09 |
| ST-004 | US-07, US-08 | FR-10, FR-11, FR-12 | S4, S5, S6 | A10–A12 |
| ST-005 | US-09, US-10 | FR-13, FR-14, FR-15 | S5, S6, S8 | A13–A15 |
| ST-006 | US-11, US-12 | FR-16, FR-17, FR-18 | S4, S9 | A16–A18 |
| ST-007 | US-13, US-14 | FR-19, FR-20, FR-21 | S7 | A19–A21 |
| ST-008 | US-15, US-16 | FR-22, FR-23, FR-24 | S1, S8, S9 | A22–A24 |

## Test data and expected outcomes

Use synthetic inputs only. Run in a disposable local workspace. Keep originals and committed evidence unchanged. All cases below are targets for the pilot unless explicitly recorded under **Baseline verification**.

### F1 · Bundled checkout example

From the repository root in a clean working copy with Python 3.10+ and SQLite, run the existing commands. On Windows use `py -3` in place of `python3`.

```sh
python3 reproduce.py
python3 verify.py
```

The first command includes the unit suite. Check the latest numbered report against [the recorded run](../../evidence/run-0001.json). Run verification before other exploratory commands change the latest run. See [operations](../OPERATIONS.md) for the working directory and history behavior.

| Policy | Units | Train | Holdout | Challenge | Replay outcome |
|---|---:|---:|---:|---:|---|
| Full collection | 100 | 0/13 | 0/17 | 0/33 | Review only |
| Manual, from the synthetic grid | 73 | 0/13 | 0/17 | 0/33 | Review only |
| Initial selection | 20 | 0/13 | 2/17 | 10/33 | Blocked |
| Additive repair | 29 | 0/13 | 0/17 | 3/33 | Blocked |
| Refit for zero source losses | 12 | 5/13 | 9/17 | 21/33 | Blocked |
| Refit for one source loss | 29 | 0/13 | 0/17 | 3/33 | Blocked |
| Refit for two source losses | 74 | 0/13 | 0/17 | 2/33 | Blocked |

For the manual row use `queue_depth`, `db_wait`, `checkout_probe` and `trace_detail`. It was selected using generated scenarios. A successful retrospective comparison cannot establish independence. The 29-unit repair uses `http_status`, `edge_latency`, `pool_full` and `checkout_probe`. In the challenge window, 04/10 and 07/10 collide immediately. Pair 10/12 collides after gateway loss. The two 29-unit rows have different fit histories.

### F2 · Shared source with pre-existing conflicts

Use this small example to check explanations and exact set differences. Create the following main JSON file in a temporary directory.

```json
{
  "signals": {"a": ["g", 1], "b": ["g", 2], "c": ["h", 3]},
  "train": [["A", "red", 0, 0, 0], ["B", "blue", 1, 1, 1]],
  "holdout": [["C", "blue", 1, 1, 0]]
}
```

Use this separate challenge JSON file.

```json
[["D", "red", 0, 0, 1]]
```

| Window | Eligible | Full collection failures | Proposal keeping a and b | New vs inherited |
|---|---:|---|---|---|
| Training | 1 | None | A/B | A/B new |
| Holdout | 1 | A/C | A/C | A/C inherited |
| Challenge | 2 | B/D | B/D, C/D | C/D new, B/D inherited |

Each failure occurs when source `g` disappears. Since a and b share g, retaining both still leaves one source. Both policies are blocked. No one-loss refit can satisfy training plus holdout, even with every field.

### F3 · Boundaries and load

Generate 100 ordered rows indexed from 0 through 99. Use a unique string ID, assign alternating diagnoses X and Y, and split into the first 60, next 20 and last 20. Define fields `f01` through `f12`, six source groups of two consecutive fields and weights 1 through 12. Use the row's parity as the integer reading in every field. With no locks, expect 4,095 subsets, 900 training pairs, 700 holdout pairs and 900 challenge pairs. Full collection has no failures. Use this fixed workload for timing and report that it has highly repetitive differences. Separately try a varied dataset for regression detection. The timing target is specific to this workload.

For byte-boundary tests append JSON whitespace to a valid file up to exactly 2,000,000 bytes, then add one space. Test each file independently. For oversize rows or signals adjust the remaining schema to be valid, so the intended bound is the sole cause of rejection.

### F4 · Billing example

Use [business.json](../../business.json) and [commercial.json](../../evidence/commercial.json) with the synthetic unit mapping. Monthly fixed charge is ₹10,000, minimum ₹90,000, rate ₹1,000 per unit. Include ₹20,000 setup, ₹30,000 assessment fee, 12 months and no extra costs. Treat this as a hypothetical example in every view.

| Retained units | Monthly invoice | Monthly gross difference | Period net |
|---:|---:|---:|---:|
| 100 | ₹1,10,000 | ₹0 | −₹50,000 |
| 90 | ₹1,00,000 | ₹10,000 | ₹70,000 |
| 80 | ₹90,000 | ₹20,000 | ₹1,90,000 |
| 73 | ₹90,000 | ₹20,000 | ₹1,90,000 |

## Functional acceptance

A01 through A24 exercise FR-01 through FR-24 respectively. Check the visible outcome and the saved evidence where applicable. Run positive and negative variants independently.

| Test | Given and when | Required result |
|---|---|---|
| A01 | Start the sample, then a local assessment and return to the sample | Separate IDs and history, persistent sample labels and no transferred customer defaults. Missing service, owner or purpose prevents local progression |
| A02 | Omit an authorization field, expire the deadline, then supply a complete unexpired scope | File access stays unavailable until authorization is complete. Display the accepted location, recipients and deadline with zone |
| A03 | Map F1's eight fields, then change a collector or mark window independence unknown | Confirm eight fields and five original groups. A changed mapping clears confirmation. Unknown independence remains visible and prevents favorable disposition |
| A04 | Try F3's byte boundary, invalid UTF-8, duplicate keys, trailing text and invalid numeric literals | Accept the exact limit and UTF-8 with a BOM. Reject each malformed or oversized file before solving without persisting a customer run |
| A05 | Try F3 and exceed each count by one. Separately duplicate an ID across windows, use one training diagnosis, wrong width, an extra root key, blank name, empty reading, null, boolean, fraction or zero weight | Accept exactly 12 fields and 100 records. Reject each invalid variant. The string “01” stays distinct from “1” and an integer reading stays distinct from its string representation |
| A06 | Remove a reading in training row 4, submit, fix it and replace the source | Identify the row, expected and found widths with no raw values. Confirm the replacement in original order. No failed result appears in history |
| A07 | Require `db_wait` and try to omit it in a manual selection. Try a duplicate, unknown name and empty custom set | Reject each invalid proposal. Every valid set includes the lock. Full collection remains 100 and the user can separately request exploration |
| A08 | Run F1, then repeat with only challenge incident 10's HTTP reading changed to 503 | Search counts and fitted fields stay fixed. The replay may change. Show the actual fit windows for initial and repaired policies and the retrospective origin of the manual row |
| A09 | Run F1 without locks, then require `db_wait`. Test a cost tie using F2 training only, empty holdout and both a and b at weight 1 | Initial counts 255 tried and 218/110/20 feasible for 0/1/2 losses. With the lock expect 128 and 112/60/12, initial 31, one-loss refit 36. The tied one-loss refit chooses a and c consistently |
| A10 | Run F2 and independently enumerate unordered cross-label pairs | Match all four eligible pairs exactly once in the latest applicable window. Omit A/D and B/C because their respective labels agree |
| A11 | Replay F2, then force two labels to have identical readings. In a test double, change one verifier pair while preserving the count | Lose both g fields together. Immediate collisions count once despite multiple outages. A swapped pair invalidates the run and prevents normal export |
| A12 | Compare F2 baseline with a+b. Then duplicate F2's B with six fresh IDs in training | Match F2's new and inherited pairs exactly. For the expanded training set count seven new conflicts, show five examples and indicate two more. No extrapolation from displayed examples |
| A13 | Open F1 results and sort by cost, then inspect both 29-unit candidates and the 74-unit fit | Baseline and proposal stay pinned. Equal sets retain their origins. All columns match F1, including the two-loss fit scored under a single loss |
| A14 | Omit F1 challenge, then use F2 where the full collection already fails holdout | F1 full is Incomplete and initial is Blocked despite the missing window. F2 reports an infeasible one-loss target and retains visible baseline and manual failures |
| A15 | Try a demo pass, a manual set informed by challenge data and a baseline-only run. Review an otherwise eligible proposal while another candidate fails | Each of the first three explains its specific evidence limitation. Failure of an unselected alternative alone does not block an eligible proposal |
| A16 | Double-submit, retry after interrupted persistence, then intentionally rerun | At most one complete result per request. The intentional rerun has a distinct ID. Save a complete manifest with UTC time and input and code digests |
| A17 | Reopen history, change a source byte or code version and request reproduction. Try an unsupported historical schema | Flag the mismatch, preserve the old record and require a new run. Unsupported versions remain preserved. Suppress improvement claims for different evidence sets |
| A18 | Preview both export modes, deny detailed permission, then permit it. Test a path collision and interrupted write | Summary omits incident aliases and readings. Details require confirmation. HTML, JSON and manifest agree on run and revision. No raw rows, private notes, full paths, silent overwrite or false success |
| A19 | Leave the billing mapping unknown. Try mixed currencies, unsupported tiers, negative rates and fractional months | Technical replay remains available. Unsupported models show Unmodeled and no money benefit. Invalid values require correction |
| A20 | Run F4. At 73 units add ₹1,000 monthly cost and ₹2,000 one-time cost | Match F4 including ₹0 additional monthly benefit from 80 to 73. Revised period net equals ₹1,76,000. If recurring costs absorb the difference, show no positive payback |
| A21 | Save a hypothetical positive scenario for a blocked proposal. Change the rate and save again | Keep it blocked. Show the hypothetical label, both revisions and the need to recheck the latest economics. No realized savings claim |
| A22 | Attempt independent review with the operator's alias, missing thresholds, failed dependencies or missing diagnostic cases | Preserve each unknown or failed check. No favorable disposition. With complete independent evidence store both outcomes, sample sizes and prespecified thresholds |
| A23 | In an isolated test environment simulate a fully eligible authorized customer review, then fail one prerequisite at a time | Permit investigation only with all FR-23 conditions. Retain and request-evidence actions remain available with a reason. Revisions preserve prior decisions. No production action is exposed |
| A24 | Withdraw scope during a run or export. Cancel deletion once, then confirm it while one managed file is locked | Block access immediately. Cancel leaves managed files intact. Confirm deletes only scoped items, identifies the remaining item and supports retry. External files and other workspaces are untouched |

## Quality and usability acceptance

Use a four-logical-core, 8 GiB RAM, SSD reference workstation or record differences. Record OS, application build, browser or local client, fixture, warm-up, timings, memory method and errors. These targets are proposals for Phase 04 benchmarking.

| Test | NFR | Procedure and pass condition |
|---|---|---|
| Q01 | NFR-01 | Run F1–F3 and at least 100 seeded small generated cases. Compare full pair identities, lock inclusion and minimum refit costs with independent enumeration. Fail on any mismatch |
| Q02 | NFR-02 | Repeat F1 three times and normalize generated IDs and times. Require matching field order, selected sets, weights, pair counts, examples, statuses and input hashes |
| Q03 | NFR-03 | Exercise inclusive limits and one-step violations in F3 and A04–A05. Reject excess before search. Verify all 4,095 permitted subsets with no locks |
| Q04 | NFR-04 | Warm up once, then measure 20 F3 runs. Use the 19th sorted value for p95. Require validation ≤2 s and submit-to-durable-result ≤30 s, visible progress ≤1 s, peak combined application process memory ≤512 MiB |
| Q05 | NFR-05 | Cancel a deliberately delayed run during search and replay. Interrupt storage before and after ledger write. Acknowledgment ≤1 s and stop ≤5 s. After restart show no partial result or duplicate, preserve earlier complete entries |
| Q06 | NFR-06 | With networking disabled complete import through reopening the HTML. In an instrumented run verify zero external attempts, remote asset loads, analytics calls or writes to monitored services |
| Q07 | NFR-07 | Use unique synthetic marker strings and markup as readings and aliases. Inspect logs, errors and both exports. Respect redaction mode, escape rendered text and execute no input as markup or script |
| Q08 | NFR-08 | Advance a controlled clock across the deadline at input, results and export. Check withdrawal, deletion and retry as in A24. Require no expired read/export and no unrelated data loss |
| Q09 | NFR-09 | Complete every journey by keyboard, check labels and error announcements with a screen reader, inspect focus return and measure all state colors against the specified contrast thresholds |
| Q10 | NFR-10 | On Windows and Linux check 320, 768 and 1,280 CSS pixels and 200% zoom, including long IDs. All actions and data remain reachable without page-wide horizontal scrolling |
| Q11 | NFR-11 | Run `reproduce.py` and `verify.py` from a clean working copy. Require successful regression suite and reference comparisons. Ensure older reports remain readable or receive a clear unsupported-version message |
| Q12 | NFR-12 | Give five first-time users F1 without coaching. Ask them to run the comparison, locate pair 10/12, explain its outage and export a summary. At least four complete within 15 minutes. All five correctly say that the workspace makes no production change |

## Baseline verification

On 20 December 2026 the Phase 03 documentation review used a scratch copy of the relevant GitHub files at `93846ff2860595d0a72a08e7060b0c3607f8c2d5`, with source bytes checked against Git blob IDs. Python 3.12.16 on Linux ran the existing demo and reference verification.

- The 19 existing unit tests passed. Verification matched geometry, replay, latest SQLite record, stress grid and commercial references.
- An independent calculation based on differing source groups agreed with every F1 policy's per-window counts and the reported outage examples. A separate run confirmed the `db_wait` locked counts, the 36-unit refit, challenge isolation and missing-window status precedence.
- F2 baseline and manual failure counts matched the four-pair enumeration. The tied one-loss refit selected a and c. The expanded training example counted seven failures and returned five examples.
- A single F3 engine run tried 4,095 subsets and returned the expected 900, 700 and 900 eligible pairs. For each input file the lab reader accepted 2,000,000 bytes and rejected one more byte. No timing result is inferred from this run.
- The four original F4 invoices and period nets matched the committed model. The extended A20 calculation was checked separately by arithmetic.
- These checks cover current engine behavior only. Future UI actions, access controls, redaction, performance budgets, cross-platform acceptance, usability and customer field results remain untested.

## Recording results and deciding readiness

For each future execution record case ID, build, fixture version, operator role, environment, expected and observed results, pass/fail/blocked status, defect link and retest outcome. Keep sensitive customer evidence in approved local storage. Use only synthetic fixtures in Git.

Engineering owns reproducibility, search, failure recovery and performance. Design and QA own accessible behavior and usability. The customer data owner checks access and cleanup. The independent reviewer checks diagnostic outcomes. The service owner and budget owner review disposition and economic assumptions.

A pilot readiness review requires the P0 cases and quality results for the intended deployment, with unresolved failures and missing evidence explicitly recorded. Data disclosure, inconsistent results, lost mandatory signals, a false favorable disposition or destructive recovery block pilot use until corrected and retested. A passed technical test cannot validate customer demand or authorize production changes.
