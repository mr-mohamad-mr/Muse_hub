# Muse Hub

<img src="hub/site/muse-mark.png" width="88" height="88" alt="Muse Hub logo">

An open-source toolkit for Meta's Muse AI, maintained by [Mamad Mirza](https://github.com/mr-mohamad-mr). Set up a specialist, search the library over MCP, or build on a Space.

Choose from **15 independent assistants**, each with Main and **three subchats**. Add **5,200+ skills**, **nearly 400 workflows**, **50+ tool guides**, **550+ task starters**, and **273 connectors**.

**[Browse Space templates](docs/spaces/README.md)** · **[Choose an assistant](docs/DOWNLOAD_A_SPECIALIST.md)** · **[Download v1.6.2](https://github.com/mr-mohamad-mr/Muse_hub/releases/tag/v1.6.2)** · **[Visit Muse Hub](https://mr-mohamad-mr.github.io/Muse_hub/)** · [Get started](docs/GETTING_STARTED.md)

## What this edition adds

[Core rules](docs/edition/CORE_RULES.md) (anti-slop tests) · [MCP server](docs/edition/MCP_SERVER.md) with six typed tools · [Personal skills index](docs/edition/PERSONAL_SKILLS_INDEX.md) (about 9,000 skills, not copied) · [Catalog](docs/edition/CATALOG.md).

## Build from a Space template

- **[Muse Planner](examples/gtd_space)** brings projects, next actions, routines, notes, and calendars together, with backup and restore.
- **[Muse Task Board](examples/task_board)** moves cards through To do, In progress, and Done. Edit and reorder cards, undo a removal, and import or export board data.
- **[Daily Desk](docs/spaces/DAILY_DESK.md)** keeps daily tasks and notes together, with saved progress and a backup you can restore.

[See the Space templates and setup guides](docs/spaces/README.md).

## Start with what you want to do

- **[Organize your day](docs/journeys/ORGANIZE_YOUR_DAY.md):** ready-to-copy reminder, calendar and goal worksheets, a Personal Companion, and a place for your notes.
- **[Build and automate](docs/journeys/BUILD_AND_AUTOMATE.md):** an engineering specialist, terminal tools, HTML accessibility checks, browser testing, and a review handoff.
- **[Create something](docs/journeys/CREATE_SOMETHING.md):** turn a concept into images, animation, video, or interactive scenes with Creative Studio. Build storyboards, plan shots, and keep the look consistent.

## Choose your assistant

1. [Choose a specialist](docs/DOWNLOAD_A_SPECIALIST.md) for your task and download its ZIP.
2. Extract it into its own folder and give Muse the included `START_HERE.md`, or attach the ZIP with your current task.
3. Follow the guide to configure a separate Muse assistant, add its Main instructions and three subchats, and try the first task.

Each kit includes role-specific skills, workflows, and examples. [Setup and saved data](docs/INSTALL_AND_PERSISTENCE.md) covers customization and updates.

## The 15 specialists

<details>
<summary><strong>Build and automate</strong> — 4 specialists</summary>

- [Software Engineer](presets/software-engineer/INSTALL.md) — Build apps, design APIs, debug, refactor, test and release software.
- [Data Engineering & Database Architect](presets/data-engineering-architect/INSTALL.md) — Design databases, build pipelines, analyze SQL and manage data quality.
- [Automation Engineer](presets/automation-engineer/INSTALL.md) — Connect steps into repeatable workflows, manage permissions, and recover interrupted work.
- [Infrastructure & Reliability Engineer](presets/infrastructure-reliability-engineer/INSTALL.md) — Deploy infrastructure, improve reliability, investigate incidents and plan recovery.

</details>
<details>
<summary><strong>Research and review</strong> — 4 specialists</summary>

- [Research Evaluator](presets/research-evaluator/INSTALL.md) — Compare research claims against original sources and numerical evidence.
- [Claims Adjudicator](presets/claims-adjudicator/INSTALL.md) — Check competing claims and document the basis of a verdict.
- [Adversarial Verifier](presets/adversarial-verifier/INSTALL.md) — Test failure cases, find security weaknesses, and check that fixes hold up.
- [Reverse Engineering & Security Researcher](presets/reverse-engineering-researcher/INSTALL.md) — Analyze software, protocols and application behavior in authorized projects.

</details>
<details>
<summary><strong>Create and learn</strong> — 4 specialists</summary>

- [Creative Studio](presets/creative-studio/INSTALL.md) — Develop visual worlds, images, animation, video, and interactive scenes from concept and storyboards through production review.
- [Product & Interface Designer](presets/product-interface-designer/INSTALL.md) — Design and review user journeys, interfaces, states, and accessibility.
- [Model Builder](presets/model-builder/INSTALL.md) — Build AI applications, design datasets, plan training and evaluate models.
- [Learning Coach](presets/learning-coach/INSTALL.md) — Create lessons, flashcards, practice sessions and adaptive study plans.

</details>
<details>
<summary><strong>Life and planning</strong> — 3 specialists</summary>

- [Personal Companion](presets/personal-companion/INSTALL.md) — Organize tasks, notes, preferences, and routines privately.
- [Garden Companion](presets/garden-companion/INSTALL.md) — Track plants, observations, seasons, and care.
- [Coordinator](presets/coordinator/INSTALL.md) — Plan complex goals, coordinate specialists and carry projects through delivery.

</details>

## Put your assistant to work

- **[Tools for each specialist](docs/collection/SPECIALIST_LIBRARY.md):** included methods, workflows and recommended plugins.
- **[50+ tool guides](docs/tools/README.md):** setup and practical recipes for research, automation, design, software and data tools.
- **[Skills and workflows](docs/SKILLS.md):** find methods for research, data analysis, design reviews and project handoffs.
- **[Task starters](collections/muse-starters-v1/CATALOG.md):** 558 focused configurations; bring your own brief and files.
- **[Engineering](docs/WORKFLOWS.md#engineering-reproduce-repair-review):** reproduce a failure, repair it, run regression checks and review.
- **[Family Link](docs/FAMILY_LINK.md):** link two Muse personal assistants through a connection you configure; each keeps its own notes and preferences.
- **[Companion Home](docs/COMPANION_HOME.md):** room notes, the Studio and an Arcade break.
- **[Connectors](docs/connectors/README.md):** setup instructions for 273 services, with the account and permissions each needs.

See [specialists by task](docs/handbook/specialists-by-task.md) or the [included tools](docs/CAPABILITIES.md).

## Use Muse from your terminal

The [terminal guide](docs/TERMINAL.md) covers chatting with your personal Muse through `muse-cli`, working with side chats, and running the included Python tools on Windows, macOS, and Linux.

For the toolkit commands below, use Python 3.12+ and Git:

```sh
git clone https://github.com/mr-mohamad-mr/Muse_hub.git
cd Muse_hub
python -B quickstart.py --role personal-companion --to "$HOME/my-assistant-kit"
python -B tools/muse_collection.py demo data-engineer
```

For more tools and exports, see the [developer quickstart](docs/GITHUB_QUICKSTART.md).

## Find and build your own pack

Search the catalog from your toolkit checkout:

```sh
python -B tools/discover.py search "sql query"
```

Filter by specialist, preview with `plan`, then `build` a ZIP with its skills, workflows and files. [Find and build guide](docs/collection/FIND_AND_BUILD.md).

## Explore Muse Hub

The site and [downloads](https://mr-mohamad-mr.github.io/Muse_hub/downloads.html) open locally from `hub/site`. Site, release and ZIP links go live once published here; until then, build kits locally.

[Current release](https://github.com/mr-mohamad-mr/Muse_hub/releases/latest) · [Checksums](docs/RELEASES.md) · [Docs](docs/README.md) · [AI-agent discovery index](llms.txt) · [Security](SECURITY.md) · [MIT license](LICENSE) · [Credits](docs/edition/NOTICE.md)

Built on the Atlas-Agents-Hub/muse-hub template v1.6.2 (MIT); its notice is kept in [LICENSE](LICENSE).
