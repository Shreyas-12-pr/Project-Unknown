"""Offline service, browser transport, lifecycle and export acceptance checks."""
import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from http.client import HTTPConnection
from io import BytesIO
import json
from pathlib import Path
import tempfile
from threading import Event, Thread
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from signaltrial import AssessmentError
from signaltrial.benchmark import fixture
from workspace_ui.analysis import ROOT
from workspace_ui.server import Server
from workspace_ui.service import Desk, Job

MANUAL = ["queue_depth", "db_wait", "checkout_probe", "trace_detail"]
SCOPE = dict(mode="local", service="private-service", owner="private-owner",
             purpose="test", baseline="full", audience="reviewer", authorized=True,
             permission="private-reference")
FORM = dict(origin="operator", labels="synthetic", units="weight", evidence="Independent",
            manual=MANUAL, confirmed=True, reasons={})


def encode(raw):
    return base64.b64encode(raw).decode()


class CustomerWorkspace(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.desk = Desk(self.root)
        self.call = self.desk.call
        self.expires = datetime.now(timezone.utc) + timedelta(hours=1)
        self.scope = dict(SCOPE, expires=self.expires.isoformat())
        self.files = dict(dataset=encode((ROOT / "sample.json").read_bytes()),
                          challenge=encode((ROOT / "challenge.json").read_bytes()))

    def ready(self, local=False, files=None):
        info = self.call("begin", self.scope if local else dict(mode="demo"))
        body = dict(mode=info["mode"], scope=info["scope"])
        if local:
            body.update(self.files if files is None else files)
        view = self.call("preview", body)
        return dict(body, **FORM, inputs=view["inputs"])

    def error(self, code, action, body):
        with self.assertRaises(AssessmentError) as failed:
            self.call(action, body)
        self.assertEqual(failed.exception.code, code)

    def test_demo_to_conflict(self):
        body = self.ready()
        view = self.call("preview", body)
        self.assertEqual(view["pairs"], [13, 17, 33])
        self.assertEqual(len(view["fields"]), 8)
        record = self.call("run", body)
        self.assertEqual(record["declaration"]["evidence"], "Retrospective")
        self.assertEqual(len(record["receipt"]["analysis"]["policies"]), 7)
        items = self.call("inspect", dict(body, policy="repair"))
        self.assertEqual(len(items), 3)
        item = next(x for x in items if x["pair"] == ["10", "12"])
        self.assertEqual(item["outage"], "gateway")
        self.assertEqual(item["kind"], "New")
        self.assertEqual([f["name"] for f in item["signals"] if f["kept"] and f["differs"]],
                         ["http_status"])
        self.assertFalse(self.call("history", dict(mode="local"))["rows"])

    def test_scope_and_input_contract(self):
        self.error("permission", "begin", dict(self.scope, authorized=False))
        self.error("missing_information", "begin", dict(self.scope, audience=" "))
        self.error("invalid_scope", "begin", dict(self.scope, expires="2000-01-01T00:00:00Z"))
        body = self.ready(True)
        self.error("invalid_json", "preview", dict(body, dataset=encode(b'{"x":1,"x":1}')))
        self.error("too_large", "preview", dict(body, dataset=encode(b" " * 2_000_001)))
        self.error("mapping", "run", dict(body, confirmed=False))
        self.error("empty_or_missing_lock", "run", dict(body, reasons={"http_status":"critical"}))
        self.error("changed", "run", dict(body, inputs=["a","b"]))
        self.assertFalse(self.call("history", body)["rows"])
        self.call("discard", body)
        self.error("access_ended", "preview", body)

    def test_reconnect_and_retry(self):
        body = dict(self.ready(True), reasons={"db_wait":"alert"})
        first = self.call("run", body)
        self.assertEqual(first["receipt"]["analysis"]["tried"], 128)
        self.assertEqual(self.call("run", body), first)
        self.error("request_conflict", "run", dict(body, manual=None))
        self.error("saved", "discard", body)
        self.assertEqual(len(self.call("history", body)["rows"]), 1)
        self.assertEqual(Desk(self.root).call("open", body), first)
        self.error("changed", "attach", dict(body, challenge=encode(b"[]")))
        self.assertEqual(self.call("attach", body)["inputs"], body["inputs"])
        self.assertEqual(self.call("run", self.ready(True))["declaration"]["evidence"], "Retrospective")

    def test_append_review_and_export_redaction(self):
        body = self.ready(True)
        self.call("run", body)
        revision = dict(body, decision="Needs evidence", reason="private-note", revision=0)
        self.call("review", revision)
        self.error("revision", "review", revision)
        self.error("revision", "export", revision)
        self.error("decision", "review", dict(revision, decision="Deploy"))
        self.error("permission", "export", dict(body, revision=1, detail=True))
        for detailed in (False, True):
            data = self.call("export", dict(body, revision=1, detail=detailed, authorized=True))
            with ZipFile(BytesIO(data)) as archive:
                self.assertEqual(set(archive.namelist()), {"report.html","report.json","manifest.json"})
                manifest = json.loads(archive.read("manifest.json"))
                report = json.loads(archive.read("report.json"))
                self.assertEqual(report["run"], manifest["run"])
                self.assertEqual(report["decision"], "Needs evidence")
                self.assertEqual(report["revision"], 1)
                self.assertEqual("examples" in report, detailed)
                for name, checksum in manifest["sha256"].items():
                    file = archive.read(name)
                    self.assertEqual(sha256(file).hexdigest(), checksum)
                    self.assertNotIn(b"private-", file)
                    self.assertNotIn(b"trace_detail", file)
                    self.assertNotIn(b"diagnoses", file)
        self.assertNotIn(b"private-reference", self.desk.spaces["local"].path.read_bytes())

    def test_markup_is_inert_and_missing_window(self):
        raw = json.loads((ROOT / "sample.json").read_text())
        raw["train"][0][0] = "<script>alert(1)</script>"
        body = dict(self.ready(True, dict(dataset=encode(json.dumps(raw).encode()))),
                    manual=["http_status"])
        saved = self.call("run", body)
        self.assertEqual(saved["receipt"]["analysis"]["policies"][0]["status"], "Incomplete")
        self.assertEqual(saved["declaration"]["evidence"], "Unknown")
        data = self.call("export", dict(body, detail=True, authorized=True, revision=0))
        with ZipFile(BytesIO(data)) as archive:
            page = archive.read("report.html")
            self.assertIn(b"&lt;script&gt;", page)
            self.assertNotIn(b"<script>", page)

    def test_expiry_and_removal(self):
        body = self.ready(True)
        self.call("run", body)
        future = self.expires + timedelta(seconds=1)
        with patch("signaltrial.workspace._utc", return_value=future), patch(
                "workspace_ui.service._utc", return_value=future):
            for action in ("preview","open","inspect","export","attach","run","review"):
                self.error("access_ended", action, body)
            self.assertEqual(self.call("history", body), dict(rows=[], cleanup=[body["scope"]]))
            self.error("confirmation", "remove", body)
            self.call("remove", dict(body, confirm=body["scope"][:8]))
            self.assertEqual(self.call("history", body)["cleanup"], [])

    def test_cancelled_child_has_no_receipt(self):
        body = self.ready()
        original = Job.compute
        def cancel(job, *args):
            self.call("cancel", body)
            return original(job, *args)
        with patch.object(Job, "compute", cancel):
            self.error("cancelled", "run", body)
        self.assertFalse(self.call("history", body)["rows"])
        self.call("run", body)
        body["confirm"] = body["scope"][:8]
        self.call("withdraw", body)
        self.error("access_ended", "open", body)
        self.call("remove", body)
        self.assertFalse(self.call("history", body)["rows"])

    def test_live_worker_cancel_and_exploration(self):
        dataset, later = fixture(True)
        files = dict(dataset=encode(json.dumps(dataset).encode()),
                     challenge=encode(json.dumps(later).encode()))
        body = dict(self.ready(True, files), manual=None, origin="")
        # Synchronize after child startup, while the parent is polling the pipe.
        polling = Event()
        original = Job.check
        def observe(job):
            original(job)
            if getattr(job, "entered", False):
                polling.set()
            job.entered = True
        with patch.object(Job, "check", observe), ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(self.call, "run", body)
            self.assertTrue(polling.wait(15))
            self.assertTrue(self.call("cancel", body)["cancelled"])
            with self.assertRaises(AssessmentError) as stop:
                future.result(timeout=5)
            self.assertEqual(stop.exception.code, "cancelled")
        self.assertFalse(self.call("history", body)["rows"])
        fresh = dict(self.ready(True), manual=None, origin="")
        saved = self.call("run", fresh)
        self.assertEqual(saved["declaration"]["origin"], "Exploratory")
        self.assertIsNone(saved["receipt"]["manual"])

    def test_loopback_boundary(self):
        with Server(self.root) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            def send(method, path, **changes):
                headers = {"Host":server.address, "Origin":"http://" + server.address,
                           "X-SignalTrial":server.token, "Content-Type":"application/json"}
                client = HTTPConnection(server.address, timeout=5)
                try:
                    client.request(method, path, b'{"action":"info"}', dict(headers, **changes))
                    response = client.getresponse()
                    self.assertEqual(response.headers["Cache-Control"], "no-store")
                    self.assertNotIn("Access-Control-Allow-Origin", response.headers)
                    return response.status, response.read()
                finally:
                    client.close()
            try:
                for path in ("/","/ui.js","/ui.css","/commercial.js","/validation.js"):
                    status, page = send("GET", path)
                    self.assertEqual(status, 200)
                    self.assertNotIn(server.token.encode(), page)
                self.assertEqual(send("GET", "/sample.json")[0], 404)
                self.assertEqual(send("POST", "/api")[0], 200)
                for changes in ({"Host":"other"},{"Origin":"https://other"},{"X-SignalTrial":"no"}):
                    self.assertEqual(send("POST", "/api", **changes)[0], 403)
            finally:
                server.shutdown()
                worker.join()
