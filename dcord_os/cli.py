from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .discord_api import DiscordAPIError, get_bot_profile
from .doctor import run_checks
from .permissions import PermissionError, decode_permissions
from .snowflake import SnowflakeError, decode_snowflake


RESET = "\033[0m"
CYAN = "\033[36m"
GREEN = "\033[32m"
RED = "\033[31m"
DIM = "\033[2m"
BOLD = "\033[1m"


def paint(value: str, color: str) -> str:
    if not sys.stdout.isatty() or os.getenv("NO_COLOR"):
        return value
    return f"{color}{value}{RESET}"


def banner() -> None:
    print(paint("DCORD OS", BOLD + CYAN))
    print(paint("Discord Operations Environment", DIM))
    print(paint(f"v{__version__}  •  {Path.cwd()}", DIM))
    print()


def doctor() -> int:
    print(paint("SYSTEM DIAGNOSTICS", BOLD))
    print()
    checks = run_checks()
    for check in checks:
        marker = paint("PASS", GREEN) if check.ok else paint("FAIL", RED)
        print(f"  [{marker}] {check.name:<16} {check.detail}")
    failed = sum(not item.ok for item in checks)
    print()
    print(f"{len(checks) - failed}/{len(checks)} checks passed")
    return 1 if failed else 0


def bot_inspect() -> int:
    print(paint("BOT INSPECTION", BOLD))
    try:
        bot = get_bot_profile()
    except DiscordAPIError as exc:
        print(paint(f"  ERROR  {exc}", RED))
        return 1

    discriminator = bot.get("discriminator")
    username = bot.get("username", "unknown")
    tag = f"{username}#{discriminator}" if discriminator and discriminator != "0" else username
    print(f"  Name          {tag}")
    print(f"  Bot ID        {bot.get('id', 'unknown')}")
    print(f"  Verified      {'yes' if bot.get('verified') else 'no'}")
    print(paint("  Authentication successful.", GREEN))
    return 0


def interactive() -> int:
    while True:
        banner()
        print("  1  Run diagnostics")
        print("  2  Inspect connected bot")
        print("  3  Show environment")
        print("  4  Help")
        print("  0  Exit")
        print()
        choice = input(paint("dcord › ", CYAN)).strip().lower()
        if choice in {"0", "q", "quit", "exit"}:
            return 0
        if choice in {"1", "doctor"}:
            print()
            doctor()
            input("\nPress Enter to continue...")
        elif choice in {"2", "bot"}:
            print()
            bot_inspect()
            input("\nPress Enter to continue...")
        elif choice in {"3", "env"}:
            print(f"Python: {sys.version.split()[0]}")
            print(f"Platform: {sys.platform}")
            print(f"Working directory: {Path.cwd()}")
            print(f"Bot token configured: {'yes' if os.getenv('DCORD_BOT_TOKEN') else 'no'}")
            input("\nPress Enter to continue...")
        elif choice in {"4", "help"}:
            print("\nCommands: dcord, dcord doctor, dcord bot inspect, dcord snowflake decode, dcord permissions decode, dcord version")
            input("\nPress Enter to continue...")
        else:
            print(paint("Unknown option.", RED))
            input("Press Enter to continue...")


def snowflake_decode(value: str) -> int:
    try:
        result = decode_snowflake(value)
    except SnowflakeError as exc:
        print(paint(f"  ERROR  {exc}", RED))
        return 2
    print(paint("SNOWFLAKE INSPECTION", BOLD))
    for key, label in (
        ("id", "ID"),
        ("timestamp_utc", "Timestamp (UTC)"),
        ("timestamp_ms", "Timestamp (ms)"),
        ("worker_id", "Worker"),
        ("process_id", "Process"),
        ("increment", "Increment"),
    ):
        print(f"  {label:<18} {result[key]}")
    return 0


def permissions_decode(value: str) -> int:
    try:
        result = decode_permissions(value)
    except PermissionError as exc:
        print(paint(f"  ERROR  {exc}", RED))
        return 2
    print(paint("PERMISSION BITFIELD", BOLD))
    print(f"  Bitfield          {result['bitfield']}")
    print(f"  Administrator    {'yes' if result['administrator'] else 'no'}")
    print(f"  Unknown bits      {result['unknown_bits']}")
    print("  Permissions")
    for permission in result["permissions"]:
        print(f"    - {permission}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dcord", description="Discord operations from your terminal.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("doctor", help="Check local runtime and Discord API connectivity")
    sub.add_parser("interactive", help="Open the interactive DCord OS shell")
    sub.add_parser("version", help="Show version")

    snowflake = sub.add_parser("snowflake", help="Snowflake utilities")
    snowflake_sub = snowflake.add_subparsers(dest="snowflake_command")
    snowflake_decode_parser = snowflake_sub.add_parser("decode", help="Decode a Discord snowflake ID")
    snowflake_decode_parser.add_argument("value")

    permissions = sub.add_parser("permissions", help="Permission utilities")
    permissions_sub = permissions.add_subparsers(dest="permissions_command")
    permissions_decode_parser = permissions_sub.add_parser("decode", help="Decode a permission bitfield")
    permissions_decode_parser.add_argument("value")

    bot = sub.add_parser("bot", help="Bot operations")
    bot_sub = bot.add_subparsers(dest="bot_command")
    bot_sub.add_parser("inspect", help="Inspect the authenticated bot profile")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "doctor":
        return doctor()
    if args.command == "interactive":
        return interactive()
    if args.command == "version":
        print(__version__)
        return 0
    if args.command == "bot" and args.bot_command == "inspect":
        return bot_inspect()
    if args.command == "snowflake" and args.snowflake_command == "decode":
        return snowflake_decode(args.value)
    if args.command == "permissions" and args.permissions_command == "decode":
        return permissions_decode(args.value)
    if args.command is None:
        return interactive()
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
