# Architecture Overview

## Purpose

Gather League of Legends data from the Riot Games API and present a data science dashboard, published as a web app.

## Architecture

```text
league-of-analytics/
└── python/
    └── src/
        ├── sample_data/          # contains sample data for endpoints
        │   ├── match_v5/
        │   └── timelines/
        └── league_of_analytics/
            ├── app/              # contains the webapp(s)
            ├── database/         # everything before app
            └── api/              # API related code
```

### Data collection

Using these APIs:

- [Riot Games API](https://developer.riotgames.com/apis)
- datadragon

There should be one class called `RequestHandler` at `api/main.py`. It will be responsible for rate limiting and running requests for each endpoint and storing the data. The storage path is read from `data_storage_path` in `.env`.

It will have a method that takes a summonername#tag as input, that finds all existing data per endpoint, sets `self.current_account` and then runs the requests necessary for gathering all missing data for the account.

Each endpoint is its own method with a shared request method which handles errors and such.

Note: list of match ids is not saved as it is just temporarily used for finding matches, not of analytical interest.

API responses are saved as they are received in the `.json.zst` format.

1 file per API response, organized in sub folders according to the api endpoint it was retrieved from.

File names are `{region}_{id}.json.zst`. Where id is either match_id, account-tag or similar.

### Database and storage

Raw API responses are stored outside the repository, by default in a `league-of-analytics-data` folder next to the `league-of-analytics` repo folder. Both live as subfolders in the same parent folder. The location is set with `data_storage_path` in `.env` (default: `../league-of-analytics-data`, relative to the repository root).

A function concats files into a duckdb file, over writing if it already exists. The duckdb file is `league.duckdb` in the repository root and is ignored by git.

Each endpoint gets its own table. The content of json files should be a VARIANT type.

The database will be a duckdb file on disk and used with read only.

Queries should be done using duckdb Python API.

Frequently used queries such as filtering to only match ids where a specific account participated should be made as reusable functions. These are placed under `database/utils/`.

There should be a `storage_tools.py` with functions to copy, move, split or consolidate file storages.

It should be possible to split by selecting only matches where a certain account was present.

It should have functions for copying local files to a shared central file storage or object storage.

There also needs to be functions for compressing all json files and adding it to an endpoint folder, or decompressing a folder to regular json files.

### File sizes

| File type | 1 file (kB) | 1,000 files (mB) |
| --- | --- | --- |
| Match_v5 | 10kB | 10mB |
| Timelines | 50-90kB | 50-90MiB |

Notes:

- Uncompressed files are larger by about 5-10x the space required.
- Size of timelines files vary be game lenght.

### Apps

Common pages should include:

- Home: Key stats such as amount of games played by queue and in total, winrates, games over time by patch and some fun stats like a high scores collection including highest amount of kills, deaths, assists, wards placed, dodged skillshots and missing pings.
- Champions: An overview of which Champions the player favors and a selector to pick a specific one for detailed stats. Selecting a champion should among other things show their splash art.
- Specific game viewer: just show all data associated with a selected match id.

Queries for this information should be functions that can be reused between apps. These are stored in `app/queries/` and can be grouped in the same file when it makes logical sense.

The Streamlit app should use pages and have a sidebar for selecting the account(s) to look at data for and navigation between pages.

### CLI tool

Common tool for the repo. Provides access to several commands:

- Modify `.env`
  - Create `.env` with sane defaults
  - Set storage path
  - Set token
  - Add account
  - Remove account
- API
  - Collect data, defaults to all configured accounts

## Technology Stack

| Area | Technology | Purpose |
|------|------------|---------|
| Language | Python 3.14 (uv) | Runtime and package management |
| Dashboard | Streamlit | Web app pages |
| Storage | DuckDB | Local analytical database |
| Data source | Riot Games API / datadragon | League of Legends data |
| Dev environment | Nix | Reproducible development shell |
| Documentation | Zensical (Diataxis) | Project documentation site |
