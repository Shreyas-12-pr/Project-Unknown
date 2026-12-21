# SignalTrial public workspace

Anonymous replay and single-meter estimates with synthetic examples. Browser-local state only. Never include private logs, SQLite files, contacts or other operational data. No external services or npm dependencies are needed to build.

1. Run `node verify.mjs` with Node 24. The optional first argument is the Python reference JSON generated from the private repository.
2. Run `node build.mjs`. Only the static distribution is deployable. Publish using the owner's saved Site project, retaining its hosting manifest, and check the public root, crawler files and status document.
3. For recovery, restore the prior verified Site version with its own distribution. If any data appears at risk, restrict access first. Recheck the public workflow before announcing recovery.
4. If the domain changes update web/index.html, build.mjs and the private repository's public monitor together.
