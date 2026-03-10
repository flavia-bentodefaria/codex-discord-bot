"""Assistant Configuration Module.

Initializes shared OpenAI client settings used by the bot runtime.
"""

from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_TIMEOUT_SECONDS, OPENAI_MAX_RETRIES

openai_client = OpenAI(
    api_key=OPENAI_API_KEY,
    timeout=OPENAI_TIMEOUT_SECONDS,
    max_retries=OPENAI_MAX_RETRIES,
)

CONVERSATION_HISTORY_LENGTH = 10
