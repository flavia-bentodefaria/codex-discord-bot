import os
import dotenv

dotenv.load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_BOT_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not DISCORD_TOKEN or not OPENAI_API_KEY:
    raise ValueError("Missing DISCORD_TOKEN or OPENAI_API_KEY environment variable.") 