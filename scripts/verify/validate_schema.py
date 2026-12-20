#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
validate_schema.py
Strict JSON Schema validator for metrics.json and provenance.json.
Uses `jsonschema` when available; falls back to an exact built-in Draft-07
subset validator (type, required, minimum, exclusiveMinimum, maximum, minLength)
so CI and local unit tests both fail loudly with zero extra dependencies.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List

try:
    import jsonschema  # type: ignore
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False


def _type_matches(value: Any, expected: str) -> bool:
    if expected == "null":
        return value is None
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "string":
        return isinstance(value, str)
    if expected == "array":
        return isinstance(value, list)
    if expected == "object":
        return isinstance(value, dict)
    return True


def _validate_subset(data: Any, schema: dict, path: str = "$") -> List[str]:
    errors: List[str] = []
    expected_type = schema.get("type")
    if expected_type is not None:
        allowed = expected_type if isinstance(expected_type, list) else [expected_type]
        if not any(_type_matches(data, t) for t in allowed):
            errors.append(f"{path}: expected type {allowed}, got {type(data).__name__} ({data!r})")
            return errors

    if data is None:
        return errors

    if isinstance(data, str) and "minLength" in schema and len(data) < schema["minLength"]:
        errors.append(f"{path}: string length {len(data)} < minLength {schema['minLength']}")

    if isinstance(data, (int, float)) and not isinstance(data, bool):
        if "minimum" in schema and data < schema["minimum"]:
            errors.append(f"{path}: value {data} < minimum {schema['minimum']}")
        if "exclusiveMinimum" in schema and data <= schema["exclusiveMinimum"]:
            errors.append(f"{path}: value {data} <= exclusiveMinimum {schema['exclusiveMinimum']}")
        if "maximum" in schema and data > schema["maximum"]:
            errors.append(f"{path}: value {data} > maximum {schema['maximum']}")

    if isinstance(data, dict):
        for req in schema.get("required", []):
            if req not in data:
                errors.append(f"{path}: missing required key '{req}'")
        for key, subschema in schema.get("properties", {}).items():
            if key in data:
                errors.extend(_validate_subset(data[key], subschema, f"{path}.{key}"))

    return errors


def validate_object(data: Any, schema: dict) -> List[str]:
    if HAS_JSONSCHEMA:
        validator = jsonschema.Draft7Validator(schema)
        return [f"{list(err.absolute_path)}: {err.message}" for err in sorted(validator.iter_errors(data), key=str)]
    return _validate_subset(data, schema)


def validate_file(json_path: Path, schema_path: Path) -> List[str]:
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{json_path}: invalid JSON ({exc})"]
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return validate_object(data, schema)


def main() -> None:
    ap = argparse.ArgumentParser(description="Validate metrics or provenance JSON against schema.")
    ap.add_argument("--schema", type=Path, required=True)
    ap.add_argument("files", nargs="+", type=Path)
    args = ap.parse_args()

    failed = False
    for fp in args.files:
        errs = validate_file(fp, args.schema)
        if errs:
            failed = True
            print(f"[FAIL] {fp} failed schema validation ({args.schema.name}):", file=sys.stderr)
            for e in errs:
                print(f"  - {e}", file=sys.stderr)
        else:
            print(f"[OK] {fp} matches {args.schema.name}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
