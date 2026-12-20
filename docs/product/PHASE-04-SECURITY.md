# SignalTrial · Local security and data handling

[Architecture](PHASE-04-ARCHITECTURE.md) · [Delivery and rollback](PHASE-04-DELIVERY.md) · [Pilot requirements](PHASE-03-REQUIREMENTS.md)

**20 December 2026 · Threat model v1 · Synthetic engineering use**

## Security decision

Use a trusted checkout and interpreter on a local, single-operator machine. Treat every import as untrusted. No network service, remote data source, identity provider, analytics SDK or automatic update channel is required. The local account, filesystem, clock and operator are trusted. The current code cannot enforce isolation between people sharing the same account or defend against a hostile administrator.

**Keep real incident files out of this build.** A nonempty permission reference and a future deadline exercise the lifecycle. They do not authenticate the operator, verify consent, establish the permitted audience or validate a storage location. There is no built-in encryption, secure erasure, role enforcement or automatic cleanup scheduler.

## People and access

These are responsibilities for a supervised pilot. Only the local operator uses the current Python API. A UUID locates a record. It confers no independent authority. For any future pilot, designate the following people in the scope agreement and enforce separation through the customer environment and supervised handoffs.

| Role | May do | Boundary |
|---|---|---|
| Data owner | Approve the purpose, local device, source files, audience and deadline. Withdraw authorization and direct deletion. | Limit copies to approved destinations. Track external copies separately. |
| Operator | Prepare pseudonymous inputs, confirm ordering, declare locks and prior exposure, run comparisons and explain failures. | Cannot self-certify independent evidence or authorize production changes through SignalTrial. |
| Independent reviewer | Review an approved minimum summary and perform separate blinded diagnosis and dependency checks. | Needs separate authorization for examples. Must remain independent of the person fitting the proposal. |
| Finance reviewer | Confirm billing units, contract floors and invoice assumptions for an identified revision. | No access to raw incidents is needed. Relative weights cannot substitute for a contract. |
| Service owner | Record a disposition against the reviewed proposal and exact revisions. | Any operational change goes through the customer's separate change process. |
| Maintainer or support | Receive synthetic reproducers, code version and safe error codes. | No default access to customer data, ledgers, exports, credentials or screen recordings. |

## What crosses each boundary

| Material | Location and lifetime | Handling |
|---|---|---|
| Original input files and approval record | Remain under the custodian's control | Only read selected files. Keep originals and any mapping back to real identities outside the repository. Never use an actual credential as the reference. |
| Parsed rows, diagnoses, source names, failure pairs | In process during a run | No raw rows or examples are written to the v1 receipt. Memory, swap, crash dumps and existing references in the caller remain host concerns. |
| Scope and receipt | Private local SQLite database plus transient journal | Persist only the fields in the [data model](PHASE-04-ARCHITECTURE.md#data-model-and-evolution). Input digests, counts, field choices and costs can still identify a dataset. Restrict them like the source. |
| Research artifacts | Existing research commands write reports and history separately under `runs/` | Use those commands only for synthetic regression here. Research reports may contain identifying incident examples and have no v1 expiry controls. |
| Delivery evidence | Git and CI | Synthetic fixtures, code, tests and aggregate measurements only. Never attach private diagnostics, database copies or customer paths to a pull request. |

## Threat register

Priority describes the potential consequence for an operator. Evidence names refer to [test_foundation.py](../../test_foundation.py). Each remaining control needs an owner and evidence before the corresponding pilot capability is enabled.

| Risk | Current control and evidence | Residual risk and required action |
|---|---|---|
| T01 · Unauthorized or stale access · High | Validate mode, nonblank reference and UTC deadline. Recheck scope before reads, analysis and persistence. `test_refuse_unapproved_scope_and_expiry` and `test_withdraw_during_analysis_prevents_commit`. | A local user can change the clock or database. The data owner must verify approval and custody. Engineering must add a deadline monitor, cancel active work and clear views. |
| T02 · Scope mix-up or duplicate result · High | Scope-qualified queries, compound retry key, input and code fingerprint, and receipt binding to scope and request. `test_receipt_cannot_be_reassigned_to_another_scope` and `test_retry_conflict_and_concurrent_submission`. | A trusted operator can access multiple IDs and files. Use separate OS profiles and storage for separate customers. No multitenant use. |
| T03 · Oversized or malformed upload · High | Bounded regular-file reads, strict JSON parsing, numeric guard and exact schema limits before search. `test_inclusive_input_sizes` and `test_validate_before_search_and_no_value_echo`. | CPU and memory still vary by data. Engineering must bound the interactive worker, test cancellation and handle resource exhaustion. |
| T04 · Path substitution or unintended network access · High | Reject direct double-slash paths, final symlinks on ordinary POSIX inputs, nonregular files and a multiply linked ledger. Check directory and ledger owner and modes on POSIX. `test_directory_and_link_policy`. | Parent links, mapped drives, Windows junctions, file replacement races and sync clients are outside these checks. Use a trusted local parent, private Windows ACLs and offline storage. Test platform-specific controls before private use. |
| T05 · Sensitive material in errors, exports or telemetry · High | Fixed error codes with safe positions, ordinal field references, aggregate receipts, static import checks and a socket-blocked demo run. `test_data_minimization`, `test_demo_parity_and_summary` and `test_standard_library_import_boundary`. | The tests do not trace every system call. Block egress during a full client test. Render all input as inert text and test export redaction, offline assets and audience confirmation before enabling exports. |
| T06 · Misleading replay or false safety conclusion · High | Complete failure-map agreement, baseline comparison, lock checks, challenge isolation and independent refit enumeration. `test_seeded_replays`, `test_shared_source_new_and_inherited` and `test_example_disagreement_prevents_save`. | Shared input or labels can be wrong. Have the reviewer check group definitions, leakage, prior exposure, alerts and fresh diagnoses. Keep the model advisory. |
| T07 · Missing, damaged or modified receipt · High | Commit once, check payload digest and identities, refuse incompatible versions. `test_failed_write_rolls_back`, `test_abrupt_writer_exit_and_recovery` and `test_damage_and_unsupported_schema`. | An unkeyed checksum catches accidental damage. Someone able to rewrite storage can replace checksums too. Validate trusted backups and rehearse host-level interruption before a pilot. |
| T08 · Over-retention or unintended deletion · High | Withdrawal denies use and deletion requires a withdrawn ID. Foreign-key cascade is scope specific. `test_scoped_purge_and_reopen`. | Logical deletion leaves possible remnants and external copies. The data owner must inventory those copies, confirm deletion and require scoped preview, retry and cleanup evidence in the client. |
| T09 · Untrusted code or dependencies · High | Standard-library runtime and local modules only, source digests per run, original reference comparison and read-only CI repository permissions. | Source hashes describe files without authenticating the publisher. Maintainers must verify the checkout, interpreter, SQLite build and workflow references under the [delivery policy](PHASE-04-DELIVERY.md#dependency-policy). |

## Retention and withdrawal procedure

1. **Before access** the custodian selects an approved, nonsynced local volume. Use device encryption, a private OS account and a trusted parent directory. Confirm the machine clock, backup coverage and authorization deadline. The generated demo uses a temporary scope with a ten-minute deadline.
2. **While active** restrict access to the current scope. On POSIX a new workspace is requested with mode `0700` and the ledger with `0600`. Existing group or other access is refused. Windows permissions require independent inspection. Do not place workspaces in a checkout or shared temporary directory.
3. **On expiry or withdrawal** stop submitting work. The API rejects later reads and runs after expiry or committed withdrawal. A withdrawal committed during analysis prevents the result from being saved. A synchronous calculation may run to completion, an operation already committing may finish first and earlier returned objects can remain in the caller. Close the caller and clear any working views. This falls short of immediate interruption under FR-24.
4. **For removal** confirm the target ID with the custodian. Call `withdraw(scope)` even for expired scopes, then `remove_withdrawn(scope)`. Only that scope's managed rows are deleted. If storage fails, stop and resolve the fault before retrying against the same scope. Never remove an entire shared ledger to clear one assessment. The owner handles originals, backup retention and previously released copies separately.
5. **Afterward** record completion and unresolved copies in the owner's approved system. A successful SQL delete cannot establish physical erasure. A restored backup must be reconciled against expirations and withdrawals before any access.

## Incident response

On suspected disclosure, unexpected connectivity, inconsistent verification or unauthorized access, stop the affected assessment and suspend sharing. Isolate the workspace under the data owner's control. Preserve only permitted evidence. Report the time, build, operation and safe error code through the agreed private route. Avoid logging raw exceptions, filenames, IDs, registration data or report contents. Have the owner determine impact and response. Reopen only after reproducing with synthetic material, fixing the issue, retesting and checking scope validity.

## Design references

The [Python JSON documentation](https://docs.python.org/3/library/json.html) describes resource risks when parsing untrusted inputs. The [SQLite atomic commit description](https://www.sqlite.org/atomiccommit.html) and [synchronous settings](https://www.sqlite.org/pragma.html#pragma_synchronous) explain the storage assumptions behind rollback. The [OWASP logging guidance](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) informs sensitive-data exclusions. These references inform the design and confer no certification.
