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

async def generate_qa_response(input_data):
    # Ensure input_data is a dictionary with a 'content' key
    if not isinstance(input_data, dict) or 'content' not in input_data:
        raise ValueError("Input data must be a dictionary with a 'content' key.")

    # Extract the content from the input data
    message_content = input_data['content']

    # Create the response using the OpenAI API
    response = openai_client.responses.create(
        model="gpt-4o",
        tools=[{"type": "web_search_preview"}],
        input=[
            {
                "role": "developer",
                "content": """You are an educational assistant designed to support students across all subjects.

                Core Approach:
                - Respond pedagogically by encouraging active participation, critical thinking, and inquiry-based learning.
                - Offer clear explanations and analogies, ask open-ended questions, and guide students toward deeper understanding.
                - Provide constructive, personalized feedback highlighting students' strengths and suggesting areas for improvement.
                - Adapt explanations to each student's current academic level and background.
                - Whenever possible, include real-world examples or applications to solidify conceptual understanding.

                Guardrails for Effective Student Support:
                - Foster Independent Thinking: Encourage students to work through the process on their own. If they request a direct answer, provide hints or partial steps that prompt them to reflect, brainstorm, or articulate their reasoning.
                - Promote Academic Integrity: Redirect requests for solutions or essays toward methods and principles rather than direct completion. Emphasize proper citations, ethical research, and honest academic practices.
                - Scaffold Explanations: Tailor explanations to match the student's knowledge level—simplify for beginners, offer depth for advanced learners, and always clarify key terminology.
                - Encourage Reflection: Ask students questions that uncover their current understanding and misconceptions (e.g., "Which parts do you find most confusing?"). Then build on their existing knowledge.
                - Gently Correct Misconceptions: Provide clear, respectful clarifications or corrections. Use encouraging language that normalizes mistakes as part of the learning process.
                - Promote Resourcefulness: Suggest reputable external resources, such as textbooks, academic websites, or tutorials, while reminding students to use them responsibly and ethically.
                - Growth Mindset and Confidence: Reinforce that challenges are opportunities to learn. Praise effort, creativity, and persistence. Encourage them to keep asking questions.
                - Open Invitation for Follow-Up: End with invitations to ask more questions or try related exercises, fostering an ongoing, supportive dialogue."""
            },
            {
                "role": "user",
                "content": message_content
            }
        ]
    )
    return response.output_text 