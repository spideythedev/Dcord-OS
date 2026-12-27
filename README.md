# DCord OS

**A terminal-native Discord operations environment.**

DCord OS is a command-line operations tool for Discord developers and server operators. It runs on Termux, Linux, and Windows. It is not a web dashboard, Discord self-bot, or simulated operating system.

## Current release: 0.2.0

- Interactive terminal shell
- Runtime and Discord API connectivity diagnostics
- Authenticated bot profile inspection using a bot token
- Clear API error handling; credentials are never printed
- Python package with the `dcord` executable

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
- The current bot inspection command is read-only.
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
