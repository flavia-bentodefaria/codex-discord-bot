"""Assistant Configuration Module

Initializes the OpenAI client using the API key from config.py and defines the developer prompt for guiding assistant responses.
"""

from openai import OpenAI
from config import OPENAI_API_KEY
from preferences import get_effective_preferences

openai_client = OpenAI(api_key=OPENAI_API_KEY)

DEVELOPER_PROMPT = get_effective_preferences()['developer_prompt']
CONVERSATION_HISTORY_LENGTH = 10