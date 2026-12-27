"""Tests for the reusable SQL query helpers."""

from league_of_analytics.app import queries
from league_of_analytics.database import utils


def test_get_account_info(db_path):
    info = queries.get_account_info(db_path, "p1")
    assert info is not None
    assert info["puuid"] == "p1"


def test_get_account_info_missing(db_path):
    assert queries.get_account_info(db_path, "nope") is None


def test_get_total_games(db_path):
    assert queries.get_total_games(db_path, "p1") == 2


def test_get_winrate(db_path):
    assert queries.get_winrate(db_path, "p1") == 0.5


def test_get_winrate_missing(db_path):
    assert queries.get_winrate(db_path, "nope") == 0.0


def test_get_winrate_by_queue(db_path):
    assert queries.get_winrate_by_queue(db_path, "p1") == {"420": 1.0, "450": 0.0}


def test_get_winrate_by_queue_missing(db_path):
    assert queries.get_winrate_by_queue(db_path, "nope") == {}


def test_get_champion_stats(db_path):
    stats = queries.get_champion_stats(db_path, "p1")
    assert stats == {"103": {"games": 2, "wins": 1, "losses": 1, "winrate": 0.5}}


def test_get_champion_stats_missing(db_path):
    assert queries.get_champion_stats(db_path, "nope") == {}


def test_get_games_by_patch(db_path):
    assert queries.get_games_by_patch(db_path, "p1") == {"15.1.1": 1, "15.2.1": 1}


def test_get_games_by_patch_missing(db_path):
    assert queries.get_games_by_patch(db_path, "nope") == {}


def test_get_high_scores(db_path):
    assert queries.get_high_scores(db_path, "p1") == {
        "kills": 5,
        "deaths": 8,
        "assists": 10,
        "wards_placed": 12,
    }


def test_get_high_scores_missing(db_path):
    assert queries.get_high_scores(db_path, "nope") == {
        "kills": 0,
        "deaths": 0,
        "assists": 0,
        "wards_placed": 0,
    }


def test_utils_get_matches_for_account(db_path):
    assert utils.get_matches_for_account(db_path, "p1") == ["EUW1_1", "EUW1_2"]


def test_utils_get_matches_for_account_missing(db_path):
    assert utils.get_matches_for_account(db_path, "nope") == []


def test_utils_get_matches_by_queue(db_path):
    assert utils.get_matches_by_queue(db_path, 420) == ["EUW1_1"]
    assert utils.get_matches_by_queue(db_path, 450) == ["EUW1_2"]
    assert utils.get_matches_by_queue(db_path, 999) == []


def test_utils_get_match_count_by_queue(db_path):
    assert utils.get_match_count_by_queue(db_path) == {"420": 1, "450": 1}


def test_utils_get_total_matches(db_path):
    assert utils.get_total_matches(db_path) == 2


def test_utils_get_recent_matches(db_path):
    assert utils.get_recent_matches(db_path, limit=1) == ["EUW1_2"]


def test_utils_get_match_by_id(db_path):
    match = utils.get_match_by_id(db_path, "EUW1_1")
    assert match is not None
    assert match["info"]["queueId"] == 420


def test_utils_get_match_by_id_missing(db_path):
    assert utils.get_match_by_id(db_path, "EUW1_999") is None


def test_utils_get_timeline_by_id(db_path):
    timeline = utils.get_timeline_by_id(db_path, "EUW1_1")
    assert timeline is not None
    assert timeline["info"]["frames"] == [1]


def test_utils_get_timeline_by_id_missing(db_path):
    assert utils.get_timeline_by_id(db_path, "EUW1_999") is None
