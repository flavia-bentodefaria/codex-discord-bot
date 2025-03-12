import os
import json
import discord
import requests
import dotenv
from openai import OpenAI
from agents import Agent, InputGuardrail, GuardrailFunctionOutput, Runner
from pydantic import BaseModel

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

# helper classes
class HomeworkOutput(BaseModel):
    is_homework: bool
    reasoning: str

# user preferences
user_preferences = {
    "learning_mode": False,
    "learning_style": "none",
}

# Create agents
biology_inquiry_agent = Agent(
    name="Biology Inquiry Agent",
    handoff_description="Specialist agent for providing a inquiry style pedagogic experience.",
    instructions="You are an educational assistant designed to support students with biology questions. Respond pedagogically by encouraging active participation, critical thinking, and inquiry-based learning. Handoff if the user remains confused after two interactions.",
)

biology_lecture_agent = Agent(
    name="Biology Lecture Agent",
    handoff_description="Specialist agent for providing a lecture style pedagogic experience.",
    instructions="You are an educational assistant designed to support students with biology questions. Provide clear, structured, lecture-style explanations when receiving a handoff.",
)

guardrail_agent = Agent(
    name="Guardrail check",
    instructions="Check if the user is asking about homework.",
    output_type=HomeworkOutput,
)

async def homework_guardrail(ctx, agent, input_data):
    result = await Runner.run(guardrail_agent, input_data, context=ctx.context)
    final_output = result.final_output_as(HomeworkOutput)
    return GuardrailFunctionOutput(
        output_info=final_output,
        tripwire_triggered=not final_output.is_homework,
    )

triage_agent = Agent(
    name="Triage Agent",
    instructions="You determine which biology tutoring agent to use based on the user's question and specified learning style. The input will include a prefix in the format 'Learning style: [inquiry/lecture]'. Choose biology_inquiry_agent if the learning style is inquiry, or biology_lecture_agent if the learning style is lecture.",
    handoffs=[biology_inquiry_agent, biology_lecture_agent],
    # input_guardrails=[InputGuardrail(guardrail_function=homework_guardrail)],
)

async def send_message_in_chunks(channel, content, chunk_size=2000):
    """Splits content into chunks no larger than chunk_size and sends each chunk."""
    if len(content) <= chunk_size:
        await channel.send(content)
    else:
        for i in range(0, len(content), chunk_size):
            await channel.send(content[i:i+chunk_size])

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
        await send_message_in_chunks(message.channel, response.output_text)


    # Command: !ping for testing, example of a command
    if message.content.lower() == "!ping":
        await message.channel.send("Pong!")

    # Command: !learning mode on, TODO handoff to learning mode agent
    if message.content.lower() == "!learning mode on":
        user_preferences["learning_mode"] = True
        await message.channel.send("Learning mode enabled! I'll now provide detailed guidance to help you deeply understand topics.")
    
    # Command: !learning mode off TODO handoff to Q&A agent
    if message.content.lower() == "!learning mode off":
        user_preferences["learning_mode"] = False
        await message.channel.send("Q&A mode enabled. I'll give you quick answers going forward.!")
    
    # If learning mode is active, use the triage agent with the current learning style context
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

        # Append the current learning style to the input for context
        modified_input = f"Learning style: {user_preferences['learning_style']}. Question: {message.content}"
        result = await Runner.run(triage_agent, modified_input)
        await send_message_in_chunks(message.channel, result.final_output)
    else:
        # Q&A Mode: Use the responses API for quick, direct answers
        response = openai_client.responses.create(
            model="gpt-4o",
            input=[
                {
                    "role": "developer",
                    "content": "You are an educational assistant designed to support students across all subjects. Respond in a straightforward Q&A format."
                },
                {
                    "role": "user",
                    "content": message.content
                }
            ]
        )
        await send_message_in_chunks(message.channel, response.output_text)

# Run the bot
discord_client.run(DISCORD_TOKEN)
