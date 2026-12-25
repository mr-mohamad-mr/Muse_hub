#!/usr/bin/env python3
"""Muse Hub as a local MCP server (stdio, JSON-RPC 2.0, standard library only).

Every tool is read-only, typed with a JSON Schema (no free-form params blob) and
answers with both text and structuredContent. Failures come back as tool errors
with a reason and a next step, never as invented data.

Run:   python -B tools/mcp_server.py
Client config (for example Claude Desktop, Cursor or any MCP host):
  {"command": "python", "args": ["-B", "tools/mcp_server.py"], "cwd": "<checkout>"}
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import skills_index  # noqa: E402

SERVER_INFO = {"name": "muse-hub", "title": "Muse Hub (Mamad Mirza edition)", "version": "1.7.0"}
SUPPORTED_PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
SKILL_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{0,99}$")
KINDS = ("skill", "workflow", "specialist", "tool-guide")
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}


class ToolError(Exception):
    """A tool failure the client should show to the model, with a next step."""


def _limit(default: int, maximum: int) -> dict:
    return {"type": "integer", "minimum": 1, "maximum": maximum, "default": default,
            "description": f"How many results to return (1-{maximum})."}


TOOLS = [
    {"name": "hub_search",
     "title": "Search the Muse Hub library",
     "description": "Find skills, workflows, specialist kits and tool guides in this repository by task words. "
                    "Returns id, kind, title, category, roles and the file to read next.",
     "inputSchema": {"type": "object", "additionalProperties": False, "required": ["query"], "properties": {
         "query": {"type": "string", "minLength": 2, "maxLength": 200, "description": "Task words, e.g. 'sql query tuning'."},
         "kind": {"type": "string", "enum": list(KINDS), "description": "Only this resource kind."},
         "category": {"type": "string", "maxLength": 80, "description": "Only this category, e.g. 'Data & AI'."},
         "role": {"type": "string", "maxLength": 80, "description": "Only resources for this specialist id."},
         "limit": _limit(10, 50)}}},
    {"name": "hub_get_skill",
     "title": "Read one library skill",
     "description": "Return the SKILL.md text of a library skill by id (as returned by hub_search).",
     "inputSchema": {"type": "object", "additionalProperties": False, "required": ["skill_id"], "properties": {
         "skill_id": {"type": "string", "pattern": SKILL_ID.pattern, "description": "Skill id, e.g. 'dotnet-core-expert'."},
         "max_chars": {"type": "integer", "minimum": 500, "maximum": 100000, "default": 20000,
                       "description": "Truncate longer files to this many characters."}}}},
    {"name": "hub_list_specialists",
     "title": "List the 15 specialists",
     "description": "Return every specialist kit with its id, title, description and setup guide.",
     "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}}},
    {"name": "hub_catalog_overview",
     "title": "Catalog overview",
     "description": "Counts by kind and by category, so a client can offer category browsing.",
     "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}}},
    {"name": "personal_skills_search",
     "title": "Search Mamad's personal skills index",
     "description": "Rank skills from the separate personal agent-skills index (not vendored here). "
                    "Needs MUSE_SKILLS_INDEX or a cache made by 'tools/skills_index.py --refresh'.",
     "inputSchema": {"type": "object", "additionalProperties": False, "required": ["query"], "properties": {
         "query": {"type": "string", "minLength": 2, "maxLength": 200, "description": "Task words."},
         "category": {"type": "string", "maxLength": 120, "description": "Only categories containing this text."},
         "limit": _limit(10, 50)}}},
    {"name": "core_rules",
     "title": "Core quality rules",
     "description": "Return the edition's core rules: five anti-slop tests, saturated looks, honesty labels, "
                    "rubric before build and review against an external signal.",
     "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}}},
]
for _tool in TOOLS:
    _tool["annotations"] = dict(READ_ONLY, openWorldHint=_tool["name"] == "personal_skills_search")
TOOL_BY_NAME = {t["name"]: t for t in TOOLS}


def check_arguments(schema: dict, arguments: object) -> dict:
    """Validate the subset of JSON Schema the tools use; raise ValueError with a clear message."""
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be an object")
    props = schema.get("properties", {})
    unknown = sorted(set(arguments) - set(props))
    if unknown and schema.get("additionalProperties") is False:
        raise ValueError(f"unknown argument(s): {', '.join(unknown)}")
    for name in schema.get("required", []):
        if name not in arguments:
            raise ValueError(f"missing required argument: {name}")
    clean = {}
    for name, spec in props.items():
        if name not in arguments:
            if "default" in spec:
                clean[name] = spec["default"]
            continue
        value = arguments[name]
        if spec["type"] == "string":
            if not isinstance(value, str):
                raise ValueError(f"{name} must be a string")
            if len(value) < spec.get("minLength", 0) or len(value) > spec.get("maxLength", 10**6):
                raise ValueError(f"{name} length is out of range")
            if "enum" in spec and value not in spec["enum"]:
                raise ValueError(f"{name} must be one of: {', '.join(spec['enum'])}")
            if "pattern" in spec and not re.fullmatch(spec["pattern"], value):
                raise ValueError(f"{name} has an invalid format")
        elif spec["type"] == "integer":
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{name} must be an integer")
            if value < spec.get("minimum", -10**9) or value > spec.get("maximum", 10**9):
                raise ValueError(f"{name} is out of range")
        clean[name] = value
    return clean


class Hub:
    """Read-only access to the repository data the tools serve."""

    def __init__(self, root: Path = ROOT):
        self.root = root
        self._downloads = None

    @property
    def downloads(self) -> dict:
        if self._downloads is None:
            path = self.root / "hub" / "site" / "downloads.json"
            try:
                self._downloads = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                raise ToolError("Library catalog hub/site/downloads.json is missing or invalid; "
                                "run scripts/render_downloads.py.") from exc
        return self._downloads

    def search(self, query: str, kind=None, category=None, role=None, limit=10) -> dict:
        terms = skills_index._words(query)
        if not terms:
            raise ToolError("The query has no searchable words; use task words such as 'sql tuning'.")
        rows = []
        for item in self.downloads["items"]:
            if kind and item.get("kind") != kind:
                continue
            if category and item.get("category", "").casefold() != category.casefold():
                continue
            if role and role not in item.get("roles", []):
                continue
            title = set(skills_index._words(item.get("title", "") + " " + item.get("id", "").replace("-", " ")))
            body = set(skills_index._words(" ".join(str(item.get(k, "")) for k in ("description", "keywords", "category"))))
            score = sum(3 * (t in title) + (t in body) for t in terms)
            if score:
                rows.append((score, item["id"], item))
        rows.sort(key=lambda r: (-r[0], r[1]))
        results = []
        for score, _, item in rows[:limit]:
            entry = item.get("entry")
            read = f"collections/library/{entry}" if entry and item.get("kind") == "skill" else item.get("guide_url")
            results.append({"id": item["id"], "kind": item["kind"], "title": item.get("title", ""),
                            "category": item.get("category", ""), "roles": item.get("roles", []),
                            "description": item.get("description", ""), "read": read, "score": score})
        return {"query": query, "total_matches": len(rows), "results": results}

    def get_skill(self, skill_id: str, max_chars: int = 20000) -> dict:
        base = (self.root / "collections" / "library" / "skills").resolve()
        path = (base / skill_id / "SKILL.md").resolve()
        if not path.is_relative_to(base) or not path.is_file():
            raise ToolError(f"No library skill named '{skill_id}'. Use hub_search to find a valid id.")
        text = path.read_text(encoding="utf-8")
        return {"skill_id": skill_id, "path": path.relative_to(self.root.resolve()).as_posix(),
                "truncated": len(text) > max_chars, "chars": len(text), "text": text[:max_chars]}

    def specialists(self) -> dict:
        rows = [{"id": i["id"], "title": i.get("title", ""), "description": i.get("description", ""),
                 "category": i.get("category", ""), "setup": f"presets/{i['id']}/INSTALL.md"}
                for i in self.downloads["items"] if i.get("kind") == "specialist"]
        return {"count": len(rows), "specialists": rows}

    def overview(self) -> dict:
        by_category: dict[str, dict[str, int]] = {}
        for item in self.downloads["items"]:
            bucket = by_category.setdefault(item.get("category") or "Uncategorized", {})
            bucket[item["kind"]] = bucket.get(item["kind"], 0) + 1
        return {"counts": self.downloads.get("counts", {}), "categories": by_category}

    def personal_search(self, query: str, category=None, limit=10) -> dict:
        try:
            records = skills_index.load()
        except skills_index.IndexError_ as exc:
            raise ToolError(f"[needs data] Personal skills index unavailable ({exc}). "
                            "Set MUSE_SKILLS_INDEX to the index file or run "
                            "'python -B tools/skills_index.py --refresh stats'.") from exc
        results = skills_index.search(records, query, category=category, limit=limit)
        return {"query": query, "index_records": len(records), "results": results}

    def core_rules(self) -> dict:
        path = self.root / "docs" / "edition" / "CORE_RULES.md"
        try:
            return {"path": "docs/edition/CORE_RULES.md", "text": path.read_text(encoding="utf-8")}
        except OSError as exc:
            raise ToolError("docs/edition/CORE_RULES.md is missing from this checkout.") from exc

    def call(self, name: str, args: dict) -> dict:
        if name == "hub_search":
            return self.search(**args)
        if name == "hub_get_skill":
            return self.get_skill(**args)
        if name == "hub_list_specialists":
            return self.specialists()
        if name == "hub_catalog_overview":
            return self.overview()
        if name == "personal_skills_search":
            return self.personal_search(**args)
        if name == "core_rules":
            return self.core_rules()
        raise ToolError(f"Unknown tool {name}")


def _error(id_, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": message}}


def handle(message: object, hub: Hub) -> dict | None:
    """Answer one JSON-RPC message; notifications return None."""
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
        return _error(message.get("id") if isinstance(message, dict) else None, -32600, "Invalid Request")
    method, id_, params = message["method"], message.get("id"), message.get("params") or {}
    if "id" not in message:
        return None  # notifications such as notifications/initialized need no answer
    if method == "initialize":
        asked = params.get("protocolVersion") if isinstance(params, dict) else None
        version = asked if asked in SUPPORTED_PROTOCOLS else SUPPORTED_PROTOCOLS[0]
        return {"jsonrpc": "2.0", "id": id_, "result": {
            "protocolVersion": version, "serverInfo": SERVER_INFO,
            "capabilities": {"tools": {"listChanged": False}},
            "instructions": "Read-only Muse Hub library. Start with hub_search, then hub_get_skill."}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": id_, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": id_, "result": {"tools": TOOLS}}
    if method == "tools/call":
        if not isinstance(params, dict) or params.get("name") not in TOOL_BY_NAME:
            return _error(id_, -32602, f"Unknown tool: {params.get('name') if isinstance(params, dict) else None}")
        tool = TOOL_BY_NAME[params["name"]]
        try:
            args = check_arguments(tool["inputSchema"], params.get("arguments"))
        except ValueError as exc:
            return _error(id_, -32602, f"Invalid arguments for {tool['name']}: {exc}")
        try:
            data = hub.call(tool["name"], args)
            return {"jsonrpc": "2.0", "id": id_, "result": {
                "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                "structuredContent": data, "isError": False}}
        except ToolError as exc:
            return {"jsonrpc": "2.0", "id": id_, "result": {
                "content": [{"type": "text", "text": str(exc)}], "isError": True}}
    return _error(id_, -32601, f"Method not found: {method}")


def serve(stdin=None, stdout=None, hub: Hub | None = None) -> None:
    stdin = stdin or sys.stdin.buffer
    stdout = stdout or sys.stdout.buffer
    hub = hub or Hub()
    for raw in stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            message = json.loads(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            reply = _error(None, -32700, "Parse error")
        else:
            reply = handle(message, hub)
        if reply is not None:
            stdout.write(json.dumps(reply, ensure_ascii=False).encode("utf-8") + b"\n")
            stdout.flush()


if __name__ == "__main__":
    serve()
