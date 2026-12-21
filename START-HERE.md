# SignalTrial 0.3.0-rc3

**Private evaluation · Project UNKNOWN · Use synthetic records for this review**

Before dropping a monitoring signal, find out which past incidents could become indistinguishable if a collector goes down. SignalTrial runs on one computer. It reads a prepared incident table, compares alternative collections and shows which clues would disappear. It cannot change your telemetry or collect payments.

## Open the app

1. Extract the whole ZIP into a new folder. Leave the files together. You need Python 3.10 or later with SQLite and a recent desktop browser. There are no pip packages to install.
2. On Windows, open **Open-SignalTrial.cmd**. On macOS or Linux, open Terminal in this folder and run `python3 -m workspace_ui`. Keep the terminal open. If your browser does not open automatically, copy the full private launch link from that terminal into a browser on the same computer. Keep the link private.
3. Choose **Explore sample**, confirm the mapping, then **Run comparison**. The eight signals cost 100 example units. Check **Additive repair → Inspect**. Select **10 / 12**. Losing the gateway hides the HTTP status difference. The retained clues can no longer separate a worker problem from a gateway problem.
4. Return to the comparison. In **Supervised diagnosis**, prepare the exercise. For this practice run you can play both reviewers. Complete four cases with all fields, then four with the proposal. Try **Unsure** when you cannot tell. The sample stays on hold even if all answers are correct.
5. Try **Check billing** to see how an invoice floor can reduce the benefit of lower usage. A weight change alone cannot predict your bill. Export a summary and open report.html from its ZIP. Scores, billing assumptions and incident examples are optional disclosures.
6. In **Commercial**, try a rehearsal of the pilot checklist. Only record external milestones that have actually occurred in a live engagement. All templates are drafts. No email, invoice, contract or money is sent.

## Rehearse an independent review

The synthetic demo deliberately reuses its practice cases. In a local assessment, enable the exercise while choosing the proposal and set the thresholds before running. Supply a separate JSON array in the same signal order as the accepted mapping. For example, a row for a three-signal service could be `["new-21","queue",502,"high",1]`. Use verified labels, new pseudonymous IDs and already categorized readings. All windows together must fit the selected profile. The assessment stores the file fingerprint and the operator alias. It omits these extra cases from fitting and replay.

The supervisor should keep the source files and results hidden from both participants. A different reviewer from the proposal operator records their alias, checks the evidence and confirms dependencies. The **Investigate further** option needs independent evidence, satisfactory replay and diagnosis results and a positive confirmed billing scenario for the manual proposal. It only records a decision to study the proposal. If any condition is missing, request evidence or retain the baseline.

## Close and clean up

Use **History → Manage** for a saved comparison. Withdrawal blocks future access. Removal deletes its stored assessment, exercise, reviews and billing revisions. Remove a rehearsal separately in Commercial. Delete exported copies and backups independently. Close the tab and press Ctrl+C in the terminal. The default private workspace is the .signaltrial folder inside your home directory. Local storage uses SQLite and relies on the operating system for protection. Use a private, unsynced directory. If you need a separate test workspace, run `python3 -m workspace_ui --directory /path/to/private/folder` with your own unused folder.

For help, use **Product support** on the public SignalTrial demo. Include the release number, operating system, Python version, failed step and a synthetic reproduction. Do not send the launch link, customer files, credentials, screenshots of private data or ledgers. For a terminal self-check, run `python3 -m signaltrial` or `py -3 -m signaltrial` on Windows.

## What a result means

- **Blocked** means a pair of differently labeled incidents collided. Check the full collection first. A collision may already exist there.
- **Incomplete** means a window lacks eligible comparisons. Seek better evidence.
- **Review only** means there are no detected conflicts in the tested cases, or the supervised exercise met its thresholds. Neither outcome establishes production safety.
- **Hold** means the exercise has unresolved issues or used practice data. Correctness and timing depend on the participants. A supervised session cannot verify reviewer identity or prove causation.

Keep the current collection in place during review. A real engagement requires independent incident labels, authorization, approved handling and review by the people responsible for operations, security and finance.

## Check and recover a workspace

Close the app and all its sessions first. With a trusted private workspace on a protected local drive, run the following from the extracted folder. Replace the example directories with your own. Use py -3 instead of python3 on Windows. Backup and restore require new destinations outside the source.

    python3 -m workspace_ui.maintenance check /private/workspace
    python3 -m workspace_ui.maintenance backup /private/workspace /private/snapshot
    python3 -m workspace_ui.maintenance restore /private/snapshot /private/recovered
    python3 -m workspace_ui.maintenance check /private/recovered

The tool checks all three SQLite ledgers, foreign keys, receipt checksums and the saved assessment declarations. Run check on the snapshot as well to verify its manifest. A snapshot cannot be used as a working folder. On POSIX systems use a workspace folder accessible only by its owner. Backup creates separate copies and a checksum manifest. Restore verifies the snapshot and never replaces an existing workspace. The manifest checks accidental damage only. Protect snapshots like the original data. Before opening a restored copy, check all subsequent withdrawals, deletions and deadlines with the data owner. Never revive withdrawn records. Run the app with --directory pointing to the recovered copy only after reconciliation. Original input files and exported downloads have separate custody and retention requirements.
