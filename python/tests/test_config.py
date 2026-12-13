"""Tests for the shared configuration module."""

from pathlib import Path

from league_of_analytics.config import (
    DB_PATH,
    DEFAULT_STORAGE_PATH,
    REPO_ROOT,
    get_storage_path,
)


def test_default_storage_path(monkeypatch):
    monkeypatch.delenv("data_storage_path", raising=False)
    assert get_storage_path() == Path(DEFAULT_STORAGE_PATH)


def test_storage_path_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("data_storage_path", str(tmp_path / "custom"))
    assert get_storage_path() == tmp_path / "custom"


def test_db_path_is_in_repo_root():
    assert DB_PATH == REPO_ROOT / "league.duckdb"
