"""Assess a local export in memory. Print aggregate results only."""
import argparse
import json
from pathlib import Path

from . import AssessmentError, Request, engine
from .adapters import import_export
from .contracts import PROFILES, read_bytes


def assess(source, export, mapping, *, profile="standard", required=(), manual=None, limit=None):
    data, later, inputs, specs = import_export(
        source, read_bytes(export, "export"), read_bytes(mapping, "mapping"), profile)
    locks = [x["name"] for x in specs if x.get("required")]
    if len(set(required)) != len(required):
        raise AssessmentError("invalid_selection", "required")
    locks.extend(k for k in required if k not in locks)
    request = Request(export, required=tuple(locks), manual=manual, profile=profile,
                      max_weight=limit)
    result = engine.analyze(data, later, request)
    return dict(source=source, mapping_version=1, profile=profile, inputs=inputs,
                required=[list(data["signals"]).index(k) + 1 for k in locks],
                max_weight=limit, analysis=result,
                limitations="Exploratory replay. Verify provenance independently. No production action.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["csv", "otlp"])
    parser.add_argument("export", type=Path)
    parser.add_argument("mapping", type=Path)
    parser.add_argument("--profile", choices=PROFILES, default="standard")
    parser.add_argument("--keep", action="append", default=[])
    parser.add_argument("--manual", nargs="+")
    parser.add_argument("--max-weight", type=int)
    args = parser.parse_args()
    try:
        result = assess(args.source, args.export, args.mapping, profile=args.profile,
                        required=args.keep, manual=tuple(args.manual) if args.manual else None,
                        limit=args.max_weight)
    except AssessmentError as exc:
        raise SystemExit(str(exc)) from None
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
