"""
This module defines configuration for the tutoring agents used in the application.
It includes definitions for specialized agents (e.g. for biology tutoring), user learning preferences,
and guardrail functions for homework validation.
It is used by commands.py to route questions and select the appropriate tutoring agent based on user preferences and learning styles.
"""
from pydantic import BaseModel
from agents import Agent, InputGuardrail, GuardrailFunctionOutput, Runner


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
    handoff_description="Specialist agent for providing an inquiry style pedagogic experience.",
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