"""Helpers Module

Provides utility functions for processing Discord messages, including sending messages in chunks and generating Q&A responses using the OpenAI API.
Utilizes user preferences and configuration from assistant_config.py to drive response generation.
"""

from preferences import get_effective_preferences, update_guild_preference
from assistant_config import openai_client, DEVELOPER_PROMPT, CONVERSATION_HISTORY_LENGTH



async def toggle_learning_mode(preferred_mode, guild_id):
    """Updates the learning mode based on the preferred mode. Returns a confirmation message."""
    # Pass guild_id so that guild-specific preferences are used.
    effective_prefs = get_effective_preferences(guild_id=guild_id)
    if preferred_mode.lower() == "on":
        effective_prefs["learning_mode"] = True
    elif preferred_mode.lower() == "off":
        effective_prefs["learning_mode"] = False
    else:
        return "Invalid learning mode. Please specify 'on' or 'off'."
    update_guild_preference(guild_id, effective_prefs)
    print(f"Learning mode updated to {effective_prefs['learning_mode']} for guild {guild_id}")
    return "Learning mode updated."

async def send_message_in_chunks(channel, content, chunk_size=2000):
    if len(content) <= chunk_size:
        await channel.send(content)
    else:
        for i in range(0, len(content), chunk_size):
            await channel.send(content[i:i+chunk_size])

async def generate_qa_response(conversation_history):
    # Prepend the developer prompt to provide context
    input_messages = [
        {"role": "developer", "content": DEVELOPER_PROMPT}
    ]
    # Extend with the conversation history (which already includes both user and assistant messages)
    input_messages.extend(conversation_history)
    
    # Create the response using the OpenAI API
    response = openai_client.responses.create(
        model="gpt-4o",
        tools=[{"type": "web_search_preview"}, {"type": "file_search", "vector_store_ids": ["vs_67f058bf8b288191be0a7da4f07b28db"]}],
        input=input_messages
    )
    return response.output_text

async def handle_commands(message, guild_id, conversation_history):
    """Processes specific commands from a message. Returns True if a command is handled, otherwise False."""
    content_lower = message.content.lower()
    thread_id = message.channel.id

    if content_lower == "!ping":
        response_text = "Pong!"
        await message.channel.send(response_text)
        conversation_history[thread_id].append({"role": "assistant", "content": response_text})
        conversation_history[thread_id] = conversation_history[thread_id][-4:]
        return True

    if "learning mode on" in content_lower:
        await toggle_learning_mode("on", guild_id)
        response_text = "Learning mode enabled! I'll now provide detailed guidance to help you deeply understand topics."
        await message.channel.send(response_text)
        conversation_history[thread_id].append({"role": "assistant", "content": response_text})
        conversation_history[thread_id] = conversation_history[thread_id][-CONVERSATION_HISTORY_LENGTH:]
        return True

    if "learning mode off" in content_lower:
        await toggle_learning_mode("off", guild_id)
        response_text = "Q&A mode enabled. I'll give you quick answers going forward!"
        await message.channel.send(response_text)
        conversation_history[thread_id].append({"role": "assistant", "content": response_text})
        conversation_history[thread_id] = conversation_history[thread_id][-CONVERSATION_HISTORY_LENGTH:]
        return True

    return False 