"""Release checks use synthetic records and temporary directories only."""
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

from signaltrial import AssessmentError
from signaltrial.workspace import _FILENAME
import test_workspace_ui as ui
from workspace_ui.maintenance import operate
from workspace_ui.server import Server
from workspace_ui.service import Desk


class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        self.case = ui.CustomerWorkspace()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.root = self.case.root
        parent = TemporaryDirectory()
        self.addCleanup(parent.cleanup)
        self.backup = Path(parent.name) / "backup"
        self.copy = Path(parent.name) / "copy"

    def test_recovery_and_withdrawal(self):
        chosen = self.case.ready()
        original = self.case.call("run", chosen)
        other = self.case.ready(True)
        self.case.call("run", other)
        self.case.call("withdraw", dict(other, confirm=other["scope"][:8]))
        expected = {"local": 1, "demo": 1, "commercial": 0}
        self.assertEqual(operate("check", self.root), expected)
        self.assertEqual(operate("backup", self.root, self.backup), expected)
        self.assertEqual(operate("restore", self.backup, self.copy), expected)
        recovered = Desk(self.copy)
        self.assertEqual(recovered.call("open", chosen), original)
        with self.assertRaisesRegex(AssessmentError, "access_ended"):
            recovered.call("open", other)
        recovered.call("remove", dict(chosen, confirm=chosen["scope"][:8]))
        self.assertEqual(self.case.call("open", chosen), original)
        with self.assertRaises(AssessmentError):
            operate("restore", self.backup, self.root)

    def test_incomplete_and_damaged_snapshot(self):
        operate("backup", self.root, self.backup)
        with self.assertRaises(AssessmentError):
            operate("backup", self.root, self.backup)
        with (self.backup / "local" / _FILENAME).open("ab") as file:
            file.write(b"unexpected")
        with self.assertRaises(AssessmentError):
            operate("restore", self.backup, self.copy)
        self.assertFalse(self.copy.exists())
        with self.assertRaises(AssessmentError):
            operate("backup", self.root, self.root / "nested")
        self.assertEqual(operate("check", self.root)["local"], 0)

    def test_bad_receipt_fails_closed(self):
        self.case.call("run", self.case.ready())
        with self.case.desk.spaces["demo"]._connection() as db:
            db.execute("UPDATE receipts SET checksum='broken'")
        with self.assertRaisesRegex(AssessmentError, "receipt_corrupt"):
            operate("backup", self.root, self.backup)
        self.assertFalse(self.backup.exists())

    def test_scope_write_rollback(self):
        space = self.case.desk.spaces["demo"]
        with space._connection() as db:
            db.execute("CREATE TRIGGER fail BEFORE INSERT ON ui_scopes BEGIN SELECT RAISE(ABORT, 'stop'); END")
        self.case.error("storage_error", "begin", {"mode":"demo"})
        with space._connection() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM scopes").fetchone()[0], 0)

    def test_transport_contract(self):
        with Server(self.root) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            def post(raw):
                client = HTTPConnection(server.address, timeout=4)
                try:
                    client.request("POST", "/api", raw, {"Origin":"http://"+server.address,
                                   "X-SignalTrial":server.token, "Content-Type":"application/json"})
                    result = client.getresponse()
                    self.assertEqual(result.headers["X-Frame-Options"], "DENY")
                    return result.status, result.read()
                finally:
                    client.close()
            try:
                self.assertEqual(post(b'{"action":"info"}')[0], 200)
                for value in (b'{"action":"info","action":"info"}', b'{"action":"info","n":NaN}',
                              b'{"action":"info","n":Infinity}', b'{"action":"info","n":2.2}'):
                    self.assertEqual(post(value)[0], 400)
                with patch.object(server.desk,"call",side_effect=RuntimeError("private-value")):
                    with self.assertLogs("signaltrial",level="ERROR") as log:
                        result = post(b'{"action":"info","name":"private-value"}')
                    self.assertEqual(result[0], 500)
                    self.assertNotIn("private-value", str(log.output)+str(result))
                    self.assertNotIn(server.token, str(log.output))
            finally:
                server.shutdown()
                thread.join()
