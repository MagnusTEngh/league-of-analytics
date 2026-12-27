"""Reusable queries with statistics about a single account.

Queries for finding and reading matches live in `database/utils/`.
"""

import json

from league_of_analytics.database.main import get_connection
from league_of_analytics.database.utils import get_matches_for_account

# Start of a query, giving one row per game the account played:
# `data` is the whole match and `p` is the account's own participant data.
ACCOUNT_GAMES = """
    WITH games AS (
        SELECT data, p
        FROM (
            SELECT data, unnest(from_json(data->'$.info.participants', '["JSON"]')) AS p
            FROM matches
        )
        WHERE p->>'$.puuid' = ?
    )
"""


def _query_account_games(db_path: str, account_id: str, select_sql: str) -> list[tuple]:
    """Run a SELECT on the `games` defined in ACCOUNT_GAMES and return all rows."""
    with get_connection(db_path) as con:
        return con.execute(ACCOUNT_GAMES + select_sql, [account_id]).fetchall()


def get_account_info(db_path: str, account_id: str) -> dict | None:
    """Get account data by PUUID, or None if it is not in the database."""
    with get_connection(db_path) as con:
        row = con.execute(
            "SELECT data FROM accounts WHERE puuid = ?", [account_id]
        ).fetchone()
    return json.loads(row[0]) if row else None


def get_total_games(db_path: str, account_id: str) -> int:
    """Get the total number of games played by an account."""
    return len(get_matches_for_account(db_path, account_id))


def get_winrate(db_path: str, account_id: str) -> float:
    """Get the overall winrate (0-1) for an account, or 0 without any games."""
    rows = _query_account_games(
        db_path, account_id, "SELECT AVG((p->>'$.win')::BOOLEAN::INT) FROM games"
    )
    return rows[0][0] or 0.0


def get_winrate_by_queue(db_path: str, account_id: str) -> dict[str, float]:
    """Get the winrate (0-1) per queue ID for an account."""
    rows = _query_account_games(
        db_path,
        account_id,
        """
        SELECT data->>'$.info.queueId' AS queue_id, AVG((p->>'$.win')::BOOLEAN::INT)
        FROM games
        GROUP BY queue_id
        """,
    )
    return dict(rows)


def get_champion_stats(db_path: str, account_id: str) -> dict[str, dict]:
    """Get games, wins, losses and winrate (0-1) per champion ID for an account."""
    rows = _query_account_games(
        db_path,
        account_id,
        """
        SELECT p->>'$.championId' AS champion_id,
               COUNT(*) AS games,
               SUM((p->>'$.win')::BOOLEAN::INT) AS wins
        FROM games
        GROUP BY champion_id
        """,
    )
    return {
        champion_id: {
            "games": games,
            "wins": wins,
            "losses": games - wins,
            "winrate": wins / games,
        }
        for champion_id, games, wins in rows
    }


def get_games_by_patch(db_path: str, account_id: str) -> dict[str, int]:
    """Get the number of games per game version for an account."""
    rows = _query_account_games(
        db_path,
        account_id,
        """
        SELECT data->>'$.info.gameVersion' AS patch, COUNT(*)
        FROM games
        GROUP BY patch
        ORDER BY patch
        """,
    )
    return dict(rows)


def get_high_scores(db_path: str, account_id: str) -> dict[str, int]:
    """Get an account's highest kills, deaths, assists and wards placed in one game."""
    rows = _query_account_games(
        db_path,
        account_id,
        """
        SELECT MAX((p->>'$.kills')::INT),
               MAX((p->>'$.deaths')::INT),
               MAX((p->>'$.assists')::INT),
               MAX((p->>'$.wardsPlaced')::INT)
        FROM games
        """,
    )
    kills, deaths, assists, wards_placed = rows[0]
    return {
        "kills": kills or 0,
        "deaths": deaths or 0,
        "assists": assists or 0,
        "wards_placed": wards_placed or 0,
    }
