# league-of-analytics

Goal: gather League of Legends data from the Riot Games API and present a data science dashboard, published as a web app.

## Sources of truth

Read before starting any task:

- `docs/index.md`: documentation index
- `docs/explanation/architecture.md`: architecture overview and data flow

Follow `docs/reference/documentation-rules.md` when changing docs/ content, and keep docs in sync with code changes.

## Task Tracking

This project can use [bd (beads)](https://github.com/beads/beads) for issue tracking. See [Agent Scaffolding](docs/how-to/development.md) for installation and commands.

## Skills

Skills are not bundled with this project. See [Agent Scaffolding](docs/how-to/development.md) for installation instructions.

## Context

- Before starting a task, read `docs/index.md` first: it maps the docs structure (tutorials, how-to, reference, explanation) and where things live
- When navigating docs/ always check a folder's `index.md` first to find which files are relevant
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

- Never commit API keys, anything under `data/`, or the `league.duckdb` database file.
- Don't change the architecture.
- Don't add dependencies without saying why.

## Rules

- Follow `docs/reference/documentation-rules.md` when changing docs/ content
- Follow .gitmessage when making commits
