# What this edition adds

Muse Hub here is maintained by Mamad Mirza. On top of the library, specialists and Spaces, it adds:

- [Core rules](CORE_RULES.md): a rubric before building, five anti-slop tests, saturated looks to avoid, honesty labels and review against an external signal.
- [MCP server](MCP_SERVER.md): the library as six typed, read-only tools for any MCP host.
- [Personal skills index](PERSONAL_SKILLS_INDEX.md): search a separate index of about 9,000 skills without copying it here.
- [Catalog](CATALOG.md): every category with counts and a place to start, generated from the library data.
- [Notice and credits](NOTICE.md): where this came from and whose ideas it uses.

## Maintenance commands

```sh
python -B tools/catalog_index.py            # rebuild CATALOG.md after the library changes
python -B scripts/refresh_site_integrity.py # after editing a file under hub/site
python -B scripts/check_public.py --refresh-manifest   # after any reviewed source change
```

Continuous integration runs the same checks with `--check`.
