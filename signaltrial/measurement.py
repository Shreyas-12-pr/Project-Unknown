"""Measure only this process on controlled workloads. No production systems or raw output."""
import csv
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
import platform
from time import perf_counter_ns, process_time_ns, sleep

from . import Request, engine
from .adapters import import_export


def measurement(kind):
    wall = perf_counter_ns()
    cpu = process_time_ns()
    if kind in ("compute", "mixed"):
        stop = perf_counter_ns() + 7_000_000
        while perf_counter_ns() < stop:
            pass
    if kind in ("wait", "mixed"):
        sleep(.025)
    return perf_counter_ns() - wall, process_time_ns() - cpu


def freeze(result):
    return (result["coverage"], result["tried"],
            [(p["id"], p["fields"], p["cost"]) for p in result["policies"]])


def experiment():
    rules = dict(version=1, id="alias", label="workload", window="split", signals=[
        dict(column="wall_ns", name="elapsed", group="elapsed", type="bucket",
             weight=2, cuts=["16000000"]),
        dict(column="cpu_ns", name="cpu", group="process", type="bucket",
             weight=3, cuts=["3000000"])])
    mapping = json.dumps(rules).encode()
    stream = StringIO()
    writer = csv.writer(stream)
    writer.writerow(["alias", "workload", "split", "wall_ns", "cpu_ns"])

    def sample(window, kinds):
        for i, kind in enumerate(kinds):
            writer.writerow([f"{window}-{i}", kind, window, *measurement(kind)])

    def load():
        return import_export("csv", stream.getvalue().encode(), mapping, "indexed")[:2]

    sample("train", ["wait", "compute"] * 6)
    sample("holdout", ["compute", "wait"] * 3)
    req = Request(Path("."), manual=("elapsed", "cpu"), profile="indexed")
    data, earlier = load()
    initial = engine.analyze(data, earlier, req)
    # Observe fresh measurements only after fitting. Mixed work is deliberately novel.
    sample("challenge", ["compute", "wait", "mixed"] * 4)
    full, later = load()
    final = engine.analyze(full, later, req)
    original = engine.analyze(full, later, replace(req, profile="standard"))
    if full != data or freeze(initial) != freeze(final) or final != original:
        raise RuntimeError("Fit changed or cross-check failed")
    return dict(workload="local synthetic CPU, wait and later mixed work",
                os=platform.system(), python=platform.python_version(),
                rows=final["rows"], identical_fit=True, standard_agrees=True,
                full_collection=final["policies"][0]["audits"],
                status=final["policies"][0]["status"])


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
