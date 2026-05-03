#!/usr/bin/env python3
"""Validate every project.yaml against SCHEMA.md and _taxonomy.yaml.

Run from the repo root:
    python3 .github/scripts/validate_registry.py

Exits non-zero on any validation error and prints a per-entry report.
"""
from __future__ import annotations

import datetime as _dt
import pathlib
import sys
from typing import Any

try:
    import yaml
except ImportError:
    sys.stderr.write("PyYAML is required: pip install pyyaml\n")
    sys.exit(2)

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
BUCKETS = {
    "applications": "application",
    "libraries": "library",
    "wrappers": "wrapper",
    "examples": "example",
}
REQUIRED = [
    "name", "slug", "type", "category", "tagline", "description",
    "software-type", "license", "homepage", "industries", "scopes",
    "languages", "platforms", "status", "source", "added",
]
OPTIONAL = {"repository", "documentation", "logo"}
URL_FIELDS = {"homepage", "repository", "documentation"}
LIST_FIELDS = {"industries", "scopes", "languages", "platforms"}


def load_taxonomy() -> dict[str, set[str]]:
    data = yaml.safe_load((REPO / "_taxonomy.yaml").read_text())
    return {
        "software-types": set(data["software-types"]),
        "industries": set(data["industries"]),
        "scopes": set(data["scopes"]),
        "platforms": set(data["platforms"]),
        "statuses": set(data["statuses"]),
        "sources": set(data["sources"]),
    }


def validate_entry(path: pathlib.Path, bucket: str, taxonomy: dict[str, set[str]]) -> list[str]:
    errors: list[str] = []
    try:
        data: Any = yaml.safe_load(path.read_text())
    except yaml.YAMLError as e:
        return [f"YAML parse error: {e}"]
    if not isinstance(data, dict):
        return ["top-level YAML is not a mapping"]

    for field in REQUIRED:
        if field not in data:
            errors.append(f"missing required field: {field}")
        elif data[field] in (None, "", []):
            errors.append(f"empty required field: {field}")

    expected_type = BUCKETS[bucket]
    if data.get("type") != expected_type:
        errors.append(f"type={data.get('type')!r} but bucket implies {expected_type!r}")

    folder_slug = path.parent.name
    if data.get("slug") != folder_slug:
        errors.append(f"slug={data.get('slug')!r} does not match folder name {folder_slug!r}")

    if (cat := data.get("category")) and cat != path.parent.parent.name:
        errors.append(f"category={cat!r} does not match parent folder {path.parent.parent.name!r}")

    if (st := data.get("software-type")) and st not in taxonomy["software-types"]:
        errors.append(f"software-type={st!r} not in _taxonomy.yaml")
    if (status := data.get("status")) and status not in taxonomy["statuses"]:
        errors.append(f"status={status!r} not in _taxonomy.yaml")
    if (src := data.get("source")) and src not in taxonomy["sources"]:
        errors.append(f"source={src!r} not in _taxonomy.yaml")

    for field, key in [("industries", "industries"), ("scopes", "scopes"), ("platforms", "platforms")]:
        values = data.get(field) or []
        if not isinstance(values, list):
            errors.append(f"{field} must be a list, got {type(values).__name__}")
            continue
        for v in values:
            if v not in taxonomy[key]:
                errors.append(f"{field}: {v!r} not in _taxonomy.yaml")

    for field in LIST_FIELDS:
        v = data.get(field)
        if v is not None and not isinstance(v, list):
            errors.append(f"{field} must be a list")

    for field in URL_FIELDS:
        v = data.get(field)
        if v is None:
            continue
        if not isinstance(v, str) or not (v.startswith("http://") or v.startswith("https://")):
            errors.append(f"{field} must be an http(s) URL, got {v!r}")

    if (tagline := data.get("tagline")) and isinstance(tagline, str) and len(tagline) > 120:
        errors.append(f"tagline exceeds 120 chars ({len(tagline)})")

    added = data.get("added")
    if isinstance(added, _dt.date):
        pass
    elif isinstance(added, str):
        try:
            _dt.date.fromisoformat(added)
        except ValueError:
            errors.append(f"added={added!r} is not ISO YYYY-MM-DD")
    elif added is not None:
        errors.append(f"added must be a date string, got {type(added).__name__}")

    unknown = set(data.keys()) - set(REQUIRED) - OPTIONAL
    if unknown:
        errors.append(f"unknown fields: {sorted(unknown)}")

    readme = path.parent / "README.md"
    if not readme.exists():
        errors.append("missing companion README.md")

    if (logo := data.get("logo")) and not (path.parent / logo).exists():
        errors.append(f"logo file not found: {logo}")

    return errors


def main() -> int:
    taxonomy = load_taxonomy()
    failures: dict[str, list[str]] = {}
    count = 0
    for bucket in BUCKETS:
        bucket_dir = REPO / bucket
        if not bucket_dir.is_dir():
            continue
        for project_file in bucket_dir.rglob("project.yaml"):
            count += 1
            rel = project_file.relative_to(REPO)
            errs = validate_entry(project_file, bucket, taxonomy)
            if errs:
                failures[str(rel)] = errs

    if failures:
        for path, errs in failures.items():
            print(f"\n{path}")
            for e in errs:
                print(f"  - {e}")
        print(f"\n{len(failures)} of {count} entries have errors.")
        return 1

    print(f"OK: {count} entries validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
