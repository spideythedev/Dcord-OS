from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

from . import __version__
from .discord_api import DiscordAPIError, get_bot_profile, get_guild_audit_logs, get_guild_structure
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


def server_inspect(guild_id: str, output_format: str = "table") -> int:
    try:
        data = get_guild_structure(guild_id)
    except DiscordAPIError as exc:
        print(paint(f"  ERROR  {exc}", RED))
        return 1

    guild = data["guild"]
    channels = data["channels"]
    roles = data["roles"]
    channel_types = {
        0: "text", 1: "dm", 2: "voice", 3: "group_dm", 4: "category",
        5: "announcement", 10: "announcement_thread", 11: "public_thread",
        12: "private_thread", 13: "stage", 14: "directory", 15: "forum", 16: "media",
    }
    channel_counts = {}
    for channel in channels:
        if not isinstance(channel, dict):
            continue
        kind = channel_types.get(channel.get("type"), f"unknown_{channel.get('type')}")
        channel_counts[kind] = channel_counts.get(kind, 0) + 1

    ordered_roles = sorted(
        (role for role in roles if isinstance(role, dict)),
        key=lambda role: (role.get("position", 0), int(role.get("id", 0))),
        reverse=True,
    )
    report = {
        "guild": {
            "id": guild.get("id", guild_id),
            "name": guild.get("name", "unknown"),
            "owner_id": guild.get("owner_id"),
            "verification_level": guild.get("verification_level"),
            "explicit_content_filter": guild.get("explicit_content_filter"),
            "features": guild.get("features", []),
            "member_count": guild.get("approximate_member_count"),
            "presence_count": guild.get("approximate_presence_count"),
        },
        "channel_count": len(channels),
        "channel_types": channel_counts,
        "role_count": len(roles),
        "roles": [
            {
                "name": role.get("name", "unknown"),
                "id": role.get("id", ""),
                "position": role.get("position", 0),
                "managed": role.get("managed", False),
                "mentionable": role.get("mentionable", False),
                "permissions": role.get("permissions", "0"),
            }
            for role in ordered_roles
        ],
    }

    if output_format == "json":
        print(json.dumps(report, indent=2))
        return 0

    print(paint("SERVER INTELLIGENCE", BOLD))
    print(f"  Server            {report['guild']['name']}")
    print(f"  Guild ID          {report['guild']['id']}")
    print(f"  Owner ID          {report['guild']['owner_id'] or 'unavailable'}")
    print(f"  Approx. members   {report['guild']['member_count'] or 'unavailable'}")
    print(f"  Approx. online    {report['guild']['presence_count'] or 'unavailable'}")
    print(f"  Channels          {report['channel_count']}")
    print(f"  Roles             {report['role_count']}")
    print()
    print("  CHANNEL DISTRIBUTION")
    for kind, count in sorted(channel_counts.items()):
        print(f"  {count:>4}  {kind}")
    print()
    print("  ROLE HIERARCHY")
    for role in ordered_roles:
        flags = []
        if role.get("managed"):
            flags.append("managed")
        if role.get("mentionable"):
            flags.append("mentionable")
        suffix = f" ({', '.join(flags)})" if flags else ""
        print(f"  {role.get('position', 0):>3}  {role.get('name', 'unknown')}{suffix}")
    return 0



def interactive() -> int:
    while True:
        banner()
        print("  1  Run diagnostics")
        print("  2  Inspect connected bot")
        print("  3  Show environment")
        print("  4  Help")
        print("  5  Analyze guild audit activity")
        print("  6  Inspect server structure")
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
        elif choice in {"5", "activity"}:
            guild_id = input("Guild ID: ").strip()
            activity_audit(guild_id, 25, "table")
            input("\\nPress Enter to continue...")
        elif choice in {"6", "server"}:
            guild_id = input("Guild ID: ").strip()
            server_inspect(guild_id)
            input("\\nPress Enter to continue...")
        elif choice in {"4", "help"}:
            print("\nCommands: dcord, dcord doctor, dcord bot inspect, dcord activity audit, dcord server inspect, dcord snowflake decode, dcord permissions decode, dcord version")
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



AUDIT_ACTIONS = {
    1: "GUILD_UPDATE", 10: "CHANNEL_CREATE", 11: "CHANNEL_UPDATE",
    12: "CHANNEL_DELETE", 20: "MEMBER_KICK", 22: "MEMBER_BAN_ADD",
    23: "MEMBER_BAN_REMOVE", 24: "MEMBER_UPDATE", 25: "MEMBER_ROLE_UPDATE",
    26: "MEMBER_MOVE", 27: "MEMBER_DISCONNECT", 28: "BOT_ADD",
    30: "ROLE_CREATE", 31: "ROLE_UPDATE", 32: "ROLE_DELETE",
    40: "INVITE_CREATE", 41: "INVITE_UPDATE", 42: "INVITE_DELETE",
    50: "WEBHOOK_CREATE", 51: "WEBHOOK_UPDATE", 52: "WEBHOOK_DELETE",
    60: "EMOJI_CREATE", 61: "EMOJI_UPDATE", 62: "EMOJI_DELETE",
    72: "MESSAGE_DELETE", 73: "MESSAGE_BULK_DELETE",
    80: "INTEGRATION_CREATE", 81: "INTEGRATION_UPDATE", 82: "INTEGRATION_DELETE",
    83: "STAGE_INSTANCE_CREATE", 84: "STAGE_INSTANCE_UPDATE", 85: "STAGE_INSTANCE_DELETE",
    90: "STICKER_CREATE", 91: "STICKER_UPDATE", 92: "STICKER_DELETE",
    100: "GUILD_SCHEDULED_EVENT_CREATE", 101: "GUILD_SCHEDULED_EVENT_UPDATE",
    102: "GUILD_SCHEDULED_EVENT_DELETE", 110: "THREAD_CREATE",
    111: "THREAD_UPDATE", 112: "THREAD_DELETE", 121: "APPLICATION_COMMAND_PERMISSION_UPDATE",
    140: "AUTO_MODERATION_RULE_CREATE", 141: "AUTO_MODERATION_RULE_UPDATE",
    142: "AUTO_MODERATION_RULE_DELETE", 143: "AUTO_MODERATION_BLOCK_MESSAGE",
    144: "AUTO_MODERATION_FLAG_TO_CHANNEL", 145: "AUTO_MODERATION_USER_COMMUNICATION_DISABLED",
}


def activity_audit(guild_id: str, limit: int, output_format: str) -> int:
    try:
        payload = get_guild_audit_logs(guild_id, limit)
    except DiscordAPIError as exc:
        print(paint(f"  ERROR  {exc}", RED))
        return 1

    users = {user.get("id"): user for user in payload.get("users", []) if isinstance(user, dict)}
    entries = payload.get("audit_log_entries", [])
    rows = []
    action_counts = {}
    actor_counts = {}

    for entry in entries:
        if not isinstance(entry, dict):
            continue
        action_type = entry.get("action_type")
        action = AUDIT_ACTIONS.get(action_type, f"UNKNOWN_{action_type}")
        actor_id = entry.get("user_id") or "unknown"
        actor = users.get(actor_id, {})
        actor_name = actor.get("global_name") or actor.get("username") or actor_id
        rows.append({
            "id": entry.get("id", ""),
            "action": action,
            "actor": actor_name,
            "actor_id": actor_id,
            "target_id": entry.get("target_id") or "",
        })
        action_counts[action] = action_counts.get(action, 0) + 1
        actor_counts[actor_name] = actor_counts.get(actor_name, 0) + 1

    if output_format == "json":
        print(json.dumps({
            "guild_id": guild_id,
            "entries_analyzed": len(rows),
            "action_counts": action_counts,
            "actor_counts": actor_counts,
            "entries": rows,
        }, indent=2))
        return 0

    if output_format == "csv":
        writer = csv.DictWriter(sys.stdout, fieldnames=["id", "action", "actor", "actor_id", "target_id"])
        writer.writeheader()
        writer.writerows(rows)
        return 0

    print(paint("ACCOUNT ACTIVITY INTELLIGENCE", BOLD))
    print(f"  Guild             {guild_id}")
    print(f"  Entries analyzed  {len(rows)}")
    print()
    print("  ACTION SUMMARY")
    for action, count in sorted(action_counts.items(), key=lambda item: (-item[1], item[0])):
        print(f"  {count:>4}  {action}")
    print()
    print("  RECENT ACTIVITY")
    for row in rows:
        print(f"  {row['action']:<38} {row['actor']:<24} target={row['target_id'] or '-'}")
    if not rows:
        print("  No audit-log entries were returned for this request.")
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

    activity = sub.add_parser("activity", help="Account activity intelligence")
    activity_sub = activity.add_subparsers(dest="activity_command")
    audit = activity_sub.add_parser("audit", help="Analyze recent guild audit-log entries")
    audit.add_argument("guild_id")
    audit.add_argument("--limit", type=int, default=25)
    audit.add_argument("--format", choices=("table", "json", "csv"), default="table")

    server = sub.add_parser("server", help="Server intelligence")
    server_sub = server.add_subparsers(dest="server_command")
    inspect_server = server_sub.add_parser("inspect", help="Inspect guild structure and role hierarchy")
    inspect_server.add_argument("guild_id")
    inspect_server.add_argument("--format", choices=("table", "json"), default="table")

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
    if args.command == "activity" and args.activity_command == "audit":
        return activity_audit(args.guild_id, args.limit, args.format)
    if args.command == "server" and args.server_command == "inspect":
        return server_inspect(args.guild_id, args.format)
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
