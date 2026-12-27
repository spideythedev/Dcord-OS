from __future__ import annotations

from datetime import datetime, timezone


DISCORD_EPOCH_MS = 1420070400000
MAX_SNOWFLAKE = (1 << 64) - 1


class SnowflakeError(ValueError):
    pass


def decode_snowflake(value: str | int) -> dict[str, int | str]:
    raw = str(value).strip()
    if not raw.isascii() or not raw.isdigit():
        raise SnowflakeError("Snowflake IDs must contain decimal digits only.")

    snowflake = int(raw)
    if snowflake <= 0 or snowflake > MAX_SNOWFLAKE:
        raise SnowflakeError("Snowflake ID is outside the unsigned 64-bit range.")

    timestamp_ms = (snowflake >> 22) + DISCORD_EPOCH_MS
    timestamp = datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc)
    return {
        "id": snowflake,
        "timestamp_ms": timestamp_ms,
        "timestamp_utc": timestamp.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "worker_id": (snowflake >> 17) & 0x1F,
        "process_id": (snowflake >> 12) & 0x1F,
        "increment": snowflake & 0xFFF,
    }
