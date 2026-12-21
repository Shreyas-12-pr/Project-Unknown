"""Pure adapter for release 0.2. No database, network or customer file I/O."""

from itertools import combinations

import lab

from . import optimizer
from .contracts import AssessmentError, Request, validate

_ORIGINS = {
    "Full collection": ("baseline", "None", None),
    "Manual comparison": ("manual", "User supplied", None),
    "Initial selection": ("initial", "Training", 1),
    "Additive repair": ("repair", "Training + holdout", 1),
    **{f"Refit for {k} source losses": (f"refit-{k}", "Training + holdout", k)
       for k in range(3)},
}


def _ensure(ok):
    if not ok:
        raise AssessmentError("verification_failed")


def _audit(signals, selected, earlier, incoming, baseline, reported):
    """Compare the complete group-difference and source-deletion failure sets."""
    rows = earlier + incoming
    pairs = [(i, j) for i, j in combinations(range(len(rows)), 2)
             if j >= len(earlier) and rows[i][1] != rows[j][1]]
    columns = [(i + 2, spec[0]) for i, (name, spec) in enumerate(signals.items())
               if name in selected]
    expected = {}
    for i, j in pairs:
        differing = {source for k, source in columns if rows[i][k] != rows[j][k]}
        if len(differing) < 2:
            expected[i, j] = next(iter(differing), None)

    observed = {}
    for lost in [None, *sorted({source for _, source in columns})]:
        active = [k for k, source in columns if source != lost]
        fingerprints = [tuple(row[k] for k in active) for row in rows]
        for i, j in pairs:
            if fingerprints[i] == fingerprints[j]:
                observed.setdefault((i, j), lost)
    _ensure(expected == observed)
    examples = [{"pair": [rows[i][0], rows[j][0]], "outage": lost}
                for (i, j), lost in list(observed.items())[:5]]
    _ensure(reported == dict(checked=len(pairs), failures=len(observed), examples=examples))

    failures = set(observed)
    if baseline is None:
        baseline = failures
    _ensure(baseline <= failures)
    return failures, dict(checked=len(pairs), failures=len(failures),
                          new=len(failures - baseline), inherited=len(failures & baseline))


def analyze(data, later, request: Request):
    """Return only aggregate audits and ordinal fields. Preserve original fit semantics."""
    validate(data, later, request)
    search = optimizer.study if request.profile == "indexed" else lab.study
    try:
        result = search(data, later, request.required, request.manual)
    except RuntimeError:
        raise AssessmentError("verification_failed") from None
    except (ValueError, TypeError, IndexError, KeyError, OverflowError):
        raise AssessmentError("engine_rejected") from None
    signals = data["signals"]
    names = list(signals)
    n = len(names)
    required = set(request.required)
    count = 2 ** (n - len(required)) - int(not required)
    _ensure(result["tried"] == count)
    train, hold = data["train"], data["holdout"]
    windows = [([], train), (train, hold), (train + hold, later)]
    base = [None] * 3
    policies = []
    for index, policy in enumerate(result["policies"]):
        title = policy["title"]
        _ensure(title in _ORIGINS)
        origin, fit, target = _ORIGINS[title]
        _ensure(policy["fit"] == fit)
        keys = policy["selected"]
        _ensure(keys and len(set(keys)) == len(keys) and required <= set(keys) <= set(names))
        _ensure(sum(signals[k][1] for k in keys) == policy["cost"])
        if index == 0:
            _ensure(keys == names and policy["title"] == "Full collection")
        if index == 1 and request.manual is not None:
            _ensure(tuple(keys) == request.manual and policy["title"] == "Manual comparison")
        _ensure(len(policy["audits"]) == 3)
        audits = []
        for split, (earlier, incoming) in enumerate(windows):
            failures, summary = _audit(signals, keys, earlier, incoming,
                                       base[split], policy["audits"][split])
            if index == 0:
                base[split] = failures
            audits.append(summary)
        state = "Review only"
        if not all(a["checked"] for a in audits):
            state = "Incomplete"
        if any(a["failures"] for a in audits):
            state = "Blocked"
        _ensure(policy["status"] == state)
        policies.append(dict(id=origin, title=title, fit=fit, target=target, status=state,
                             fields=[names.index(k) + 1 for k in keys],
                             cost=policy["cost"], audits=audits))
    ids = {p["id"] for p in policies}
    _ensure(len(ids) == len(policies) and "baseline" in ids)
    _ensure(("manual" in ids) == (request.manual is not None))
    coverage = result["coverage"]
    _ensure(len(coverage) == 3 and count >= coverage[0] >= coverage[1] >= coverage[2] >= 0)
    for k, total in enumerate(coverage):
        _ensure((f"refit-{k}" in ids) == (total > 0))
    if request.max_weight is not None:
        for policy in policies:
            policy["headroom"] = request.max_weight - policy["cost"]
            policy["within_limit"] = policy["headroom"] >= 0
    return dict(tried=count, coverage=result["coverage"], rows=result["rows"],
                source_count=result["source_count"], policies=policies)
