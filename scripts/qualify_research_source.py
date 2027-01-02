#!/usr/bin/env python3
"""Offline synthetic source-intake labels; never fetch or authorize a source."""
import argparse
import json
from datetime import datetime
from pathlib import Path


def aware_datetime(value):
    try:
        parsed = datetime.fromisoformat(value)
        return parsed if parsed.utcoffset() is not None else None
    except (TypeError, ValueError):
        return None


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def qualify(source):
    """Classify declared metadata, not actual access or validity."""
    if not isinstance(source, dict):
        return "hold"
    if source.get("access") in ("blocked", "restricted", "login_required"):
        return "stop_access"
    if source.get("scope") != "read_only" or source.get("access_reviewed") is not True:
        return "hold"
    access = source.get("access")
    method = source.get("method")
    permitted = {
        "public": ("official_api", "public_web", "approved_connector"),
        "authorized": ("approved_connector", "user_supplied"),
    }
    if not isinstance(access, str) or access not in permitted or method not in permitted[access]:
        return "hold"
    if source.get("retrieval") != "observed":
        return "missing_evidence"
    if not all(nonempty(source.get(key)) for key in ("title", "reference", "publisher", "observation")):
        return "hold"
    observed = aware_datetime(source.get("observed_at"))
    before = aware_datetime(source.get("window_end"))
    if observed is None or (source.get("window_end") is not None and before is None):
        return "hold"
    # When a historical information cutoff is declared, label evidence observed
    # after it rather than treating it as contemporaneous by default.
    if before is not None and observed > before:
        return "out_of_window"
    if source.get("coverage") not in ("full", "partial", "caption", "metadata"):
        return "hold"
    if source.get("source_type") not in ("primary", "secondary", "commentary", "user_excerpt"):
        return "hold"
    if (source.get("source_type") == "primary" and source.get("coverage") == "full"
            and method != "user_supplied" and source.get("conflict") is False):
        return "primary_review_candidate"
    return "context_only"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    args = parser.parse_args()
    data = json.loads(args.fixtures.read_text(encoding="utf-8"))
    if not isinstance(data, list) or any(
        not isinstance(row, dict) or row.get("synthetic") is not True for row in data
    ):
        parser.error("Only synthetic fixtures are supported")
    failed = False
    for row in data:
        result = qualify(row.get("source"))
        print(f'{row["fixture"]}: {result}')
        failed |= result != row["expected"]
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
