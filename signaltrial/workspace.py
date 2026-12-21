"""Private local receipt ledger. The calling desktop owns file selection and custody."""

import json
import os
import sqlite3
import stat
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

import lab
import trial

from . import contracts, engine, optimizer, adapters
from .contracts import API_VERSION, AssessmentError, Request, digest, read_input, validate

_SCHEMA = """
CREATE TABLE scopes (
    id TEXT PRIMARY KEY,
    mode TEXT NOT NULL CHECK(mode IN ('demo','local')),
    authorization_hash TEXT NOT NULL,
    expires TEXT NOT NULL,
    withdrawn INTEGER NOT NULL DEFAULT 0 CHECK(withdrawn IN (0,1))
);
CREATE TABLE receipts (
    scope TEXT NOT NULL REFERENCES scopes(id) ON DELETE CASCADE,
    request TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    payload TEXT NOT NULL,
    checksum TEXT NOT NULL,
    PRIMARY KEY(scope, request)
);
PRAGMA user_version=1;
"""
_FILENAME = "signaltrial-v1.sqlite3"


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _hash(value):
    return digest(_json(value).encode())


def _uuid(value):
    if not isinstance(value, UUID):
        raise AssessmentError("invalid_id")
    return value.hex


def _utc():
    return datetime.now(timezone.utc)


def _code():
    paths = [Path(m.__file__) for m in (lab, trial, contracts, engine, optimizer, adapters)] + [Path(__file__)]
    return {p.name: digest(p.read_bytes()) for p in paths}


def _decode(scope, request, payload, checksum):
    if not isinstance(payload, str) or digest(payload.encode()) != checksum:
        raise AssessmentError("receipt_corrupt")
    value = json.loads(payload)
    if (not isinstance(value, dict) or value.get("scope") != scope.hex
            or value.get("request") != request):
        raise AssessmentError("receipt_corrupt")
    if value.get("version") != API_VERSION:
        raise AssessmentError("receipt_version")
    return value


class Workspace:
    """Single-operator, trusted local directory. IDs are references, not credentials."""

    def __init__(self, root: Path):
        if not isinstance(root, Path) or root.as_posix().startswith("//"):
            raise AssessmentError("invalid_workspace")
        self.root = root.absolute()
        self.path = self.root / _FILENAME
        try:
            self.root.mkdir(mode=0o700, exist_ok=True)
            self._check_directory()
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                fresh = False
            else:
                os.close(fd)
                fresh = True
        except (OSError, ValueError):
            raise AssessmentError("workspace_unavailable") from None
        with self._connection(initialize=fresh):
            pass

    def _check_directory(self):
        info = self.root.lstat()
        if not stat.S_ISDIR(info.st_mode):
            raise AssessmentError("invalid_workspace")
        if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise AssessmentError("private_directory_required")

    @contextmanager
    def _connection(self, initialize=False):
        try:
            self._check_directory()
            info = self.path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise AssessmentError("invalid_ledger")
            if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
                raise AssessmentError("private_ledger_required")
            with closing(sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True,
                                         timeout=2)) as db:
                db.execute("PRAGMA foreign_keys=ON")
                db.execute("PRAGMA trusted_schema=OFF")
                if initialize:
                    db.executescript("BEGIN IMMEDIATE;\n" + _SCHEMA + "\nCOMMIT;")
                if db.execute("PRAGMA user_version").fetchone()[0] != API_VERSION:
                    raise AssessmentError("ledger_version")
                if db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                    raise AssessmentError("unsupported_journal")
                db.execute("PRAGMA synchronous=EXTRA")
                with db:
                    yield db
        except (OSError, sqlite3.Error, ValueError, OverflowError):
            raise AssessmentError("storage_error") from None

    def create_scope(self, *, mode: str, authorization: str, expires: datetime) -> UUID:
        if (mode not in ("demo", "local") or not isinstance(authorization, str)
                or not authorization.strip() or not isinstance(expires, datetime)
                or expires.utcoffset() is None or expires <= _utc()):
            raise AssessmentError("invalid_scope")
        key = uuid4()
        with self._connection() as db:
            db.execute("INSERT INTO scopes(id,mode,authorization_hash,expires) VALUES(?,?,?,?)",
                       (key.hex, mode, _hash(authorization),
                        expires.astimezone(timezone.utc).isoformat()))
        return key

    @staticmethod
    def _active(db, scope):
        row = db.execute("SELECT mode, expires, withdrawn FROM scopes WHERE id=?",
                         (_uuid(scope),)).fetchone()
        if not row or row[2] or datetime.fromisoformat(row[1]) <= _utc():
            raise AssessmentError("access_ended")
        return row[0]

    def withdraw(self, scope: UUID):
        with self._connection() as db:
            if not db.execute("UPDATE scopes SET withdrawn=1 WHERE id=?", (_uuid(scope),)).rowcount:
                raise AssessmentError("unknown_scope")

    def remove_withdrawn(self, scope: UUID):
        """Remove only this scope's managed rows. Does not touch user-selected files."""
        with self._connection() as db:
            changed = db.execute("DELETE FROM scopes WHERE id=? AND withdrawn=1", (_uuid(scope),))
            if changed.rowcount != 1:
                raise AssessmentError("withdraw_first")

    def history(self, scope: UUID):
        with self._connection() as db:
            self._active(db, scope)
            rows = db.execute("SELECT request,payload,checksum FROM receipts WHERE scope=? "
                              "ORDER BY rowid DESC", (scope.hex,))
            results = [_decode(scope, *row) for row in rows]
            self._active(db, scope)
            return results

    def run(self, scope: UUID, request: Request):
        """Recheck permission at each I/O boundary. No lock during the expensive search."""
        if (not isinstance(request, Request) or type(request.version) is not int
                or request.version != API_VERSION):
            raise AssessmentError("request_version")
        rid = _uuid(request.request_id)
        with self._connection() as db:
            mode = self._active(db, scope)
            if mode == "demo":
                root = Path(__file__).resolve().parent.parent
                if (request.dataset != root / "sample.json"
                        or request.challenge != root / "challenge.json"):
                    raise AssessmentError("demo_files_only")
            data, data_hash = read_input(request.dataset, "dataset")
            later, later_hash = [], None
            if request.challenge is not None:
                self._active(db, scope)
                later, later_hash = read_input(request.challenge, "challenge")
        return self._assess(scope, request, data, later, [data_hash, later_hash])

    def _assess(self, scope, request, data, later, inputs, *, compute=None,
                declaration=None, on_save=None):
        """Commit a trusted adapter's snapshot through the same verification path."""
        rid = _uuid(request.request_id)
        with self._connection() as db:
            mode = self._active(db, scope)
            validate(data, later, request)
            fields = list(data["signals"])
            config = dict(version=API_VERSION, engine="0.2", mode=mode,
                          inputs=inputs, audit_losses=[0, 1],
                          targets=[0, 1, 2], verifier="pair-sets-v1",
                          required=[fields.index(k) + 1 for k in request.required],
                          manual=None if request.manual is None else
                          [fields.index(k) + 1 for k in request.manual], code=_code())
            config["profile"] = request.profile
            config["max_weight"] = request.max_weight
            if declaration is not None:
                config["declaration_hash"] = _hash(declaration)
            fingerprint = _hash(config)
            self._active(db, scope)
            old = self._existing(db, scope, rid, fingerprint)
            if old is not None:
                return old

        result = (compute or engine.analyze)(data, later, request)
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            self._active(db, scope)
            old = self._existing(db, scope, rid, fingerprint)
            if old is not None:
                return old
            receipt = dict(config, scope=scope.hex, request=rid, run=uuid4().hex,
                           created=_utc().isoformat(), analysis=result)
            payload = _json(receipt)
            db.execute("INSERT INTO receipts VALUES (?,?,?,?,?)",
                       (scope.hex, rid, fingerprint, payload, digest(payload.encode())))
            if on_save is not None:
                on_save(db, receipt)
            self._active(db, scope)
        return receipt

    @staticmethod
    def _existing(db, scope, rid, fingerprint):
        row = db.execute("SELECT fingerprint,payload,checksum FROM receipts "
                         "WHERE scope=? AND request=?", (scope.hex, rid)).fetchone()
        if row is None:
            return None
        if row[0] != fingerprint:
            raise AssessmentError("request_conflict")
        return _decode(scope, rid, row[1], row[2])
