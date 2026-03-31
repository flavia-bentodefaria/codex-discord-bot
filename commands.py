"""Commands Module

Processes incoming Discord messages for the bot.
Routes messages based on command triggers (e.g. !ping, !learning mode on/off)
and integrates with tutoring agents to generate dynamic responses.
"""

from collections import OrderedDict

from agents import InputGuardrailTripwireTriggered, Runner
from agents_config import triage_agent
from assistant_config import CONVERSATION_HISTORY_LENGTH
from helpers import generate_qa_response, handle_commands, send_message_in_chunks
from preferences import get_effective_preferences

MAX_TRACKED_THREADS = 250
MAX_USER_MESSAGE_CHARS = 4000

# LRU map keyed by thread id, storing recent messages.
conversation_history = OrderedDict()


async def process_message(client, message):
    # Ignore messages from the bot itself.
    if message.author == client.user:
        return

    guild_id = message.guild.id if message.guild else None
    channel_name = getattr(message.channel, "name", "Unnamed channel")
    print(
        f"Received message in channel={channel_name}, "
        f"guild_id={guild_id}, user_id={message.author.id}, "
        f"content_len={len(message.content)}"
    )

    if len(message.content) > MAX_USER_MESSAGE_CHARS:
        await message.channel.send(
            f"Please keep messages under {MAX_USER_MESSAGE_CHARS} characters."
        )
        return

    thread_id = message.channel.id
    if thread_id in conversation_history:
        conversation_history.move_to_end(thread_id)
    conversation_history.setdefault(thread_id, [])

    while len(conversation_history) > MAX_TRACKED_THREADS:
        evicted_thread_id, _ = conversation_history.popitem(last=False)
        print(f"Evicted conversation history for thread {evicted_thread_id}")

    if not conversation_history[thread_id]:
        history = []
        async for old_msg in message.channel.history(
            limit=CONVERSATION_HISTORY_LENGTH, before=message
        ):
            history.append(
                {
                    "role": "assistant" if old_msg.author == client.user else "user",
                    "content": old_msg.content,
                }
            )
        conversation_history[thread_id] = history[::-1]

    conversation_history[thread_id].append({"role": "user", "content": message.content})
    conversation_history[thread_id] = conversation_history[thread_id][
        -CONVERSATION_HISTORY_LENGTH:
    ]
    print(
        f"Updated conversation history for thread {thread_id}. "
        f"message_count={len(conversation_history[thread_id])}"
    )

    # In guild channels, generate a response only when @ mentioned.
    # Allow responses in build-help (text OR forum threads)
    channel_name = getattr(message.channel, "name", "")
    parent = getattr(message.channel, "parent", None)
    parent_name = getattr(parent, "name", "") if parent else ""

    # Allow messages in build-help or threads under it
    if not (
        channel_name == "build-help"
        or parent_name == "build-help"
    ):
        return

    # Only respond when bot is mentioned
    print(f"mentions: {[user.name for user in message.mentions]}")
    if message.guild is not None and client.user not in message.mentions:
        return

    if await handle_commands(message, guild_id, conversation_history):
        return

    # --- HARD-CODED FAQ RESPONSES ---

    content_lower = message.content.lower()

    # 1. Codex credit / offer questions
    if any(phrase in content_lower for phrase in [
        "get $100",
        "codex credits",
        "claim codex",
        "codex access",
        "chatgpt credits",
        "claim the offer",
        "claim my offer",
   	"claim offer",
        "how to get codex",
        "codex offer",
    ]):
        response_text = (
            "To claim your offer, go here:\n"
            "https://chatgpt.com/codex/students/?utm_source=Handshake&utm_medium=website&utm_campaign=FY26Q2-NWK-HS-Codex-Campaign+&utm_term=faq_codex_lp&utm_content=faq_openai_offer_link"
            "Then click *Apply*, log in to your ChatGPT account, and verify your student status.\n\n"
            "Once verified, your Codex credits will be added immediately and you’ll be directed to get started."
        )

        await message.channel.send(response_text)
        return

    input_messages = conversation_history[thread_id]
    print(f"Historical context prepared with {len(input_messages)} messages.")

    print("Normal Q&A mode.")
    bot_response = await generate_qa_response(input_messages)

    # Add submission link if relevant
    if any(word in content_lower for word in ["submit", "submission", "upload"]):
        bot_response += "\n\nSubmit your project here to join the Codex Creator Challenge:\nhttps://app.joinhandshake.com/ai-showcase"

    # Send response
    await send_message_in_chunks(message.channel, bot_response)

    conversation_history[thread_id].append({"role": "assistant", "content": bot_response})
    conversation_history[thread_id] = conversation_history[thread_id][
        -CONVERSATION_HISTORY_LENGTH:
    ]
