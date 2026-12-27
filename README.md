# DCord OS

**A terminal-native Discord operations environment.**

DCord OS is a real command-line tool for Discord developers and server operators. It is designed for Termux, Linux, and Windows. It is not a web app, dashboard, Discord self-bot, or simulated operating system.

## Current status

**0.1.0 — Foundation**

- Interactive terminal shell
- Command-line entry point
- Runtime and network diagnostics
- Public Discord API connectivity check
- Optional bot-token environment detection (the token is never printed)

## Requirements

- Python 3.10+
- Internet connection for Discord API diagnostics

## Install from source

```bash
git clone https://github.com/spideythedev/Dcord-OS.git
cd Dcord-OS
python -m pip install .
```

Then run:

```bash
dcord
dcord doctor
dcord version
```

To run without installing:

```bash
python -m dcord_os.cli
```

## Commands

| Command | Description |
| --- | --- |
| `dcord` | Open the interactive shell |
| `dcord interactive` | Open the interactive shell |
| `dcord doctor` | Check Python, platform, network and Discord API reachability |
| `dcord version` | Print the installed version |

## Security

DCord OS uses supported public Discord API endpoints for connectivity checks. It does not request Discord user tokens, browser cookies, or user-account credentials. Never paste those credentials into third-party tools.

A future bot integration will use bot authorization and the minimum required permissions.

## Development

```bash
python -m dcord_os.cli doctor
```

## License

MIT
