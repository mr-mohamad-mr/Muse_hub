#!/usr/bin/env python3
"""Generate docs/edition/CATALOG.md: the library by category, with counts and entry points.

The page is derived from hub/site/downloads.json, so it never drifts from the
website catalog. Use --check in CI to fail when it is stale.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "edition" / "CATALOG.md"
KIND_ORDER = ("skill", "workflow", "specialist", "tool-guide")
KIND_LABEL = {"skill": "Skills", "workflow": "Workflows", "specialist": "Specialists", "tool-guide": "Tool guides"}


def slug(category: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-")


def render(downloads: dict, root: Path = ROOT) -> str:
    items = downloads["items"]
    per_category: dict[str, Counter] = defaultdict(Counter)
    top: dict[str, list[dict]] = defaultdict(list)
    for item in items:
        per_category[item["category"]][item["kind"]] += 1
        if item["kind"] == "skill":
            if item.get("entry") and (root / "collections" / "library" / item["entry"]).is_file():
                top[item["category"]].append(item)
    totals = Counter(item["kind"] for item in items)
    lines = [
        "# Library catalog",
        "",
        "Generated from `hub/site/downloads.json` by `tools/catalog_index.py`. Do not edit by hand.",
        "",
        " · ".join(f"**{totals[k]:,}** {KIND_LABEL[k].lower()}" for k in KIND_ORDER),
        "",
        "## Find something fast",
        "",
        "```sh",
        'python -B tools/discover.py search "sql query"          # this library',
        'python -B tools/skills_index.py search "sql query"      # the personal index (not vendored)',
        "python -B tools/mcp_server.py                            # the same search over MCP",
        "```",
        "",
        "## Browse by category",
        "",
        "| Category | " + " | ".join(KIND_LABEL[k] for k in KIND_ORDER) + " | Start here |",
        "| --- | " + " | ".join("---:" for _ in KIND_ORDER) + " | --- |",
    ]
    for category in sorted(per_category):
        counts = per_category[category]
        first = root / "collections" / "library" / "subjects" / f"{slug(category)}-001.md"
        start = (f"[Skill pages](../../collections/library/subjects/{slug(category)}-001.md)"
                 if first.is_file() else "")
        lines.append(f"| {category} | " + " | ".join(f"{counts[k]:,}" for k in KIND_ORDER) + f" | {start} |")
    lines += ["", "## A first look in each category", "",
              "The first five skills of each category in alphabetical order. Use search for anything specific.", ""]
    for category in sorted(top):
        sample = sorted(top[category], key=lambda i: i["title"].casefold())[:5]
        lines.append(f"- **{category}:** " + ", ".join(
            f"[{i['title']}](../../collections/library/{i['entry']})" for i in sample))
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when the page is stale")
    args = parser.parse_args()
    downloads = json.loads((ROOT / "hub" / "site" / "downloads.json").read_text(encoding="utf-8"))
    text = render(downloads)
    if args.check:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.is_file() else ""
        print("CATALOG_CURRENT" if current == text else "CATALOG_STALE")
        return 0 if current == text else 1
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(text, encoding="utf-8", newline="\n")
    print("CATALOG_WRITTEN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
