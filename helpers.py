"""Helpers Module

Provides utility functions for processing Discord messages, including sending messages in chunks and generating Q&A responses using the OpenAI API.
Utilizes user preferences and configuration from assistant_config.py to drive response generation.
"""

from preferences import user_preferences
from agents import function_tool
from assistant_config import openai_client, DEVELOPER_PROMPT

@function_tool
def toggle_learning_mode(preferred_mode: str) -> str:
    """Updates the learning mode based on the preferred mode. Returns a confirmation message."""
    if preferred_mode.lower() == "on":
        user_preferences["learning_mode"] = True
        return "Learning mode enabled. Detailed guidance will be provided."
    elif preferred_mode.lower() == "off":
        user_preferences["learning_mode"] = False
        return "Q&A mode enabled. Quick answers will be provided."
    else:
        return "Invalid learning mode. Please specify 'on' or 'off'."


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
        tools=[{"type": "web_search_preview"}],
        input=input_messages
    )
    return response.output_text


from preferences import user_preferences

async def handle_commands(message, conversation_history):
    """Processes specific commands from a message. Returns True if a command is handled, otherwise False."""
    content_lower = message.content.lower()
    thread_id = message.channel.id

    if content_lower == "!ping":
        response_text = "Pong!"
        await message.channel.send(response_text)
        conversation_history[thread_id].append({"role": "assistant", "content": response_text})
        conversation_history[thread_id] = conversation_history[thread_id][-4:]
        return True

    if "!learning mode on" in content_lower:
        user_preferences["learning_mode"] = True
        response_text = "Learning mode enabled! I'll now provide detailed guidance to help you deeply understand topics."
        await message.channel.send(response_text)
        conversation_history[thread_id].append({"role": "assistant", "content": response_text})
        conversation_history[thread_id] = conversation_history[thread_id][-4:]
        return True

    if "!learning mode off" in content_lower:
        user_preferences["learning_mode"] = False
        response_text = "Q&A mode enabled. I'll give you quick answers going forward!"
        await message.channel.send(response_text)
        conversation_history[thread_id].append({"role": "assistant", "content": response_text})
        conversation_history[thread_id] = conversation_history[thread_id][-4:]
        return True

    return False 