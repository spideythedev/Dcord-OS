# Changelog

All notable changes to DCord OS are documented here.

This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Added read-only Account Activity Intelligence for guild audit-log analysis.
- Added table, JSON and CSV output for audit summaries.
- Added validation and actionable permission errors for audit-log access.
- Added read-only Server Intelligence for guild metadata, channel distribution and role hierarchy.
- Added JSON output for server inspection.

## [0.2.0] - 2026-12-27

### Added
- Hybrid terminal interface with an interactive shell and standalone commands.
- Runtime diagnostics for Python, platform, network and Discord API reachability.
- Read-only bot profile inspection through the official Discord API.
- Bot-token configuration through the `DCORD_BOT_TOKEN` environment variable.
- Initial architecture documentation for modular engines, including Account Activity Intelligence.
- Automated test workflow on pushes and pull requests.

### Security
- Bot authentication only; user-account tokens and browser cookies are unsupported.
- Credentials are not printed by commands or stored in repository files.
