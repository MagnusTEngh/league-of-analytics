# league-of-analytics

Goal: gather League of Legends data from the Riot Games API and present a data science dashboard, published as a web app.

## Sources of truth

Read before starting any task:

- `docs/00_index.qmd`: documentation index
- `docs/architecture/00_overview.qmd`: architecture overview and data flow

Follow `docs/01_rules.qmd` when changing docs/ content, and keep docs in sync with code changes.

## Task Tracking

This project can use [bd (beads)](https://github.com/beads/beads) for issue tracking. See the [Development Guide](docs/development/00_index.qmd) for installation and commands.

## Skills

Skills are not bundled with this project. See the [Development Guide](docs/development/00_index.qmd) for installation instructions.

## Context

- Before starting a task, check `docs/00_index.qmd` for relevant project documentation
- When navigating docs/ always check a folder's index file first (e.g., `00_index.qmd`) to find which files are relevant

- Consult additional documentation selectively, focusing only on information relevant to the current task
- Prefer existing documentation over assumptions when determining project conventions, architecture, and workflows
- If documentation is missing, outdated, or inconsistent with the codebase, take note and update it when appropriate
- If a change introduces a significant architectural decision, propose a new ADR

## Conventions

- Keep code simple and readable; prefer clarity over cleverness.
- Keep responses and explanations brief.
- Python, managed with `uv`.
- Dev environment managed with nix.
- Type hints and short docstrings, matching existing style.

## Don'ts

- Never commit API keys or anything under `data/`.
- Don't change the architecture.
- Don't add dependencies without saying why.

## Rules

- Follow `docs/01_rules.qmd` when changing docs/ content

- Follow .gitmessage when making commits
