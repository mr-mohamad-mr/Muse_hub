# Personal skills index

Mamad Mirza keeps a separate index of about 9,000 agent skills, published at [mr-mohamad-mr/agent-skills-index](https://github.com/mr-mohamad-mr/agent-skills-index). This repository does not copy it. `tools/skills_index.py` reads it when asked, and reports which library skills already exist there, so nothing is maintained twice.

## Use it

```sh
python -B tools/skills_index.py --refresh stats          # download once into the local cache
python -B tools/skills_index.py search "mcp server tests" --limit 5
python -B tools/skills_index.py categories
python -B tools/skills_index.py overlap                  # library skills that the index already has
```

Choose the source in this order:

1. `--source PATH_OR_URL`
2. the `MUSE_SKILLS_INDEX` environment variable (a file path or an `https://` URL)
3. the cache written by `--refresh`, in your user cache folder under `muse-hub/skills-index.json`
4. the default URL, only with `--refresh`

Each record has `name`, `description`, `category`, `source`, `source_url` and `installs`. Malformed files are rejected with a reason code instead of being partly read.

## Rule against duplication

When a skill you need is already in the index, link to its `source_url` or search it with `personal_skills_search` over [MCP](MCP_SERVER.md). Add a skill to `collections/library` only when it is reviewed for this library and is not already in the index under the same name.
