# SignalTrial · Delivery, capacity and recovery

[Architecture](PHASE-04-ARCHITECTURE.md) · [Threat register](PHASE-04-SECURITY.md) · [Acceptance plan](PHASE-03-ACCEPTANCE.md) · [Raw measurements](phase-04-benchmark.json)

**20 December 2026 · Phase 04 engineering record**

The deliverable is a source checkout, an offline example and repeatable checks. No installer, package publication, external deployment or customer connection is part of this change.

## Run from a clean checkout

On Windows with a Python 3.10+ interpreter and SQLite, run these commands individually from the repository root. Stop at the first nonzero exit. On Linux substitute `python3` for `py -3`.

```powershell
py -3 -m signaltrial
py -3 -m unittest -v test_foundation
py -3 reproduce.py
py -3 verify.py
py -3 -m signaltrial.benchmark
```

The first command prints the synthetic seven-policy comparison and checks a round trip through a temporary ledger. The focused suite is useful for fast feedback. [reproduce.py](../../reproduce.py) runs the entire suite, reconstructs the research outputs and writes only under `runs/` for the research examples. [verify.py](../../verify.py) checks the most recent run against the reference JSON, its SQLite entry, the stress grid, commercial scenario and geometry output. Keep [evidence](../../evidence) unchanged during routine verification. Benchmark times vary, so compare counts and input digests before comparing timings.

## Quality gates and observed evidence

[Verify experiments](../../.github/workflows/verify.yml) already runs reproduction and verification on pushes, pull requests and manual dispatch. It specifies Ubuntu and Windows, Python 3.10 and 3.12, a five-minute job limit, read-only repository contents and checkout without persisted credentials. Unit test discovery includes [the new tests](../../test_foundation.py) without changing workflow permissions. Timing is a separate recorded experiment because shared runner load varies.

| Local clean-copy run | Tests | Research comparison | New demo |
|---|---:|---|---|
| Linux x86_64, Python 3.12.16, SQLite 3.55.0 | 41 passed | Matched | 7 policies, readback matched |
| Linux x86_64, Python 3.13.5, SQLite 3.46.1 | 41 passed | Matched | 7 policies, readback matched |

There are 19 research tests and 22 new tests. The POSIX permissions case is conditional and skips on Windows. The table covers local runs only. Check hosted jobs for the exact pull request head separately. A green job cannot establish that Windows ACLs, accessibility, cancellation or data handling have been approved.

| Phase 03 coverage | Evidence supplied by this change | Remaining work |
|---|---|---|
| ST-001, FR-01–03 | Demo and local modes, ID, authorization reference digest, deadline and withdrawal | Customer scope form, verified approval, owner, audience, provenance and mapping confirmation |
| ST-002, FR-04–06, Q03 | Both file sizes at 2,000,000 and one byte above, invalid values before solver entry, row and field limits, safe error positions | Guided recovery and alignment review |
| ST-003, FR-07–09, Q01–02 | Locks, manual proposal validation, challenge-only change, three repeated F1 receipts and 100 seeded cases. A separate enumerator removes source groups and checks the winning cost, fields and feasible counts for all three targets | Capture reasons, prior exposure and post-fit changes in the UI. Extend oracle coverage to further input families |
| ST-004–005, FR-10–15 | Full pair maps, F2 shared source, inherited and new failures including seven new failures with a five-example display limit, disagreement rejection and status precedence | Inspectable details, ranking and human decision gates |
| ST-006, FR-16–18, Q05 | Concurrent retries, conflict rejection, transaction abort, abrupt writer exit and restart, version refusal and receipt corruption checks | Cancellable worker, side-by-side history, controlled export, export failure and power-loss exercises |
| ST-007–008, FR-19–24, Q08 | Original synthetic billing reference still matches. Scope expiry, withdrawal during work and targeted deletion covered | Billing and decision revisions, immediate stop, cleanup inventory and independent review |
| Q04, Q06–07, Q09–12 | Capacity observations below, import and socket checks, marker exclusion and research regression checks | Full client instrumentation, accessibility, Windows and Linux layout and five-user study |

## Capacity baseline

[benchmark.py](../../signaltrial/benchmark.py) generates the Phase 03 F3 fixture and an additional varied case. Both use 12 signals, six shared sources, weights 1–12, 100 alternating diagnoses split 60/20/20, no locks and a four-field manual comparison. Each run considers all 4,095 nonempty subsets. The baseline checks 900, 700 and 900 pairs respectively.

The recorded build is the API v1 code in the same change as [the results](phase-04-benchmark.json), run from source with Python 3.12.16 and SQLite 3.55.0. Linux x86_64 reported nine CPUs and about 9.7 GiB of memory. CPU sharing and storage type were uncontrolled. The proposed reference is four logical cores, 8 GiB and SSD. No graphical client was running.

| Workload | Measured runs | Validation p95 | Submit p50 | Submit p95 | Submit max | Feasible sets for 0 / 1 / 2 losses |
|---|---:|---:|---:|---:|---:|---|
| F3 repeated parity | 20 | 1.123 ms | 74.930 ms | 122.492 ms | 136.531 ms | 4,095 / 4,077 / 3,942 |
| Varied readings, seed 41 | 3 | 1.184 ms | 1,467.825 ms | 1,556.432 ms | 1,556.432 ms | 2,441 / 529 / 19 |

Each workload has one excluded warm-up. A monotonic clock measures file read, parsing and validation separately. The full timer starts at `Workspace.run` and includes a fresh read, scope checks, code and input hashes, fitting, verification, transaction and return. The process reuses a workspace with fresh request IDs. The probe compares all material analysis fields on each rerun and verifies history length. No mismatch or failed run occurred.

The p95 is the nearest rank, the 19th sorted F3 time. For three varied trials the p95 is just the maximum. Linux peak resident memory from `ru_maxrss` for the single benchmark process was **17.0 MiB** across both workloads. This includes interpreter memory. It excludes future client and child processes.

The F3 observations fall inside the proposed two-second validation, thirty-second commit and 512 MiB budgets here. Repeated readings collapse many differences during fitting. The varied run is substantially slower and three samples give no reliable tail estimate. No general worst-case or throughput guarantee follows. Repeat on the reference hardware and measure progress within one second, combined memory and cancellation before accepting Q04–Q05.

## Dependency policy

- Keep the source checkout runnable with the Python standard library and its bundled SQLite support. Record Python, SQLite, OS, code revision and input digests for each release candidate. Verify a supported interpreter build through the operator's approved distribution channel.
- The static import check covers the service package, lab, solver and renderer. It rejects unapproved top-level dependencies and selected network modules. It cannot establish transitive runtime behavior. Exercise the full client with outbound traffic blocked and observed before beta.
- For each proposed dependency, document the need, maintainer, license, distribution source, transitive dependencies, security review and removal path. Pin exact artifact versions and hashes, review upgrades through pull requests, and repeat offline and compatibility checks. Keep credentials and downloads out of runtime code.
- The inherited CI workflow references action major tags. Before distributing builds, review and pin actions to verified full commit SHAs, review their updates and keep permissions minimal. See [GitHub's secure use reference](https://docs.github.com/en/actions/reference/security/secure-use). No workflow or repository settings were changed in this increment.
- On an interpreter, SQLite or dependency advisory, assess the affected runtime and inputs, suspend affected releases, test the fix against synthetic fixtures and retain the prior compatible build for recovery. Record the decision and responsible maintainer.

## Recovery and rollback

| Trigger | First action | Evidence needed before resuming |
|---|---|---|
| Bad import or verifier disagreement | Discard the attempted result. Preserve prior history. Use synthetic data to reproduce and correct the fault. | All required oracle and reference comparisons agree. |
| Lock timeout, disk failure or uncertain response | Stop competing writers, check local storage, reopen the same ledger and check active history. Retry with the same request ID, bytes, settings and build. | Exactly one receipt for that key. A conflict requires investigation. Never change the key simply to bypass it. |
| Damaged ledger, unexpected journal or unknown version | Stop access. Keep the original and any journal together in authorized custody. Do not delete sidecar files or run an automatic downgrade. | A compatible reader, successful integrity and receipt checks on an approved isolated copy and a reconciled retention inventory. |
| Regression in a candidate build | Stop the client. Revert the product change through a reviewed Git revert or select the last verified checkout in a separate directory. Leave private storage untouched. | Clean reproduction, reference match, supported ledger version and a synthetic smoke run. A pre-v1 build can run only its research workflow. |

**Crash rehearsal.** `test_abrupt_writer_exit_and_recovery` commits one receipt, starts a child and terminates it with exit 73 after the next insert but before commit, bypassing Python cleanup. Reopening exposed only the original receipt. A retry and a second identical retry produced just one additional record. SQLite integrity checking returned `ok` on both local builds. A separate test aborts the write with a SQLite trigger. Neither simulates power loss or storage hardware failure.

**Backup and restore.** No automatic backups are created. If the data owner permits a backup, stop writers and use a consistent SQLite snapshot with an approved destination, encryption and expiry. Restore to an isolated path, check SQLite integrity, supported schema, scope identity, checksums and recent withdrawals against the owner's records before access. Revoke stale scopes before reopening. Preserve the failed original only as authorized. If no permitted copy is available, report the loss. Recompute only with fresh approval and matching source bytes.

## Review gate and Phase 05 handoff

- [x] Isolate engine, file contract, in-memory verification and receipt storage. Keep original code and reference evidence intact.
- [x] Exercise limits, reference parity, retry races, controlled expiry, interruption, recovery and synthetic capacity locally.
- [ ] Have the product and security owners review the architecture, integer guard, local storage assumptions, residual threats and independent evidence requirements. Record decisions in the pull request.
- [ ] Confirm the hosted verification matrix and run Windows-specific private directory, disconnected operation and recovery checks.
- [ ] Continue [customer discovery](PHASE-02-CUSTOMER-VALIDATION.md) before freezing pilot scope. Keep the assisted workflow restricted to synthetic material until custody, cancellation, redaction, review and deletion controls are demonstrated.

Start Phase 05 with the [S1–S4 workflow](PHASE-03-UX.md#navigation-and-state) on the bundled example. Require an explicit mapping confirmation, show locked fields and prior exposure, and move computation to a cancellable worker. The parent must drop late results when expired, cancelled or withdrawn. Then build S5–S6 from authorized matching inputs and S7–S9 from the versioned record design. Keep billing, independent review and export separate from the engine. No production write path is planned.
