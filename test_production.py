"""Release checks use synthetic records and temporary directories only."""
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
import os
from unittest.mock import Mock, patch

from signaltrial import AssessmentError
from signaltrial.workspace import _FILENAME
import test_workspace_ui as ui
from workspace_ui.maintenance import operate
from workspace_ui.server import Server
from workspace_ui.service import Desk, Job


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

    def test_snapshot_is_not_a_working_directory(self):
        operate("backup", self.root, self.backup)
        with self.assertRaises(AssessmentError):
            Desk(self.backup)
        with self.assertRaises(AssessmentError):
            operate("backup", self.backup, self.copy)
        self.assertFalse(self.copy.exists())
        operate("restore", self.backup, self.copy)
        Desk(self.copy)

    @unittest.skipUnless(os.name == "posix", "POSIX workspace permissions only")
    def test_shared_root_rejected_before_writing(self):
        self.copy.mkdir()
        self.copy.chmod(0o755)
        with self.assertRaises(AssessmentError):
            Desk(self.copy)
        self.assertFalse(list(self.copy.iterdir()))

    def test_check_detects_changed_declaration_and_missing_receipt(self):
        self.case.call("run", self.case.ready())
        with self.case.desk.spaces["demo"]._connection() as db:
            db.execute("UPDATE ui_scopes SET declaration='{}'")
        with self.assertRaises(AssessmentError):
            operate("check", self.root)
        with self.case.desk.spaces["demo"]._connection() as db:
            db.execute("DELETE FROM receipts")
        with self.assertRaises(AssessmentError):
            operate("backup", self.root, self.backup)
        self.assertFalse(self.backup.exists())

    def test_check_snapshot_verifies_its_manifest(self):
        operate("backup", self.root, self.backup)
        self.assertEqual(operate("check", self.backup), operate("check", self.root))
        (self.backup / "backup.json").write_text("{}", encoding="utf8")
        with self.assertRaises(AssessmentError):
            operate("check", self.backup)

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

    def test_final_message_between_poll_and_exit(self):
        with patch("workspace_ui.service.multiprocessing.get_context") as factory:
            ctx = factory.return_value
            rx = Mock()
            ctx.Pipe.return_value = rx, Mock()
            child = ctx.Process.return_value
            child.is_alive.return_value = False
            rx.poll.side_effect = [False, True, True]
            rx.recv.return_value = True, {"complete": True}
            self.assertEqual(Job(None, self.case.expires).compute({}, [], None), {"complete": True})
            rx.recv.assert_called_once()
            rx.poll.side_effect = [False, False]
            with self.assertRaisesRegex(AssessmentError, "worker_failed"):
                Job(None, self.case.expires).compute({}, [], None)

    def test_session_and_content_type_must_be_unambiguous(self):
        with Server(self.root) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for duplicate, status in (("Content-Type", 400), ("X-SignalTrial", 403)):
                    client = HTTPConnection(server.address, timeout=4)
                    try:
                        client.putrequest("POST", "/api")
                        client.putheader("Origin", "http://" + server.address)
                        client.putheader("X-SignalTrial", server.token)
                        client.putheader("Content-Type", "application/json")
                        client.putheader(duplicate, "extra")
                        client.putheader("Content-Length", "17")
                        client.endheaders(b'{"action":"info"}')
                        self.assertEqual(client.getresponse().status, status)
                    finally:
                        client.close()
            finally:
                server.shutdown()
                thread.join()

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
