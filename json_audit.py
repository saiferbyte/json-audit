#!/usr/bin/env python3
"""
json-audit: A lightweight, zero-dependency CLI tool to validate JSON syntax,
detect duplicate keys, and flag null or empty fields across a directory.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List, Tuple


class DuplicateKeyError(ValueError):
    """Raised when duplicate keys are encountered in a JSON object."""


def _detect_duplicate_keys(pairs: List[Tuple[str, Any]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"Duplicate key found: '{key}'")
        result[key] = value
    return result


def _find_empty_fields(data: Any, path: str = "$") -> List[str]:
    issues = []
    if isinstance(data, dict):
        if not data:
            issues.append(f"{path} (empty object)")
        for k, v in data.items():
            issues.extend(_find_empty_fields(v, f"{path}.{k}"))
    elif isinstance(data, list):
        if not data:
            issues.append(f"{path} (empty list)")
        for idx, item in enumerate(data):
            issues.extend(_find_empty_fields(item, f"{path}[{idx}]"))
    elif data is None or (isinstance(data, str) and not data.strip()):
        issues.append(f"{path} (null or blank value)")
    return issues


def audit_file(filepath: Path, check_empty: bool = False) -> Tuple[bool, List[str]]:
    """Audits a single JSON file. Returns (is_valid, messages)."""
    messages = []
    try:
        raw = filepath.read_text(encoding="utf-8")
        data = json.loads(raw, object_pairs_hook=_detect_duplicate_keys)
    except DuplicateKeyError as exc:
        return False, [f"[FAIL] {filepath}: {exc}"]
    except json.JSONDecodeError as exc:
        return False, [f"[FAIL] {filepath}: Syntax error at line {exc.lineno}, col {exc.colno} ({exc.msg})"]
    except OSError as exc:
        return False, [f"[ERROR] {filepath}: Could not read file ({exc})"]

    if check_empty:
        empty_issues = _find_empty_fields(data)
        for issue in empty_issues:
            messages.append(f"[WARN] {filepath}: Empty/null field at {issue}")

    return True, messages


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="json-audit",
        description="Validate JSON files, catch duplicate keys, and flag empty fields.",
    )
    parser.add_argument("target", type=Path, help="Path to a JSON file or directory to scan recursively")
    parser.add_argument(
        "--strict-empty",
        action="store_true",
        help="Warn when null, blank string, or empty array/object values are found",
    )
    args = parser.parse_args()

    if not args.target.exists():
        print(f"Error: Target '{args.target}' does not exist.", file=sys.stderr)
        return 2

    files = [args.target] if args.target.is_file() else sorted(args.target.rglob("*.json"))
    if not files:
        print(f"No .json files found under '{args.target}'.")
        return 0

    has_errors = False
    for file_path in files:
        valid, msgs = audit_file(file_path, check_empty=args.strict_empty)
        if not valid:
            has_errors = True
        for msg in msgs:
            print(msg)

    status = "completed with errors" if has_errors else "passed"
    print(f"\nAudit {status}: {len(files)} file(s) scanned.")
    return 1 if has_errors else 0


if __name__ == "__main__":
    sys.exit(main())
