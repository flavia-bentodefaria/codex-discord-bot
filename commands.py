"""
This module processes incoming Discord messages for the bot.
It routes messages based on command triggers (like !ping, learning mode toggling, and Q&A responses),
and integrates with different agents for generating dynamic responses.
It is invoked by discord_client.py's message event handler and utilizes helper functions from helpers.py and configuration from agents_config.py.
"""
from helpers import generate_qa_response, send_message_in_chunks
from agents_config import triage_agent, user_preferences
from agents import Runner

# Global dictionary to store conversation history for each thread
conversation_history = {}

async def process_message(client, message):
    # Ignore messages from the bot itself
    if message.author == client.user:
        return

    # Get the thread ID (or channel ID if not in a thread)
    thread_id = message.channel.id

    # Initialize the conversation history for this thread if it doesn't exist
    if thread_id not in conversation_history:
        conversation_history[thread_id] = []

    # Append the new message to the conversation history
    conversation_history[thread_id].append(f"{message.author.name}: {message.content}")

    # Debugging: Print the current state of the conversation history
    print(f"Updated conversation history for thread {thread_id}: {conversation_history[thread_id]}")

    # Debug logging
    if hasattr(message.channel, 'name'):
        print(f"Received message in channel: {message.channel.name}")
        print(f"Received message: {message.content}")
    else:
        print(f"Received message in a non-named channel: {message.channel}")
        print(f"Received message: {message.content}")

    # Include the entire conversation history in the input to the OpenAI API
    history_text = "\n".join(conversation_history[thread_id])

    print(f"Historical text: {history_text}")
    # Create a dictionary to pass to generate_qa_response
    input_data = {
        "content": f"Conversation history:\n{history_text}\n\nCurrent message: {message.content}"
    }
    response = await generate_qa_response(input_data)
    print(f"Answer: {response}")
    await send_message_in_chunks(message.channel, response)

    # Command: !ping
    if message.content.lower() == "!ping":
        await message.channel.send("Pong!")
        return

    # Command: !learning mode on
    if message.content.lower() == "!learning mode on":
        user_preferences["learning_mode"] = True
        await message.channel.send("Learning mode enabled! I'll now provide detailed guidance to help you deeply understand topics.")
        return

    # Command: !learning mode off
    if message.content.lower() == "!learning mode off":
        user_preferences["learning_mode"] = False
        await message.channel.send("Q&A mode enabled. I'll give you quick answers going forward.!")
        return

    # If learning mode is active
    if user_preferences["learning_mode"]:
        # Check for learning style change command
        if message.content.lower().startswith("!change learning style "):
            learning_style = message.content.lower().split("!change learning style ", 1)[1].strip()
            if learning_style in ["inquiry", "lecture"]:
                user_preferences["learning_style"] = learning_style
                await message.channel.send(f"Learning style switched to {learning_style} mode.")
            else:
                await message.channel.send("Invalid learning style. Please choose either 'inquiry' or 'lecture'.")
            return

        # Append the current learning style to the question
        modified_input = f"Learning style: {user_preferences['learning_style']}. Question: {message.content}"
        result = await Runner.run(triage_agent, modified_input)
        await send_message_in_chunks(message.channel, result.final_output)
    else:
        # Q&A Mode: Use the responses API for quick, direct answers
        input_data = {
            "content": message.content
        }
        response = await generate_qa_response(input_data)
        await send_message_in_chunks(message.channel, response) 