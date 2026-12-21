"""Exact subset search using a coverage table and collector-deletion recurrence."""
from itertools import combinations

import lab


def _margins(rows, groups, size):
    """Minimum distinct differing sources over all cross-label pairs, capped at 3."""
    uncovered = bytearray(size)
    for a, b in combinations(rows, 2):
        if a[1] != b[1]:
            difference = sum(1 << i for i, (x, y) in enumerate(zip(a[2:], b[2:])) if x != y)
            uncovered[difference] = 1

    # Subset OR transform. uncovered[x] now says a pair differs only inside x.
    step = 1
    while step < size:
        for block in range(0, size, step * 2):
            for mask in range(block, block + step):
                uncovered[mask + step] |= uncovered[mask]
        step *= 2

    margin = bytearray(size)
    for mask in range(1, size):
        if uncovered[(size - 1) ^ mask]:
            continue
        # Delete one whole group at a time. All subproblems have smaller masks.
        best = 3
        for group in groups:
            if mask & group:
                best = min(best, 1 + margin[mask & ~group])
                if best == 1:
                    break
        margin[mask] = best
    return margin


def fit(signals, train, holdout, required=()):
    """Calculate policies without receiving any evaluation-only rows."""
    names = list(signals)
    groups = {}
    costs = []
    for i, (source, weight) in enumerate(signals.values()):
        groups[source] = groups.get(source, 0) | (1 << i)
        costs.append(weight)
    size = 1 << len(names)
    lock = sum(1 << names.index(name) for name in required)
    training = _margins(train, groups.values(), size)
    combined = _margins(train + holdout, groups.values(), size) if holdout else training
    prices = [0] * size
    counts, winners = [0] * 3, [None] * 3
    tried = 0
    initial = None

    def selected(mask):
        return tuple(v for i, v in enumerate(names) if mask & (1 << i))

    for mask in range(1, size):
        bit = mask & -mask
        prices[mask] = prices[mask ^ bit] + costs[bit.bit_length() - 1]
        rank = (prices[mask], mask.bit_count(), mask)
        if training[mask] >= 2 and (initial is None or rank < initial):
            initial = rank
        if mask & lock != lock:
            continue
        tried += 1
        for target in range(combined[mask]):
            counts[target] += 1
            previous = winners[target]
            if previous is None or rank[:2] <= previous[:2]:
                candidate = (*rank[:2], selected(mask))
                if previous is None or candidate < previous:
                    winners[target] = candidate

    choices = []
    if initial:
        start = initial[2]
        choices.append(("Initial selection", selected(start | lock), "Training"))
        if combined[start] < 2 <= combined[-1]:
            # The price of the fixed start is common to all supersets.
            _, added = min((prices[m], m ^ start) for m in range(1, size)
                           if m & start == start and combined[m] >= 2)
            choices.append(("Additive repair", selected(start | added | lock), "Training + holdout"))
    for target, winner in enumerate(winners):
        if winner:
            choices.append((f"Refit for {target} source losses", winner[2], "Training + holdout"))
    return tried, counts, choices


def study(data, challenge, required=(), manual=None):
    signals = data["signals"]
    train, holdout = data["train"], data["holdout"]
    tried, counts, choices = fit(signals, train, holdout, required)
    policies = []
    if manual is not None:
        choices.insert(0, ("Manual comparison", manual, "User supplied"))
    choices.insert(0, ("Full collection", list(signals), "None"))
    for title, selected, fit_window in choices:
        audits = [lab.replay(signals, selected, before, incoming) for before, incoming in
                  (([], train), (train, holdout), (train + holdout, challenge))]
        state = "Review only" if all(a["checked"] for a in audits) else "Incomplete"
        if any(a["failures"] for a in audits):
            state = "Blocked"
        policies.append(dict(title=title, fit=fit_window, selected=list(selected),
                             cost=sum(signals[k][1] for k in selected), status=state, audits=audits))
    return dict(tried=tried, coverage=counts, policies=policies,
                rows=list(map(len, (train, holdout, challenge))),
                source_count=len({v[0] for v in signals.values()}))
