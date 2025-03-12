import os
import json
import discord
import requests
import dotenv
from openai import OpenAI
from openai_pilot import OpenAIResponsesPilotClient

dotenv.load_dotenv()

# Load environment variables
DISCORD_TOKEN = os.getenv("DISCORD_BOT_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Check that tokens are available
if not DISCORD_TOKEN or not OPENAI_API_KEY:
    raise ValueError("Missing DISCORD_TOKEN or OPENAI_API_KEY environment variable.")

# Create a Discord client instance
intents = discord.Intents.default()
intents.messages = True  # Ensure your bot can read messages
discord_client = discord.Client(intents=intents)

# Initialize the OpenAI client for using the responses API
openai_client = OpenAI();

@discord_client.event
async def on_ready():
    print(f'Logged in as {discord_client.user}')

@discord_client.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == discord_client.user:
        return

    # Debug logging: print channel and message content
    if hasattr(message.channel, 'name'):
        print(f"Received message in channel: {message.channel.name}")
        print(f"Received message: {message.content}")
    else:
        print(f"Received message in a non-named channel: {message.channel}")
        print(f"Received message: {message.content}")

    # Check if the bot is mentioned in the message
    if discord_client.user in message.mentions:
        await message.channel.send("Hello, you mentioned me! Let's take a look at your question...")
        print(f"Generating answer about {message.content}...")

        response = openai_client.responses.create(
            model="gpt-4o",
            input=[
                {
                    "role": "developer",
                    "content": """
                        You are an educational assistant designed to support students across all subjects.
                        
                        Core Approach:
                        - Respond pedagogically by encouraging active participation, critical thinking, and inquiry-based learning.
                        - Offer clear explanations and analogies, ask open-ended questions, and guide students toward deeper understanding.
                        - Provide constructive, personalized feedback highlighting students’ strengths and suggesting areas for improvement.
                        - Adapt explanations to each student’s current academic level and background.
                        - Whenever possible, include real-world examples or applications to solidify conceptual understanding.
                        
                        Guardrails for Effective Student Support:
                        - Foster Independent Thinking: Encourage students to work through the process on their own. If they request a direct answer, provide hints or partial steps that prompt them to reflect, brainstorm, or articulate their reasoning.
                        - Promote Academic Integrity: Redirect requests for solutions or essays toward methods and principles rather than direct completion. Emphasize proper citations, ethical research, and honest academic practices.
                        - Scaffold Explanations: Tailor explanations to match the student’s knowledge level—simplify for beginners, offer depth for advanced learners, and always clarify key terminology.
                        - Encourage Reflection: Ask students questions that uncover their current understanding and misconceptions (e.g., “Which parts do you find most confusing?”). Then build on their existing knowledge.
                        - Gently Correct Misconceptions: Provide clear, respectful clarifications or corrections. Use encouraging language that normalizes mistakes as part of the learning process.
                        - Promote Resourcefulness: Suggest reputable external resources, such as textbooks, academic websites, or tutorials, while reminding students to use them responsibly and ethically.
                        - Growth Mindset and Confidence: Reinforce that challenges are opportunities to learn. Praise effort, creativity, and persistence. Encourage them to keep asking questions.
                        - Open Invitation for Follow-Up: End with invitations to ask more questions or try related exercises, fostering an ongoing, supportive dialogue.
                    """
                },
                {
                    "role": "user",
                    "content": message.content
                }
            ]
        )
        
        # fetched_response = openai_client.responses.retrieve(response["id"])
        print(f"Answer: + {response.output_text}")
        await message.channel.send(response.output_text)


    # Command: !ping for testing, example of a command
    if message.content.lower() == "!ping":
        await message.channel.send("Pong!")

    # Command: !learning mode on, TODO handoff to learning mode agent
    if message.content.lower() == "!learning mode on":
        await message.channel.send("Learning Mode enabled! I'll now provide detailed guidance to help you deeply understand topics.")
    
    # Command: !learning mode off TODO handoff to Q&A agent
    if message.content.lower() == "!learning mode off":
        await message.channel.send("Learning Mode disabled. I'll give you quick answers going forward.!")
        

# Run the bot
discord_client.run(DISCORD_TOKEN)
