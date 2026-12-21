"""View models for the offline workspace. No file creation or network calls."""
from base64 import b64decode
from itertools import combinations
from pathlib import Path

from signaltrial import AssessmentError, Request
from signaltrial.adapters import import_export
from signaltrial.contracts import parse_input, read_input, validate

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ("Training", "Holdout", "Challenge")


def require(ok, code="bad_request"):
    if not ok:
        raise AssessmentError(code)


def snapshot(mode, payload):
    source = payload.get("source", "native")
    profile = payload.get("profile", "standard")
    require(source in ("native", "csv", "otlp"), "source_format")
    specs = []
    if mode == "demo":
        require(source == "native" and profile == "standard", "demo_files_only")
        data, first = read_input(ROOT / "sample.json", "dataset")
        later, second = read_input(ROOT / "challenge.json", "challenge")
    else:
        def decode(role):
            try:
                raw = b64decode(payload[role], validate=True)
            except (ValueError, TypeError, KeyError):
                raise AssessmentError("invalid_file", role) from None
            return raw
        if source == "native":
            require("mapping" not in payload, "source_format")
            data, first = parse_input(decode("dataset"), "dataset")
            later, second = (parse_input(decode("challenge"), "challenge")
                             if payload.get("challenge") is not None else ([], None))
        else:
            require("challenge" not in payload, "source_format")
            data, later, (first, second), specs = import_export(
                source, decode("dataset"), decode("mapping"), profile)
    validate(data, later, Request(Path("."), profile=profile))
    fields = data["signals"]
    labels = [x for name, (group, _) in fields.items() for x in (name, group)]
    labels.extend(x for row in data["train"] + data["holdout"] + later for x in row[:2])
    require(all(len(x) <= 128 for x in labels), "label_length")
    return data, later, [first, second], specs


def windows(data, later):
    rows = []
    for incoming in (data["train"], data["holdout"], later):
        start = len(rows)
        rows += incoming
        yield rows, [(i, j) for i, j in combinations(range(len(rows)), 2)
                     if j >= start and rows[i][1] != rows[j][1]]


def preview(data, later, inputs, specs):
    return dict(inputs=inputs, specs=specs, rows=[len(data["train"]), len(data["holdout"]), len(later)],
                pairs=[len(pairs) for _, pairs in windows(data, later)],
                fields=[dict(name=k, group=g, weight=str(w))
                        for k, (g, w) in data["signals"].items()])


def examples(data, later, policy, *, readings=False):
    """Select up to five per window, prioritizing new collisions. Check all totals."""
    names = list(data["signals"])
    groups = [v[0] for v in data["signals"].values()]
    kept = {i - 1 for i in policy["fields"]}
    out = []
    for part, (rows, pairs) in enumerate(windows(data, later)):
        failures = []
        for i, j in pairs:
            a, b = rows[i], rows[j]
            different = {k for k in range(len(names)) if a[2+k] != b[2+k]}
            sources = {groups[k] for k in different & kept}
            if len(sources) > 1:
                continue
            fresh = len({groups[k] for k in different}) > 1
            failures.append((not fresh, i, j, next(iter(sources), None)))
        audit = policy["audits"][part]
        require(len(failures) == audit["failures"] and len(pairs) == audit["checked"]
                and sum(x[0] for x in failures) == audit["inherited"], "verification_failed")
        for inherited, i, j, outage in sorted(failures)[:5]:
            a, b = rows[i], rows[j]
            item = dict(window=WINDOWS[part], kind="Inherited" if inherited else "New",
                        pair=[a[0], b[0]], outage=outage)
            if readings:
                item["diagnoses"] = [a[1], b[1]]
                item["signals"] = [
                    dict(name=name, group=groups[k], kept=k in kept,
                         lost=groups[k] == outage, differs=a[k+2] != b[k+2],
                         values=[str(row[k+2])[:160] for row in (a, b)],
                         types=["text" if isinstance(row[k+2], str) else "integer"
                                for row in (a, b)],
                         clipped=any(len(str(row[k+2])) > 160 for row in (a, b)))
                    for k, name in enumerate(names)]
            out.append(item)
    return out
