# Configure the Repo with the CLI

Use the `league-of-analytics` command to set up and change the app configuration without editing `.env` by hand. Run all commands from `python/` after installing the environment with `uv sync --all-groups`.

Arguments are verified by the CLI: keys are limited to the known configuration values, and accounts must use the `name#tag` form.

## Create the configuration

```bash
uv run league-of-analytics init
```

This creates a `.env` file at the repository root with default values:

```text
Created .../league-of-analytics/.env with default values.
Next steps:
  league-of-analytics set token <riot-api-key>
  league-of-analytics account add <name#tag>
```

| Key | Default | Meaning |
|---|---|---|
| `RIOT_GAMES_API_KEY` | (empty) | Key for the [Riot Games API](https://developer.riotgames.com/apis) |
| `data_storage_path` | `../league-of-analytics-data` | Folder for raw API responses, next to the repo |
| `ACCOUNTS` | (empty) | Comma-separated accounts on `name#tag` form |

If `.env` already exists, it is left unchanged:

```text
.env already exists at .../league-of-analytics/.env, leaving it unchanged.
```

Running `league-of-analytics` without a command does the same as `init`.

## Set the API token

```bash
uv run league-of-analytics set token <riot-api-key>
```

```text
Set RIOT_GAMES_API_KEY in .../league-of-analytics/.env.
```

## Set the storage path

```bash
uv run league-of-analytics set storage_path <path>
```

```text
Set data_storage_path in .../league-of-analytics/.env.
```

The path may be absolute or relative to the repository root. The folder is created when data is first collected.

## Add and remove accounts

```bash
uv run league-of-analytics account add player1#euw
uv run league-of-analytics account add player2#na
uv run league-of-analytics account remove player1#euw
```

```text
ACCOUNTS is now: player1#euw
ACCOUNTS is now: player1#euw,player2#na
ACCOUNTS is now: player2#na
```

Names with spaces must be quoted: `account add "Hide on bush#KR1"`.

Adding an account that is already configured or removing one that is not leaves the list unchanged with a note. Riot IDs that do not match `name#tag` are rejected:

```text
Invalid value for 'riot_id': Invalid Riot ID 'player1', expected name#tag
```

## Check the result

Inspect the `.env` file directly, or run `uv run league-of-analytics --help` for command help. See `.env.example` for the full template with comments.
