"""Offline smoke test using the two bundled examples and an ephemeral ledger."""

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from . import AssessmentError, Request, Workspace


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    here = Path(__file__).resolve().parent.parent
    request = Request(here / "sample.json", here / "challenge.json",
                      manual=("queue_depth", "db_wait", "checkout_probe", "trace_detail"))
    with TemporaryDirectory() as directory:
        ws = Workspace(Path(directory) / "demo")
        scope = ws.create_scope(mode="demo", authorization="bundled synthetic example",
                                expires=datetime.now(timezone.utc) + timedelta(minutes=10))
        receipt = ws.run(scope, request)
        if ws.history(scope) != [receipt]:
            raise AssessmentError("readback_failed")
        print("SignalTrial | synthetic replay | one source loss | no production changes")
        print("Policy                         Units   Train   Holdout   Challenge   Status")
        for p in receipt["analysis"]["policies"]:
            counts = [f"{a['failures']}/{a['checked']}" for a in p["audits"]]
            print(f"{p['title']:30} {p['cost']:5} {counts[0]:>7} {counts[1]:>9} "
                  f"{counts[2]:>11}   {p['status']}")
        print("Manual comparison uses the retrospective synthetic grid. No independent validation.")
        ws.withdraw(scope)
        ws.remove_withdrawn(scope)


if __name__ == "__main__":
    try:
        main()
    except AssessmentError as error:
        raise SystemExit(str(error)) from None
