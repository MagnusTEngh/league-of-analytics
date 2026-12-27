"""Tests for the Riot API request handler and collection entry point."""

import pytest
import requests

from league_of_analytics.api import main as api_main
from league_of_analytics.api.main import RequestHandler
from league_of_analytics.database import read_compressed_json


@pytest.fixture
def handler(tmp_path):
    return RequestHandler(api_key="test-key", storage_path=tmp_path)


class FakeResponse:
    """Minimal stand-in for a successful HTTP response."""

    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        """Pretend the response status is ok."""

    def json(self):
        """Return the canned payload."""
        return self._payload


class FakeSession:
    """Minimal stand-in for a requests session."""

    def __init__(self, payload=None, error=None):
        self.payload = payload
        self.error = error

    def get(self, url, params=None, timeout=None):
        """Return the canned response or raise the canned error."""
        self.last_url = url
        if self.error:
            raise self.error
        return FakeResponse(self.payload)


def test_init_without_key_raises(monkeypatch):
    monkeypatch.delenv("RIOT_GAMES_API_KEY", raising=False)
    with pytest.raises(ValueError):
        RequestHandler()


def test_init_uses_env_key(monkeypatch):
    monkeypatch.setenv("RIOT_GAMES_API_KEY", "env-key")
    assert RequestHandler().session.headers["X-Riot-Token"] == "env-key"


def test_make_request_success(handler):
    handler.session = FakeSession({"ok": True})
    assert handler._make_request("/path") == {"ok": True}
    assert handler._make_request("/path", {"a": 1}) == {"ok": True}


def test_make_request_error_returns_none(handler):
    handler.session = FakeSession(error=requests.ConnectionError("boom"))
    assert handler._make_request("/path") is None


def test_save_data(handler, tmp_path):
    handler._save_data({"a": 1}, "match_v5", "EUW1_1")
    path = tmp_path / "match_v5" / "europe_EUW1_1.json.zst"
    assert read_compressed_json(path) == {"a": 1}


def test_account_names_are_escaped_in_url(handler):
    handler.session = FakeSession({"puuid": "p1"})
    handler.get_account_by_riot_id("Hide on/bush?", "KR1")
    assert handler.session.last_url.endswith("/by-riot-id/Hide%20on%2Fbush%3F/KR1")


def test_endpoint_methods_use_make_request(handler, monkeypatch):
    responses = {
        "by-riot-id": {"puuid": "p1"},
        "by-puuid": ["EUW1_1"],
        "matches/EUW1_1/timeline": {"info": {"frames": [1]}},
        "matches/EUW1_1": {"info": {}},
    }

    def fake_request(url, params=None):
        for key, payload in responses.items():
            if key in url:
                return payload
        return None

    monkeypatch.setattr(handler, "_make_request", fake_request)
    assert handler.get_account_by_riot_id("n", "t") == {"puuid": "p1"}
    assert handler.get_matches_by_puuid("p1") == ["EUW1_1"]
    assert handler.get_match("EUW1_1") == {"info": {}}
    assert handler.get_match_timeline("EUW1_1") == {"info": {"frames": [1]}}


def test_get_all_match_ids_paginates(handler, monkeypatch):
    pages = [[f"M{i}" for i in range(100)], [f"M{i}" for i in range(50)]]
    calls = []

    def fake_request(url, params=None):
        calls.append(params)
        return pages[len(calls) - 1]

    monkeypatch.setattr(handler, "_make_request", fake_request)
    assert len(handler.get_all_match_ids("p1")) == 150
    assert calls[0]["start"] == 0
    assert calls[1]["start"] == 100


def test_get_all_match_ids_failed_request(handler, monkeypatch):
    monkeypatch.setattr(handler, "_make_request", lambda url, params=None: None)
    assert handler.get_all_match_ids("p1") == []


def test_gather_data_for_account_saves_all_responses(handler, monkeypatch):
    match = {"info": {"participants": []}}
    timeline = {"info": {"frames": []}}

    def fake_request(url, params=None):
        if "by-riot-id" in url:
            return {"puuid": "p1"}
        if "by-puuid" in url:
            return ["EUW1_1"]
        if "timeline" in url:
            return timeline
        return match

    monkeypatch.setattr(handler, "_make_request", fake_request)
    handler.gather_data_for_account("player1#euw")

    assert handler._file_path("account", "p1").exists()
    assert handler._file_path("match_v5", "EUW1_1").exists()
    assert handler._file_path("timelines", "EUW1_1").exists()


def test_gather_data_for_account_skips_existing_files(handler, monkeypatch):
    match_calls = []

    def fake_request(url, params=None):
        if "by-riot-id" in url:
            return {"puuid": "p1"}
        if "by-puuid" in url:
            return ["EUW1_1"]
        if url.endswith("/matches/EUW1_1"):
            match_calls.append(url)
            return {"info": {"participants": []}}
        return {"info": {"frames": []}}

    monkeypatch.setattr(handler, "_make_request", fake_request)
    handler.gather_data_for_account("player1#euw")
    assert len(match_calls) == 1
    handler.gather_data_for_account("player1#euw")
    assert len(match_calls) == 1


def test_gather_data_for_account_rejects_invalid_format(handler, tmp_path):
    handler.gather_data_for_account("no-tag")
    assert list(tmp_path.iterdir()) == []


def test_gather_data_for_account_handles_failed_account(handler, monkeypatch):
    monkeypatch.setattr(handler, "_make_request", lambda url, params=None: None)
    handler.gather_data_for_account("player1#euw")
    assert not handler._file_path("account", "p1").exists()


def test_run_collection_continues_after_failure(handler, monkeypatch):
    calls = []

    def fake_gather(account):
        calls.append(account)
        if account == "bad#euw":
            raise RuntimeError("boom")

    monkeypatch.setattr(handler, "gather_data_for_account", fake_gather)
    handler.run_collection(["bad#euw", "good#euw"])
    assert calls == ["bad#euw", "good#euw"]


def test_main_without_accounts_exits(monkeypatch):
    monkeypatch.delenv("ACCOUNTS", raising=False)
    with pytest.raises(SystemExit):
        api_main.main()


def test_main_collects_configured_accounts(monkeypatch):
    monkeypatch.setenv("RIOT_GAMES_API_KEY", "test-key")
    monkeypatch.setenv("ACCOUNTS", "a1#euw, a2#euw, ,")
    calls = {}
    monkeypatch.setattr(
        RequestHandler,
        "run_collection",
        lambda self, accounts: calls.update(accounts=accounts),
    )
    api_main.main()
    assert calls["accounts"] == ["a1#euw", "a2#euw"]
