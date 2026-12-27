# DCord OS Architecture

DCord OS is a terminal-native Discord operations tool. It is not an operating system, web dashboard, self-bot, or general-purpose Discord client.

## Interface model

DCord OS uses a hybrid interface:
- **Standalone CLI:** deterministic commands suitable for scripts and automation.
- **Interactive shell:** guided access to the same command handlers.
- **Shared core:** command-line and interactive operations call the same tested services.

The interactive shell must not become a separate implementation of business logic.

## Engine boundaries

| Engine | Responsibility |
| --- | --- |
| Bot Intelligence | Connected bot identity and application metadata |
| Server Intelligence | Guild structure and configuration visible to the bot |
| Permission Engine | Permission bitfields, effective access and security checks |
| API Laboratory | Documented API operations, request construction and response inspection |
| Override Engine | Local, isolated API response simulation |
| Testing Engine | Fixtures, scenarios, assertions and regression execution |
| Gateway Engine | Gateway connection state and authorised event diagnostics |
| Snowflake Engine | Snowflake parsing, timestamp extraction and validation |
| Payload Studio | Message, embed and interaction payload validation |
| Rate Limit Engine | Rate-limit interpretation and request budgeting |
| Automation Engine | Explicit reusable operational workflows |
| Extension Engine | Versioned extension interfaces and trusted integrations |
| Account Activity Intelligence | Authorised activity timelines, audit analysis and interaction analytics |

Each engine should expose small Python interfaces, avoid importing CLI presentation code, and be independently testable.

## Account Activity Intelligence

### Purpose

Turn activity data available to an authorised bot or explicitly imported by an operator into useful, reviewable operational insight.

### Inputs

- Gateway events the bot is permitted and configured to receive
- Interactions and commands handled by the bot
- Guild audit-log entries when the bot has the required permission
- Explicitly imported JSON or CSV event data

### Components

1. **Collector** — accepts only configured, permitted event sources.
2. **Normalizer** — converts source-specific events into a stable internal event format.
3. **Timeline** — filters and orders events by time, actor, target and event type.
4. **Audit Analyzer** — summarises available audit events and relevant changes.
5. **Interaction Analytics** — aggregates command and interaction counts, outcomes and latency where available.
6. **Signal Engine** — detects configurable unusual patterns and explains why a signal was raised.
7. **Reporter** — exports filtered summaries to JSON and CSV.

### Event model

A normalized event should include, when available:
- `event_id`
- `event_type`
- `occurred_at`
- `source`
- `actor_id`
- `target_id`
- `guild_id`
- `summary`
- `metadata`

Missing fields remain absent or null; the collector must not invent attribution.

### Privacy and permission rules

- Use official Discord bot authentication only for live Discord access.
- Respect gateway intents, endpoint permissions and guild permissions.
- Never request or accept user-account tokens, browser cookies or private session data.
- Do not attempt to access private messages or account activity unavailable to the bot.
- Make collection scope visible and configurable.
- Minimise retention; provide clear local data locations and deletion controls.
- Redact credentials and avoid logging sensitive payloads.
- Treat anomaly signals as review prompts, not proof of wrongdoing.

## Override Engine safety model

Overrides apply only to DCord OS's own transport/adapters in local test mode. Use synthetic fixtures and deterministic responses. Never patch Discord globally or silently alter live Discord operations. Live requests remain separate and explicit.

## Implementation order

1. Stabilise CLI, configuration and test foundations.
2. Build Testing Engine and local Override Engine.
3. Add Snowflake Engine and Payload Studio.
4. Add Bot Intelligence and Server Intelligence.
5. Add Permission Engine and API Laboratory.
6. Add Account Activity Intelligence with explicit collection controls.
7. Add Gateway diagnostics, rate-limit analysis and reporting.
8. Add automation and the extension interface.

## Engineering principles

- Python-first and cross-platform.
- Standard library by default; dependencies need a clear reason.
- Shared command handlers for CLI and interactive modes.
- No secrets in source files, logs, fixtures or reports.
- Read-only operations by default.
- Destructive or disruptive operations require explicit confirmation and safe test coverage.
