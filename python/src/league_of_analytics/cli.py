"""CLI for configuring the app, including creating the `.env` file."""

import re
from enum import Enum

import typer

from league_of_analytics.config import DEFAULT_STORAGE_PATH, REPO_ROOT

ENV_PATH = REPO_ROOT / ".env"
# name#tag, where the name can have spaces inside it but not at its start or end.
# Commas are not allowed since they separate the accounts in `.env`.
RIOT_ID_RE = re.compile(r"^[^#,\s]([^#,]*[^#,\s])?#[^#,\s]+$")

ENV_TEMPLATE = """\
# Created by `league-of-analytics init`. See .env.example for the full template.
RIOT_GAMES_API_KEY=
data_storage_path={storage_path}
ACCOUNTS=
"""


class Key(str, Enum):
    """Keys that can be set in `.env` through the CLI."""

    TOKEN = "token"
    STORAGE_PATH = "storage_path"


KEY_ALIASES = {
    Key.TOKEN: "RIOT_GAMES_API_KEY",
    Key.STORAGE_PATH: "data_storage_path",
}

app = typer.Typer(
    help="Configure the app, including creating the .env file.",
    invoke_without_command=True,
    no_args_is_help=False,
)


def _read_lines() -> list[str]:
    """Read the `.env` file lines, or an empty list if it does not exist."""
    if not ENV_PATH.exists():
        return []
    return ENV_PATH.read_text().splitlines()


def _set_value(key: str, value: str) -> None:
    """Set a key in `.env`, replacing the existing line or appending it."""
    lines = _read_lines()
    for i, line in enumerate(lines):
        if line.split("=", 1)[0].strip() == key:
            lines[i] = f"{key}={value}"
            break
    else:
        lines.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(lines) + "\n")


def _get_value(key: str) -> str:
    """Get a key's value from `.env`, or an empty string if unset."""
    for line in _read_lines():
        if line.split("=", 1)[0].strip() == key:
            return line.split("=", 1)[1].strip()
    return ""


def _get_accounts() -> list[str]:
    """Get the ACCOUNTS list from `.env`."""
    accounts = _get_value("ACCOUNTS").split(",")
    return [account.strip() for account in accounts if account.strip()]


def _save_accounts(accounts: list[str]) -> None:
    """Store the ACCOUNTS list in `.env` and print it."""
    _set_value("ACCOUNTS", ",".join(accounts))
    print(f"ACCOUNTS is now: {','.join(accounts) or '(empty)'}")


def _validate_riot_id(value: str) -> str:
    """Verify a Riot ID is on the `name#tag` form, for use as a Typer callback."""
    if not RIOT_ID_RE.match(value):
        raise typer.BadParameter(f"Invalid Riot ID '{value}', expected name#tag")
    return value


def _write_default_env() -> None:
    """Create `.env` at the repository root with sane defaults if missing."""
    if ENV_PATH.exists():
        print(f".env already exists at {ENV_PATH}, leaving it unchanged.")
        return
    ENV_PATH.write_text(ENV_TEMPLATE.format(storage_path=DEFAULT_STORAGE_PATH))
    print(f"Created {ENV_PATH} with default values.")
    print("Next steps:")
    print("  league-of-analytics set token <riot-api-key>")
    print("  league-of-analytics account add <name#tag>")


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Configure the app, including creating the .env file."""
    if ctx.invoked_subcommand is None:
        _write_default_env()


@app.command("init")
def init_command() -> None:
    """Create `.env` at the repository root with sane defaults if missing."""
    _write_default_env()


@app.command("set")
def set_value(key: Key, value: str) -> None:
    """Set a single value in `.env` by its key."""
    _set_value(KEY_ALIASES[key], value)
    print(f"Set {KEY_ALIASES[key]} in {ENV_PATH}.")


account_app = typer.Typer(help="Manage the ACCOUNTS list.")
app.add_typer(account_app, name="account")


@account_app.command()
def add(riot_id: str = typer.Argument(callback=_validate_riot_id)) -> None:
    """Add an account (name#tag) to the ACCOUNTS list."""
    accounts = _get_accounts()
    if riot_id in accounts:
        print(f"Account {riot_id} is already configured.")
    else:
        accounts.append(riot_id)
    _save_accounts(accounts)


@account_app.command()
def remove(riot_id: str = typer.Argument(callback=_validate_riot_id)) -> None:
    """Remove an account (name#tag) from the ACCOUNTS list."""
    accounts = _get_accounts()
    if riot_id in accounts:
        accounts.remove(riot_id)
    else:
        print(f"Account {riot_id} is not configured.")
    _save_accounts(accounts)


if __name__ == "__main__":
    app()
