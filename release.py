"""Build a reproducible internal ZIP. Verify exact bytes before running any smoke test."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
VERSION = "0.3.0-rc2"
NAME = "SignalTrial-" + VERSION
FILES = """
START-HERE.md Open-SignalTrial.cmd sample.json challenge.json lab.py trial.py report.py
signaltrial/__init__.py signaltrial/__main__.py signaltrial/contracts.py signaltrial/engine.py
signaltrial/adapters.py signaltrial/commercial.py signaltrial/optimizer.py signaltrial/workspace.py
workspace_ui/__init__.py workspace_ui/__main__.py workspace_ui/analysis.py workspace_ui/pilots.py
workspace_ui/maintenance.py workspace_ui/reports.py workspace_ui/server.py workspace_ui/service.py workspace_ui/validation.py
workspace_ui/static/index.html workspace_ui/static/ui.css workspace_ui/static/ui.js
workspace_ui/static/validation.js workspace_ui/static/commercial.js
examples/telemetry/incidents.csv examples/telemetry/incidents.jsonl examples/telemetry/mapping.json
docs/product/pilot/Offer.md docs/product/pilot/Data-Schedule.md docs/product/pilot/Pilot-Agreement.md
docs/product/pilot/Payment-Checklist.md docs/product/pilot/Delivery-Acceptance.md
""".split()


def archive():
    files = {}
    for name in FILES:
        path = ROOT / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError("Missing file or linked component: " + name)
        files[name] = path.read_bytes()
    manifest = dict(product="SignalTrial", version=VERSION, channel="private-review",
                    sha256={name: sha256(data).hexdigest() for name, data in files.items()})
    files["manifest.json"] = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_STORED) as output:
        for name, raw in sorted(files.items()):
            entry = ZipInfo(NAME + "/" + name, (2026, 12, 21, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            output.writestr(entry, raw)
    return buffer.getvalue()


SMOKE = """
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
from zipfile import ZipFile
from workspace_ui.server import Server, ASSETS, STATIC
from workspace_ui.pilots import TEMPLATES, kit
with TemporaryDirectory() as root, Server(Path(root)) as server:
    for path, mime in ASSETS.values():
        if not (STATIC / path).read_bytes():
            raise ValueError(path)
    with ZipFile(BytesIO(kit())) as z:
        if set(z.namelist()) != set(TEMPLATES) or z.testzip():
            raise ValueError("Incomplete pilot kit")
    desk = server.desk
    scope = desk.call("begin", {"mode":"demo"})
    preview = desk.call("preview", scope)
    if preview["pairs"] != [13, 17, 33]:
        raise ValueError("Synthetic preview mismatch")
from http.client import HTTPConnection
from threading import Thread
import json
def exercise(server):
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    def call(action, **body):
        headers = {"Origin":"http://" + server.address, "X-SignalTrial":server.token,
                   "Content-Type":"application/json"}
        client = HTTPConnection(server.address, timeout=25)
        try:
            client.request("POST", "/api", json.dumps(dict(body, action=action)), headers)
            result = client.getresponse()
            content = result.read()
            if result.status != 200:
                raise ValueError("Failed release check " + action)
            return content if action == "export" else json.loads(content)
        finally:
            client.close()
    try:
        key = call("begin", mode="demo")["scope"]
        ref = dict(mode="demo", scope=key)
        info = call("preview", **ref)
        run = call("run", **ref, confirmed=True, inputs=info["inputs"], origin="Test",
                   units="units", labels="Test", evidence="Retrospective",
                   manual=["queue_depth","db_wait","checkout_probe","trace_detail"],
                   protocol=dict(time=100, accuracy=100))
        sheets = call("exercises", **ref)["rounds"]
        if [len(s["fields"]) for s in sheets] != [8, 4]:
            raise ValueError("Wrong supervised fields")
        answers = [[[-1, 500] for case in sheet["cases"]] for sheet in sheets]
        scored = call("score", **ref, revision=0, run=run["receipt"]["run"], answers=answers,
                      alerts=False, attested=True)
        if scored["validation"]["status"] != "Hold":
            raise ValueError("Demo must be held")
        with ZipFile(BytesIO(call("export", **ref, revision=0, validation_revision=1))) as z:
            if "validation" in json.loads(z.read("report.json")):
                raise ValueError("Unexpected exercise disclosure")
        call("remove", **ref, confirm=key[:8])
        if call("history", mode="demo")["rows"]:
            raise ValueError("Temporary assessment was not removed")
    finally:
        server.shutdown()
        thread.join()

with TemporaryDirectory() as root, Server(Path(root)) as server:
    exercise(server)
"""


def verify(raw, smoke=False):
    if raw != archive():
        raise ValueError("Package differs from the trusted source checkout")
    if smoke:
        with TemporaryDirectory() as folder:
            with ZipFile(BytesIO(raw)) as z:
                z.extractall(folder)
            for args in (["-m", "signaltrial"], ["-c", SMOKE]):
                subprocess.run([sys.executable, "-E", "-s", "-B", *args],
                               cwd=Path(folder) / NAME, check=True, timeout=60)
    return sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--output", type=Path, help="New .zip destination")
    group.add_argument("--verify", type=Path, help="Compare an existing ZIP to this checkout")
    args = parser.parse_args()
    path = args.verify or args.output or ROOT / "runs" / (NAME + ".zip")
    if args.verify:
        raw = path.read_bytes()
    else:
        if path.suffix.lower() != ".zip":
            parser.error("Choose a .zip destination")
        raw = archive()
    checksum = verify(raw, smoke=True)
    if not args.verify:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            if path.read_bytes() != raw:
                parser.error("Destination differs. Choose a new file.")
        else:
            with path.open("xb") as stream:
                stream.write(raw)
    print("Verified", path.name, "SHA256", checksum)


if __name__ == "__main__":
    main()
