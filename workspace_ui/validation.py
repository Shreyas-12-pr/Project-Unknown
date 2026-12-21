"""Paired, label-blind challenge runs on a single supervised workstation."""
from base64 import b64decode
import json
from hashlib import sha256
from statistics import median

from signaltrial import AssessmentError, Request
from signaltrial.adapters import import_export
from signaltrial.contracts import parse_input, validate
from signaltrial.workspace import _hash
from .analysis import ROOT, require


def bundled(later):
    """Renaming case IDs or reordering a bundled example is still a rehearsal."""
    def identities(rows):
        return sorted(json.dumps(row[1:], ensure_ascii=False) for row in rows)
    known = json.loads((ROOT / "challenge.json").read_text(encoding="utf8"))
    if identities(later) == identities(known):
        return True
    base = ROOT / "examples" / "telemetry"
    _, other, _, _ = import_export("csv", (base / "incidents.csv").read_bytes(),
                                    (base / "mapping.json").read_bytes())
    return identities(later) == identities(other)


def check_readings(later):
    require(all(len(json.dumps(v, ensure_ascii=False)) <= 160 for row in later for v in row[2:]),
            "reading_too_long")


def separate_cases(data, replay, body):
    """The fourth window never enters the selection or replay engine."""
    try:
        raw = b64decode(body["review_set"], validate=True)
    except (ValueError, TypeError, KeyError):
        raise AssessmentError("review_file") from None
    rows, digest = parse_input(raw, "review_set")
    require(isinstance(rows, list) and rows, "review_file")
    validate(data, replay + rows, Request(ROOT, profile=body.get("profile", "standard")))
    require(all(len(x) <= 128 for row in rows for x in row[:2]), "label_length")
    check_readings(rows)
    require(not bundled(rows), "review_file")
    # Reject obvious duplicate windows even if case aliases were changed.
    def fingerprint(window):
        return _hash(sorted(json.dumps(row[1:]) for row in window))
    identity = fingerprint(rows)
    require(all(identity != fingerprint(w) for w in [data["train"], data["holdout"], replay]),
            "review_file")
    return rows, dict(digest=digest, identity=identity, count=len(rows))


def can_investigate(record):
    run, outcome = record["receipt"], record["validation"]
    if (not record["compatible"] or record["mode"] != "local" or not run["manual"]
            or not outcome or outcome["status"] != "Review only" or not record["billing"]
            or not outcome.get("reviewer") or not record["declaration"].get("review_set")
            or record["declaration"]["evidence"] != "Independent"
            or not set(run["required"]).issubset(run["manual"])):
        return False
    bill = record["billing"][-1]
    return (bill["policy"] == "manual" and bill["status"] == bill["baseline_status"] == "Review only"
            and bill["state"] == "Modeled" and bill["terms"]["confirmed"] is True
            and bill["terms"]["source"] in ("Customer-confirmed", "Invoice evidence")
            and int(bill["net"].replace(".", "")) > 0)


def thresholds(value):
    require(isinstance(value, dict) and set(value) == {"accuracy", "time"}, "thresholds")
    for key, low, high in (("accuracy", 1, 100), ("time", 1, 100)):
        require(type(value[key]) is int and low <= value[key] <= high, "thresholds")
    return dict(value)


def order(run, arm, n):
    # Each reviewer sees the same cases in a repeatable, arm-specific order.
    def key(i):
        return sha256(f"{run}/{arm}/{i}".encode()).digest()
    return sorted(range(n), key=key)


def protocol(record, later):
    plan = record["declaration"].get("protocol")
    run = record["receipt"]
    require(plan and run["manual"] and later and record["compatible"], "no_protocol")
    require(not record["validation"], "already_scored")
    return run, thresholds(plan)


def exercises(data, later, record):
    run, _ = protocol(record, later)
    names = list(data["signals"])
    rounds = []
    for arm, fields in enumerate((range(1, len(names)+1), run["manual"])):
        rounds.append({
            "fields": [names[i - 1] for i in fields],
            "cases": [[json.dumps(later[j][i + 1], ensure_ascii=False) for i in fields]
                      for j in order(run["run"], arm, len(later))],
        })
    check_readings(later)
    # Future diagnoses are never used to construct the list of choices.
    return dict(rounds=rounds, choices=sorted({r[1] for r in data["train"]}))


def score(data, later, record, body):
    run, plan = protocol(record, later)
    choices = exercises(data, later, record)["choices"]
    answers = body.get("answers")
    require(body.get("run") == run["run"] and body.get("attested") is True, "exercise_attest")
    require(type(body.get("alerts")) is bool, "answers")
    require(isinstance(answers, list) and len(answers) == 2, "answers")
    n = len(later)
    results = []
    for arm, sheet in enumerate(answers):
        require(isinstance(sheet, list) and len(sheet) == n, "answers")
        correct = unknown = 0
        times = []
        for j, answer in zip(order(run["run"], arm, n), sheet):
            require(isinstance(answer, list) and len(answer) == 2, "answers")
            pick, elapsed = answer
            require(type(pick) is int and -1 <= pick < len(choices) and
                    type(elapsed) is int and 0 < elapsed <= 86_400_000, "answers")
            if pick < 0:
                unknown += 1
            elif choices[pick] == later[j][1]:
                correct += 1
            times.append(elapsed)
        results.append(dict(correct=correct, unknown=unknown, median_ms=median(times)))
    base, candidate = results
    reasons = []
    policies = run["analysis"]["policies"]
    if any(p["status"] != "Review only" for p in policies if p["id"] in ("baseline", "manual")):
        reasons.append("Replay blocked or incomplete")
    if record["mode"] != "local" or record["declaration"]["evidence"] != "Independent":
        reasons.append("Synthetic or unconfirmed independent window")
    if record["mode"] == "local" and body.get("independent") is not True:
        reasons.append("Reviewer did not confirm independent evidence")
    if any(row[1] not in choices for row in later):
        reasons.append("Unseen diagnosis outside training choices")
    if not body["alerts"]:
        reasons.append("Alert or audit dependencies unresolved")
    if candidate["correct"] < base["correct"] or candidate["correct"] * 100 < n * plan["accuracy"]:
        reasons.append("Correctness fell or missed the minimum")
    if 100 * candidate["median_ms"] > plan["time"] * base["median_ms"]:
        reasons.append("Identification time exceeded the agreed ratio")
    if any(p["id"] == "manual" and p.get("within_limit") is False for p in policies):
        reasons.append("Proposal exceeds the weight limit")
    return dict(plan=plan, count=n, baseline=base, candidate=candidate, reasons=reasons,
                alerts=body["alerts"], status="Hold" if reasons else "Review only")
