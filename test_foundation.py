"""Phase 04 gates, discovered by the existing unittest and reproduction jobs."""

import ast
import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import lab
from signaltrial import AssessmentError, Request, Workspace, engine
from signaltrial.benchmark import write_fixture
from signaltrial.contracts import MAX_BYTES, read_input

ROOT = Path(__file__).resolve().parent
SAMPLE = Request(ROOT / "sample.json", ROOT / "challenge.json",
                 manual=("queue_depth", "db_wait", "checkout_probe", "trace_detail"))


def _interrupt_writer(folder, scope, rid):
    """Only called in a disposable child using a synthetic ledger."""
    ws = Workspace(Path(folder))
    live = ws._active

    def after_insert(db, key):
        if db.in_transaction and db.execute("SELECT count(*) FROM receipts").fetchone()[0] == 2:
            os._exit(73)  # Bypass Python cleanup and transaction context managers.
        return live(db, key)

    ws._active = after_insert
    ws.run(UUID(scope), replace(SAMPLE, request_id=UUID(rid)))


def enumerate_refits(data, required):
    """Brute-force each allowed outage, without using solver difference sets."""
    signals = list(data["signals"])
    rows = data["train"] + data["holdout"]
    feasible = [[], [], []]
    for mask in range(1, 1 << len(signals)):
        chosen = [i for i in range(len(signals)) if mask & (1 << i)]
        keys = tuple(signals[i] for i in chosen)
        if set(required) - set(keys):
            continue
        sources = {data["signals"][k][0] for k in keys}
        cost = sum(data["signals"][k][1] for k in keys)
        for loss in range(3):
            for missing in combinations(sources, loss):
                keep = [i + 2 for i in chosen if data["signals"][signals[i]][0] not in missing]
                labels = {}
                for row in rows:
                    fingerprint = tuple(row[i] for i in keep)
                    if labels.setdefault(fingerprint, row[1]) != row[1]:
                        break
                else:
                    continue
                break
            else:
                feasible[loss].append((cost, len(keys), keys))
                continue
            break
    return feasible


class Foundation(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.ws = Workspace(self.root / "ledger")
        self.deadline = datetime.now(timezone.utc) + timedelta(hours=1)
        self.scope = self.grant()

    def grant(self, mode="local"):
        return self.ws.create_scope(mode=mode, authorization="private-authority-marker",
                                    expires=self.deadline)

    def write(self, data, later=None, **options):
        main = self.root / "service-input.json"
        main.write_text(json.dumps(data), encoding="utf8")
        path = None
        if later is not None:
            path = self.root / "future.json"
            path.write_text(json.dumps(later), encoding="utf8")
        return Request(main, path, **options)

    def fails(self, code, fn, *args, **kwargs):
        with self.assertRaises(AssessmentError) as caught:
            fn(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)
        return str(caught.exception)

    def test_demo_parity_and_summary(self):
        scope = self.grant("demo")
        with patch("socket.socket", side_effect=AssertionError("unexpected socket")):
            receipt = self.ws.run(scope, SAMPLE)
            self.assertEqual(self.ws.history(scope), [receipt])
        result = receipt["analysis"]
        fixture = json.loads((ROOT / "evidence/run-0001.json").read_text(encoding="utf8"))
        self.assertEqual(receipt["inputs"], fixture["inputs"])
        self.assertEqual(result["coverage"], [218, 110, 20])
        self.assertEqual(len(result["policies"]), 7)
        for real, expected in zip(result["policies"], fixture["policies"]):
            for key in ("title", "cost", "status", "fit"):
                self.assertEqual(real[key], expected[key])
            for actual, ref in zip(real["audits"], expected["audits"]):
                self.assertEqual((actual["checked"], actual["failures"], actual["new"]),
                                 (ref["checked"], ref["failures"], ref["failures"]))
        self.assertEqual(self.ws.history(self.scope), [])
        self.fails("demo_files_only", self.ws.run, scope, self.write({}))

    def test_shared_source_new_and_inherited(self):
        data = dict(signals={"a": ["g", 1], "b": ["g", 2], "c": ["h", 3]},
                    train=[["A", "red", 0, 0, 0], ["B", "blue", 1, 1, 1]],
                    holdout=[["C", "blue", 1, 1, 0]])
        later = [["D", "red", 0, 0, 1]]
        req = self.write(data, later, manual=("a", "b"))
        p = self.ws.run(self.scope, req)["analysis"]["policies"][1]
        self.assertEqual([(x["new"], x["inherited"]) for x in p["audits"]],
                         [(1, 0), (0, 1), (1, 1)])
        data["train"].extend([[str(i), "blue", 1, 1, 1] for i in range(6)])
        req = self.write(data, later, manual=("a", "b"))
        p = self.ws.run(self.scope, req)["analysis"]["policies"][1]
        self.assertEqual(p["audits"][0]["new"], 7)

    def test_reproduction_and_challenge_isolation(self):
        repeated = [self.ws.run(self.scope, replace(SAMPLE, request_id=uuid4()))
                    for _ in range(3)]
        for row in repeated[1:]:
            for key in ("inputs", "code", "analysis", "required", "manual"):
                self.assertEqual(row[key], repeated[0][key])
        later = json.loads(SAMPLE.challenge.read_text(encoding="utf8"))
        later[0][2] = 503
        path = self.root / "different.json"
        path.write_text(json.dumps(later), encoding="utf8")
        changed = self.ws.run(self.scope, replace(SAMPLE, challenge=path))
        self.assertNotEqual(changed["inputs"], repeated[0]["inputs"])
        def fits(row):
            result = row["analysis"]
            return (result["coverage"], result["tried"],
                    [(p["title"], p["fields"], p["cost"]) for p in result["policies"]])
        self.assertEqual(fits(changed), fits(repeated[0]))

    def test_incomplete_and_lock(self):
        run = self.ws.run(self.scope, replace(SAMPLE, challenge=None, manual=None,
                                              required=("db_wait",)))
        self.assertEqual(run["analysis"]["tried"], 128)
        self.assertEqual(run["analysis"]["policies"][0]["status"], "Incomplete")
        self.assertTrue(all(5 in x["fields"] for x in run["analysis"]["policies"]))

    def test_policy_input_contract(self):
        for args in (dict(required=("other",)), dict(required=("queue_depth",) * 2),
                     dict(manual=("db_wait",) * 2), dict(manual=("unknown",))):
            self.fails("invalid_selection", self.ws.run, self.scope, replace(SAMPLE, **args))
        for req in (replace(SAMPLE, manual=()), replace(SAMPLE, required=("http_status",))):
            self.fails("empty_or_missing_lock", self.ws.run, self.scope, req)
        self.fails("request_version", self.ws.run, self.scope, replace(SAMPLE, version=2))
        self.assertEqual(self.ws.history(self.scope), [])

    def test_bounded_json_and_file_type(self):
        path = self.root / "input"
        path.write_bytes(b'\xef\xbb\xbf{}'.ljust(MAX_BYTES, b' '))
        self.assertEqual(read_input(path, "dataset")[0], {})
        path.write_bytes(b' ' * (MAX_BYTES + 1))
        self.fails("too_large", read_input, path, "challenge")
        self.fails("invalid_file", read_input, self.root, "dataset")
        for raw in (b'{"a":1,"a":2}', b'NaN', b'Infinity', b'{}[]', b'\xff',
                    b'2.0', b'1' * 129, b'[' * 3000):
            path.write_bytes(raw)
            self.fails("invalid_json", read_input, path, "dataset")

    def test_inclusive_input_sizes(self):
        for role in ("dataset", "challenge"):
            path = self.root / (role + ".json")
            path.write_bytes(getattr(SAMPLE, role).read_bytes().ljust(MAX_BYTES, b" "))
            req = replace(SAMPLE, request_id=uuid4(), **{role: path})
            self.assertEqual(self.ws.run(self.scope, req)["analysis"]["tried"], 255)
            path.write_bytes(path.read_bytes() + b" ")
            with patch.object(lab, "study", side_effect=AssertionError("solver called")):
                self.fails("too_large", self.ws.run, self.scope, req)

    def test_validate_before_search_and_no_value_echo(self):
        data = dict(signals={"a": ["g", 1]}, train=[["01", "ok", 1], ["02", "bad", 0]],
                    holdout=[])
        with patch.object(lab, "study", side_effect=AssertionError("solver called")):
            for val in (None, False, [], "  ", {"secret": "private-value"}):
                req = self.write(data, [["03", "later", val]])
                error = self.fails("invalid_reading", self.ws.run, self.scope, req)
                self.assertEqual(error, "invalid_reading challenge[1].reading[1]")
            for label, rows in (("duplicate_id", [["01", "L", 1]]),
                                ("row_width", [["03", "L"]]),
                                ("row_limit", [[str(i), "L", 1] for i in range(99)])):
                self.fails(label, self.ws.run, self.scope, self.write(data, rows))
            for label, new in (("signal_count", dict(signals={str(i): ["g", 1] for i in range(13)})),
                               ("signal_definition", dict(signals={"a": ["g", True]})),
                               ("training_labels", dict(train=[data["train"][0]])),
                               ("dataset_shape", dict(raw="private"))):
                self.fails(label, self.ws.run, self.scope, self.write(dict(data, **new)))
        self.assertEqual(self.ws.history(self.scope), [])

    def test_data_minimization(self):
        data = dict(signals={"private-field": ["private-source", 1]},
                    train=[["private-01", "private-ok", "private-value"],
                           ["private-02", "private-bad", 0]], holdout=[])
        req = self.write(data)
        value = self.ws.run(self.scope, req)
        self.assertNotIn("private-", json.dumps(value))
        self.assertNotIn(b"private-", self.ws.path.read_bytes())
        self.assertNotIn(str(req.dataset), repr(req))
        self.assertNotIn("service-input", self.fails("unreadable", self.ws.run, self.scope,
                         replace(req, dataset=self.root / "service-input-missing")))

    def test_refuse_unapproved_scope_and_expiry(self):
        for authorization, deadline in (("", self.deadline), ("ref", datetime.now()),
                                        ("ref", self.deadline - timedelta(hours=2))):
            self.fails("invalid_scope", self.ws.create_scope, mode="local",
                       authorization=authorization, expires=deadline)
        self.ws.run(self.scope, SAMPLE)
        with patch("signaltrial.workspace._utc", return_value=self.deadline), \
             patch("signaltrial.workspace.read_input", side_effect=AssertionError):
            self.fails("access_ended", self.ws.run, self.scope, SAMPLE)
            self.fails("access_ended", self.ws.history, self.scope)

    def test_withdraw_during_analysis_prevents_commit(self):
        real = engine.analyze

        def withdraw(*args):
            self.ws.withdraw(self.scope)
            return real(*args)

        with patch.object(engine, "analyze", side_effect=withdraw):
            self.fails("access_ended", self.ws.run, self.scope, SAMPLE)
        with closing(sqlite3.connect(self.ws.path)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM receipts").fetchone()[0], 0)

    def test_scoped_purge_and_reopen(self):
        other = self.grant()
        one = self.ws.run(self.scope, SAMPLE)
        two = self.ws.run(other, SAMPLE)
        self.assertNotEqual(one["run"], two["run"])
        self.fails("withdraw_first", self.ws.remove_withdrawn, self.scope)
        self.ws.withdraw(self.scope)
        self.fails("access_ended", self.ws.history, self.scope)
        self.ws.remove_withdrawn(self.scope)
        reopened = Workspace(self.ws.root)
        self.assertEqual(reopened.history(other), [two])
        self.assertTrue(SAMPLE.dataset.exists())
        with closing(sqlite3.connect(self.ws.path)) as db:
            self.assertEqual(db.execute("SELECT scope FROM receipts").fetchall(), [(other.hex,)])

    def test_retry_conflict_and_concurrent_submission(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            a, b = pool.map(lambda req: self.ws.run(self.scope, req), [SAMPLE, SAMPLE])
        self.assertEqual(a, b)
        self.assertEqual(self.ws.run(self.scope, SAMPLE), a)
        self.fails("request_conflict", self.ws.run, self.scope, replace(SAMPLE, manual=None))
        new = self.ws.run(self.scope, replace(SAMPLE, request_id=uuid4()))
        self.assertEqual(new["analysis"], a["analysis"])
        self.assertEqual(self.ws.history(self.scope), [new, a])

    def test_failed_write_rolls_back(self):
        first = self.ws.run(self.scope, SAMPLE)
        with closing(sqlite3.connect(self.ws.path)) as db:
            db.execute("CREATE TRIGGER interrupt_save AFTER INSERT ON receipts "
                       "BEGIN SELECT RAISE(ABORT, 'fixture interruption'); END")
        req = replace(SAMPLE, request_id=uuid4())
        self.fails("storage_error", self.ws.run, self.scope, req)
        self.assertEqual(self.ws.history(self.scope), [first])
        with closing(sqlite3.connect(self.ws.path)) as db:
            db.execute("DROP TRIGGER interrupt_save")
        self.ws.run(self.scope, req)
        self.assertEqual(len(self.ws.history(self.scope)), 2)

    def test_abrupt_writer_exit_and_recovery(self):
        first = self.ws.run(self.scope, SAMPLE)
        req = replace(SAMPLE, request_id=uuid4())
        child = subprocess.run([
            sys.executable, "-c",
            "import sys, test_foundation as t; t._interrupt_writer(*sys.argv[1:])",
            str(self.ws.root), self.scope.hex, req.request_id.hex,
        ], cwd=ROOT, timeout=20)
        self.assertEqual(child.returncode, 73)
        reopened = Workspace(self.ws.root)
        self.assertEqual(reopened.history(self.scope), [first])
        second = reopened.run(self.scope, req)
        self.assertEqual(reopened.run(self.scope, req), second)
        self.assertEqual(reopened.history(self.scope), [second, first])
        with closing(sqlite3.connect(reopened.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])

    def test_receipt_cannot_be_reassigned_to_another_scope(self):
        self.ws.run(self.scope, SAMPLE)
        other = self.grant()
        with closing(sqlite3.connect(self.ws.path)) as db, db:
            db.execute("UPDATE receipts SET scope=?", (other.hex,))
        self.fails("receipt_corrupt", self.ws.history, other)

    def test_damage_and_unsupported_schema(self):
        self.ws.run(self.scope, SAMPLE)
        with closing(sqlite3.connect(self.ws.path)) as db, db:
            db.execute("UPDATE receipts SET payload='{}'")
        self.fails("receipt_corrupt", self.ws.history, self.scope)
        with closing(sqlite3.connect(self.ws.path)) as db:
            db.execute("PRAGMA user_version=99")
        self.fails("ledger_version", Workspace, self.ws.root)

    @unittest.skipUnless(os.name == "posix", "POSIX ownership and mode checks")
    def test_directory_and_link_policy(self):
        self.ws.root.chmod(0o755)
        self.fails("private_directory_required", self.ws.history, self.scope)
        self.ws.root.chmod(0o700)
        link = self.root / "linked-data"
        link.symlink_to(SAMPLE.dataset)
        self.fails("invalid_file", read_input, link, "dataset")
        other = self.root / "second"
        other.mkdir(mode=0o700)
        (other / self.ws.path.name).symlink_to(self.ws.path)
        self.fails("invalid_ledger", Workspace, other)

    def test_example_disagreement_prevents_save(self):
        real = lab.study

        def inconsistent(*args):
            result = real(*args)
            result["policies"][-1]["audits"][2]["examples"][0]["outage"] = "wrong"
            return result

        with patch.object(lab, "study", side_effect=inconsistent):
            self.fails("verification_failed", self.ws.run, self.scope, SAMPLE)
        self.assertEqual(self.ws.history(self.scope), [])

    def test_seeded_replays(self):
        rng = random.Random(972)
        for _ in range(100):
            names = {f"f{i}": [f"g{rng.randrange(4)}", rng.randint(1, 5)] for i in range(6)}
            rows = [[str(i), str(i % 3), *[rng.randrange(3) for _ in names]] for i in range(10)]
            data = dict(signals=names, train=rows[:5], holdout=rows[5:8])
            req = Request(Path("unused"), required=("f0",), manual=("f0", "f2", "f3"))
            result = engine.analyze(data, rows[8:], req)
            self.assertTrue(all(1 in p["fields"] for p in result["policies"]))
            oracle = enumerate_refits(data, req.required)
            self.assertEqual(result["coverage"], list(map(len, oracle)))
            winners = {p["title"]: (p["cost"], p["fields"]) for p in result["policies"]
                       if p["title"].startswith("Refit")}
            expected = {}
            for loss, feasible in enumerate(oracle):
                if feasible:
                    cost, _, fields = min(feasible)
                    expected[f"Refit for {loss} source losses"] = (
                        cost, [list(names).index(k) + 1 for k in fields])
            self.assertEqual(winners, expected)

    def test_f3_capacity(self):
        result = self.ws.run(self.scope, write_fixture(self.root))["analysis"]
        self.assertEqual(result["tried"], 4095)
        self.assertEqual([a["checked"] for a in result["policies"][0]["audits"]],
                         [900, 700, 900])

    def test_standard_library_import_boundary(self):
        sources = [*ROOT.joinpath("signaltrial").glob("*.py"),
                   *(ROOT / (name + ".py") for name in ("lab", "trial", "report"))]
        for path in sources:
            for node in ast.walk(ast.parse(path.read_text(encoding="utf8"))):
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module]
                else:
                    continue
                for name in names:
                    module = name.split(".")[0]
                    self.assertIn(module, sys.stdlib_module_names | {"lab", "trial", "report"})
                    self.assertNotIn(module, {"socket", "urllib", "http", "ftplib", "smtplib"})
