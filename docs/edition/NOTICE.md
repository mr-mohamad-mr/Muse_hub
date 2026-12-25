# Notice and credits

## Origin

This repository started from the [Atlas-Agents-Hub/muse-hub](https://github.com/Atlas-Agents-Hub/muse-hub) template, version 1.6.2, released under the MIT License by the Muse AI Agent Presets contributors. Their copyright notice is kept in [LICENSE](../../LICENSE). Changes since then are copyright (c) 2026 Mamad Mirza and are released under the same MIT License. LICENSE itself is left byte-for-byte unchanged because the specialist source kits pin its hash.

The repository has no runtime or build dependency on the template: links, scripts and workflows point to this repository.

Third-party skills in `collections/library/skills` keep their own `LICENSE.txt` and `NOTICE.txt` files.

## Ideas borrowed, with credit

| Project | License | What was borrowed | How |
| --- | --- | --- | --- |
| [ikrimabaskoro/muse-mega-skill](https://github.com/ikrimabaskoro/muse-mega-skill) | MIT | Five anti-slop tests, saturated looks, rubric before build, review against an external signal | Rewritten in [CORE_RULES.md](CORE_RULES.md); no files copied |
| [wahyunuriman999/Muse-Skill-Hub](https://github.com/wahyunuriman999/Muse-Skill-Hub) | AGPL-3.0 | Executable skills behind typed MCP tools, honest stubs, structured errors | Idea only; [the MCP server](MCP_SERVER.md) is written from scratch |
| [aicodedecode/awesome-muse-skills](https://github.com/aicodedecode/awesome-muse-skills) | MIT | Category-first catalog with counts and a single search entry point | Idea only; [CATALOG.md](CATALOG.md) is generated from this library's own data |
