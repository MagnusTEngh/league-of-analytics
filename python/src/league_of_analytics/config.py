"""Shared configuration for data storage and database paths."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DEFAULT_STORAGE_PATH = "../league-of-analytics-data"

REPO_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = REPO_ROOT / "league.duckdb"


def get_storage_path() -> Path:
    """Get the raw data storage path from `.env`, with the recommended default."""
    return Path(os.getenv("data_storage_path", DEFAULT_STORAGE_PATH))
