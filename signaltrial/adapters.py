"""Read-only incident projections. No discovery, source writes or implicit field mapping."""
from bisect import bisect_right
import csv
from decimal import Decimal, InvalidOperation
from io import StringIO
import json
from pathlib import Path
import re

from .contracts import (MAX_BYTES, PROFILES, AssessmentError, Request, _integer,
                        _reject_number, _text, _unique, digest, parse_input, validate)

_WINDOWS = ("train", "holdout", "challenge")
_INT = re.compile(r"-?(?:0|[1-9][0-9]{0,127})")
_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]{1,3})?")


def _check(condition, code="mapping_schema", location=""):
    if not condition:
        raise AssessmentError(code, location)


def _number(value):
    token = str(value)
    if len(token) > 128 or not _NUMBER.fullmatch(token):
        raise ValueError
    return Decimal(token)


def _mapping(raw, profile):
    obj, fingerprint = parse_input(raw, "mapping")
    _check(isinstance(obj, dict) and set(obj) == {"version", "id", "label", "window", "signals"})
    _check(type(obj["version"]) is int and obj["version"] == 1)
    _check(profile in PROFILES, "unknown_profile")
    specs = obj["signals"]
    _check(isinstance(specs, list) and 1 <= len(specs) <= PROFILES[profile][0], "signal_count")
    columns = [obj["id"], obj["label"], obj["window"]]
    fields = {}
    for i, spec in enumerate(specs, 1):
        loc = f"mapping.signals[{i}]"
        needed = {"column", "name", "group", "weight", "type"}
        _check(isinstance(spec, dict) and needed <= spec.keys()
               and not (spec.keys() - needed - {"cuts", "required"}), location=loc)
        _check(all(_text(spec[k]) for k in ("name", "group", "column"))
               and spec["name"] not in fields and type(spec["weight"]) is int
               and spec["weight"] > 0 and type(spec.get("required", False)) is bool
               and spec["type"] in ("text", "integer", "bucket"), location=loc)
        if spec["type"] == "bucket":
            cuts = spec.get("cuts")
            _check(isinstance(cuts, list) and 1 <= len(cuts) <= 32
                   and all(isinstance(v, str) for v in cuts), location=loc)
            try:
                limits = [_number(x) for x in cuts]
            except (ValueError, InvalidOperation):
                raise AssessmentError("mapping_schema", loc) from None
            _check(limits == sorted(set(limits)), location=loc)
        else:
            _check("cuts" not in spec, location=loc)
        fields[spec["name"]] = [spec["group"], spec["weight"]]
        columns.append(spec["column"])
    _check(all(_text(k) and len(k) <= 128 for k in columns) and len(set(columns)) == len(columns))
    return fields, columns, specs, fingerprint


def _csv(raw, columns):
    try:
        rows = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        header = next(rows, [])
        _check(len(header) == len(columns) and set(header) == set(columns), "column_mismatch")
        positions = [header.index(k) for k in columns]
        for index, row in enumerate(rows, 1):
            _check(len(row) == len(header), "column_mismatch", f"record[{index}]")
            yield [row[i] for i in positions]
    except (UnicodeError, csv.Error):
        raise AssessmentError("invalid_csv") from None


def _attribute(value):
    _check(isinstance(value, dict) and len(value) == 1, "otlp_value")
    kind, raw = next(iter(value.items()))
    if kind == "stringValue" and isinstance(raw, str):
        return raw
    if kind == "intValue" and type(raw) in (int, str) and _INT.fullmatch(str(raw)):
        n = int(raw)
        _check(-(1 << 63) <= n < (1 << 63), "otlp_value")
        return n
    if kind == "doubleValue" and type(raw) in (Decimal, int):
        return Decimal(raw)
    raise AssessmentError("otlp_value")


def _items(obj, key):
    _check(isinstance(obj, dict) and isinstance(obj.get(key), list) and obj[key], "otlp_shape")
    return obj[key]


def _otlp(raw, columns):
    # Each physical line contains an OTLP ExportLogsServiceRequest.
    try:
        for line in StringIO(raw.decode("utf-8-sig"), newline=None):
            request = json.loads(line, object_pairs_hook=_unique, parse_constant=_reject_number,
                                 parse_int=_integer, parse_float=_number)
            _check(isinstance(request, dict) and set(request) == {"resourceLogs"}, "otlp_shape")
            for resource in _items(request, "resourceLogs"):
                for scope in _items(resource, "scopeLogs"):
                    for record in _items(scope, "logRecords"):
                        attrs = {}
                        _check(isinstance(record, dict) and "body" not in record
                               and not record.get("droppedAttributesCount"), "otlp_shape")
                        for attr in _items(record, "attributes"):
                            _check(isinstance(attr, dict) and set(attr) == {"key", "value"}
                                   and _text(attr["key"]) and attr["key"] not in attrs,
                                   "column_mismatch")
                            attrs[attr["key"]] = _attribute(attr["value"])
                        _check(set(attrs) == set(columns), "column_mismatch")
                        yield [attrs[k] for k in columns]
    except (ValueError, InvalidOperation, OverflowError, RecursionError, UnicodeError):
        raise AssessmentError("otlp_shape") from None


def _convert(value, spec, limits, source):
    if spec["type"] == "text":
        if _text(value):
            return value
    elif spec["type"] == "integer":
        if type(value) is int or (source == "csv" and _INT.fullmatch(value)):
            return int(value)
    elif source == "csv" or type(value) in (int, Decimal):
        return bisect_right(limits, _number(value))
    raise ValueError


def import_export(source, raw, mapping, profile="standard"):
    """Return native structures, original input hashes and the ordered field declarations."""
    _check(source in ("csv", "otlp"), "source_format")
    _check(len(raw) <= MAX_BYTES and len(mapping) <= MAX_BYTES, "too_large")
    fields, columns, specs, mapping_hash = _mapping(mapping, profile)
    limits = [[_number(x) for x in s.get("cuts", [])] for s in specs]
    reader = _csv if source == "csv" else _otlp
    windows = {w: [] for w in _WINDOWS}
    for number, (alias, label, split, *values) in enumerate(reader(raw, columns), 1):
        _check(number <= PROFILES[profile][1], "row_limit")
        _check(split in _WINDOWS, "window_name", f"record[{number}]")
        row = [alias, label]
        for i, (value, spec) in enumerate(zip(values, specs)):
            try:
                row.append(_convert(value, spec, limits[i], source))
            except (ValueError, InvalidOperation):
                raise AssessmentError("mapping_value", f"record[{number}].signal[{i+1}]") from None
        windows[split].append(row)
    later = windows.pop("challenge")
    data = dict(signals=fields, **windows)
    validate(data, later, Request(Path("."), profile=profile))
    return data, later, [digest(raw), mapping_hash], specs
