"""Emit an exhaustive, synthetic site parity fixture using the unchanged Python replay."""
import json
from itertools import combinations
from pathlib import Path

from lab import replay


def reference():
    here = Path(__file__).parent
    sample = json.loads((here / "sample.json").read_text(encoding="utf8"))
    later = json.loads((here / "challenge.json").read_text(encoding="utf8"))
    signals = sample["signals"]
    train, hold = sample["train"], sample["holdout"]
    windows = [([], train), (train, hold), (train + hold, later)]
    rows = train + hold + later
    for mask in range(1, 1 << len(signals)):
        chosen = [k for i, k in enumerate(signals) if mask & (1 << i)]
        audits = [replay(signals, chosen, *window) for window in windows]
        pairs = []
        # The public lab report limits examples. Replay single pairs to cover every ID.
        for a, b in combinations(rows, 2):
            if a[1] == b[1]:
                continue
            result = replay(signals, chosen, [a], [b])
            if result["failures"]:
                pairs.append([a[0], b[0], result["examples"][0]["outage"]])
        yield [sum(signals[k][1] for k in chosen),
               [[a["checked"], a["failures"]] for a in audits], sorted(pairs)]


if __name__ == "__main__":
    print(json.dumps(list(reference())))
