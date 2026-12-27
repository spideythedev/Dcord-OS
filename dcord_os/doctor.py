from __future__ import annotations

import os
import platform
import socket
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class Check:
    name: str
    ok: bool
    detail: str


def run_checks() -> list[Check]:
    checks = [
        Check("Python", sys.version_info >= (3, 10), platform.python_version()),
        Check("Platform", True, f"{platform.system()} {platform.machine()}"),
        Check("Bot credential", bool(os.getenv("DCORD_BOT_TOKEN")), 
              "DCORD_BOT_TOKEN is configured" if os.getenv("DCORD_BOT_TOKEN") else "Not configured (optional for local diagnostics)"),
    ]

    try:
        with socket.create_connection(("discord.com", 443), timeout=4):
            checks.append(Check("Network", True, "discord.com:443 reachable"))
    except OSError as exc:
        checks.append(Check("Network", False, f"discord.com:443 unavailable ({exc.__class__.__name__})"))

    request = urllib.request.Request(
        "https://discord.com/api/v10/gateway",
        headers={"User-Agent": "DCord-OS/0.1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            checks.append(Check("Discord API", response.status == 200, f"HTTP {response.status}"))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        checks.append(Check("Discord API", False, f"Request failed ({exc.__class__.__name__})"))

    return checks
