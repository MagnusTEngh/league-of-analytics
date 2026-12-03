# league-of-analytics

Goal: gather League of Legends data from the Riot Games API and present a data science dashboard, published as a web app.

## Sources of truth

Read before starting any task:

- `docs/00_index.qmd`: documentation index
- `README.md` and `architecture.md`: project overview and architecture notes

**Do not edit `README.md` or `architecture.md` directly.** No direct commits, no pushes to the main branch.

If you think one needs a change, open a pull request containing only that change, with a short description of what and why. A human reviews and merges it. Never bundle these edits into a PR with code changes.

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

## Task tracking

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

## Skills

Skills are not bundled with this project. Install them when needed:

### npx ([skills.sh](https://skills.sh))

```bash
npx skills@latest add mattpocock/skills -a <agent>
```

- Omit `-a <agent>` to choose agents interactively
- When the installer asks which skills to take, include `setup-matt-pocock-skills`
- Run `/setup-matt-pocock-skills` once after installing to configure the issue tracker, triage labels, and domain docs
- Update installed skills with `npx skills update`

### gh (manual install from GitHub)

```bash
gh repo clone mattpocock/skills /tmp/mattpocock-skills
mkdir -p .agents/skills
cp -r /tmp/mattpocock-skills/.agents/skills/<skill-name> .agents/skills/
```

- List available skills: `gh api repos/mattpocock/skills/contents/.agents/skills --jq '.[].name'`
- Copy only the skills you need; each skill is a self-contained folder with a `SKILL.md`
- Update by re-copying the skill folder from the upstream repo

## Rules

- Follow .gitmessage when making commits
- Follow `docs/01_rules.qmd` when changing docs/ content
