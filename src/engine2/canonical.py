"""Deterministic JSON helpers for the frozen fixture's RFC 8785 safe subset."""

import hashlib
import json
from typing import Any


def canonical_json(value: Any) -> bytes:
    """Serialize JSON-compatible contract data deterministically as UTF-8.

    Engine 2 currently accepts only the fixture's safe subset: strings,
    booleans, integers, null, arrays, and string-keyed objects. Floats are
    rejected until a conforming RFC 8785 number implementation is selected.
    """
    _validate(value)
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def sha256_digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest().upper()


def _validate(value: Any) -> None:
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        raise ValueError("floating-point values are outside the Engine 2 safe subset")
    if isinstance(value, list):
        for item in value:
            _validate(item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError("contract object keys must be strings")
            _validate(item)
        return
    raise ValueError(f"unsupported contract value type: {type(value).__name__}")
