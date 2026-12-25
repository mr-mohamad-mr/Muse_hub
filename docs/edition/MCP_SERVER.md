# MCP server

`tools/mcp_server.py` serves this library to any MCP host (Claude Desktop, Cursor, VS Code, Muse-compatible clients) over stdio. It uses only the Python standard library.

```sh
python -B tools/mcp_server.py
```

Host configuration:

```json
{"mcpServers": {"muse-hub": {"command": "python", "args": ["-B", "tools/mcp_server.py"], "cwd": "/path/to/Muse_hub"}}}
```

## Tools

Each tool has its own JSON Schema with `additionalProperties: false`, answers with text and `structuredContent`, and is marked read-only.

| Tool | Input | Returns |
| --- | --- | --- |
| `hub_search` | `query`, optional `kind`, `category`, `role`, `limit` | Ranked skills, workflows, specialists and tool guides, with the file to read next |
| `hub_get_skill` | `skill_id`, optional `max_chars` | The skill's `SKILL.md` text |
| `hub_list_specialists` | none | The 15 specialist kits and their setup guides |
| `hub_catalog_overview` | none | Counts by kind and by category |
| `personal_skills_search` | `query`, optional `category`, `limit` | Ranked results from the personal skills index ([details](PERSONAL_SKILLS_INDEX.md)) |
| `core_rules` | none | [The core rules](CORE_RULES.md) |

## Failure behaviour

- Bad arguments return JSON-RPC error `-32602` with the field that failed.
- A missing skill, catalog or index returns a tool result with `isError: true` and the next step to take. The personal index answers `[needs data]` when it is not configured; it never returns invented records.
- Skill ids are matched against a strict pattern and resolved inside `collections/library/skills`, so path traversal is refused.

## Tests

`tests/test_mcp_server.py` drives a real stdio session (initialize, tools/list, tools/call) and checks schemas, errors and traversal refusal.

The executable, typed-tool approach was inspired by [Muse-Skill-Hub](https://github.com/wahyunuriman999/Muse-Skill-Hub). No code was taken from it (it is AGPL-3.0); see [NOTICE.md](NOTICE.md).
