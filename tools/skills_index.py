#!/usr/bin/env python3
"""Search Mamad Mirza's personal agent-skills index without copying it into this repo.

Muse Hub ships its own reviewed library (collections/library). Mamad keeps a much
larger personal index of agent skills elsewhere. This tool reads that index on
demand, so the two stay separate: nothing from the index is vendored here, and
skills that already exist in the index are reported instead of duplicated.

Sources, in order:
  1. --source PATH_OR_URL on the command line
  2. the MUSE_SKILLS_INDEX environment variable (a file path or an https URL)
  3. the local cache written by --refresh (~/.cache/muse-hub/skills-index.json)
  4. DEFAULT_URL, only when --refresh is given

Examples:
  python -B tools/skills_index.py --refresh stats
  python -B tools/skills_index.py search "mcp server testing" --limit 5
  python -B tools/skills_index.py overlap
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_URL = "https://raw.githubusercontent.com/mr-mohamad-mr/agent-skills-index/main/skills-index.json"
ENV_VAR = "MUSE_SKILLS_INDEX"
MAX_BYTES = 64_000_000
MAX_RECORDS = 200_000
REQUIRED_FIELDS = ("name", "description", "category", "source", "source_url", "installs")
STOP_WORDS = frozenset("a an and for the to with my me how do i in of on or using use".split())


class IndexError_(ValueError):
    """Raised when the index is missing, unreadable or malformed."""


def cache_path() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "muse-hub" / "skills-index.json"


def _words(value: str) -> list[str]:
    return [w for w in re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold())
            if w not in STOP_WORDS]


def normalize_name(value: str) -> str:
    return "-".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKC", value).casefold()))


def validate(document: object) -> list[dict]:
    """Return clean records or raise IndexError_ with a reason code."""
    if isinstance(document, dict):
        document = document.get("skills", document.get("records"))
    if not isinstance(document, list):
        raise IndexError_("INDEX_NOT_A_LIST")
    if len(document) > MAX_RECORDS:
        raise IndexError_("INDEX_TOO_LARGE")
    records = []
    for position, row in enumerate(document):
        if not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"].strip():
            raise IndexError_(f"INVALID_RECORD_AT_{position}")
        installs = row.get("installs") or 0
        if isinstance(installs, bool) or not isinstance(installs, int) or installs < 0:
            raise IndexError_(f"INVALID_INSTALLS_AT_{position}")
        records.append({
            "name": row["name"].strip(),
            "description": str(row.get("description") or ""),
            "category": str(row.get("category") or ""),
            "source": str(row.get("source") or ""),
            "source_url": str(row.get("source_url") or ""),
            "installs": installs,
        })
    return records


def _read_url(url: str) -> bytes:
    if not url.startswith("https://"):
        raise IndexError_("INDEX_URL_MUST_BE_HTTPS")
    request = urllib.request.Request(url, headers={"User-Agent": "muse-hub-skills-index/1"})
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310 - https only
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise IndexError_("INDEX_TOO_LARGE")
    return raw


def load(source: str | None = None, *, refresh: bool = False) -> list[dict]:
    """Load the index from an explicit source, the environment, the cache or the network."""
    source = source or os.environ.get(ENV_VAR)
    cache = cache_path()
    if source is None and refresh:
        source = DEFAULT_URL
    if source is None:
        if not cache.is_file():
            raise IndexError_("INDEX_NOT_AVAILABLE: run with --refresh, set MUSE_SKILLS_INDEX or pass --source")
        source = str(cache)
    try:
        if source.startswith(("https://", "http://")):
            raw = _read_url(source)
        else:
            path = Path(source)
            if path.stat().st_size > MAX_BYTES:
                raise IndexError_("INDEX_TOO_LARGE")
            raw = path.read_bytes()
        records = validate(json.loads(raw.decode("utf-8")))
    except IndexError_:
        raise
    except (OSError, ValueError, UnicodeError) as exc:
        raise IndexError_(f"INDEX_UNREADABLE: {type(exc).__name__}") from exc
    if refresh and source.startswith("https://"):
        cache.parent.mkdir(parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(dir=cache.parent, suffix=".tmp")
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
        os.replace(temp, cache)
    return records


def search(records: list[dict], query: str, *, category: str | None = None, limit: int = 10) -> list[dict]:
    """Rank records by query words in name (x3), category (x1) and description (x1), then installs."""
    terms = _words(query)
    if not terms:
        return []
    wanted = category.casefold() if category else None
    scored = []
    for row in records:
        if wanted and wanted not in row["category"].casefold():
            continue
        name = set(_words(row["name"].replace("-", " ")))
        cat = set(_words(row["category"]))
        desc = set(_words(row["description"]))
        score = sum(3 * (t in name) + (t in cat) + (t in desc) for t in terms)
        if score:
            scored.append((score, row["installs"], row["name"], row))
    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    return [dict(row, score=score) for score, _, _, row in scored[:max(1, min(limit, 100))]]


def categories(records: list[dict]) -> list[tuple[str, int]]:
    return sorted(Counter(r["category"] or "Uncategorized" for r in records).items(), key=lambda kv: (-kv[1], kv[0]))


def hub_skill_ids(root: Path = ROOT) -> set[str]:
    skills = root / "collections" / "library" / "skills"
    return {p.name for p in skills.iterdir() if (p / "SKILL.md").is_file()} if skills.is_dir() else set()


def overlap(records: list[dict], hub_ids: set[str]) -> dict:
    """Report hub skills whose normalized name already exists in the personal index."""
    by_name: dict[str, list[dict]] = {}
    for row in records:
        by_name.setdefault(normalize_name(row["name"]), []).append(row)
    shared = sorted(i for i in hub_ids if normalize_name(i) in by_name)
    return {
        "hub_skills": len(hub_ids),
        "index_records": len(records),
        "shared_names": len(shared),
        "examples": [{"hub_id": i, "index_sources": sorted({r["source"] for r in by_name[normalize_name(i)]})}
                     for i in shared[:25]],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", help="index file path or https URL")
    parser.add_argument("--refresh", action="store_true", help="download the index and update the local cache")
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search", help="rank skills for a task")
    s.add_argument("query")
    s.add_argument("--category")
    s.add_argument("--limit", type=int, default=10)
    sub.add_parser("stats", help="record count and top categories")
    sub.add_parser("categories", help="every category with its count")
    sub.add_parser("overlap", help="hub skills that already exist in the personal index")
    args = parser.parse_args(argv)
    try:
        records = load(args.source, refresh=args.refresh)
    except IndexError_ as exc:
        print(json.dumps({"status": "UNAVAILABLE", "reason": str(exc)}))
        return 2
    if args.command == "search":
        result = {"query": args.query, "results": search(records, args.query, category=args.category, limit=args.limit)}
    elif args.command == "stats":
        result = {"records": len(records), "top_categories": categories(records)[:10]}
    elif args.command == "categories":
        result = {"categories": categories(records)}
    else:
        result = overlap(records, hub_skill_ids())
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
