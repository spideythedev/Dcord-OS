from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .doctor import run_checks


RESET = "\\033[0m"
CYAN = "\\033[36m"
GREEN = "\\033[32m"
RED = "\\033[31m"
DIM = "\\033[2m"
BOLD = "\\033[1m"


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


def interactive() -> int:
    while True:
        banner()
        print("  1  Run diagnostics")
        print("  2  Show environment")
        print("  3  Help")
        print("  0  Exit")
        print()
        choice = input(paint("dcord › ", CYAN)).strip().lower()
        if choice in {"0", "q", "quit", "exit"}:
            return 0
        if choice in {"1", "doctor"}:
            print()
            doctor()
            input("\\nPress Enter to continue...")
        elif choice in {"2", "env"}:
            print(f"Python: {sys.version.split()[0]}")
            print(f"Platform: {sys.platform}")
            print(f"Working directory: {Path.cwd()}")
            print(f"Bot token configured: {'yes' if os.getenv('DCORD_BOT_TOKEN') else 'no'}")
            input("\\nPress Enter to continue...")
        elif choice in {"3", "help"}:
            print("\\nCommands: dcord, dcord doctor, dcord version")
            input("\\nPress Enter to continue...")
        else:
            print(paint("Unknown option.", RED))
            input("Press Enter to continue...")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dcord", description="Discord operations from your terminal.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("doctor", help="Check local runtime and Discord API connectivity")
    sub.add_parser("interactive", help="Open the interactive DCord OS shell")
    sub.add_parser("version", help="Show version")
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
    if args.command is None:
        return interactive()
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
