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

    # Command: !ping
    if message.content.lower() == "!ping":
        await message.channel.send("Pong!")
        return

    # Command: !learning mode on
    if "!learning mode on" in message.content.lower():
        user_preferences["learning_mode"] = True
        await message.channel.send("Learning mode enabled! I'll now provide detailed guidance to help you deeply understand topics.")
        return

    # Command: !learning mode off
    if "!learning mode off" in message.content.lower():
        user_preferences["learning_mode"] = False
        await message.channel.send("Q&A mode enabled. I'll give you quick answers going forward!")
        return



### THE IMPORTANT STUFF FOR GEORGIA TECH!


    
    # send to triage agent if learning mode is on
    if user_preferences["learning_mode"]:
        print(f"agent mode: on. sending to triage agent")
        result = await Runner.run(triage_agent, message.content)
        await send_message_in_chunks(message.channel, result.final_output)
    else:
        input_data = {
            "content": message.content
        }
        print(f"normal qa mode")
        response = await generate_qa_response(input_data)
        await send_message_in_chunks(message.channel, response) 
    
    
    
    
    """
    ### Example of how to use the InputGuardrailTripwireTriggered exception
    
    
    if user_preferences["learning_mode"]:
        print(f"agent mode: on. sending to triage agent")
        try:
            result = await Runner.run(triage_agent, message.content)
            print(result.final_output)
            # If the guardrail didn't trigger, we use the result as the input for the next run
            await send_message_in_chunks(message.channel, result.final_output)
        except InputGuardrailTripwireTriggered:
            # If the guardrail triggered, we instead add a refusal message to the input
            refusal_message = "Sorry, I can only help with homework while you're in learning mode."
            print(refusal_message)
            await send_message_in_chunks(message.channel, refusal_message)
    else:
        input_data = {
            "content": message.content
        }
        print(f"normal qa mode")
        response = await generate_qa_response(input_data)
        await send_message_in_chunks(message.channel, response) 
   """     