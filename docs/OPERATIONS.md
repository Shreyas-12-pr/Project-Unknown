# Project UNKNOWN • SignalTrial 0.2

Start with UNKNOWN-Review.html, then open evidence/run-0001.html to inspect individual failures. Nothing installs, contacts customers or controls production. This is a local research release for a supervised pilot. The lab explores finite hypotheses using deterministic search. It does not train a general AI model or continuously run in the background.

## Run on Windows, macOS or Linux

Extract the ZIP first. From the UNKNOWN directory use Python 3.10 or later with SQLite. No pip packages, credentials or internet required. Only Python 3.12 on Linux was tested here. On Windows use py in place of python or double-click Run-Windows.cmd after installing Python.

    python reproduce.py
    python lab.py --history
    python -m unittest -v

The first command runs both experiment families, checks the demo, produces the calculator and writes results under runs. The second lists local ledger entries. The evidence directory contains synthetic reference reports. The demo creates the SQLite history locally in runs. Database files are excluded from Git. Delete the generated runs folder to clear local history after saving permitted outputs. Each replay has a numbered JSON and HTML report. The stress test and economics summaries in runs are refreshed on each reproduction.

## Analyze your own prepared data

    python lab.py cases.json --challenge later.json --keep http_status --manual http_status checkout_probe --out local-review

Use your own field names. Repeat --keep for each mandatory field. The comparator must include all of them. Initial and additive plans apply these fields after selection. The refit plans optimize with required fields included. If you omit --challenge, no selection earns review status. A successful lab command means the report was written, not that any plan passed. Use the JSON policies and audits for evaluation. The older trial.py is the two-split solver component. Use lab.py for review.

Copy sample.json and challenge.json into separate working files. Order of signals must match every row. Do not sort the keys. Each field has [source group, positive integer cost]. Each incident is [unique string ID, diagnosis string, reading 1, reading 2, ...]. Use complete string or integer categories. Boundaries must be fixed before data splitting. No raw identifiers, timestamps, secrets or diagnosis labels as measurements. Group signals sharing an outage under a single source. Maximum 12 fields, 100 combined rows and 2 MB per file. Use two or more training diagnoses. Each split should represent later, unrelated incidents. Keep a final unseen window separate from all experiments.

## Model and evidence

A pair with different diagnoses remains separable after losing any one source exactly when the differing signals span at least two source groups. The solver tests subsets. A second implementation deletes whole source groups and compares remaining fingerprints. The initial selection sees training only. Repairs and refits see training and holdout. The challenge is evaluated separately. A pair that conflicts during several outages counts once. This tests distinguishability, not diagnosis accuracy or time to resolve incidents.

The grid in stress.py enumerates 78 hypothetical combinations for the bundled example. It uses the exact sample column order. Never substitute customer data into that script. The 73-unit manual comparator came from this synthetic grid. It was evaluated retrospectively. It has no independent validation. The negative control collapses every trace to the same value. Continuous noise, correlated multi-source failure, missing values, irregular pricing and changes over time need separate study.

## Operations

The schema contains incident IDs in examples. Use pseudonyms. Treat local reports, SQLite and input hashes as confidential. Store only on approved encrypted storage. Reports have no login or encryption. Do not serve this folder on the internet. Keep raw data with the customer. Discard runs according to the agreed retention schedule. The application never applies cuts. Rollback consists of discontinuing the tool and removing its derived files. A pilot must preserve mandatory telemetry, alert dependencies and audit requirements externally.

The human-reviewed research register is RESEARCH.md. Go-to-market drafts and release criteria are in LAUNCH.md. The commercial assumptions can be edited in business.json. Run python evaluate.py to recalculate using the bundled synthetic scenario. Only use consistent unit definitions. The calculator does not check whether billing is actually linear.
