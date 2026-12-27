from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


API_BASE = "https://discord.com/api/v10"
USER_AGENT = "DCord-OS/0.2.0"


class DiscordAPIError(Exception):
    pass


def get_bot_profile() -> dict:
    """Fetch the authenticated bot profile using a bot token."""
    token = os.getenv("DCORD_BOT_TOKEN", "").strip()
    if not token:
        raise DiscordAPIError(
            "DCORD_BOT_TOKEN is not set. Configure a bot token from the Discord Developer Portal."
        )

    request = urllib.request.Request(
        f"{API_BASE}/users/@me",
        headers={
            "Authorization": f"Bot {token}",
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise DiscordAPIError("Discord rejected the bot token (HTTP 401). Check the token.") from None
        if exc.code == 403:
            raise DiscordAPIError("Discord denied this request (HTTP 403).") from None
        raise DiscordAPIError(f"Discord API returned HTTP {exc.code}.") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise DiscordAPIError("Could not reach Discord. Check your internet connection.") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise DiscordAPIError("Discord returned an unreadable response.") from None

    if not isinstance(payload, dict) or payload.get("bot") is not True:
        raise DiscordAPIError("The authenticated account is not identified as a bot.")
    return payload
