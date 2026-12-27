"""Build and open the DuckDB database made from the stored API responses."""

import json
import re
from pathlib import Path

import duckdb
import zstandard as zstd

from league_of_analytics.config import DB_PATH, get_storage_path

# File names are {region}_{id}.json.zst, where id is a match ID or a PUUID
FILENAME_RE = re.compile(r"^(?P<region>[a-z]+)_(?P<id>[A-Za-z0-9_-]+)\.json\.zst$")


def list_compressed_files(subdir: str) -> list[Path]:
    """List all .json.zst files in a subfolder of the storage path."""
    return sorted((get_storage_path() / subdir).glob("*.json.zst"))


def read_compressed_json(path: Path) -> dict | None:
    """Read a .json.zst file, or return None if it can't be read."""
    try:
        return json.loads(zstd.decompress(path.read_bytes()))
    except (OSError, ValueError, zstd.ZstdError) as error:
        print(f"Error reading {path}: {error}")
        return None


def _load_table(
    con: duckdb.DuckDBPyConnection, table: str, id_column: str, subdir: str
) -> None:
    """Create a table with one row per file in an endpoint's folder.

    Args:
        con: Open database connection
        table: Name of the table to create
        id_column: Name of the column for the ID in the file name
        subdir: Folder with the files, under the storage path
    """
    con.execute(f"""
        CREATE OR REPLACE TABLE {table} (
            {id_column} VARCHAR PRIMARY KEY,
            region VARCHAR,
            data JSON
        )
    """)

    loaded = 0
    for path in list_compressed_files(subdir):
        filename = FILENAME_RE.match(path.name)
        if not filename:
            print(f"  Skipping unrecognised file name: {path}")
            continue

        data = read_compressed_json(path)
        if data is None:
            continue

        con.execute(
            f"INSERT INTO {table} VALUES (?, ?, ?)",
            [filename["id"], filename["region"], json.dumps(data)],
        )
        loaded += 1

    if loaded:
        print(f"  Loaded {loaded} {table}")


def make_duckdb(db_path: str = str(DB_PATH)) -> str:
    """Build (or rebuild) the database, with one table per endpoint.

    Args:
        db_path: Path to the duckdb database file

    Returns:
        Path to the duckdb database file
    """
    with duckdb.connect(db_path) as con:
        _load_table(con, "matches", id_column="match_id", subdir="match_v5")
        _load_table(con, "timelines", id_column="match_id", subdir="timelines")
        _load_table(con, "accounts", id_column="puuid", subdir="account")

    print(f"Database written to {db_path}")
    return db_path


def get_connection(db_path: str = str(DB_PATH)) -> duckdb.DuckDBPyConnection:
    """Get a read-only connection to the database.

    Use it in a `with` block, so the connection is closed afterwards.
    """
    return duckdb.connect(db_path, read_only=True)


def check_db(db_path: str = str(DB_PATH)) -> None:
    """Print the row count and columns of every table in the database."""
    with get_connection(db_path) as con:
        for (table,) in con.execute("SHOW TABLES").fetchall():
            (row_count,) = con.execute(f"SELECT COUNT(*) FROM {table}").fetchall()[0]
            print(f"\nTable: {table} ({row_count} rows)")
            for name, column_type, *_ in con.execute(f"DESCRIBE {table}").fetchall():
                print(f"  {name}: {column_type}")


def build() -> None:
    """Build the database from collected files and print a summary of it."""
    make_duckdb()
    check_db()


if __name__ == "__main__":
    build()
