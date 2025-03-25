"""
This module defines configuration for the tutoring agents used in the application.
It includes definitions for specialized agents (e.g. for biology tutoring), user learning preferences,
and guardrail functions for homework validation.
It is used by commands.py to route questions and select the appropriate tutoring agent based on user preferences and learning styles.
"""
from pydantic import BaseModel
from agents import Agent, InputGuardrail, GuardrailFunctionOutput, Runner, WebSearchTool, trace
from helpers import toggle_learning_mode
from preferences import user_preferences


# Guardrails
class HomeworkOutput(BaseModel):
    is_homework: bool
    reasoning: str
    
guardrail_agent = Agent(
    name="Guardrail check",
    instructions="Check if the user is asking about homework or learning mode.",
    output_type=HomeworkOutput,
)

async def homework_guardrail(ctx, agent, input_data):
    result = await Runner.run(guardrail_agent, input_data, context=ctx.context)
    final_output = result.final_output_as(HomeworkOutput)
    return GuardrailFunctionOutput(
        output_info=final_output,
        tripwire_triggered=not final_output.is_homework,
    )
    
    

# Agents
# Learning Settings
learning_settings_agent = Agent(
    name="Learning Settings Agent",
    instructions="You update the user's learning preferences based on the user's input. You can turn learning mode on or off.",
    tools=[toggle_learning_mode],
)

# Tutor Agents
biology_agent = Agent(
    name="Biology Agent",
    instructions="You are an educational assistant designed to support students with biology questions, attempting to drive user understanding of the topic. Ask the user follow up questions to help them understand their own thinking.",
)

history_agent = Agent(
    name="History Agent",
    instructions="You are an educational assistant designed to support students with history questions, attempting to drive user understanding of the topic. Use the WebSearchTool to find information on the latest news and events.",
    tools=[WebSearchTool(user_location={"type": "approximate", "city": "New York"})],
)

general_tutor_agent = Agent(
    name="General Tutor Agent",
    instructions="You are an educational assistant designed to support students with general academic questions, attempting to drive user understanding of the topic. Ask the user follow up questions to help them understand their own thinking.",
)

academic_field_agent = Agent(
    name="Academic Field Agent",
    instructions="Hand off to agents that specialize in different academic fields based on the user's question. If unsure, handoff to the General Tutor Agent.",
    handoffs=[biology_agent, general_tutor_agent, history_agent],
)

triage_agent = Agent(
    name="Triage Agent",
    instructions="Handoff to the appropriate agent based on the user's question. Any academic-related question should be handed off to the academic field agent.",
    handoffs=[learning_settings_agent, academic_field_agent],
    # input_guardrails=[InputGuardrail(guardrail_function=homework_guardrail)],
) 