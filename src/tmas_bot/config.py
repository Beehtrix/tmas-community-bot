"""Configuration management for the TMAS Academy Community Bot."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"


@dataclass(frozen=True)
class Settings:
    """Validated runtime settings required to start the bot."""

    discord_token: str
    guild_id: int


def get_required_env(name: str) -> str:
    """Read a required non-empty environment variable."""
    value = os.getenv(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value.strip()


def load_config() -> Settings:
    """Load and validate all runtime configuration values."""
    load_dotenv(ENV_FILE)

    discord_token = get_required_env("DISCORD_TOKEN")
    raw_guild_id = get_required_env("GUILD_ID")

    try:
        guild_id = int(raw_guild_id)
    except ValueError as error:
        raise RuntimeError("GUILD_ID must be a valid integer.") from error

    if guild_id <= 0:
        raise RuntimeError("GUILD_ID must be a valid integer.")

    return Settings(
        discord_token=discord_token,
        guild_id=guild_id,
    )
