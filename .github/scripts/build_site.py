#!/usr/bin/env python3
"""Generate Jekyll listing pages from project.yaml metadata.

Writes plain ASCII Markdown to:
  - index.md           (root: all projects, anchors per bucket)
  - <bucket>/index.md  (per-bucket listing)

These files are gitignored and produced at CI build time. Source README
files are never modified.

Run from the repo root:
    python3 .github/scripts/build_site.py
"""
from __future__ import annotations

import pathlib
import sys
from collections import defaultdict
from typing import Any

try:
    import yaml
except ImportError:
    sys.stderr.write("PyYAML is required: pip install pyyaml\n")
    sys.exit(2)

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
GITHUB_REPO = "https://github.com/Open-Cascade-SAS/OCCT-Samples"
BUCKETS = [
    ("applications", "Applications"),
    ("libraries", "Libraries"),
    ("wrappers", "Wrappers"),
    ("examples", "Examples"),
]


def collect() -> dict[str, list[dict[str, Any]]]:
    by_bucket: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for bucket, _ in BUCKETS:
        bucket_dir = REPO / bucket
        if not bucket_dir.is_dir():
            continue
        for yaml_path in sorted(bucket_dir.rglob("project.yaml")):
            data = yaml.safe_load(yaml_path.read_text())
            data["_path"] = yaml_path.parent.relative_to(REPO).as_posix()
            data["_category"] = yaml_path.parent.parent.name
            by_bucket[bucket].append(data)
    return by_bucket


def project_row(p: dict[str, Any], link_base: str) -> str:
    href = p["_path"]
    if link_base and href.startswith(link_base + "/"):
        href = href[len(link_base) + 1:]
    name = f"[{p['name']}]({href}/)"
    repo = p.get("repository") or p.get("homepage") or ""
    repo_cell = f"[link]({repo})" if repo else ""
    license_ = p.get("license", "")
    status = p.get("status", "")
    tagline = (p.get("tagline") or "").replace("|", "\\|")
    return f"| {name} | {tagline} | `{license_}` | {status} | {repo_cell} |"


def render_table(projects: list[dict[str, Any]], link_base: str) -> list[str]:
    lines = [
        "| Project | Tagline | License | Status | Repo |",
        "| --- | --- | --- | --- | --- |",
    ]
    lines.extend(project_row(p, link_base) for p in projects)
    return lines


def write_root(by_bucket: dict[str, list[dict[str, Any]]]) -> None:
    total = sum(len(v) for v in by_bucket.values())
    populated = [(slug, title) for slug, title in BUCKETS if by_bucket.get(slug)]

    out: list[str] = []
    out.append(
        f"{total} projects across applications, libraries, wrappers, and examples."
    )
    out.append("")
    out.append(
        " | ".join(f"[{title}](#{slug})" for slug, title in populated)
    )
    out.append("")
    out.append(
        f"Scope, governance, and legal notes: [README on GitHub]({GITHUB_REPO}#readme). "
        f"How to add a project: [CONTRIBUTING on GitHub]({GITHUB_REPO}/blob/main/CONTRIBUTING.md)."
    )
    out.append("")

    for slug, title in BUCKETS:
        projects = by_bucket.get(slug, [])
        out.append(f"## {title}")
        out.append("")
        if not projects:
            out.append("No entries yet.")
            out.append("")
            continue
        by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for p in projects:
            by_cat[p["_category"]].append(p)
        for cat in sorted(by_cat):
            out.append(f"### {cat}")
            out.append("")
            out.extend(render_table(by_cat[cat], link_base=""))
            out.append("")

    (REPO / "index.md").write_text("\n".join(out).rstrip() + "\n")


def write_bucket(slug: str, title: str, projects: list[dict[str, Any]]) -> None:
    out: list[str] = []
    out.append("---")
    out.append(f"title: {title}")
    out.append("---")
    out.append("")
    out.append("[Back to registry](../)")
    out.append("")
    if not projects:
        out.append("No entries yet.")
        (REPO / slug / "index.md").write_text("\n".join(out).rstrip() + "\n")
        return

    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for p in projects:
        by_cat[p["_category"]].append(p)
    for cat in sorted(by_cat):
        out.append(f"## {cat}")
        out.append("")
        out.extend(render_table(by_cat[cat], link_base=slug))
        out.append("")

    (REPO / slug / "index.md").write_text("\n".join(out).rstrip() + "\n")


def main() -> int:
    by_bucket = collect()
    write_root(by_bucket)
    for slug, title in BUCKETS:
        write_bucket(slug, title, by_bucket.get(slug, []))
    total = sum(len(v) for v in by_bucket.values())
    print(f"Built site listings: 1 root + {len(BUCKETS)} bucket pages, {total} entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
