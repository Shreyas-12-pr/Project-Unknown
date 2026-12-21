"""Phase 06 parity, boundary, provenance, integration and source preservation tests."""
from base64 import b64encode
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path
import random
import tempfile
import unittest
from zipfile import ZipFile

from signaltrial import AssessmentError, Request, Workspace, engine
from signaltrial.adapters import import_export
from signaltrial.contracts import validate
from signaltrial.scaling import generate
from signaltrial.telemetry import assess
from test_foundation import enumerate_refits
from workspace_ui.service import Desk

ROOT = Path(__file__).resolve().parent
EX = ROOT / "examples" / "telemetry"
CSV, OTLP, MAPPING = (EX / file for file in ("incidents.csv", "incidents.jsonl", "mapping.json"))
INDEXED = Request(Path("."), profile="indexed")


class ExactSearch(unittest.TestCase):
    def test_200_seeded_cross_checks(self):
        rng = random.Random(6021)
        for _ in range(200):
            n = rng.randint(1, 7)
            names = list("zaycbxw"[:n])
            signals = {k: [str(rng.randrange(4)), rng.randint(1, 3)] for k in names}
            rows = [[str(i), str(i % 3), *[rng.choice([0, "0", 1, "1"]) for k in names]]
                    for i in range(12)]
            end = rng.randint(5, 11)
            data = dict(signals=signals, train=rows[:5], holdout=rows[5:end])
            locks = tuple(rng.sample(names, rng.randint(0, n)))
            req = replace(INDEXED, required=locks, manual=tuple(reversed(names)), max_weight=6)
            got = engine.analyze(data, rows[end:], req)
            expected = engine.analyze(data, rows[end:], replace(req, profile="standard"))
            self.assertEqual(got, expected)
            feasible = enumerate_refits(data, locks)
            self.assertEqual(got["coverage"], [len(group) for group in feasible])
            for p in got["policies"]:
                chosen = tuple(names[j-1] for j in p["fields"])
                self.assertTrue(set(locks) <= set(chosen))
                self.assertEqual(p["within_limit"], p["cost"] <= 6)
                if p["id"].startswith("refit-"):
                    self.assertEqual((p["cost"], len(chosen), chosen), min(feasible[p["target"]]))

    def test_repair_and_challenge_independence(self):
        data = json.loads((ROOT / "sample.json").read_bytes())
        later = json.loads((ROOT / "challenge.json").read_bytes())
        for locks in ((), ("db_wait",), tuple(data["signals"])):
            req = replace(INDEXED, required=locks, max_weight=0)
            first = engine.analyze(data, [], req)
            last = engine.analyze(data, later, req)
            self.assertEqual(last, engine.analyze(data, later, replace(req, profile="standard")))
            self.assertEqual(first["coverage"], last["coverage"])
            for x, y in zip(first["policies"], last["policies"], strict=True):
                self.assertEqual((x["id"], x["fields"], x["cost"]), (y["id"], y["fields"], y["cost"]))
                self.assertFalse(y["within_limit"])
            self.assertIn("repair", [p["id"] for p in first["policies"]])

    def test_profile_limits(self):
        data, later = generate(16, 256)
        self.assertEqual(engine.analyze(data, later, INDEXED)["tried"], 65535)
        for n, size, msg in [(17, 256, "signal_count"), (16, 257, "row_limit")]:
            with self.assertRaisesRegex(AssessmentError, msg):
                engine.analyze(*generate(n, size), INDEXED)
        for cap in (-1, True, 2.5, 10**128):
            with self.assertRaisesRegex(AssessmentError, "weight_limit"):
                validate(data, later, replace(INDEXED, max_weight=cap))
        with self.assertRaisesRegex(AssessmentError, "signal_count"):
            validate(data, later, replace(INDEXED, profile="standard"))
        with self.assertRaisesRegex(AssessmentError, "unknown_profile"):
            validate(data, later, replace(INDEXED, profile="other"))

    def test_full_width_oracle_with_a_mandatory_signal(self):
        # Eight groups of two. Every signal separates every unlike pair.
        # With f01 locked there are 2 choices in its group and 3 nonempty
        # choices in each of seven others. Count sets using 1 or 2 groups.
        data, later = generate(16, 256)
        for row in data["train"] + data["holdout"] + later:
            row[2:] = [int(row[1] == "X")] * 16
        result = engine.analyze(data, later, replace(INDEXED, required=("f01",)))
        self.assertEqual(result["tried"], 32768)
        self.assertEqual(result["coverage"], [32768, 32768-2, 32768-2-2*7*3])
        winners = {p["target"]: p["fields"] for p in result["policies"]
                   if p["id"].startswith("refit")}
        self.assertEqual(winners, {0: [1], 1: [1, 3], 2: [1, 3, 5]})

    def test_profile_and_weight_are_frozen(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace(Path(tmp) / "records")
            scope = ws.create_scope(mode="local", authorization="fixture",
                                    expires=datetime.now(timezone.utc) + timedelta(minutes=5))
            req = replace(INDEXED, dataset=ROOT / "sample.json", max_weight=100)
            run = ws.run(scope, req)
            self.assertEqual(run["profile"], "indexed")
            self.assertEqual(run["analysis"]["policies"][0]["headroom"], 0)
            for changed in (replace(req, profile="standard"), replace(req, max_weight=101)):
                with self.assertRaisesRegex(AssessmentError, "request_conflict"):
                    ws.run(scope, changed)
            self.assertEqual(ws.history(scope), [run])


class ExportAdapters(unittest.TestCase):
    def setUp(self):
        self.raw, self.otlp, self.mapping = (f.read_bytes() for f in (CSV, OTLP, MAPPING))

    def test_projection_parity_and_read_only_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for s in (CSV, OTLP, MAPPING):
                copy = Path(tmp) / s.name
                copy.write_bytes(s.read_bytes())
                paths.append(copy)
            before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths}
            results = [assess(fmt, file, paths[2], profile="indexed", limit=12,
                              manual=("queue","probe")) for fmt, file in zip(("csv","otlp"), paths[:2])]
            self.assertEqual(results[0]["analysis"], results[1]["analysis"])
            self.assertNotEqual(results[0]["inputs"][0], results[1]["inputs"][0])
            self.assertEqual(results[0]["required"], [4])
            manual = results[0]["analysis"]["policies"][1]
            self.assertTrue(manual["within_limit"])
            self.assertEqual(manual["status"], "Blocked")
            self.assertEqual({p.name: (p.read_bytes(), p.stat().st_mtime_ns)
                              for p in Path(tmp).iterdir()}, before)
            with self.assertRaisesRegex(AssessmentError, "missing_lock"):
                assess("csv", paths[0], paths[2], manual=("queue",))

    def test_cut_boundaries_column_order_and_alias_preservation(self):
        reordered = "\r\n".join(",".join(reversed(line.split(",")))
                                for line in self.raw.decode().splitlines()).encode("utf-8-sig")
        data, later, _, _ = import_export("csv", reordered, self.mapping)
        self.assertEqual(data["train"][0][:3], ["001","healthy",0])
        self.assertEqual(data["holdout"][2][2:], [2, 504, "idle", "slow", 1])
        self.assertEqual(later[0][2], 1)
        self.assertEqual((data, later), import_export("otlp", self.otlp, self.mapping)[:2])

    def test_reject_lossy_inputs_before_search(self):
        for old, new, code in ((b"case.id",b"case.label","column_mismatch"),
                               (b"008,gateway",b"001,gateway","duplicate_id"),
                               (b"45.5",b"NaN","mapping_value"),
                               (b"challenge",b"later","window_name"),
                               (b"200,",b"200.0,","mapping_value")):
            with self.assertRaisesRegex(AssessmentError, code):
                import_export("csv", self.raw.replace(old, new), self.mapping)
        with self.assertRaisesRegex(AssessmentError, "too_large"):
            import_export("csv", self.raw.ljust(2_000_001), self.mapping)
        for change in ({"cuts":["50","20"]}, {"column":"case.label"},
                       {"type":"percentile"}, {"required":1}, {"weight":True}):
            mapping = json.loads(self.mapping)
            mapping["signals"][0].update(change)
            with self.assertRaisesRegex(AssessmentError, "mapping_schema"):
                import_export("csv", self.raw, json.dumps(mapping).encode())

    def test_otlp_bad_attributes_and_raw_bodies(self):
        for bad in (self.otlp.replace(b'"attributes":', b'"body":{"stringValue":"private"},"attributes":'),
                    self.otlp.replace(b'"case.id"', b'"case.label"'),
                    self.otlp.replace(b'"intValue":"200"', b'"intValue":"9223372036854775808"'),
                    self.otlp.replace(b'"stringValue":"healthy"', b'"boolValue":true'),
                    self.otlp.replace(b'"attributes":', b'"droppedAttributesCount":1,"attributes":'),
                    b'{"resourceLogs":[],"resourceLogs":[]}'):
            with self.assertRaises(AssessmentError) as err:
                import_export("otlp", bad, self.mapping)
            self.assertNotIn("private", str(err.exception))

    def test_workspace_reuse_and_detailed_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            call = Desk(Path(tmp)).call
            def ready(source, raw):
                start = call("begin", dict(mode="local", service="api", owner="owner",
                             purpose="example", baseline="all", audience="tester", authorized=True,
                             permission="synthetic", expires="2099-01-01T00:00:00Z"))
                body = dict(mode="local", scope=start["scope"], profile="indexed", source=source,
                            dataset=b64encode(raw).decode(), mapping=b64encode(self.mapping).decode())
                preview = call("preview", body)
                self.assertTrue(preview["specs"][3]["required"])
                return dict(body, confirmed=True, manual=["probe","queue"], inputs=preview["inputs"],
                            reasons={"probe":"alert"}, evidence="Independent", limit="12",
                            origin="review", labels="synthetic", units="points")
            body = ready("csv", self.raw)
            with self.assertRaisesRegex(AssessmentError, "missing_lock"):
                call("run", dict(body, reasons={}))
            first = call("run", body)
            self.assertEqual(first["receipt"]["max_weight"], 12)
            changed = dict(body, mapping=b64encode(self.mapping+b" ").decode())
            with self.assertRaisesRegex(AssessmentError, "changed"):
                call("attach", changed)
            second = call("run", ready("otlp", self.otlp))
            self.assertEqual(second["declaration"]["evidence"], "Retrospective")
            pack = call("export", dict(body, authorized=True, revision=0, detail=True))
            with ZipFile(BytesIO(pack)) as z:
                report = json.loads(z.read("report.json"))
                self.assertEqual(report["source"], "csv")
                self.assertEqual(report["receipt"]["profile"], "indexed")
                self.assertIn("manual", report["examples"])
                self.assertIn(b"Over limit", z.read("report.html"))
                self.assertNotIn(b"latency.ms", z.read("report.json"))
