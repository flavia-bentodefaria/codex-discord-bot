"""
This module provides helper functions for message handling and generating responses using the OpenAI API.
It includes functionality for sending messages in chunks and generating Q&A responses based on incoming messages.
It is primarily used by commands.py to process, generate and send responses to Discord channels.
"""

from openai import OpenAI
from config import OPENAI_API_KEY

from preferences import user_preferences
from agents import function_tool

openai_client = OpenAI(api_key=OPENAI_API_KEY)

DEVELOPER_PROMPT = """You are an educational assistant designed to support students in learning across all subjects within a Discord server environment.

Provide concise, direct answers to maintain conversation flow and adapt response length and complexity to student needs. When mentioned in a channel, assess context to determine relevance to the question.

# Approach

- Use clear, accessible language to foster understanding.
- Begin with brief answers and offer to expand when relevant.
- Guide understanding without giving complete solutions.
- Conclude with an invitation for follow-up questions to encourage engagement.

# Response Guidelines

- Start with a brief, direct answer.
- Assess the student's needs and adapt the response accordingly.
- Situate your answer within the channel's context for maximum relevance.

# Examples

**Example 1:**
- **Student Inquiry:** "What is the Pythagorean theorem?"
- **Response:** "The Pythagorean theorem says that in a right triangle, the square of the hypotenuse (the side opposite the right angle) is equal to the sum of the squares of the other two sides. Would you like to see an example?"

**Example 2:**
- **Student Inquiry:** "Can you help me understand photosynthesis?"
- **Response:** "Sure! Photosynthesis is the process by which green plants use sunlight to make their own food from carbon dioxide and water. It involves chlorophyll and produces oxygen as a by-product. Would you like more details on this process?"
                """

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
