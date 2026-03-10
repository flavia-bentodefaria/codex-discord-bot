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
    if message.guild is not None and client.user not in message.mentions:
        print("Bot not mentioned. Message stored for context only.")
        return

    if await handle_commands(message, guild_id, conversation_history):
        return

    input_messages = conversation_history[thread_id]
    print(f"Historical context prepared with {len(input_messages)} messages.")

    learning_mode = get_effective_preferences(
        guild_id=guild_id,
        channel_id=message.channel.id,
        user_id=message.author.id,
    )["learning_mode"]

    if learning_mode:
        print("Agent mode: on. Sending to triage agent.")
        try:
            result = await Runner.run(triage_agent, input_messages)
            bot_response = result.final_output
        except InputGuardrailTripwireTriggered:
            bot_response = (
                "Sorry, I can only help with homework while you're in learning mode."
            )
        except Exception as exc:
            print(f"Agent execution failed: {exc}")
            bot_response = "I hit an error while handling that request. Please try again."
        await send_message_in_chunks(message.channel, bot_response)
    else:
        print("Normal Q&A mode.")
        bot_response = await generate_qa_response(input_messages)
        await send_message_in_chunks(message.channel, bot_response)

    conversation_history[thread_id].append({"role": "assistant", "content": bot_response})
    conversation_history[thread_id] = conversation_history[thread_id][
        -CONVERSATION_HISTORY_LENGTH:
    ]
