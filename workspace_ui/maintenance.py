"""Check, back up or restore the three local ledgers. Close the app first."""
import argparse
from contextlib import closing, ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import stat
from uuid import UUID

from signaltrial import AssessmentError
from signaltrial.contracts import API_VERSION, _unique
from signaltrial.workspace import _decode, _FILENAME, _hash

SPACES = ("demo", "local", "commercial")
MANIFEST = "backup.json"


def check(condition):
    if not condition:
        raise AssessmentError("invalid_snapshot")


def private(path, directory=False):
    info = path.lstat()
    check(stat.S_ISDIR(info.st_mode) if directory else
          stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    if os.name == "posix":
        check(info.st_uid == os.getuid() and not info.st_mode & 0o077)


def digest(path):
    result = sha256()
    with path.open("rb") as source:
        for data in iter(lambda: source.read(65536), b""):
            result.update(data)
    return result.hexdigest()


def is_snapshot(root):
    marker = root / MANIFEST
    return marker.exists() or marker.is_symlink()


def verify(db, mode):
    db.execute("PRAGMA trusted_schema=OFF")
    check(db.execute("PRAGMA user_version").fetchone() == (API_VERSION,))
    check(db.execute("PRAGMA journal_mode").fetchone() == ("delete",))
    check(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
    check(db.execute("PRAGMA foreign_key_check").fetchone() is None)
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    required = {"pilots", "milestones"} if mode == "commercial" else {
        "ui_scopes", "ui_billing", "ui_reviews", "ui_validation"}
    check(required | {"scopes", "receipts"} <= tables)
    check(db.execute("SELECT 1 FROM scopes WHERE mode<>? LIMIT 1", (mode,)).fetchone() is None)
    if mode == "commercial":
        check(db.execute("SELECT 1 FROM receipts LIMIT 1").fetchone() is None)
        return 0
    # A valid SQLite file can still contain an incomplete application record.
    # Draft scopes have neither a declaration nor a receipt. Saved UI scopes
    # have exactly one matching receipt, including after withdrawal.
    rows = db.execute("SELECT u.scope, u.context, u.declaration, r.request, r.payload, r.checksum "
                      "FROM ui_scopes u LEFT JOIN receipts r ON r.scope=u.scope")
    count = 0
    for scope, context, declaration, request, payload, checksum in rows:
        info = json.loads(context, object_pairs_hook=_unique)
        check(isinstance(info, dict))
        if declaration is None:
            check(request is None)
            continue
        check(request == scope)
        receipt = _decode(UUID(scope), request, payload, checksum)
        plan = json.loads(declaration, object_pairs_hook=_unique)
        check(isinstance(plan, dict) and receipt.get("mode") == mode)
        check(receipt.get("declaration_hash") == _hash([info, plan]))
        count += 1
    check(count == db.execute("SELECT count(*) FROM receipts").fetchone()[0])
    return count


def operate(action, source, destination=None):
    """Take read locks before copying. Commit a manifest only after all copies pass."""
    check(action in ("check", "backup", "restore"))
    source = Path(source).absolute()
    check(not source.as_posix().startswith("//"))
    private(source, True)
    if action != "check":
        check(destination is not None)
        dest = Path(destination).absolute()
        check(not dest.as_posix().startswith("//") and not dest.is_symlink())
        check(not dest.exists() and source.resolve() not in dest.resolve().parents)
    expected = None
    snapshot = is_snapshot(source)
    check(action != "restore" or snapshot)
    check(action != "backup" or not snapshot)
    if snapshot:
        private(source / MANIFEST)
        check((source / MANIFEST).stat().st_size <= 4096)
        expected = json.loads((source / MANIFEST).read_text(encoding="utf-8"), object_pairs_hook=_unique)
        check(isinstance(expected, dict) and set(expected) == set(SPACES))
    opened, counts, hashes = {}, {}, {}
    with ExitStack() as stack:
        for mode in SPACES:
            folder = source / mode
            private(folder, True)
            path = folder / _FILENAME
            private(path)
            check(not any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-journal", "-shm")))
            db = stack.enter_context(closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=2)))
            db.execute("BEGIN")
            db.execute("SELECT count(*) FROM sqlite_master").fetchone()
            if expected is not None:
                check(digest(path) == expected[mode])
            counts[mode] = verify(db, mode)
            opened[mode] = db
        if action == "check":
            return counts
        dest.mkdir(mode=0o700)
        try:
            for mode, db in opened.items():
                folder = dest / mode
                folder.mkdir(mode=0o700)
                path = folder / _FILENAME
                path.touch(mode=0o600, exist_ok=False)
                with closing(sqlite3.connect(path)) as out:
                    db.backup(out)
                    check(verify(out, mode) == counts[mode])
                hashes[mode] = digest(path)
            if action == "backup":
                with (dest / MANIFEST).open("x", encoding="utf-8") as out:
                    if os.name == "posix":
                        os.fchmod(out.fileno(), 0o600)
                    json.dump(hashes, out, sort_keys=True)
        except BaseException:
            shutil.rmtree(dest)
            raise
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "backup", "restore"))
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path, nargs="?")
    args = parser.parse_args()
    if (args.action == "check") != (args.destination is None):
        parser.error("Backup and restore require a new destination. Check takes only the source.")
    try:
        operate(args.action, args.source, args.destination)
    except (AssessmentError, sqlite3.Error, OSError, ValueError, TypeError, AttributeError, RecursionError):
        raise SystemExit("Check failed. Close the app and verify paths, permissions and snapshot integrity.") from None
    print(args.action + " succeeded for all three local ledgers.")
