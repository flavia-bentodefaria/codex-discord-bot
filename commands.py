"""Commands Module

Processes incoming Discord messages for the bot.
Routes messages based on command triggers (e.g. !ping, !learning mode on/off) and integrates with tutoring agents to generate dynamic responses.
Utilizes helper functions from helpers.py and configuration from agents_config.py.
"""
from helpers import generate_qa_response, send_message_in_chunks, handle_commands
from agents_config import triage_agent
from preferences import get_effective_preferences
from agents import Runner, InputGuardrailTripwireTriggered
from assistant_config import CONVERSATION_HISTORY_LENGTH

# Global dictionary to store conversation history for each thread
conversation_history = {}

async def process_message(client, message):
    # Ignore messages from the bot itself
    if message.author == client.user:
        return

    # Log incoming message details
    channel_name = getattr(message.channel, 'name', 'Unnamed channel')
    print(f"Received message in channel: {channel_name}")
    print(f"Received message: {message.content}")

    thread_id = message.channel.id
    
    # Initialize history if it doesn't exist
    conversation_history.setdefault(thread_id, [])

    # If no existing history, fetch the prior messages (both user and bot)
    if not conversation_history[thread_id]:
        history = []
        async for old_msg in message.channel.history(limit=CONVERSATION_HISTORY_LENGTH, before=message):
            history.append({
                "role": "assistant" if old_msg.author == client.user else "user",
                "content": old_msg.content
            })
        # Reverse to get chronological order (oldest first, most recent last)
        conversation_history[thread_id] = history[::-1]

    # Append the current user's message
    conversation_history[thread_id].append({
        "role": "user",
        "content": message.content
    })

    # Trim history to keep the most recent messages
    conversation_history[thread_id] = conversation_history[thread_id][-CONVERSATION_HISTORY_LENGTH:]
    print(f"Updated conversation history for thread {thread_id}: {conversation_history[thread_id]}")

    # In guild channels, generate a response only when @ mentioned
    if message.guild is not None and client.user not in message.mentions:
        print("Bot not mentioned. Message stored for context only.")
        return

    # Handle any commands; return early if a command was processed.
    if await handle_commands(message, message.guild.id, conversation_history):
        return

    # Use the full conversation history as input context
    input_messages = conversation_history[thread_id]
    # (Optional) Log the context for debugging:
    history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in input_messages])
    print(f"Historical context: {history_text}")

    learning_mode = get_effective_preferences(guild_id=message.guild.id, channel_id=message.channel.id, user_id=message.author.id)["learning_mode"]
    # Generate the response based on current mode
    if learning_mode:
        print("Agent mode: on. Sending to triage agent.")
        try:
            result = await Runner.run(triage_agent, input_messages)
            bot_response = result.final_output
        except InputGuardrailTripwireTriggered:
            bot_response = "Sorry, I can only help with homework while you're in learning mode."
        await send_message_in_chunks(message.channel, bot_response)
    else:
        print("Normal Q&A mode.")
        response_obj = await generate_qa_response(input_messages)
        bot_response = response_obj if isinstance(response_obj, str) else response_obj.get("output", "")
        await send_message_in_chunks(message.channel, bot_response)

    # Append the bot's response to the conversation history and trim again
    conversation_history[thread_id].append({
        "role": "assistant",
        "content": bot_response
    })
    conversation_history[thread_id] = conversation_history[thread_id][-CONVERSATION_HISTORY_LENGTH:]