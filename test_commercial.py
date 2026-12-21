"""Phase 07. Synthetic scenarios only, with no external payment service."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import tempfile
import unittest
from zipfile import ZipFile

from signaltrial import AssessmentError
from signaltrial.commercial import amount, billing, economics
from workspace_ui.pilots import STEPS, TEMPLATES
from workspace_ui.service import Desk

F4 = dict(shape="Monthly", currency="INR", source="Illustrative", confirmed=True,
          meter="Example", provenance="private-contract", reviewer="private-finance",
          mapping="private-volumes", baseline="100", candidate="73", minimum="90000",
          fixed="10000", rate="1000", months="12", monthly="0", setup="20000",
          fee="30000", other="0")
BASE = dict(fee="30000", hourly="900", support="4000", sales="3000", hours="20",
            charges="0", demand="1", available="80", overhead="0")


class Calculations(unittest.TestCase):
    def test_f4_invoice_floor_payback_and_extras(self):
        for units, after, net, payback in (
                ("100", "110000.00", "-50000.00", None), ("90", "100000.00", "70000.00", "5.00"),
                ("80", "90000.00", "190000.00", "2.50"), ("73", "90000.00", "190000.00", "2.50")):
            row = billing(dict(F4, candidate=units))
            self.assertEqual((row["after"], row["net"], row["payback"]), (after, net, payback))
            self.assertEqual(row["floor"], int(units) <= 80)
        self.assertEqual(billing(dict(F4, monthly="1000", other="2000"))["net"], "176000.00")
        self.assertIsNone(billing(dict(F4, monthly="20000"))["payback"])
        self.assertEqual(billing(dict(F4, candidate="110"))["net"], "-170000.00")

    def test_no_guessing(self):
        for patch in (dict(confirmed=False), dict(currency="USD"), dict(confirmed=1),
                      *[dict(shape=s) for s in ("Unknown", "Tiered", "Commitment",
                                                 "Mixed currencies", "Different units", "Other")]):
            result = billing({**F4, **patch})
            self.assertEqual(result["state"], "Unmodeled")
            self.assertNotIn("net", result)
            self.assertNotIn("terms", result)
        for change in (dict(months="0"), dict(months="1.5"), dict(rate="-1"),
                       dict(provenance=" "), dict(candidate="2.5"), dict(source="Realized")):
            self.assertRaises(AssessmentError, billing, {**F4, **change})
        self.assertRaises(AssessmentError, billing, dict(F4, source="Invoice evidence"), demo=True)
        for source in ("Invoice evidence", "Customer-confirmed"):
            self.assertEqual(billing(dict(F4, source=source))["state"], "Modeled")

    def test_exact_minor_units(self):
        for value in (1.0, True, None, "00.001", "NaN", "inf", "-0", "1e4", "1,234", "0."):
            self.assertRaises(AssessmentError, amount, value)
        row = billing(dict(F4, rate="0.01", minimum="0", fixed="0.1", fee="0.01", setup="0"))
        self.assertEqual((row["before"], row["after"], row["net"]), ("1.10", "0.83", "3.23"))
        big = billing(dict(F4, baseline="999999999", rate="9999999999.99", fixed="0"))
        self.assertEqual(big["before"], "9999999989990000000.01")

    def test_capacity_and_cost_sensitivity(self):
        model = economics(BASE)
        self.assertEqual((model["contribution"], model["margin"], model["breakHours"]),
                         ("5000.00", "16.67", "25.56"))
        for fee, expected in (("25000", (4500, 0, -9000)), ("30000", (9500, 5000, -4000)),
                              ("40000", (19500, 15000, 6000))):
            for hours, direct in zip(("15", "20", "30"), expected):
                result = economics(dict(BASE, fee=fee, hours=hours))
                self.assertEqual(result["contribution"], f"{direct}.00")
                if direct <= 0:
                    self.assertIsNone(result["breakCount"])
        result = economics(dict(BASE, charges="500", overhead="10000", demand="7"))
        self.assertEqual((result["delivered"], result["unscheduled"], result["breakCount"]), (4, 3, 3))
        self.assertEqual((result["revenue"], result["profit"]), ("120000.00", "8000.00"))
        self.assertEqual(economics(dict(BASE, demand="0", overhead="10000"))["profit"], "-10000.00")
        self.assertRaises(AssessmentError, economics, dict(BASE, hours="0"))


class Operations(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = root.name
        self.desk = Desk(self.root)
        self.call = self.desk.call

    def rejects(self, code, action, **body):
        with self.assertRaises(AssessmentError) as failure:
            self.call(action, body)
        self.assertEqual(failure.exception.code, code)

    def assessment(self):
        ref = self.call("begin", {"mode": "demo"})
        self.call("run", dict(ref, inputs=self.call("preview", ref)["inputs"], labels="synthetic",
                              units="weights", evidence="Unknown", confirmed=True))
        return dict(ref, revision=0, billing_revision=0, policy="repair", **F4)

    def test_review_revisions_and_export_privacy(self):
        body = self.assessment()
        self.rejects("invalid_selection", "billing", **dict(body, policy="baseline"))
        record = self.call("billing", body)
        self.assertEqual(record["billing"][0]["status"], "Blocked")
        self.rejects("revision", "billing", **body)
        body.update(billing_revision=1, decision="Retain baseline", reason="Keep all")
        self.call("review", body)
        body.update(revision=1)
        self.rejects("permission", "export", **dict(body, include_billing=True))
        for opt_in in (True, False):
            raw = self.call("export", dict(body, include_billing=opt_in, finance_approved=opt_in))
            with ZipFile(BytesIO(raw)) as z:
                report = json.loads(z.read("report.json"))
                self.assertEqual("billing" in report, opt_in)
                self.assertEqual(b"190000.00" in z.read("report.html"), opt_in)
                self.assertNotIn(b"private-", b"".join(z.read(name) for name in z.namelist()))
                self.assertEqual(report["decision"], "Retain baseline")
        record = self.call("billing", dict(body, rate="800"))
        self.assertIsNone(record["decision"])
        self.assertIsNone(self.call("history", body)["rows"][0]["decision"])
        self.assertEqual(record["billing"][0]["net"], "190000.00")
        self.assertEqual(record["billing"][1]["status"], "Blocked")
        self.assertEqual(record["reviews"][0]["billing_revision"], 1)
        self.rejects("revision", "review", **body)
        self.rejects("revision", "export", **body)
        body.update(billing_revision=2)
        saved = Desk(self.root).call("billing", dict(body, shape="Tiered"))
        self.assertEqual(saved["billing"][-1]["state"], "Unmodeled")
        with ZipFile(BytesIO(self.call("export", dict(body, billing_revision=3)))) as z:
            self.assertEqual(json.loads(z.read("report.json"))["decision"], "Review pending")
        self.call("withdraw", dict(body, confirm=body["scope"][:8]))
        self.rejects("access_ended", "billing", **body)
        self.call("remove", dict(body, confirm=body["scope"][:8]))
        with self.desk.spaces["demo"]._connection() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM ui_billing").fetchone()[0], 0)

    def test_billing_and_review_race(self):
        data = dict(self.assessment(), decision="Needs evidence", reason="Check")
        def attempt(action):
            try:
                self.call(action, data)
                return "ok"
            except AssessmentError as exc:
                return exc.code
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(attempt, ["review", "billing"]), ["revision", "ok"])

    def test_legacy_decision_survives_additive_upgrade(self):
        body = self.assessment()
        with self.desk.spaces["demo"]._connection() as db:
            db.execute("DROP TABLE ui_billing")
            previous = dict(revision=1, decision="Retain baseline", owner="Demo team",
                            reason="Earlier review", created="2026-01-01T00:00:00+00:00")
            db.execute("INSERT INTO ui_reviews VALUES (?,?,?)",
                       (body["scope"], 1, json.dumps(previous)))
        call = Desk(self.root).call
        self.assertEqual(call("open", body)["decision"], "Retain baseline")
        revised = call("billing", dict(body, revision=1))
        self.assertIsNone(revised["decision"])
        self.assertEqual(revised["reviews"], [previous])

    def pilot(self, track="Rehearsal"):
        return self.call("start_pilot", dict(fee="30000", track=track))["pilots"][0]["id"]

    def step(self, key, number, **patch):
        return dict(dict(id=key, revision=number, stage=STEPS[number][0],
                         attested=True, reference="Code-"+key+"-"+str(number)), **patch)

    def invoice(self, key):
        for i in range(5):
            self.call("advance", self.step(key, i))
        values = self.step(key, 5, tax="35.25", due="30035.25", currency="INR")
        self.rejects("invoice_total", "advance", **dict(values, due="30035.24"))
        self.call("advance", values)
        return self.step(key, 6, currency="INR", gross="30035.25", charges="200", invoice=values["reference"],
                         bank="29835.25", credit="Bank-"+key, environment="Test", status="Settled")

    def test_gates_receipts_and_exceptions(self):
        key = self.pilot()
        self.rejects("pilot_changed", "advance", **self.step(key, 0, stage="accepted"))
        self.rejects("attest", "advance", **self.step(key, 0, attested=False))
        self.rejects("evidence_code", "advance", **self.step(key, 0, reference="me@example.org"))
        pay = self.invoice(key)
        self.rejects("wrong_invoice", "advance", **dict(pay, invoice="Other-123"))
        for change in (dict(status="Partial"), dict(status="Pending"), dict(status="Refunded"),
                       dict(environment="Live"), dict(gross="30000"), dict(currency="USD"),
                       dict(bank="29835.26")):
            self.rejects("settlement_mismatch", "advance", **{**pay, **change})
        self.call("advance", pay)
        self.rejects("pilot_changed", "advance", **pay)
        final = self.call("advance", self.step(key, 7, delivery_cost="25000"))
        close = final["pilots"][0]["events"][-1]
        self.assertEqual((close["contribution"], close["margin"]), ("4800.00", "16.00"))
        held = self.call("advance", self.step(key, 7, revision=8, stage="hold",
                                              reason="Refund", reference="Case-0001"))
        self.assertEqual(held["pilots"][0]["events"][-1]["reason"], "Refund")
        self.assertNotIn(pay["credit"], json.dumps(held))
        other = self.invoice(self.pilot())
        self.rejects("duplicate_record", "advance", **dict(other, credit=pay["credit"]))
        self.rejects("duplicate_record", "advance", **dict(other, reference=pay["reference"].lower()))
        self.assertEqual(len(Desk(self.root).call("pilots", {})["pilots"]), 2)
        self.call("forget_pilot", dict(id=key, confirm=key[:8], revision=9))
        self.assertEqual(len(self.call("pilots", {})["pilots"]), 1)

    def test_operator_record_cannot_count_sandbox(self):
        key = self.pilot("Operator record")
        pay = self.invoice(key)
        self.rejects("settlement_mismatch", "advance", **pay)
        saved = self.call("advance", dict(pay, environment="Live"))
        self.assertEqual(saved["pilots"][0]["events"][-1]["bank"], "29835.25")
        self.assertEqual(self.call("history", {"mode":"local"})["rows"], [])

    def test_kit_only_includes_blank_templates(self):
        self.pilot()
        with ZipFile(BytesIO(self.call("kit", {}))) as z:
            self.assertCountEqual(z.namelist(), TEMPLATES)
            for name in TEMPLATES:
                self.assertIn("Draft", z.read(name).decode())
