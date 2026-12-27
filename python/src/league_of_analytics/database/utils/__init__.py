"""Reusable queries for finding and reading matches.

Statistics about a single account live in `app/queries/`.
"""

import json

from league_of_analytics.database.main import get_connection


def get_matches_for_account(db_path: str, puuid: str) -> list[str]:
    """Get the IDs of all matches an account (PUUID) participated in."""
    query = """
        SELECT match_id
        FROM (
            SELECT match_id, unnest(from_json(data->'$.info.participants', '["JSON"]')) AS p
            FROM matches
        )
        WHERE p->>'$.puuid' = ?
        ORDER BY match_id
    """
    with get_connection(db_path) as con:
        rows = con.execute(query, [puuid]).fetchall()
    return [match_id for (match_id,) in rows]


def get_matches_by_queue(db_path: str, queue_id: int) -> list[str]:
    """Get the IDs of all matches played in a queue."""
    query = """
        SELECT match_id
        FROM matches
        WHERE data->>'$.info.queueId' = ?
        ORDER BY match_id
    """
    with get_connection(db_path) as con:
        rows = con.execute(query, [str(queue_id)]).fetchall()
    return [match_id for (match_id,) in rows]


def get_match_count_by_queue(db_path: str) -> dict[str, int]:
    """Get the number of matches per queue ID."""
    query = """
        SELECT data->>'$.info.queueId' AS queue_id, COUNT(*)
        FROM matches
        GROUP BY queue_id
    """
    with get_connection(db_path) as con:
        return dict(con.execute(query).fetchall())


def get_total_matches(db_path: str) -> int:
    """Get the total number of matches in the database."""
    with get_connection(db_path) as con:
        rows = con.execute("SELECT COUNT(*) FROM matches").fetchall()
    return rows[0][0]


def get_recent_matches(db_path: str, limit: int = 10) -> list[str]:
    """Get the IDs of the most recent matches, newest first."""
    query = """
        SELECT match_id
        FROM matches
        ORDER BY (data->>'$.info.gameCreation')::BIGINT DESC
        LIMIT ?
    """
    with get_connection(db_path) as con:
        rows = con.execute(query, [limit]).fetchall()
    return [match_id for (match_id,) in rows]


def get_match_by_id(db_path: str, match_id: str) -> dict | None:
    """Get the full data for a match, or None if it is not in the database."""
    with get_connection(db_path) as con:
        row = con.execute(
            "SELECT data FROM matches WHERE match_id = ?", [match_id]
        ).fetchone()
    return json.loads(row[0]) if row else None


def get_timeline_by_id(db_path: str, match_id: str) -> dict | None:
    """Get the timeline for a match, or None if it is not in the database."""
    with get_connection(db_path) as con:
        row = con.execute(
            "SELECT data FROM timelines WHERE match_id = ?", [match_id]
        ).fetchone()
    return json.loads(row[0]) if row else None
