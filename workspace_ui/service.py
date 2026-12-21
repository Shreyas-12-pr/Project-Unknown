"""Single-user orchestration. Only the parent process owns the ledger and commits."""
import json
import multiprocessing
import re
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID, uuid4

from signaltrial import AssessmentError, Request, Workspace, engine
from signaltrial.commercial import billing, economics
from signaltrial.workspace import _code, _hash, _json, _utc
from . import pilots, validation
from .analysis import examples, preview, require, snapshot
from .reports import package
from .maintenance import is_snapshot, private

_SCHEMA = """
CREATE TABLE IF NOT EXISTS ui_scopes(
    scope TEXT PRIMARY KEY REFERENCES scopes(id) ON DELETE CASCADE,
    context TEXT NOT NULL, declaration TEXT, challenge TEXT
);
CREATE TABLE IF NOT EXISTS ui_reviews(
    scope TEXT REFERENCES scopes(id) ON DELETE CASCADE,
    revision INTEGER, body TEXT NOT NULL, PRIMARY KEY(scope, revision)
);
CREATE TABLE IF NOT EXISTS ui_validation(
    scope TEXT PRIMARY KEY REFERENCES scopes(id) ON DELETE CASCADE,
    body TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ui_billing(
    scope TEXT REFERENCES scopes(id) ON DELETE CASCADE,
    revision INTEGER, body TEXT NOT NULL, PRIMARY KEY(scope, revision)
);
"""
DEMO = dict(service="Checkout", owner="Demo team", purpose="Compare a monitoring cut",
            baseline="All eight checkout signals", audience="Demo reviewers")
DECISIONS = ("Retain baseline", "Needs evidence")


def current(db, key, body):
    """Compare all revision counters inside the same write transaction."""
    scored = db.execute("SELECT count(*) FROM ui_validation WHERE scope=?", (key.hex,)).fetchone()[0]
    supplied = body.get("validation_revision", 0)
    require(type(supplied) is int and supplied == scored, "revision")
    for table, field in (("ui_reviews", "revision"), ("ui_billing", "billing_revision")):
        actual = db.execute(f"SELECT count(*) FROM {table} WHERE scope=?", (key.hex,)).fetchone()[0]
        supplied = body.get(field, 0 if field == "billing_revision" else None)
        require(type(supplied) is int and supplied == actual, "revision")


def text_field(obj, key, limit=160):
    value = obj.get(key)
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit and
            value.isprintable(), "missing_information")
    return value.strip()


def _worker(pipe, data, later, request):
    try:
        pipe.send((True, engine.analyze(data, later, request)))
    except AssessmentError as exc:
        pipe.send((False, exc.code))
    except Exception:
        pipe.send((False, "worker_failed"))
    finally:
        pipe.close()


class Job:
    def __init__(self, scope, end):
        self.scope, self.end = scope, end
        self.cancel = threading.Event()
        self.committing = False

    def check(self):
        require(_utc() < self.end, "access_ended")
        require(not self.cancel.is_set(), "cancelled")

    def compute(self, data, later, request):
        self.check()
        ctx = multiprocessing.get_context("spawn")
        rx, tx = ctx.Pipe(duplex=False)
        child = ctx.Process(target=_worker, args=(tx, data, later, request), daemon=True)
        try:
            child.start()
            tx.close()
            while not rx.poll(0.05):
                self.check()
                # A child may send and exit just after the timed poll expires.
                # Its final message (or EOF) can be waiting in the pipe.
                require(child.is_alive() or rx.poll(), "worker_failed")
            ok, result = rx.recv()
            self.check()
            if not ok:
                raise AssessmentError(result)
            return result
        except (OSError, EOFError) as exc:
            raise AssessmentError("worker_failed") from exc
        finally:
            rx.close()
            tx.close()
            if child.pid is not None:
                if child.is_alive():
                    child.terminate()
                child.join(1)
                if child.is_alive():
                    child.kill()
                    child.join()
                child.close()


class Desk:
    def __init__(self, root):
        self.root = Path(root).absolute()
        require(not self.root.as_posix().startswith("//"), "invalid_workspace")
        self.root.mkdir(mode=0o700, exist_ok=True)
        # Fail before touching ledgers or creating child directories. A snapshot
        # must be restored into a new directory before starting the desktop app.
        private(self.root, True)
        require(not is_snapshot(self.root), "restore_first")
        self.spaces = {mode: Workspace(self.root / mode) for mode in ("demo", "local")}
        self.commercial = Workspace(self.root / "commercial")
        pilots.setup(self.commercial)
        for space in self.spaces.values():
            with space._connection() as db:
                db.executescript(_SCHEMA)
        self.lock = threading.Lock()
        self.job = None

    def _begin(self, ws, mode, body):
        if mode == "demo":
            context = dict(DEMO)
            expires = _utc() + timedelta(days=7)
            authority = "bundled sample"
        else:
            context = {k: text_field(body, k) for k in DEMO}
            require(body.get("authorized") is True, "permission")
            authority = text_field(body, "permission")
            try:
                expires = datetime.fromisoformat(body["expires"].replace("Z", "+00:00"))
            except (ValueError, KeyError, AttributeError):
                raise AssessmentError("invalid_scope") from None
        # The UI record and its access scope must survive or roll back together.
        # mode is selected from self.spaces and authority has already been validated.
        require(expires.utcoffset() is not None and expires > _utc(), "invalid_scope")
        key = uuid4()
        with ws._connection() as db:
            db.execute("INSERT INTO scopes(id,mode,authorization_hash,expires) VALUES(?,?,?,?)",
                       (key.hex, mode, _hash(authority), expires.astimezone(timezone.utc).isoformat()))
            db.execute("INSERT INTO ui_scopes(scope,context) VALUES (?,?)",
                       (key.hex, _json(context)))
        return dict(scope=key.hex, mode=mode, context=context,
                    expires=expires.astimezone(timezone.utc).isoformat())

    @staticmethod
    def _meta(ws, key):
        with ws._connection() as db:
            db.execute("BEGIN")
            mode = ws._active(db, key)
            row = db.execute("SELECT context,expires,declaration FROM ui_scopes u "
                             "JOIN scopes s ON s.id=u.scope WHERE scope=?", (key.hex,)).fetchone()
            require(row, "access_ended")
            reviews = [json.loads(v[0]) for v in db.execute(
                "SELECT body FROM ui_reviews WHERE scope=? ORDER BY revision", (key.hex,))]
            models = [json.loads(v[0]) for v in db.execute(
                "SELECT body FROM ui_billing WHERE scope=? ORDER BY revision", (key.hex,))]
            scored = db.execute("SELECT body FROM ui_validation WHERE scope=?", (key.hex,)).fetchone()
            decision = None
            if (reviews and reviews[-1].get("billing_revision", 0) == len(models)
                    and reviews[-1].get("validation_revision", 0) == int(bool(scored))):
                decision = reviews[-1]["decision"]
            return dict(scope=key.hex, mode=mode, context=json.loads(row[0]), expires=row[1],
                        billing=models, decision=decision, validation=json.loads(scored[0]) if scored else None,
                        declaration=json.loads(row[2]) if row[2] else None, reviews=reviews)

    def _open(self, ws, key):
        info = self._meta(ws, key)
        rows = ws.history(key)
        require(len(rows) == 1, "no_run")
        run = rows[0]
        require(run["declaration_hash"] == _hash([info["context"], info["declaration"]]),
                "receipt_corrupt")
        record = dict(info, receipt=run, compatible=run["code"] == _code())
        record["can_investigate"] = validation.can_investigate(record)
        return record

    def _history(self, ws):
        with ws._connection() as db:
            keys = db.execute("SELECT u.scope, s.expires, s.withdrawn, u.declaration "
                              "IS NOT NULL FROM ui_scopes u JOIN scopes s ON u.scope=s.id "
                              "ORDER BY u.rowid DESC").fetchall()
        rows, cleanup = [], []
        for raw, expires, withdrawn, saved in keys:
            if withdrawn or datetime.fromisoformat(expires) <= _utc():
                cleanup.append(raw)
            elif saved:
                try:
                    item = self._open(ws, UUID(raw))
                    row = item["receipt"]
                    p = row["analysis"]["policies"][int(row["manual"] is not None)]
                    rows.append(dict(scope=raw, service=item["context"]["service"],
                                     created=row["created"], inputs=row["inputs"], code=row["code"],
                                     version=row["version"], run=row["run"], manual=row["manual"],
                                     profile=row.get("profile", "standard"), source=item["declaration"].get("source", "native"),
                                     required=row["required"], status=p["status"], cost=str(p["cost"]),
                                     expires=expires, compatible=item["compatible"],
                                     evidence=item["declaration"]["evidence"],
                                     decision=item["decision"]))
                except AssessmentError as exc:
                    if exc.code == "access_ended":
                        cleanup.append(raw)
                    else:
                        raise
        return dict(rows=sorted(rows, key=lambda r: r["created"], reverse=True), cleanup=cleanup)

    def _run(self, ws, key, body, info, data, later, inputs, specs):
        require(body.get("confirmed") is True, "mapping")
        require(body.get("inputs") == inputs, "changed")
        names = list(data["signals"])
        reasons = body.get("reasons", {})
        require(isinstance(reasons, dict) and set(reasons) <= set(names), "invalid_selection")
        locks = tuple(k for k in names if k in reasons)
        require(all(s["name"] in locks for s in specs if s.get("required")), "missing_lock")
        source, profile = body.get("source", "native"), body.get("profile", "standard")
        limit = body.get("limit", "")
        require(isinstance(limit, str) and (not limit or re.fullmatch(r"[0-9]{1,128}", limit)),
                "weight_limit")
        manual = body.get("manual")
        require(manual is None or isinstance(manual, list), "invalid_selection")
        request = Request(Path("."), required=locks,
                          manual=None if manual is None else tuple(manual), request_id=key,
                          profile=profile, max_weight=int(limit) if limit else None)
        evidence = body.get("evidence")
        require(evidence in ("Independent", "Unknown", "Retrospective"), "missing_information")
        declaration = dict(source=source, profile=profile,
                           reasons={str(names.index(k)+1): text_field(reasons, k) for k in locks},
                           origin="Exploratory" if manual is None else text_field(body, "origin"),
                           units=text_field(body, "units"),
                           labels=text_field(body, "labels"), evidence=evidence)
        if body.get("protocol") is not None:
            require(manual and later, "no_protocol")
            declaration["protocol"] = validation.thresholds(body["protocol"])
            if info["mode"] == "local":
                declaration["operator"] = text_field(body, "operator")
                _, frozen = validation.separate_cases(data, later, body)
                declaration["review_set"] = frozen
        # Re-encoding or reordering identical later rows cannot create fresh evidence.
        challenge_key = _hash(sorted(later, key=lambda row: row[0])) if later else None
        if info["mode"] == "demo" or (later and validation.bundled(later)):
            declaration["evidence"] = "Retrospective"
        elif not later:
            declaration["evidence"] = "Unknown"
        elif not info["declaration"]:
            with ws._connection() as db:
                if db.execute("SELECT 1 FROM ui_scopes WHERE challenge IN (?,?) AND scope<>?",
                              (challenge_key, inputs[1] if source == "native" else None, key.hex)).fetchone():
                    declaration["evidence"] = "Retrospective"
        elif info["declaration"]["evidence"] == "Retrospective":
            declaration["evidence"] = "Retrospective"

        job = Job(key, datetime.fromisoformat(info["expires"]))
        with self.lock:
            require(self.job is None, "busy")
            self.job = job

        def save(db, receipt):
            with self.lock:
                job.check()
                job.committing = True
            if "review_set" in declaration:
                # Read and claim a fresh exercise within the same IMMEDIATE transaction.
                existing = db.execute("SELECT declaration FROM ui_scopes WHERE scope<>? "
                                      "AND declaration IS NOT NULL", (key.hex,))
                identity = declaration["review_set"]["identity"]
                require(all(json.loads(row[0]).get("review_set", {}).get("identity")
                            != identity for row in existing), "used_cases")
                if declaration["evidence"] == "Independent":
                    require(not db.execute("SELECT 1 FROM ui_scopes WHERE challenge=? AND scope<>?",
                                           (challenge_key, key.hex)).fetchone(), "used_cases")
            db.execute("UPDATE ui_scopes SET declaration=?, challenge=? WHERE scope=?",
                       (_json(declaration), challenge_key, key.hex))
        try:
            ws._assess(key, request, data, later, inputs, compute=job.compute,
                       declaration=[info["context"], declaration], on_save=save)
        finally:
            with self.lock:
                self.job = None
        return self._open(ws, key)

    def _cancel(self, key):
        with self.lock:
            if self.job and self.job.scope == key and not self.job.committing:
                self.job.cancel.set()
                return True
        return False

    def call(self, action, body):
        require(isinstance(body, dict))
        if action == "info":
            return dict(directory=str(self.root))
        if action == "economics":
            return economics(body)
        if action == "kit":
            return pilots.kit()
        if action in ("pilots", "start_pilot", "advance", "forget_pilot"):
            return pilots.tracker(self.commercial, action, body)
        mode = body.get("mode")
        require(mode in self.spaces)
        ws = self.spaces[mode]
        if action == "begin":
            return self._begin(ws, mode, body)
        if action == "history":
            return self._history(ws)
        key = UUID(body["scope"])
        if action == "cancel":
            return dict(cancelled=self._cancel(key))
        if action in ("remove", "withdraw", "discard"):
            with ws._connection() as db:
                db.execute("BEGIN IMMEDIATE")
                row = db.execute("SELECT declaration FROM ui_scopes WHERE scope=?",
                                 (key.hex,)).fetchone()
                require(row, "unknown_scope")
                if action == "discard":
                    require(row[0] is None, "saved")
                else:
                    require(body.get("confirm") == key.hex[:8], "confirmation")
                self._cancel(key)
                db.execute("UPDATE scopes SET withdrawn=1 WHERE id=?", (key.hex,))
            if action != "withdraw":
                ws.remove_withdrawn(key)
            return dict(done=True)
        info = self._meta(ws, key)
        if action == "active":
            return dict(expires=info["expires"])
        if action in ("preview", "run", "attach", "inspect", "exercises", "score") or (
                action == "export" and body.get("detail") is True):
            data, later, inputs, specs = snapshot(mode, body)
            if action == "preview":
                self._meta(ws, key)
                return preview(data, later, inputs, specs)
            if action == "run":
                return self._run(ws, key, body, info, data, later, inputs, specs)
        record = self._open(ws, key)
        run = record["receipt"]
        if action == "open":
            return record
        if action in ("exercises", "score"):
            require(record["receipt"]["inputs"] == inputs and record["compatible"]
                    and body.get("source", "native") == record["declaration"]["source"]
                    and body.get("profile", "standard") == record["receipt"]["profile"], "changed")
            cases = later
            if mode == "local":
                require(record["declaration"].get("review_set"), "no_protocol")
                cases, frozen = validation.separate_cases(data, later, body)
                require(frozen == record["declaration"]["review_set"], "changed")
            if action == "exercises":
                result = validation.exercises(data, cases, record)
                self._meta(ws, key)
                return result
            result = validation.score(data, cases, record, body)
            if mode == "local":
                reviewer = text_field(body, "reviewer")
                require(reviewer.casefold() != record["declaration"]["operator"].casefold(),
                        "same_reviewer")
                result.update(reviewer=reviewer, independent=body.get("independent") is True)
            result["created"] = _utc().isoformat()
            with ws._connection() as db:
                db.execute("BEGIN IMMEDIATE")
                ws._active(db, key)
                require(body.get("validation_revision", 0) == 0, "revision")
                current(db, key, body)
                db.execute("INSERT INTO ui_validation VALUES(?,?)", (key.hex, _json(result)))
            return self._open(ws, key)
        if action in ("billing", "review"):
            if action == "billing":
                baseline, *options = run["analysis"]["policies"]
                policy = next((p for p in options if p["id"] == body.get("policy")), None)
                require(policy is not None, "invalid_selection")
                entry = billing(body, demo=mode == "demo")
                entry.update(policy=policy["id"], status=policy["status"],
                             baseline_status=baseline["status"], run=run["run"])
                table, number = "ui_billing", len(record["billing"]) + 1
            else:
                if body.get("decision") == "Investigate further":
                    require(record["can_investigate"], "investigation")
                else:
                    require(body.get("decision") in DECISIONS, "decision")
                entry = dict(decision=body["decision"], reason=text_field(body, "reason", 400),
                             owner=record["context"]["owner"], billing_revision=len(record["billing"]),
                             supersedes=len(record["reviews"]) or None,
                             validation_revision=int(bool(record["validation"])))
                table, number = "ui_reviews", len(record["reviews"]) + 1
            with ws._connection() as db:
                db.execute("BEGIN IMMEDIATE")
                ws._active(db, key)
                current(db, key, body)
                require(len(record["reviews"]) == body.get("revision") and
                        len(record["billing"]) == body.get("billing_revision", 0), "revision")
                entry.update(revision=number, created=_utc().isoformat())
                db.execute(f"INSERT INTO {table} VALUES (?,?,?)", (key.hex, number, _json(entry)))
            return self._open(ws, key)
        detail = action == "export" and body.get("detail") is True
        result = None
        if action in ("inspect", "attach") or detail:
            require(inputs == run["inputs"] and record["compatible"]
                    and body.get("source", "native") == record["declaration"].get("source", "native")
                    and body.get("profile", "standard") == run.get("profile", "standard"), "changed")
            policies = run["analysis"]["policies"]
            if action == "attach":
                result = preview(data, later, inputs, specs)
            elif action == "inspect":
                policy = next((p for p in policies if p["id"] == body["policy"]), None)
                require(policy is not None)
                result = examples(data, later, policy, readings=True)
            else:
                require(body.get("authorized") is True, "permission")
                result = {p["id"]: examples(data, later, p) for p in policies}
        if action == "export":
            require(body.get("revision") == len(record["reviews"]) and
                    body.get("billing_revision", 0) == len(record["billing"]), "revision")
            share = body.get("include_billing") is True
            require(not share or (record["billing"] and body.get("finance_approved") is True), "permission")
            include_scores = body.get("include_scores") is True
            require(not include_scores or (record["validation"] and body.get("scores_approved") is True),
                    "permission")
            require(body.get("validation_revision", 0) == int(bool(record["validation"])), "revision")
            result = package(record, result, share, include_scores)
            with ws._connection() as db:
                db.execute("BEGIN")
                ws._active(db, key)
                current(db, key, body)
            return result
        require(result is not None)
        self._meta(ws, key)
        return result
