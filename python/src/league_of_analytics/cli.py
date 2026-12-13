"""CLI for configuring the app, including creating the `.env` file."""

import argparse

from league_of_analytics.config import DEFAULT_STORAGE_PATH, REPO_ROOT

ENV_PATH = REPO_ROOT / ".env"

ENV_TEMPLATE = """\
# Created by `league-of-analytics init`. See .env.example for the full template.
RIOT_GAMES_API_KEY=
data_storage_path={storage_path}
ACCOUNTS=
"""

KEY_ALIASES = {
    "token": "RIOT_GAMES_API_KEY",
    "storage_path": "data_storage_path",
}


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


def _validate_riot_id(riot_id: str) -> None:
    """Ensure a Riot ID is on the `name#tag` form."""
    if riot_id.count("#") != 1 or not all(riot_id.split("#")):
        raise SystemExit(f"Invalid Riot ID '{riot_id}', expected name#tag")


def init(_: argparse.Namespace) -> None:
    """Create `.env` at the repository root with sane defaults if missing."""
    if ENV_PATH.exists():
        print(f".env already exists at {ENV_PATH}, leaving it unchanged.")
        return
    ENV_PATH.write_text(ENV_TEMPLATE.format(storage_path=DEFAULT_STORAGE_PATH))
    print(f"Created {ENV_PATH} with default values.")
    print("Next steps:")
    print("  league-of-analytics set token <riot-api-key>")
    print("  league-of-analytics account add <name#tag>")


def set_value(args: argparse.Namespace) -> None:
    """Set a single value in `.env` by its alias."""
    _set_value(KEY_ALIASES[args.key], args.value)
    print(f"Set {KEY_ALIASES[args.key]} in {ENV_PATH}.")


def _update_accounts(update) -> None:
    """Apply an update function to the ACCOUNTS list and store it."""
    accounts = [a for a in _get_value("ACCOUNTS").split(",") if a]
    accounts = update(accounts)
    _set_value("ACCOUNTS", ",".join(accounts))
    print(f"ACCOUNTS is now: {','.join(accounts) if accounts else '(empty)'}")


def add_account(args: argparse.Namespace) -> None:
    """Add an account to the ACCOUNTS list in `.env`."""
    _validate_riot_id(args.riot_id)

    def update(accounts: list[str]) -> list[str]:
        if args.riot_id in accounts:
            print(f"Account {args.riot_id} is already configured.")
            return accounts
        return accounts + [args.riot_id]

    _update_accounts(update)


def remove_account(args: argparse.Namespace) -> None:
    """Remove an account from the ACCOUNTS list in `.env`."""
    _validate_riot_id(args.riot_id)

    def update(accounts: list[str]) -> list[str]:
        if args.riot_id not in accounts:
            print(f"Account {args.riot_id} is not configured.")
            return accounts
        return [a for a in accounts if a != args.riot_id]

    _update_accounts(update)


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="league-of-analytics",
        description="Configure the app, including creating the .env file.",
    )
    sub = parser.add_subparsers(dest="command")

    init_parser = sub.add_parser(
        "init", help="Create .env with sane defaults if missing"
    )
    init_parser.set_defaults(func=init)

    set_parser = sub.add_parser("set", help="Set a value in .env")
    set_parser.add_argument("key", choices=sorted(KEY_ALIASES))
    set_parser.add_argument("value")
    set_parser.set_defaults(func=set_value)

    account_parser = sub.add_parser("account", help="Manage the ACCOUNTS list")
    account_sub = account_parser.add_subparsers(dest="account_command", required=True)
    for name, func, help_text in (
        ("add", add_account, "Add an account (name#tag)"),
        ("remove", remove_account, "Remove an account (name#tag)"),
    ):
        account_cmd = account_sub.add_parser(name, help=help_text)
        account_cmd.add_argument("riot_id")
        account_cmd.set_defaults(func=func)

    return parser


def main(argv: list[str] | None = None) -> None:
    """Run the CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if getattr(args, "func", None) is None:
        init(args)
    else:
        args.func(args)


if __name__ == "__main__":
    main()
