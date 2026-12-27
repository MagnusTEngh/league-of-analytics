"""RequestHandler for Riot Games API interactions.

This module provides the main RequestHandler class that handles rate limiting,
request execution, and data storage for all Riot Games API endpoints.
"""

import json
import logging
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests
import zstandard as zstd
from requests_ratelimiter import LimiterSession

from league_of_analytics.config import get_storage_path

logger = logging.getLogger(__name__)

MATCHES_PER_PAGE = 100  # the most match IDs Riot returns per request
REQUEST_TIMEOUT = 30  # seconds


class RequestHandler:
    """Main handler for Riot Games API requests.

    Handles rate limiting, request execution, error handling, and data storage.
    Each endpoint has its own method, and they all share `_make_request`.
    """

    def __init__(
        self,
        api_key: str | None = None,
        region: str = "europe",
        storage_path: Path | None = None,
    ):
        """Initialize the RequestHandler.

        Args:
            api_key: Riot Games API key (default: RIOT_GAMES_API_KEY from .env)
            region: Region to send API requests to
            storage_path: Folder for API responses (default: data_storage_path from .env)
        """
        api_key = api_key or os.getenv("RIOT_GAMES_API_KEY")
        if not api_key:
            raise ValueError(
                "Missing RIOT_GAMES_API_KEY environment variable. "
                "Please add RIOT_GAMES_API_KEY=your_api_key to your .env file or provide it directly to the script."
            )
        self.region = region
        self.base_url = f"https://{region}.api.riotgames.com"
        self.storage_path = storage_path or get_storage_path()
        self.current_account: str | None = None

        # This session waits when needed to stay within the rate limits
        self.session = LimiterSession(per_second=20, per_minute=50)
        self.session.headers.update({"X-Riot-Token": api_key})

    def run_collection(self, accounts: list[str]) -> None:
        """Gather data for multiple Riot accounts.

        Args:
            accounts: List of Riot IDs in the format "game_name#tag".
        """
        total = len(accounts)
        for index, account in enumerate(accounts, start=1):
            logger.info("[%s/%s] Collecting data for %s", index, total, account)
            try:
                self.gather_data_for_account(account)
            except Exception:
                # Log the error and continue, so one account can't stop the rest
                logger.exception("Failed to collect data for %s", account)

        logger.info("Collection complete. Processed %s accounts.", total)

    def gather_data_for_account(self, riot_id: str) -> None:
        """Download all data for an account that is not already stored.

        Args:
            riot_id: Riot ID in the format "game_name#tag"
        """
        if "#" not in riot_id:
            logger.warning("Invalid Riot ID: %s. Expected format: name#tag", riot_id)
            return

        self.current_account = riot_id
        game_name, tag = riot_id.split("#", 1)

        account = self.get_account_by_riot_id(game_name, tag)
        if account is None:
            logger.warning("Failed to get account info for %s", riot_id)
            return

        puuid = account["puuid"]
        if not self._file_path("account", puuid).exists():
            self._save_data(account, "account", puuid)

        # The list of match IDs is only used here, so it is not saved
        match_ids = self.get_all_match_ids(puuid)
        logger.info("Found %s matches for %s", len(match_ids), riot_id)

        for match_id in match_ids:
            self._download_if_missing("match_v5", match_id, self.get_match)
            self._download_if_missing("timelines", match_id, self.get_match_timeline)

    # --- Endpoints ---

    def get_account_by_riot_id(self, game_name: str, tag: str) -> dict | None:
        """Get account information by Riot ID, or None if the request failed."""
        # Names can contain spaces and symbols, so they must be escaped in the URL
        riot_id = f"{quote(game_name, safe='')}/{quote(tag, safe='')}"
        return self._make_request(f"/riot/account/v1/accounts/by-riot-id/{riot_id}")

    def get_matches_by_puuid(
        self, puuid: str, start: int = 0, count: int = MATCHES_PER_PAGE
    ) -> list[str] | None:
        """Get one page of match IDs for a player, or None if the request failed.

        Args:
            puuid: Player UUID
            start: Index of the first match to return
            count: Number of matches to return (max: 100)
        """
        return self._make_request(
            f"/lol/match/v5/matches/by-puuid/{puuid}/ids",
            {"start": start, "count": count},
        )

    def get_all_match_ids(self, puuid: str) -> list[str]:
        """Get all match IDs for a player, one page at a time."""
        all_match_ids = []
        while True:
            page = self.get_matches_by_puuid(puuid, start=len(all_match_ids))
            all_match_ids.extend(page or [])
            # A failed or partly filled page means there is nothing more to get
            if not page or len(page) < MATCHES_PER_PAGE:
                return all_match_ids

    def get_match(self, match_id: str) -> dict | None:
        """Get match data by match ID, or None if the request failed."""
        return self._make_request(f"/lol/match/v5/matches/{match_id}")

    def get_match_timeline(self, match_id: str) -> dict | None:
        """Get match timeline by match ID, or None if the request failed."""
        return self._make_request(f"/lol/match/v5/matches/{match_id}/timeline")

    # --- Shared helpers ---

    def _make_request(self, path: str, params: dict | None = None) -> Any:
        """Send a GET request and return the parsed JSON, or None if it failed.

        Args:
            path: The endpoint path, starting with "/"
            params: Optional query parameters
        """
        url = self.base_url + path
        try:
            response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            logger.warning("Request to %s failed: %s", url, error)
            return None

    def _file_path(self, subdir: str, item_id: str) -> Path:
        """Get the path where a response is stored, e.g. match_v5/europe_EUW1_1.json.zst."""
        return self.storage_path / subdir / f"{self.region}_{item_id}.json.zst"

    def _save_data(self, data: dict, subdir: str, item_id: str) -> None:
        """Save a response as a compressed JSON file."""
        path = self._file_path(subdir, item_id)
        path.parent.mkdir(parents=True, exist_ok=True)

        json_text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        path.write_bytes(zstd.compress(json_text.encode("utf-8")))
        logger.info("Saved %s", path)

    def _download_if_missing(
        self, subdir: str, match_id: str, fetch: Callable[[str], dict | None]
    ) -> None:
        """Fetch and save a match response, unless it is already stored.

        Args:
            subdir: Folder for the endpoint, e.g. "match_v5"
            match_id: The match ID to download
            fetch: The endpoint method to call with the match ID
        """
        if self._file_path(subdir, match_id).exists():
            return
        data = fetch(match_id)
        if data:
            self._save_data(data, subdir, match_id)


def main() -> None:
    """Collect data for all accounts configured in the ACCOUNTS env var."""
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )

    accounts = [a.strip() for a in os.getenv("ACCOUNTS", "").split(",") if a.strip()]
    if not accounts:
        raise SystemExit(
            "No accounts configured. "
            "Add accounts with `league-of-analytics account add <name#tag>`."
        )

    handler = RequestHandler()
    handler.run_collection(accounts)


if __name__ == "__main__":
    main()
