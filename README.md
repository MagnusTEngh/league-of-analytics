# league-of-analytics

Gather League of Legends data from the Riot Games API and present a data science dashboard, published as a web app.

The goal is to create a simple data storage to build analytical apps on.

## Documentation

- [Documentation index](https://magnustengh.github.io/league-of-analytics/user-guide/)
- [Architecture Overview](https://magnustengh.github.io/league-of-analytics/user-guide/architecture/overview.html)
- [Development Guide](https://magnustengh.github.io/league-of-analytics/user-guide/development/)

## Prek

This project uses [Prek](https://github.com/prek/prek) for pre-commit hooks. Each hook can be run individually and set as required independently in GitHub workflows.

## Nix

Prek hooks:

- **nixfmt**: Formats Nix files
- **statix**: Lints Nix files for common issues
- **deadnix**: Checks for dead code in Nix files

Nix is used for providing the development environment.

## Python

All Python lives in `python/`. Run `uv sync --all-groups` there first.

Prek hooks:

- **ty**: Type checking with ty
- **pytest**: Runs Python tests
- **ruff**: Lints Python files
- **ruff-format**: Formats Python files
