# SignalTrial public demo and offline workspace

## Public availability

1. Open [the production site](https://signaltrial.bonnyflounder128.chatgpt.site/) in a signed-out browser. Confirm the checkout replay appears without requesting credentials. Verify the site ID, current deployment, audience and administrator before changing the host. A matching title alone is insufficient.
2. Run `python3 check_public.py` from an internet-connected checkout. On Windows substitute `py -3`. The probe reads nine fixed public documents over HTTPS without cookies or redirects. Check failures against the real page from another network. A script response alone cannot prove that the application hydrated.
3. Turn Gateway off with Space, restore it, and try **Additive repair**. Confirm 29 units and 3 conflicts including 10 vs 12. **Grid selection** should show 73 units and zero conflicts. Open the report. Confirm the same selection. Preview the email and verify the authorized recipient, without sending anything.
4. Repeat at phone width and with a keyboard. Verify the host logs, deploy history and access policy in the owner account. Confirm who receives monitoring failures and test escalation. Do not rely on an untested alert channel.
5. Share only the production homepage or its #demo link. The website is a research preview. Never publish a workspace URL, SQLite file, input, report, or the private package. The contact form opens a local draft. It does not register, book or charge a visitor.

## Release and rollback

* Keep the reviewed commit and the last healthy archived deployment ID. Run `python3 reproduce.py`, `python3 verify.py`, `node test_exercise_ui.mjs`, `python3 release.py` and follow [website checks](../../product_site/README.md). Check the final artifact and its hosted settings separately. An unconfigured example address must never reach production.
* Use only the owner-accessible existing site with the matching live URL. Preserve its authorized recipient. Set the bare HTTPS public origin, build, test the built handler, save an immutable version, and publish to the public audience. Check success, reopen signed out, rerun steps 2–4 and record the version and timestamp. A GitHub merge alone cannot update the host.
* If a deployment fails the checks, pause promotions. For data exposure restrict access immediately and alert the responsible owner. For a broken release restore the previous confirmed public artifact on the same site, verify the audience and repeat the checks. Do not promote an earlier private build to public. If the owner controls are inaccessible, recover access with the original publishing account or hosting support before attempting rollback.
* Keep a separate, protected copy of each local workspace before upgrades. See [snapshot commands](../../START-HERE.md#check-and-recover-a-workspace). Restore only into a new location and reconcile withdrawals and expiry before use. The checksums detect accidental damage and do not authenticate a backup.
* The laboratory evidence and a public preview do not qualify the product for unsupervised customer records or payments. Follow the [pilot readiness gates](RELEASE-REVIEW.md#decision-register) before offering those services.
