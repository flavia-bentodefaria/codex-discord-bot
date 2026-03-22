"""Configuration Module.

Loads and validates environment variables used by the Discord bot.
"""
import os
from typing import Optional

import dotenv

dotenv.load_dotenv(override=False)


def _required_env(*keys: str) -> str:
    """Return the first non-empty env var from keys or raise."""
    for key in keys:
        value = os.getenv(key)
        if value:
            return value
    raise ValueError(f"Missing required environment variable. Checked: {', '.join(keys)}")


def _optional_int_env(key: str, default: int) -> int:
    raw_value: Optional[str] = os.getenv(key)
    if raw_value is None:
        return default
    try:
        return int(raw_value)
    except ValueError:
        return default


DISCORD_TOKEN = _required_env("DISCORD_BOT_KEY", "DISCORD_TOKEN")
OPENAI_API_KEY = _required_env("OPENAI_API_KEY")

OPENAI_RESPONSE_MODEL = os.getenv("OPENAI_RESPONSE_MODEL", "gpt-5.4")
OPENAI_AGENT_MODEL = os.getenv("OPENAI_AGENT_MODEL", "gpt-5.4")
OPENAI_TIMEOUT_SECONDS = _optional_int_env("OPENAI_TIMEOUT_SECONDS", 45)
OPENAI_MAX_RETRIES = _optional_int_env("OPENAI_MAX_RETRIES", 2)

HANDBOOK_VECTOR_STORE_ID = "vs_69badf2e86648191ada9c92b0d64ef86"
