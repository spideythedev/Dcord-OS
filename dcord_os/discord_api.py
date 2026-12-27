from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request


API_BASE = "https://discord.com/api/v10"
USER_AGENT = "DCord-OS/0.2.0"


class DiscordAPIError(Exception):
    pass


def _request_json(path: str) -> dict | list:
    token = os.getenv("DCORD_BOT_TOKEN", "").strip()
    if not token:
        raise DiscordAPIError(
            "DCORD_BOT_TOKEN is not set. Configure a bot token from the Discord Developer Portal."
        )

    request = urllib.request.Request(
        f"{API_BASE}{path}",
        headers={
            "Authorization": f"Bot {token}",
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise DiscordAPIError("Discord rejected the bot token (HTTP 401). Check the token.") from None
        if exc.code == 403:
            raise DiscordAPIError(
                "Discord denied this request (HTTP 403). Check the bot's guild membership and required permissions."
            ) from None
        if exc.code == 404:
            raise DiscordAPIError("Discord could not find that resource (HTTP 404). Check the guild ID.") from None
        if exc.code == 429:
            raise DiscordAPIError("Discord rate-limited this request (HTTP 429). Wait before retrying.") from None
        raise DiscordAPIError(f"Discord API returned HTTP {exc.code}.") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise DiscordAPIError("Could not reach Discord. Check your internet connection.") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise DiscordAPIError("Discord returned an unreadable response.") from None

    if not isinstance(payload, (dict, list)):
        raise DiscordAPIError("Discord returned an unexpected response.")
    return payload


def get_bot_profile() -> dict:
    """Fetch the authenticated bot profile using a bot token."""
    payload = _request_json("/users/@me")
    if payload.get("bot") is not True:
        raise DiscordAPIError("The authenticated account is not identified as a bot.")
    return payload


def get_guild_audit_logs(guild_id: str, limit: int = 25) -> dict:
    """Fetch recent guild audit-log entries available to the authenticated bot."""
    raw_id = str(guild_id).strip()
    if not raw_id.isascii() or not raw_id.isdigit() or int(raw_id) <= 0:
        raise DiscordAPIError("Guild ID must be a positive decimal Discord snowflake.")

    if not 1 <= limit <= 100:
        raise DiscordAPIError("Audit-log limit must be between 1 and 100.")

    query = urllib.parse.urlencode({"limit": limit})
    payload = _request_json(f"/guilds/{raw_id}/audit-logs?{query}")
    entries = payload.get("audit_log_entries")
    if not isinstance(entries, list):
        raise DiscordAPIError("Discord returned an unexpected audit-log response.")
    return payload


def get_guild_structure(guild_id: str) -> dict:
    """Fetch guild metadata, channels and roles visible to the authenticated bot."""
    raw_id = str(guild_id).strip()
    if not raw_id.isascii() or not raw_id.isdigit() or int(raw_id) <= 0:
        raise DiscordAPIError("Guild ID must be a positive decimal Discord snowflake.")

    guild = _request_json(f"/guilds/{raw_id}?with_counts=true")
    channels = _request_json(f"/guilds/{raw_id}/channels")
    roles = _request_json(f"/guilds/{raw_id}/roles")
    if not isinstance(channels, list) or not isinstance(roles, list):
        raise DiscordAPIError("Discord returned an unexpected guild structure response.")
    return {"guild": guild, "channels": channels, "roles": roles}
