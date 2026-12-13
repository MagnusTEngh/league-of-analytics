"""Shared fixtures for the test suite."""

import json
from pathlib import Path

import pytest
import zstandard as zstd


def compress(data: dict) -> bytes:
    """Compress a dict as a .json.zst file body."""
    return zstd.ZstdCompressor(level=1).compress(json.dumps(data).encode())


def match_data(queue_id: int, version: str, creation: int, p1: dict, p2: dict) -> dict:
    """Build a match response with two participants."""
    return {
        "info": {
            "queueId": queue_id,
            "gameVersion": version,
            "gameCreation": creation,
            "participants": [p1, p2],
        }
    }


P1_DEFAULT = {
    "puuid": "p1",
    "championId": "103",
    "win": True,
    "kills": 5,
    "deaths": 2,
    "assists": 10,
    "wardsPlaced": 12,
}

P2_DEFAULT = {
    "puuid": "p2",
    "championId": "7",
    "win": False,
    "kills": 1,
    "deaths": 5,
    "assists": 3,
    "wardsPlaced": 8,
}


@pytest.fixture
def data_dir(tmp_path: Path, monkeypatch) -> Path:
    """Storage directory with match, timeline, and account fixtures."""
    storage = tmp_path / "storage"
    for subdir in ("match_v5", "timelines", "account"):
        (storage / subdir).mkdir(parents=True)

    (storage / "match_v5" / "euw_EUW1_1.json.zst").write_bytes(
        compress(match_data(420, "15.1.1", 1000, P1_DEFAULT, P2_DEFAULT))
    )
    (storage / "match_v5" / "euw_EUW1_2.json.zst").write_bytes(
        compress(
            match_data(
                450,
                "15.2.1",
                2000,
                P1_DEFAULT
                | {
                    "win": False,
                    "kills": 2,
                    "deaths": 8,
                    "assists": 4,
                    "wardsPlaced": 6,
                },
                P2_DEFAULT | {"win": True, "kills": 9},
            )
        )
    )
    (storage / "timelines" / "euw_EUW1_1.json.zst").write_bytes(
        compress({"info": {"frames": [1]}})
    )
    (storage / "account" / "euw_p1.json.zst").write_bytes(
        compress({"puuid": "p1", "region": "euw", "gameName": "player1"})
    )

    monkeypatch.setenv("data_storage_path", str(storage))
    return storage


@pytest.fixture
def db_path(data_dir: Path, tmp_path: Path) -> str:
    """Build the DuckDB database from the fixture files."""
    from league_of_analytics.database.main import make_duckdb

    return make_duckdb(db_path=str(tmp_path / "league.duckdb"))
