"""Local milestone log. Only an operator can attest to records held elsewhere."""
from io import BytesIO
import json
import re
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from signaltrial.commercial import amount, check, money, ratio
from signaltrial.workspace import _hash, _json, _utc
from .analysis import ROOT


TEMPLATES = ("Offer.md", "Pilot-Agreement.md", "Data-Schedule.md", "Delivery-Acceptance.md",
             "Payment-Checklist.md")
STEPS = [
    ("qualified", "Qualify the buyer", "Confirm one service, a pending decision, a budget owner, "
     "a viable export and a positive contribution estimate. Record the dated offer."),
    ("signed", "Agree the scope", "Both authorized parties signed the reviewed agreement at the "
     "recorded fee. Confirm payment terms, acceptance, cancellation and remedies."),
    ("data", "Approve data handling", "Security and data owners approved the data schedule, "
     "device, permission, recipients and deletion date before any access."),
    ("channel", "Check the payment route", "Finance approved the merchant, tax treatment, invoice "
     "process, refund owner and channel. Test reconciliation passed. Kickoff can be scheduled."),
    ("accepted", "Record delivery and acceptance", "Record the signed delivery review, including "
     "any retain-all outcome. Confirm the data return or deletion plan is on track."),
    ("invoice", "Match the issued invoice", "Finance checked the externally issued invoice, "
     "currency, due date and approved tax against the agreement."),
    ("settlement", "Reconcile one receipt", "Match the full INR payment to this invoice and its "
     "bank credit. Exclude partial, pending, disputed, reversed or refunded payments."),
    ("closed", "Close the pilot", "Finance reviewed the costs and receipt. Confirm acceptance, "
     "support closure, authorized deletion and the decision on any follow-up."),
]
_SCHEMA = """
CREATE TABLE IF NOT EXISTS pilots(
    id TEXT PRIMARY KEY, track TEXT NOT NULL, fee TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS milestones(
    pilot TEXT REFERENCES pilots(id) ON DELETE CASCADE,
    seq INTEGER, stage TEXT NOT NULL, token TEXT UNIQUE NOT NULL,
    bank_token TEXT UNIQUE, body TEXT NOT NULL, PRIMARY KEY(pilot,seq)
);
"""


def kit():
    out = BytesIO()
    with ZipFile(out, "w", ZIP_DEFLATED) as files:
        for name in TEMPLATES:
            files.write(ROOT / "docs" / "product" / "pilot" / name, name)
    return out.getvalue()


def setup(space):
    with space._connection() as db:
        db.executescript(_SCHEMA)


def _token(track, stage, value):
    # Opaque internal aliases only. Keep signed files, payer and bank data elsewhere.
    check(isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{5,47}", value),
          "evidence_code")
    return _hash([track, stage, value.lower()])


def _pilot(db, key):
    check(isinstance(key, str), "pilot_changed")
    row = db.execute("SELECT track,fee FROM pilots WHERE id=?", (key,)).fetchone()
    check(row, "pilot_changed")
    events = [json.loads(r[0]) for r in db.execute(
        "SELECT body FROM milestones WHERE pilot=? ORDER BY seq", (key,))]
    return dict(id=key, track=row[0], fee=row[1], events=events)


def _advance(db, pilot, data):
    events, track = pilot["events"], pilot["track"]
    index = len(events)
    check(type(data.get("revision")) is int and data["revision"] == index, "pilot_changed")
    check(not events or events[-1]["stage"] != "hold", "pilot_changed")
    stage = data.get("stage")
    check((stage == "hold" and index > 0) or
          (index < len(STEPS) and stage == STEPS[index][0]), "pilot_changed")
    check(data.get("attested") is True, "attest")
    token = _token(track, stage, data.get("reference"))
    check(not db.execute("SELECT 1 FROM milestones WHERE token=?", (token,)).fetchone(),
          "duplicate_record")
    event = dict(stage=stage, created=_utc().isoformat(), fingerprint=token[:12])
    bank_ref = None
    if stage == "invoice":
        tax, due = amount(data.get("tax")), amount(data.get("due"))
        check(data.get("currency") == "INR" and due == amount(pilot["fee"]) + tax, "invoice_total")
        event.update(tax=money(tax), due=money(due))
    if stage == "settlement":
        invoice_token = _token(track, "invoice", data.get("invoice"))
        check(db.execute("SELECT 1 FROM milestones WHERE pilot=? AND stage='invoice' AND token=?",
                         (pilot["id"], invoice_token)).fetchone(), "wrong_invoice")
        gross, charges, bank = (amount(data.get(k)) for k in ("gross", "charges", "bank"))
        check(data.get("currency") == "INR" and data.get("status") == "Settled"
              and data.get("environment") == ("Test" if track == "Rehearsal" else "Live")
              and gross == amount(events[-1]["due"]) and bank > 0 and gross - charges == bank,
              "settlement_mismatch")
        bank_ref = _token(track, "bank", data.get("credit"))
        check(not db.execute("SELECT 1 FROM milestones WHERE bank_token=?",
                             (bank_ref,)).fetchone(), "duplicate_record")
        event.update(gross=money(gross), charges=money(charges), bank=money(bank),
                     bank_fingerprint=bank_ref[:12], environment=data["environment"])
    if stage == "closed":
        # Use actual allocated costs from the closeout sheet. Pass-through tax is excluded.
        fee = amount(pilot["fee"])
        direct = amount(data.get("delivery_cost"))
        charges = amount(events[-1]["charges"])
        contribution = fee - direct - charges
        event.update(delivery_cost=money(direct), contribution=money(contribution),
                     margin=ratio(100 * contribution, fee))
    if stage == "hold":
        check(data.get("reason") in ("Cancellation", "Refund", "Dispute", "Reversal",
                                         "Access withdrawn", "Other exception"), "attest")
        event["reason"] = data["reason"]
    db.execute("INSERT INTO milestones VALUES(?,?,?,?,?,?)",
               (pilot["id"], index + 1, stage, token, bank_ref, _json(event)))


def tracker(space, action, data):
    with space._connection() as db:
        db.execute("BEGIN IMMEDIATE" if action != "pilots" else "BEGIN")
        if action == "start_pilot":
            fee, track = amount(data.get("fee")), data.get("track")
            check(fee > 0 and track in ("Rehearsal", "Operator record"))
            db.execute("INSERT INTO pilots VALUES(?,?,?)", (uuid4().hex, track, money(fee)))
        elif action in ("advance", "forget_pilot"):
            pilot = _pilot(db, data.get("id"))
            if action == "forget_pilot":
                check(data.get("confirm") == pilot["id"][:8], "confirmation")
                check(data.get("revision") == len(pilot["events"]), "pilot_changed")
                db.execute("DELETE FROM pilots WHERE id=?", (pilot["id"],))
            else:
                _advance(db, pilot, data)
        return dict(steps=STEPS, pilots=[_pilot(db, key) for key, in db.execute(
            "SELECT id FROM pilots ORDER BY rowid DESC")])
