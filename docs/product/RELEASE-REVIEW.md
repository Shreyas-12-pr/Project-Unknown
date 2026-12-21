# SignalTrial · Release review

**Current split** · See [public demo verification](PUBLIC-LAUNCH.md). The private-site notes below describe the earlier rc1 review. Only the synthetic website is public. The offline package remains for private evaluation.

**21 December 2026 · Project UNKNOWN · Owner review only**

The engineering manager considering a monitoring cut can use SignalTrial to answer a concrete question. Which previously different outages become indistinguishable after the proposed cut, including when one collector fails? The assessment produces an offline comparison, examples where permitted, a billing scenario when supported and an owner decision. Keeping every signal is a valid outcome.

[Getting started](../../START-HERE.md) · [Site sources](../../product_site) · [Pilot terms and rehearsal](PHASE-07-COMMERCIAL.md) · [Security review](PHASE-04-SECURITY.md) · [Register](ROADMAP.md)

## Phase 08 · Demonstrate the risk

The private site uses the eight synthetic checkout fields. Choose the repair preset, compare the lost gateway on incidents 10 and 12, then try the manual proposal. The repair weighs 29 and fails 3 of 63 eligible pairs. The manual example weighs 73 and fails none in these cases. The records are retrospective. Pair counts share incidents and cannot estimate the probability of production failure. Weights carry no currency.

The site's scope is a proposed one-time ₹30,000 supervised assessment for one service, up to 12 fields and 100 prepared incidents. Five working days is a target after approved inputs. Validate terms and cost before quoting. Email opens a draft for the visitor. No inquiry is recorded until the visitor sends it. The approved recipient is configured in the hosted copy only. The repository's reserved test address must never be used for a deployment.

Release checks covered desktop and narrow views at 320, 390 and 420 CSS pixels, sample controls, the draft recipient and the production build. The [parity checker](../../product_site/check-demo.mjs) compared all 255 nonempty masks to Python, including weights, window counts, failed pairs and missing sources. The deployed page requires ChatGPT sign-in. The effective audience was one owner with no invited visitors, editors or groups. Review accessibility with keyboard and assistive technology, privacy, claims, branding, support capacity and the intended audience before any expansion. An inbox delivery test requires a separately approved message.

## Phase 09 · Run a supervised review

1. **Qualify.** Use the [discovery questions](PHASE-02-CUSTOMER-VALIDATION.md). Ask for the actual upcoming decision, the current process, the buyer and a credible export path. Keep prospect notes in authorized private storage. No incident attachments by email.
2. **Agree on boundaries.** Check the [pilot documents](pilot) with the accountable parties. Obtain the signed scope, data authorization, approved device, recipients, retention deadline, escalation contacts and payment route before access. Record the real source groups and all locked fields, including audit evidence. Keep an external record of exposure to previous windows.
3. **Freeze the comparison.** Fix training, holdout and later challenge cases. Specify a manual proposal and optional weight cap. Check the full collection for existing collisions. An identical later window can be recognized as reused within a ledger. A changed alias, partial overlap or a different workspace can conceal reuse. The data owner must independently confirm freshness and labels.
4. **Separate human evaluation.** Select the timed exercise, record the proposal operator alias and agree on minimum accuracy and maximum median time as a percentage of baseline. Defaults are 100% correct and no slowdown. Confirm the fourth file before running. Diagnosis cases never go to the optimizer or pair replay. All four windows together must fit the profile. The first pilot stays within the Standard limits even when a larger search is available.
5. **Supervise.** Use two similarly experienced responders who have seen neither diagnoses nor replay output. Randomly assign people to the two roles outside the app. One sees all fields, one sees the manual selection. They see the same cases in separately determined order. The supervisor controls the device, tab and source files. No result feedback appears between cases. A diagnosis missing from training or an Unsure response cannot count as correct. Timing includes reading and choosing. If interrupted, discard the session and document why. Use fresh cases for an independent retry.
6. **Review.** A reviewer with an alias different from the operator records independent evidence and dependency checks. Confirm dashboards, alert routing, regulatory and audit retention, and changes to source ownership with the appropriate owners outside the app. Exercise Hold reasons include replay failures, missing independence, unmet thresholds, reduced accuracy, unresolved checks or an over-budget proposal. Synthetic practice always stays on hold.
7. **Check costs and decide.** Model the manual proposal in Check billing. The service permits Investigate further only when the independent exercise and replay both qualify, locks remain intact and the latest matching model has positive period net on confirmed terms. Unconfirmed, hypothetical, nonpositive or unrelated billing leaves this option closed. A changed exercise or billing revision reopens the decision. The owner can always request more evidence or retain the baseline. No disposition changes production.
8. **Deliver and close.** Review a summary first. Approve sharing billing, exercise aggregates and detailed examples separately. Verify the audience, report manifest and agreed retention date. Record acceptance and reconcile actual settlement outside the tool using the [payment checklist](pilot/Payment-Checklist.md). Delete or return inputs, downloads and backups as agreed. Remove each stored run and commercial record separately when due.

### Fourth file

Supply a UTF-8 JSON array in the same signal order and already mapped categories as the replay. Each row contains a new pseudonymous ID, a verified diagnosis and one integer or text value per signal. Use at most 2,000,000 bytes for each file. A three-signal illustration follows.

```json
[
  ["extra-01", "worker", 502, "high", 1],
  ["extra-02", "normal", 200, "low", 0]
]
```

Reattach the original replay files from History, then supply the matching fourth file to resume an unscored exercise. The application checks the byte digest and rejects duplicate IDs across windows. It recognizes whole repeated exercise sets within the retained ledger, including reordered rows or changed IDs. Do not put the answer in a reading or signal name. A supervisor must check leakage and any overlaps manually.

The ledger keeps thresholds, digests, aliases, attested checks, aggregate results and decision history. Raw exercise answers are transient. Score exports omit reviewer and operator aliases. The exercise uses a supervised single workstation with local SQLite storage. It cannot authenticate individuals, prevent a participant from using another tab, establish that labels are correct or remove participant skill differences. There is no automatic purge of external copies or guarantee of secure erasure. Never infer savings, incident response times in production or a causal effect from this exercise.

## Phase 10 · Release, recover and support

Use a clean, reviewed checkout with Python 3.10+ and SQLite. Run these commands from the repository root. Windows users can substitute py -3 for python3. The optional JavaScript checks run under Node. Site checks need the existing hosting checkout described in [the site guide](../../product_site/README.md).

```sh
python3 reproduce.py
python3 verify.py
node test_exercise_ui.mjs
python3 release.py
python3 release.py --verify runs/SignalTrial-0.3.0-rc3.zip
```

The [builder](../../release.py) accepts only named runtime files, synthetic examples, pilot drafts and a start guide. It rejects symlinks and compares the complete ZIP against a fresh in-memory build before extracting it. The manifest covers each payload file. The ZIP is reproducible for identical source bytes. Different Git line-ending settings can change the digest. These checks need a trusted checkout. This internal package is unsigned and contains readable Python and JavaScript. Keep it private.

The release test opens a clean copy, runs the CLI, checks static assets and the five templates, starts a loopback server, submits a synthetic comparison and two exercise rounds, validates a redacted report and removes the test run. The [recovery test](../../test_release.py) copies a closed synthetic workspace into an isolated directory, verifies receipt equality, removes the restored copy's run and checks that the source is intact. The optional ChromeDriver journey needs Chrome and a matching driver. Run it on supported customer devices before accepting live records.

| Event | Immediate response | Recovery evidence |
| --- | --- | --- |
| Unintended access or sensitive email | The support owner stops intake, restricts access and alerts the designated data and security owners through approved channels. Keep a minimal incident timeline. | Owner-approved containment, audience review and recorded handling of affected copies |
| Replay inconsistency, wrong score or report leakage | Engineering suspends the affected build. The delivery owner stops distribution and identifies affected reports by run and revision. | Isolated reproduction, corrected build, regression test, customer review and replacement decision |
| Workspace corruption or failed upgrade | Close all sessions. Preserve approved snapshots, never overwrite the original. Test the prior compatible build against a separate authorized copy. | Compare receipt and report fingerprints, exercise state and expiry. Reapply withdrawals before access. Stop if an older build cannot understand later decisions. |
| Broken website or draft link | Keep access restricted. Restore the last approved private version if one exists. Otherwise suspend the site pending correction. | Verify owner-only settings, sign-in barrier, demo parity, correct contact and mobile flow |
| Billing dispute or refund | Finance pauses claims and flags the event in the external register. | Reconciled invoice, credit and exception record with documented approval |

Use Product support on the private site. Ask only for version, device, failing step and a synthetic reproduction. The founder must assign a primary and backup support owner and agree on response expectations before taking a customer. No service level has been promised.

## Decision register

| Decision | Current position | Evidence to proceed |
| --- | --- | --- |
| Owner review | Available | Capture usability feedback and proposed corrections against this build |
| Authorized pilot | Pending | Independent customer discovery, named support owners, reviewed terms, permission and test of the finance route |
| Repeatable private beta | Pending | Independent cases on unrelated services, diagnosis outcomes, alert checks, acceptance, measured costs, invoice reconciliation, recovery and device checks |
| Public sale | Hold | No outstanding critical defects, externally reviewed claims, privacy and security sign-off, approved price, ownership and explicit founder decision on audience and date |

Track qualified conversations, offers and outcomes with denominators, time to prepare a valid assessment, abandoned imports, review decisions changed by a concrete conflict, unresolved defects, time to close support cases, accepted deliveries, actual delivery hours, reconciled net receipts and repeat requests. Review after each pilot. Keep this private and permission-based. There is no website tracking. The target of five interviews, two design partners and a first paid pilot remains unverified. The research decision remains **Hold expansion**.
