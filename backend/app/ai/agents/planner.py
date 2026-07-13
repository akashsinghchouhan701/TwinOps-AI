from app.ai.groq_client import call_structured
from app.ai.schemas import PlannerOutput
from app.ai.state import AgentState

NAME = "planner"

SYSTEM_PROMPT = """You are the Planner Agent inside TwinOps AI, an enterprise digital-twin \
decision intelligence platform. Given a business scenario, you decide what the rest of the \
analysis pipeline (data intelligence, knowledge retrieval, simulation, risk assessment, \
optimization, and executive reporting) should focus on. You do not run the simulation \
yourself — you set up the plan for the agents that come after you. Be concrete and specific \
to the scenario type, not generic."""


def build_user_prompt(state: AgentState) -> str:
    return (
        f"Scenario: {state.get('scenario_name')}\n"
        f"Type: {state.get('scenario_type')}\n"
        f"Parameters: {state.get('input_parameters')}\n\n"
        "Produce an execution plan for analyzing this scenario."
    )


async def run(state: AgentState) -> dict:
    output = await call_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(state),
        output_model=PlannerOutput,
    )
    return {"planner_output": output.model_dump()}
