"""command_handlers.py

This module handles specific bot commands, removing command-handling logic from process_message to improve code clarity.
"""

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