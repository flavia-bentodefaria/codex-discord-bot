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
    if thread_id not in conversation_history:
        conversation_history[thread_id] = []

    # Fetch up to the last 4 user messages if there's no stored history yet
    if not conversation_history[thread_id]:
        async for old_msg in message.channel.history(limit=4, before=message):
            if old_msg.author != client.user:  # Skip bot's own messages
                conversation_history[thread_id].append({
                    "role": "user",
                    "content": old_msg.content
                })

    # Append the current user's message
    conversation_history[thread_id].append({
        "role": "user",
        "content": message.content
    })

    
    # Trim history to keep only the last 10 messages
    conversation_history[thread_id] = conversation_history[thread_id][-10:]
    print(f"Updated conversation history for thread {thread_id}: {conversation_history[thread_id]}")
    # Prepare input data using the last 4 messages
    input_data = conversation_history[thread_id]
    
    if client.user not in message.mentions:
        print("Bot not mentioned. Message content stored: ", message.content)
        return
        
    # Only generate a response if the bot is mentioned in the message
    
    # Handle commands
    if await handle_commands(message, conversation_history):
        return

    # Process commands and generate a response based on current mode
    history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history[thread_id]])
    print(f"Historical text: {history_text}")
    # Check if the bot is mentioned
    bot_mentioned = any(user.id == client.user.id for user in message.mentions)
    if bot_mentioned:
        # Prepend a developer instruction to the entire conversation history
        input_messages = [
            {
                "role": "developer",
                "content": "When generating your response, only consider relevant context from the conversation history."
            }
        ] + conversation_history[thread_id]
    else:
        input_messages = [
            {
                "role": "user",
                "content": message.content
            }
        ]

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