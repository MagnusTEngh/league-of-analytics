"""Shared configuration for data storage and database paths."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Relative storage paths are resolved from the repository root, so this default
# is a folder next to the repository.
DEFAULT_STORAGE_PATH = "../league-of-analytics-data"

REPO_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = REPO_ROOT / "league.duckdb"


def get_storage_path() -> Path:
    """Get the raw data storage path from `.env`, with the recommended default.

    The result does not depend on which folder a command is run from.
    """
    storage_path = os.getenv("data_storage_path") or DEFAULT_STORAGE_PATH
    # Joining with an absolute path gives that absolute path unchanged.
    return (REPO_ROOT / storage_path).resolve()
