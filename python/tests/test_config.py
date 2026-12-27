"""Tests for the shared configuration module."""

from league_of_analytics.config import (
    DB_PATH,
    REPO_ROOT,
    get_storage_path,
)


def test_default_storage_path(monkeypatch):
    monkeypatch.delenv("data_storage_path", raising=False)
    assert get_storage_path() == REPO_ROOT.parent / "league-of-analytics-data"


def test_relative_storage_path_ignores_current_folder(monkeypatch, tmp_path):
    monkeypatch.setenv("data_storage_path", "../my-data")
    monkeypatch.chdir(tmp_path)
    assert get_storage_path() == REPO_ROOT.parent / "my-data"


def test_storage_path_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("data_storage_path", str(tmp_path / "custom"))
    assert get_storage_path() == tmp_path / "custom"


def test_db_path_is_in_repo_root():
    assert DB_PATH == REPO_ROOT / "league.duckdb"
