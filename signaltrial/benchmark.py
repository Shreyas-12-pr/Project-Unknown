"""Reproducible synthetic capacity probe. Run as python -m signaltrial.benchmark."""

import json
import os
import platform
import random
import sqlite3
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from uuid import uuid4

from . import Request, Workspace
from .contracts import read_input, validate


def fixture(varied=False):
    """Phase 03 F3. The second workload uses deterministic, varied readings."""
    fields = {f"f{i + 1:02d}": [f"g{i // 2}", i + 1] for i in range(12)}
    rng = random.Random(41)
    rows = []
    for i in range(100):
        values = [rng.randrange(4) for _ in fields] if varied else [i % 2] * 12
        rows.append([str(i), "XY"[i % 2], *values])
    return dict(signals=fields, train=rows[:60], holdout=rows[60:80]), rows[80:]


def write_fixture(folder, varied=False):
    data, later = fixture(varied)
    main, challenge = folder / "main.json", folder / "challenge.json"
    main.write_text(json.dumps(data), encoding="utf8")
    challenge.write_text(json.dumps(later), encoding="utf8")
    return Request(main, challenge, manual=tuple(list(data["signals"])[:4]))


def _stats(samples):
    ordered = sorted(samples)
    return {key: round(ordered[ceil(q * len(ordered)) - 1] * 1000, 3)
            for key, q in (("p50_ms", 0.50), ("p95_ms", 0.95), ("max_ms", 1.0))}


def _peak_mib():
    if sys.platform != "linux":
        return None
    import resource
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 2)


def measure(varied, repetitions):
    with TemporaryDirectory() as temp:
        root = Path(temp)
        request = write_fixture(root, varied)
        workspace = Workspace(root / "ledger")
        scope = workspace.create_scope(mode="local", authorization="generated test",
                                       expires=datetime.now(timezone.utc) + timedelta(hours=1))
        parse, full = [], []
        reference = None
        for i in range(repetitions + 1):
            req = replace(request, request_id=uuid4())
            start = perf_counter()
            data, _ = read_input(req.dataset, "dataset")
            later, _ = read_input(req.challenge, "challenge")
            validate(data, later, req)
            validation_time = perf_counter() - start
            start = perf_counter()
            result = workspace.run(scope, req)
            elapsed = perf_counter() - start
            analysis = result["analysis"]
            baseline = analysis["policies"][0]["audits"]
            if (analysis["tried"] != 4095 or
                    [a["checked"] for a in baseline] != [900, 700, 900]):
                raise RuntimeError("fixture mismatch")
            if reference is None:
                reference = analysis
            elif analysis != reference:
                raise RuntimeError("repeatability failure")
            if i:
                parse.append(validation_time)
                full.append(elapsed)
        if len(workspace.history(scope)) != repetitions + 1:
            raise RuntimeError("missing receipt")
        return dict(warmups=1, runs=repetitions, validation=_stats(parse),
                    submit_to_commit=_stats(full), inputs=result["inputs"],
                    tried=analysis["tried"], coverage=analysis["coverage"])


def main():
    metrics = dict(os=platform.system(), architecture=platform.machine(),
                   cpus=os.cpu_count(), python=platform.python_version(),
                   sqlite=sqlite3.sqlite_version, f3=measure(False, 20),
                   varied=measure(True, 3), peak_process_mib=_peak_mib())
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
