"""Private distribution checks independent of the working directory."""
from hashlib import sha256
from io import BytesIO
import json
import unittest
from zipfile import ZipFile

import release


class Release(unittest.TestCase):
    def test_reproducible_distribution(self):
        raw = release.archive()
        self.assertEqual(raw, release.archive())
        with ZipFile(BytesIO(raw)) as z:
            base = release.NAME + "/"
            manifest = json.loads(z.read(base + "manifest.json"))
            self.assertEqual(manifest["version"], release.VERSION)
            self.assertEqual(len(z.namelist()), len(set(release.FILES)) + 1)
            self.assertEqual(set(manifest["sha256"]), set(release.FILES))
            for path, digest in manifest["sha256"].items():
                self.assertNotRegex(path, r"sqlite|private|pipeline|runs/|evidence/|product_site|\.git")
                self.assertEqual(sha256(z.read(base + path)).hexdigest(), digest)
        self.assertEqual(release.verify(raw, smoke=True), sha256(raw).hexdigest())

    def test_untrusted_zip_never_runs(self):
        raw = release.archive()
        for changed in (raw[1:], raw + b"append", b"invalid"):
            with self.assertRaises(ValueError):
                release.verify(changed, smoke=True)

    def test_offline_recovery_rehearsal(self):
        """Quiescent synthetic ledger only, never touch the default workspace."""
        from pathlib import Path
        import shutil
        from tempfile import TemporaryDirectory
        import test_workspace_ui as ui
        from workspace_ui.service import Desk

        case = ui.CustomerWorkspace()
        case.setUp()
        self.addCleanup(case.doCleanups)
        body = case.ready()
        outcome = case.call("run", body)
        # Desk closes its connections after each operation. No HTTP server is active.
        with TemporaryDirectory() as folder:
            backup = Path(folder) / "snapshot"
            restored = Path(folder) / "isolated"
            shutil.copytree(case.root, backup)
            shutil.copytree(backup, restored)
            recovered = Desk(restored)
            self.assertEqual(recovered.call("open", body), outcome)
            recovered.call("remove", dict(body, confirm=body["scope"][:8]))
            self.assertEqual(recovered.call("history", body)["rows"], [])
            self.assertEqual(case.call("open", body), outcome)
