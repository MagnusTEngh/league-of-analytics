# Build the Database

Use the `build-db` entry point to build the DuckDB database from the collected files. Run from `python/` after `uv sync --all-groups`.

## Prerequisites

- Collected data files, see [Collect data from the Riot API](collect-data.md)

## Build the database

```bash
uv run build-db
```

Rebuilds `league.duckdb` in the repository root from all `.json.zst` files under the `data_storage_path` folder, overwriting the existing database. There is one table per endpoint: `matches`, `timelines`, and `accounts`, each with the parsed id, region, and the response JSON.

Expected output:

```text
  Loaded 10 matches
  Loaded 10 timelines
  Loaded 3 accounts
Database written to .../league-of-analytics/league.duckdb
```

followed by a column description and the first row of each table. With no collected data the tables are created empty and `Loaded` lines are omitted.

The database file is ignored by git. Rebuild it after collecting new data; the app reads it read-only.
