"""Versioned request and bounded, ordered JSON import for the offline workspace."""

import hashlib
import json
import os
import stat
from dataclasses import dataclass, field
from pathlib import Path
from uuid import UUID, uuid4

API_VERSION = 1
MAX_BYTES = 2_000_000
MAX_FIELDS = 12
MAX_ROWS = 100
PROFILES = {'standard': (MAX_FIELDS, MAX_ROWS), 'indexed': (16, 256)}


class AssessmentError(Exception):
    """Public errors contain only service-defined codes, file roles and positions."""

    def __init__(self, code: str, location: str = ""):
        self.code = code
        self.location = location
        super().__init__(f"{code} {location}".rstrip())


@dataclass(frozen=True)
class Request:
    """Reuse request_id only for a retry of the exact same request."""

    dataset: Path = field(repr=False)
    challenge: Path | None = field(default=None, repr=False)
    required: tuple[str, ...] = field(default=(), repr=False)
    manual: tuple[str, ...] | None = field(default=None, repr=False)
    request_id: UUID = field(default_factory=uuid4)
    version: int = API_VERSION
    profile: str = "standard"
    max_weight: int | None = None


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError
    return obj


def _integer(token):
    # Uniform parsing cost across Python versions, including interpreters
    # without a default integer conversion limit.
    if len(token.lstrip("-")) > 128:
        raise ValueError
    return int(token)


def _reject_number(_):
    raise ValueError


def read_bytes(path: Path, role: str):
    """Check type before and after opening. Never read a whole unbounded file."""
    try:
        if (not isinstance(path, Path) or path.as_posix().startswith("//")
                or not stat.S_ISREG(path.lstat().st_mode)):
            raise AssessmentError("invalid_file", role)
        with path.open("rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise AssessmentError("invalid_file", role)
            raw = stream.read(MAX_BYTES + 1)
    except (OSError, ValueError, OverflowError):
        raise AssessmentError("unreadable", role) from None
    if len(raw) > MAX_BYTES:
        raise AssessmentError("too_large", role)
    return raw


def read_input(path: Path, role: str):
    return parse_input(read_bytes(path, role), role)


def parse_input(raw: bytes, role: str):
    """Apply the same byte and JSON rules to local files and browser-selected bytes."""
    if len(raw) > MAX_BYTES:
        raise AssessmentError("too_large", role)
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique,
                          parse_constant=_reject_number, parse_float=_reject_number,
                          parse_int=_integer)
    except (ValueError, RecursionError, OverflowError):
        raise AssessmentError("invalid_json", role) from None
    return data, digest(raw)


def _text(value):
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        value.encode("utf-8")
    except UnicodeError:
        return False
    return True


def validate(data, later, request: Request):
    """Validate all three windows before passing any data to the optimizer."""
    if not isinstance(request.profile, str) or request.profile not in PROFILES:
        raise AssessmentError("unknown_profile")
    max_fields, max_rows = PROFILES[request.profile]
    if request.max_weight is not None and (type(request.max_weight) is not int or
                                           not 0 <= request.max_weight < 10 ** 128):
        raise AssessmentError("weight_limit")
    if not isinstance(data, dict) or set(data) != {"signals", "train", "holdout"}:
        raise AssessmentError("dataset_shape")
    signals = data["signals"]
    if not isinstance(signals, dict) or not 1 <= len(signals) <= max_fields:
        raise AssessmentError("signal_count")
    for index, (name, spec) in enumerate(signals.items(), 1):
        if (not _text(name) or not isinstance(spec, list) or len(spec) != 2
                or not _text(spec[0]) or type(spec[1]) is not int or spec[1] <= 0):
            raise AssessmentError("signal_definition", f"signals[{index}]")

    windows = {"train": data["train"], "holdout": data["holdout"], "challenge": later}
    if not all(isinstance(rows, list) for rows in windows.values()):
        raise AssessmentError("window_shape")
    if sum(map(len, windows.values())) > max_rows:
        raise AssessmentError("row_limit")
    seen = set()
    for window, rows in windows.items():
        for i, row in enumerate(rows, 1):
            loc = f"{window}[{i}]"
            if not isinstance(row, list) or len(row) != 2 + len(signals):
                length = len(row) if isinstance(row, list) else 0
                raise AssessmentError("row_width", f"{loc} · expected {2+len(signals)} cells, found {length}")
            if not _text(row[0]) or not _text(row[1]):
                raise AssessmentError("identity_or_label", loc)
            if row[0] in seen:
                raise AssessmentError("duplicate_id", loc)
            seen.add(row[0])
            for j, value in enumerate(row[2:], 1):
                if type(value) is not int and not _text(value):
                    raise AssessmentError("invalid_reading", f"{loc}.reading[{j}]")
    if len({r[1] for r in data["train"]}) < 2:
        raise AssessmentError("training_labels")

    for name, keys in (("required", request.required), ("manual", request.manual)):
        if name == "manual" and keys is None:
            continue
        if (not isinstance(keys, tuple) or len(keys) > len(signals)
                or any(not isinstance(k, str) or k not in signals for k in keys)
                or len(set(keys)) != len(keys)):
            raise AssessmentError("invalid_selection", name)
    if request.manual is not None:
        if not request.manual or not set(request.required).issubset(request.manual):
            raise AssessmentError("empty_or_missing_lock", "manual")
