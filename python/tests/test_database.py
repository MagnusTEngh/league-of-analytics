"""Tests for building and reading the DuckDB database."""

import duckdb
import pytest

from league_of_analytics.database.main import (
    check_db,
    get_connection,
    list_compressed_files,
    make_duckdb,
    read_compressed_json,
)


def test_list_compressed_files_missing_dir(data_dir):
    assert list_compressed_files("does_not_exist") == []


def test_list_compressed_files(data_dir):
    files = list_compressed_files("match_v5")
    names = {path.name for path in files}
    assert names == {"euw_EUW1_1.json.zst", "euw_EUW1_2.json.zst"}


def test_read_compressed_json(data_dir):
    path = list_compressed_files("match_v5")[0]
    data = read_compressed_json(path)
    assert data is not None
    assert data["info"]["queueId"] in (420, 450)


def test_read_compressed_json_invalid(data_dir):
    path = data_dir / "match_v5" / "euw_BROKEN.json.zst"
    path.write_bytes(b"not zstd")
    assert read_compressed_json(path) is None


def test_read_compressed_json_missing(tmp_path):
    assert read_compressed_json(tmp_path / "nope.json.zst") is None


def test_make_duckdb_skips_unknown_filenames(data_dir, tmp_path, capsys):
    (data_dir / "match_v5" / "garbage.json.zst").write_bytes(b"junk")
    db = make_duckdb(db_path=str(tmp_path / "league.duckdb"))
    assert db == str(tmp_path / "league.duckdb")
    assert "Skipping unrecognised file name" in capsys.readouterr().out


def test_make_duckdb_skips_unreadable_files(data_dir, tmp_path, capsys):
    (data_dir / "match_v5" / "euw_BROKEN.json.zst").write_bytes(b"junk")
    make_duckdb(db_path=str(tmp_path / "league.duckdb"))
    assert "Loaded 2 matches" in capsys.readouterr().out


def test_make_duckdb_empty_storage(tmp_path, monkeypatch):
    monkeypatch.setenv("data_storage_path", str(tmp_path / "empty"))
    db = make_duckdb(db_path=str(tmp_path / "league.duckdb"))
    con = duckdb.connect(db, read_only=True)
    tables = {row[0] for row in con.execute("SHOW TABLES").fetchall()}
    assert tables == {"matches", "timelines", "accounts"}
    con.close()


def test_make_duckdb_loads_fixture_data(db_path):
    con = get_connection(db_path)
    try:
        assert con.execute("SELECT COUNT(*) FROM matches").fetchone() == (2,)
        assert con.execute("SELECT COUNT(*) FROM timelines").fetchone() == (1,)
        assert con.execute("SELECT COUNT(*) FROM accounts").fetchone() == (1,)
    finally:
        con.close()


def test_get_connection_is_read_only(db_path):
    con = get_connection(db_path)
    try:
        with pytest.raises(Exception):
            con.execute("CREATE TABLE t (a INT)")
    finally:
        con.close()


def test_check_db_prints_summary(db_path, capsys):
    check_db(db_path)
    out = capsys.readouterr().out
    assert "Table: matches (2 rows)" in out
    assert "match_id: VARCHAR" in out
