"""
Module to load environment variables and configuration for the Discord bot and OpenAI API.
It loads variables from a .env file and exposes them as constants (DISCORD_TOKEN and OPENAI_API_KEY).
Raises an error if the required environment variables are missing.
This module is used across the application to provide necessary configuration for the Discord and OpenAI integrations.
"""
import os
import dotenv

dotenv.load_dotenv(override=True)

DISCORD_TOKEN = os.getenv("DISCORD_BOT_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not DISCORD_TOKEN or not OPENAI_API_KEY:
    raise ValueError("Missing DISCORD_TOKEN or OPENAI_API_KEY environment variable.") 