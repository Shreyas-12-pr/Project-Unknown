# SignalTrial website

The product page, interactive replay and draft composer are private for owner review. The [before-and-after report](../docs/product/WEB-QUALITY.md) includes measurements, the manual accessibility checklist and the separate launch procedure. A merge here does not deploy the website or change its audience.

## Run the review checks

Use Node 24, npm and Python 3.10+ from this folder. The browser audits also require Chrome or Chromium. These are development tools. The offline customer workspace still uses only the Python standard library.

```sh
npm install --include=dev --ignore-scripts --no-audit --no-fund
python3 ../demo_reference.py | node check-demo.mjs
npm run check
export CHROME_PATH="$(command -v google-chrome)"
npm run audit
node audit-workspace.mjs
```

Set CHROME_PATH to the installed browser executable if the command above does not locate it. The [Website review workflow](../.github/workflows/web-quality.yml) also renders the original release with the same tooling for comparison. The browser checks run against loopback only. Lighthouse reports go into the ignored quality-results folder. The audit-public directory uses a reserved example domain. Neither directory is a deployment artifact.

The checker verifies all 255 nonempty policies against the Python replay, including weights, window counts, failed pairs and lost sources. It checks report outcomes and draft recipients. If the fixture changes, update app/sample.json and review masks, labels, incidents 10 and 12, and all written claims. Keep customer data out of the website.

## Keep the managed source in sync

This folder mirrors the authored files with a reserved test address. The private checkout retains the authorized address, Vinext runtime, lockfile, authentication and hosting configuration. Preserve its app/contact.ts and existing middleware. Sync the other files in app/ including publication.ts, robots.txt/route.ts and sitemap.xml/route.ts. Also sync public/favicon.svg, both public/trace-*.svg files, generate-traces.mjs and check-demo.mjs. Keep the review package and scripts separate from the hosted runtime.

Run the following in the private checkout with dependencies installed. Adjust the path to the sibling repository as needed.

```sh
python3 ../Project-Unknown/demo_reference.py | node check-demo.mjs
node generate-traces.mjs --check
npx tsc --noEmit
npm run build
```

Keep SIGNALTRIAL_PUBLIC_ORIGIN unset for owner review. The page then omits the canonical URL, requests no indexing, disallows crawling and serves no sitemap. Access control remains on the host. Only after public approval, configure the verified bare HTTPS origin in the serving environment and rebuild. Verify the response headers, page source, crawler access and effective audience separately.

Before any release, check the gateway switch, keyboard focus, narrow screens, presets, custom signals, report download and email draft. The draft stays local until the visitor sends it from their mail client. There is no intake API, attached customer database or payment checkout.
