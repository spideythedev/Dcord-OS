# DCord OS

**A terminal-native Discord operations environment.**

![Tests](https://img.shields.io/github/actions/workflow/status/spideythedev/Dcord-OS/tests.yml?branch=main&style=for-the-badge&label=tests)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Platforms](https://img.shields.io/badge/platforms-Termux%20%7C%20Linux%20%7C%20Windows%20%7C%20macOS-64748B?style=for-the-badge)
![Discord API](https://img.shields.io/badge/Discord_API-v10-5865F2?style=for-the-badge&logo=discord&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-16A34A?style=for-the-badge)
![Version](https://img.shields.io/badge/version-0.2.0-0F172A?style=for-the-badge)

DCord OS is a command-line operations tool for Discord developers and server operators. It runs on Termux, Linux, and Windows. It is not a web dashboard, Discord self-bot, or simulated operating system.

## Current release: 0.2.0

- Interactive terminal shell
- Runtime and Discord API connectivity diagnostics
- Authenticated bot profile inspection using a bot token
- Clear API error handling; credentials are never printed
- Python package with the `dcord` executable

## Architecture

DCord OS uses a hybrid terminal interface: standalone commands for scripting and automation, plus an interactive shell for guided operations.

The planned architecture is modular. Each engine owns a focused domain and can be tested independently.

| Engine | Responsibility |
| --- | --- |
| Bot Intelligence | Inspect the connected bot and its application metadata |
| Server Intelligence | Analyse guild structure and configuration available to the bot |
| Permission Engine | Resolve permission bitfields and audit effective access |
| API Laboratory | Explore documented API operations and inspect responses |
| Override Engine | Simulate API responses in isolated local test environments |
| Testing Engine | Run fixtures, scenarios, assertions and regression checks |
| Gateway Engine | Inspect authorised gateway connection and event diagnostics |
| Snowflake Engine | Decode and validate Discord snowflake IDs |
| Payload Studio | Build and validate message, embed and interaction payloads |
| Rate Limit Engine | Explain rate-limit responses and request budgets |
| Automation Engine | Run explicit, reusable operational workflows |
| Extension Engine | Load trusted extensions through a documented interface |
| Account Activity Intelligence | Analyse authorised bot/server activity, audit events and interaction trends |

### Account Activity Intelligence

This engine is designed for activity data DCord OS is authorised to access, such as bot gateway events, interactions handled by the bot, and server audit-log entries when the bot has the required permissions.

Planned capabilities:

- Chronological activity timelines
- Audit-log summaries and configuration-change detection
- Interaction and command usage analytics
- Configurable anomaly signals for human review
- JSON and CSV report exports

It will not use user-account tokens, browser cookies, private account sessions, covert tracking, or attempt to read activity the bot cannot access. Data collection will be explicit, permission-aware and configurable.

See [the architecture document](docs/architecture.md) for module boundaries and implementation principles.

Project history is tracked in the [changelog](CHANGELOG.md). See the [release process](docs/releases.md) for versioning and publishing instructions.

## Developer utilities

Decode a Discord snowflake ID without making an API request:

```bash
dcord snowflake decode 175928847299117063
```

Inspect a permission bitfield locally:

```bash
dcord permissions decode 8
```

These utilities are offline and do not grant, change, or verify permissions on a live server.

Analyze recent audit-log activity from a guild the connected bot can access:

```bash
dcord activity audit YOUR_GUILD_ID --limit 25
dcord activity audit YOUR_GUILD_ID --format json
dcord activity audit YOUR_GUILD_ID --format csv
```

The bot needs the **View Audit Log** permission in that guild. This command is read-only and only reports audit entries Discord makes available to the bot.

Inspect a server's structure and role hierarchy:

```bash
dcord server inspect YOUR_GUILD_ID
dcord server inspect YOUR_GUILD_ID --format json
```

The connected bot must be a member of the guild. Member and presence totals are approximate values supplied by Discord when available. The command does not change server settings or permissions.

## Requirements

- Python 3.10+
- Internet connection for API commands

## Install

```bash
git clone https://github.com/spideythedev/Dcord-OS.git
cd Dcord-OS
python -m pip install .
```

## Commands

| Command | Description |
| --- | --- |
| `dcord` | Open the interactive shell |
| `dcord doctor` | Check Python, platform, network and Discord API reachability |
| `dcord bot inspect` | Inspect the authenticated bot profile |
| `dcord activity audit <guild_id>` | Analyze accessible guild audit-log activity |
| `dcord server inspect <guild_id>` | Inspect guild metadata, channels and role hierarchy |
| `dcord snowflake decode <id>` | Decode a Discord snowflake ID and timestamp |
| `dcord permissions decode <bitfield>` | Decode known Discord permission flags |
| `dcord version` | Print the installed version |

## Configure bot access

Create a bot in the [Discord Developer Portal](https://discord.com/developers/applications). Use its **bot token**, not a user token or browser cookie.

Set the token as an environment variable before running bot commands.

Linux / Termux:

```bash
export DCORD_BOT_TOKEN='your-bot-token'
dcord bot inspect
```

PowerShell:

```powershell
$env:DCORD_BOT_TOKEN = "your-bot-token"
dcord bot inspect
```

The token is sent only in the Authorization header to Discord's official API. DCord OS does not display or save it. Avoid putting real tokens in shell history, screenshots, issue reports, or source files. For persistent use, prefer your operating system's secret manager.

## Security model

- Bot authorization only; user-account tokens and browser cookies are not supported.
- Bot, server and audit inspection commands are read-only.
- API requests use Discord API v10 over HTTPS.
- No token value is printed in diagnostics or error messages.

## Development

Run from the repository:

```bash
python -m dcord_os.cli doctor
python -m dcord_os.cli bot inspect
```

## License

MIT
