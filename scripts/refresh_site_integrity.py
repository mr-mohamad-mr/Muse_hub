"""Refresh hub/site/INTEGRITY.json byte counts and SHA-256 digests.

Run after editing any file listed in the overlay inventory. The set of files is
kept exactly as recorded; adding or removing a site file stays a reviewed change.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "hub/site/INTEGRITY.json"


def refreshed(document: dict, site: Path) -> dict:
    files = {}
    for name in document["files"]:
        content = (site / name).read_bytes()
        files[name] = {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    return {**document, "files": files}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when the inventory is stale")
    args = parser.parse_args()
    raw = INVENTORY.read_text(encoding="utf-8")
    current = json.loads(raw)
    new = refreshed(current, INVENTORY.parent)
    text = json.dumps(new, indent=2) + "\n"
    if args.check:
        if text != raw:
            print("SITE_INTEGRITY_STALE")
            return 1
        print("SITE_INTEGRITY_CURRENT")
        return 0
    INVENTORY.write_text(text, encoding="utf-8", newline="\n")
    print("SITE_INTEGRITY_REFRESHED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
