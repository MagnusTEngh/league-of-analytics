"""Tests for the Typer CLI."""

import pytest
from dotenv import dotenv_values
from typer.testing import CliRunner

from league_of_analytics import cli

runner = CliRunner()


@pytest.fixture
def env_file(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    monkeypatch.setattr(cli, "ENV_PATH", path)
    return path


def read(env_file) -> str:
    return env_file.read_text()


def test_init_creates_env_with_defaults(env_file):
    result = runner.invoke(cli.app, ["init"])
    assert result.exit_code == 0
    assert "RIOT_GAMES_API_KEY=" in read(env_file)
    assert "data_storage_path=../league-of-analytics-data" in read(env_file)
    assert "ACCOUNTS=" in read(env_file)


def test_init_leaves_existing_env_unchanged(env_file):
    env_file.write_text("RIOT_GAMES_API_KEY=keep\n")
    result = runner.invoke(cli.app, ["init"])
    assert result.exit_code == 0
    assert read(env_file) == "RIOT_GAMES_API_KEY=keep\n"


def test_bare_invocation_creates_env(env_file):
    result = runner.invoke(cli.app, [])
    assert result.exit_code == 0
    assert env_file.exists()


def test_set_token(env_file):
    runner.invoke(cli.app, ["init"])
    result = runner.invoke(cli.app, ["set", "token", "abc"])
    assert result.exit_code == 0
    assert "RIOT_GAMES_API_KEY=abc" in read(env_file)


def test_set_storage_path(env_file):
    runner.invoke(cli.app, ["init"])
    result = runner.invoke(cli.app, ["set", "storage_path", "../my-data"])
    assert result.exit_code == 0
    assert "data_storage_path=../my-data" in read(env_file)


def test_set_creates_missing_env(env_file):
    result = runner.invoke(cli.app, ["set", "token", "abc"])
    assert result.exit_code == 0
    assert "RIOT_GAMES_API_KEY=abc" in read(env_file)


def test_set_rejects_unknown_key(env_file):
    result = runner.invoke(cli.app, ["set", "bogus", "x"])
    assert result.exit_code != 0
    assert not env_file.exists()


def test_set_preserves_comments_and_order(env_file):
    runner.invoke(cli.app, ["init"])
    runner.invoke(cli.app, ["set", "token", "abc"])
    lines = read(env_file).splitlines()
    assert lines[0].startswith("#")
    assert lines[1] == "RIOT_GAMES_API_KEY=abc"
    assert lines[2].startswith("data_storage_path=")


def test_account_add_and_remove(env_file):
    runner.invoke(cli.app, ["init"])
    runner.invoke(cli.app, ["account", "add", "p1#euw"])
    assert "ACCOUNTS=p1#euw" in read(env_file)
    runner.invoke(cli.app, ["account", "add", "p2#na"])
    assert "ACCOUNTS=p1#euw,p2#na" in read(env_file)
    runner.invoke(cli.app, ["account", "remove", "p1#euw"])
    assert "ACCOUNTS=p2#na" in read(env_file)


def test_account_add_duplicate_is_noop(env_file):
    runner.invoke(cli.app, ["init"])
    runner.invoke(cli.app, ["account", "add", "p1#euw"])
    runner.invoke(cli.app, ["account", "add", "p1#euw"])
    assert "ACCOUNTS=p1#euw" in read(env_file)


def test_account_remove_missing_is_noop(env_file):
    runner.invoke(cli.app, ["init"])
    result = runner.invoke(cli.app, ["account", "remove", "p1#euw"])
    assert result.exit_code == 0
    assert "ACCOUNTS=p1" not in read(env_file)


def test_account_name_can_contain_spaces(env_file):
    runner.invoke(cli.app, ["account", "add", "Hide on bush#KR1"])
    assert dotenv_values(env_file)["ACCOUNTS"] == "Hide on bush#KR1"


@pytest.mark.parametrize("riot_id", ["badformat", "a,b#euw", "name #euw", "name#"])
def test_account_rejects_invalid_riot_id(env_file, riot_id):
    runner.invoke(cli.app, ["init"])
    result = runner.invoke(cli.app, ["account", "add", riot_id])
    assert result.exit_code != 0
    assert "name#tag" in result.output
