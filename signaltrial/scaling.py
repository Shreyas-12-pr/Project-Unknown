"""Reproducible varied-input scale probe with exact cross-profile equality checks."""
import argparse
import json
import os
from pathlib import Path
import platform
import random
from statistics import median
from time import perf_counter

from . import Request, engine
from .benchmark import _peak_mib
from .contracts import digest


def generate(n, total, seed=41):
    rng = random.Random(seed)
    signals = {f"f{i+1:02d}": [f"g{i//2}", i+1] for i in range(n)}
    rows = [[str(i), "XY"[i % 2], *(rng.randrange(4) for _ in range(n))]
            for i in range(total)]
    a, b = total * 3 // 5, total * 4 // 5
    return dict(signals=signals, train=rows[:a], holdout=rows[a:b]), rows[b:]


def measure(n, total, trials):
    data, later = generate(n, total)
    result = dict(signals=n, rows=total, seed=41)
    reference = None
    for profile in (("standard", "indexed") if n <= 12 and total <= 100 else ("indexed",)):
        request = Request(Path("."), manual=tuple(list(data["signals"])[:4]), profile=profile)
        elapsed = []
        for trial in range(trials + 1):
            started = perf_counter()
            output = engine.analyze(data, later, request)
            duration = perf_counter() - started
            if reference is None:
                reference = output
            if output != reference or output["tried"] != (1 << n) - 1:
                raise RuntimeError("Material result mismatch")
            if trial:
                elapsed.append(round(duration * 1000, 3))
        result[profile] = dict(median_ms=median(elapsed), observations_ms=elapsed)
    if "standard" in result:
        result["median_ratio"] = round(result["standard"]["median_ms"] /
                                        result["indexed"]["median_ms"], 2)
    result.update(tried=reference["tried"], coverage=reference["coverage"],
                  checked=[x["checked"] for x in reference["policies"][0]["audits"]],
                  result_sha256=digest(json.dumps(reference, sort_keys=True).encode()))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=5, choices=range(1, 31))
    count = parser.parse_args().trials
    metrics = dict(python=platform.python_version(), os=platform.system(), cpus=os.cpu_count(),
                   workload="four categories, alternating labels, paired sources",
                   warmups=1, trials=count, cases=[
                       measure(n, size, count) for n, size in
                       [(6, 32), (10, 80), (12, 100), (14, 160), (16, 256)]],
                   peak_process_mib=_peak_mib())
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
