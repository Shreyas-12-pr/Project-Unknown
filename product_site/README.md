# SignalTrial website

The owner is the only authorized viewer. This folder mirrors the authored files for review, with the contact address replaced by a reserved test address. The private Sites checkout retains the real address, Vinext starter, lockfile, authentication and hosting configuration. Merging here does not deploy or change access.

To update, preserve the authorized address in app/contact.ts and copy the other app files, public/favicon.svg and check-demo.mjs into the existing private Sites checkout. Keep its authentication middleware intact. In that checkout with its installed dependencies, run the following, adjusting the relative path for the Python repository.

    python3 ../Project-Unknown/demo_reference.py | node check-demo.mjs
    npx tsc --noEmit
    npm run build

The checker uses esbuild 0.28.0 and compares each nonempty selection against the Python replay, including window counts, failed incident pairs and lost sources. It checks report outcomes, preset weights and draft recipients. If the synthetic example changes, update app/sample.json and review masks, labels, sample pair 10/12 and all written claims before deployment. Never copy pilot data into the website.

Check the hero outage toggle, keyboard operation, focus, mobile layout, presets, custom fields, report download and draft email manually. The draft opens locally, with copy and plain address alternatives. There is no intake API, attached customer database or payment checkout. Keep the audience private until explicitly approved. Verify the effective audience after every deployment.
