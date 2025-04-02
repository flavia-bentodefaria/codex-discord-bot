"""Configuration Module

Loads environment variables from a .env file using dotenv and sets up constants for Discord (DISCORD_TOKEN) and OpenAI (OPENAI_API_KEY) integration.
Raises a ValueError if any required environment variable is missing.
"""
import os
import dotenv

dotenv.load_dotenv(override=True)

DISCORD_TOKEN = os.getenv("DISCORD_BOT_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not DISCORD_TOKEN or not OPENAI_API_KEY:
    raise ValueError("Missing DISCORD_TOKEN or OPENAI_API_KEY environment variable.") 