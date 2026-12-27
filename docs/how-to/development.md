# Development

This guide explains how to use the different components of this template, plus the conventions specific to this project.

## Project Conventions

- Keep code simple and readable; prefer clarity over cleverness
- Keep responses and explanations brief
- Use type hints and short docstrings, matching existing style
- Python is managed with `uv`; the dev environment is managed with Nix
- Never commit API keys, anything under `data/`, or the `league.duckdb` database file
- Don't add dependencies without saying why

## Getting Started

1. Clone the repo
2. Create a `.env` file with the setup CLI: `uv run league-of-analytics init` from `python/` (see [Configure the repo with the CLI](configure.md)). The `data_storage_path` value points to the raw API response storage; the recommended default is a `league-of-analytics-data` folder next to the `league-of-analytics` repo folder
3. Enter the repository with a terminal and run `nix develop`, and install the python environment using `uv sync --all-groups` from `python/`
4. Collect data with `uv run collect` from `python/` (see [Collect data from the Riot API](collect-data.md))
5. Build the database with `uv run build-db` from `python/` (see [Build the database](build-database.md)). This writes `league.duckdb` to the repository root

## Common Commands

| Process | Command |
|---|---|
| Create `.env` with defaults | `uv run league-of-analytics init` |
| Collect json files from api | `uv run collect` |
| Build database | `uv run build-db` |
| Run streamlit locally | `uv run --project python streamlit run python/src/league_of_analytics/app/main.py` |
| Run streamlit in Docker | |

Run commands from `python/`, except streamlit: run it from the repository root, otherwise the theme in `.streamlit/config.toml` is not loaded.

## Setup CLI

The `league-of-analytics` command configures the app without editing `.env` by hand. It creates the `.env` file with sane defaults, sets the API token and storage path, and manages the accounts list. See [Configure the repo with the CLI](configure.md) for every command with expected outcomes.

The full template with comments lives in `.env.example`.

## Python Development

All Python lives in `python/`. Run `uv sync --all-groups` there first.

### Running Tests

Run all tests with coverage:

```bash
cd python
uv run pytest
```

### Code Quality

- **Linting**: `cd python && uv run ruff check .`
- **Formatting**: `cd python && uv run ruff format .`

See [Coverage](../reference/coverage.md) for the threshold and reports.

## Nix Development

Enter the Nix development shell:

```bash
nix develop
```

This provides all the tools and dependencies defined in `flake.nix`.

Nix tools:

- **Format**: `nix fmt`
- **Lint**: `nix run nixpkgs/statix -- check`
- **Dead code check**: `nix run nixpkgs/deadnix -- .`

## Git Configuration

The template includes:

- `.gitattributes` for file handling and line endings
- `.gitmessage` for commit message template

These files are automatically included when you initialize a git repository.

## Agent Scaffolding

### Skills

Skills are not bundled with this project. Install them when needed:

With npx ([skills.sh](https://skills.sh)):

```bash
npx skills@latest add mattpocock/skills -a <agent>
```

- Omit `-a <agent>` to choose agents interactively
- When the installer asks which skills to take, include `setup-matt-pocock-skills`
- Run `/setup-matt-pocock-skills` once after installing to configure the issue tracker, triage labels, and domain docs
- Update installed skills with `npx skills update`

With gh (manual install from GitHub):

```bash
gh repo clone mattpocock/skills /tmp/mattpocock-skills
mkdir -p .agents/skills
cp -r /tmp/mattpocock-skills/.agents/skills/<skill-name> .agents/skills/
```

- List available skills: `gh api repos/mattpocock/skills/contents/.agents/skills --jq '.[].name'`
- Copy only the skills you need; each skill is a self-contained folder with a `SKILL.md`
- Update by re-copying the skill folder from the upstream repo

Skills are installed to `.agents/skills/` and configured via `AGENTS.md`.

### Task Tracking

This project can use [bd (beads)](https://github.com/beads/beads) for issue tracking. To use it, install beads first:

```bash
pip install beads
```

Then use these commands:

- `bd ready` lists unblocked work
- `bd show <id>` shows details
- `bd update <id> --claim` claims a task
- `bd create "Title" -p <priority>` files new work
- `bd close <id> "reason"` finishes a task
- `bd remember "insight"` stores project memory

## Documentation

The docs are built with [Zensical](https://zensical.org/) and organized by [Diataxis](https://diataxis.fr/). Preview the site locally:

```bash
uvx zensical serve
```

Build the site to `site/`:

```bash
uvx zensical build --clean
```

With Python, Zensical is pinned in the Python dev group, so Renovate keeps it up to date. The coverage table and the API pages include generated fragments from `.generated/`, so generate them before serving or building:

```bash
cd python
uv run pytest
mkdir -p ../.generated
uv run coverage report --format=markdown --fail-under=0 > ../.generated/coverage-python.md
uv run python scripts/gen_api_python.py
cd ..
uv --project python run --all-groups zensical serve
```

Generate the Nix API fragment from the repository root (requires Nix):

```bash
mkdir -p .generated
nix run nixpkgs#nixdoc -- --file flake.nix --category "" --description "" --prefix "" --anchor-prefix "" > .generated/api-nix.md
```

Follow [Documentation Rules](../reference/documentation-rules.md) before adding or changing docs.
