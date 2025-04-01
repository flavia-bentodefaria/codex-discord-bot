"""
This module processes incoming Discord messages for the bot.
It routes messages based on command triggers (like !ping, learning mode toggling, and Q&A responses),
and integrates with different agents for generating dynamic responses.
It is invoked by discord_client.py's message event handler and utilizes helper functions from helpers.py and configuration from agents_config.py.
"""
from helpers import generate_qa_response, send_message_in_chunks
from agents_config import triage_agent
from agents import Runner, InputGuardrailTripwireTriggered
from preferences import user_preferences
from command_handlers import handle_commands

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

    # Prepare message content and thread context
    content_lower = message.content.lower()

    thread_id = message.channel.id
    conversation_history_window = 10
    if thread_id not in conversation_history:
        conversation_history[thread_id] = []

    # Fetch up to the last 10 messages if there's no stored history yet
    if not conversation_history[thread_id]:
        async for old_msg in message.channel.history(limit=conversation_history_window, before=message):
            role = "assistant" if old_msg.author == client.user else "user"
            conversation_history[thread_id].append({
                "role": role,
                "content": old_msg.content
            })
    conversation_history[thread_id].reverse()

    # Append the current user's message
    conversation_history[thread_id].append({
        "role": "user",
        "content": message.content
    })

    
    # Trim history to keep only the last 10 messages
    conversation_history[thread_id] = conversation_history[thread_id][-conversation_history_window:]
    print(f"Updated conversation history for thread {thread_id}: {conversation_history[thread_id]}")

    # In group channels, only proceed if the bot is mentioned
    if (getattr(message, "guild", None) is not None and client.user not in message.mentions):
        print("Bot not mentioned. Message content stored: ", message.content)
        return

    # Handle commands
    if (await handle_commands(message, conversation_history)):
        return

    # Build a historical text log for debugging purposes.
    history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history[thread_id]])
    print(f"Historical text: {history_text}")

    # Always use the full conversation history as input messages.
    input_messages = conversation_history[thread_id]

    # IMPORTANT: learning mode not currently in use
    if user_preferences["learning_mode"]:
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

    # Append the bot's response to the conversation history and trim to the last 10 messages
    conversation_history[thread_id].append({
        "role": "assistant",
        "content": bot_response
    })
    conversation_history[thread_id] = conversation_history[thread_id][-10:]