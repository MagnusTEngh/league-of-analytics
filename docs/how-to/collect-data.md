# Collect Data from the Riot API

Use the `collect` entry point to download match, timeline, and account data for every account configured in `.env`. Run from `python/` after `uv sync --all-groups`.

## Prerequisites

- A configured `.env`, see [Configure the repo with the CLI](configure.md): at minimum an API token (`set token`) and one account (`account add name#tag`)
- A valid Riot Games API key; personal keys expire and must be renewed regularly

## Collect data for all configured accounts

```bash
uv run collect
```

For each account in the `ACCOUNTS` list, it finds all matches for the account and downloads every API response that does not exist yet, skipping already collected files. Responses are saved as `.json.zst`, one file per response, in subfolders per endpoint under the `data_storage_path` folder from `.env`:

```text
league-of-analytics-data/
├── account/
├── match_v5/
└── timelines/
```

The command logs each saved file and failed request, and ends when the last account is processed.

If no accounts are configured, it exits with:

```text
No accounts configured. Add accounts with `league-of-analytics account add <name#tag>`.
```

If the API key is missing, it exits with an error asking for `RIOT_GAMES_API_KEY` in `.env`.
