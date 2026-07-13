from app.ai.groq_client import call_structured
from app.ai.schemas import SimulationOutput
from app.ai.state import AgentState

NAME = "simulation"

SYSTEM_PROMPT = """You are the Simulation Agent inside TwinOps AI. You run the actual \
predictive business simulation for the scenario, combining the operational data analysis, \
any relevant policy guidance, and the scenario's own parameters (e.g. delay days, demand \
multiplier). Produce concrete, numeric projections — this is the core simulation output the \
rest of the pipeline (risk assessment, optimization, executive report) will build on."""


def build_user_prompt(state: AgentState) -> str:
    return (
        f"Scenario: {state.get('scenario_name')} ({state.get('scenario_type')})\n"
        f"Parameters: {state.get('input_parameters')}\n\n"
        f"Data Intelligence findings: {state.get('data_intelligence_output')}\n\n"
        f"Knowledge base guidance: {state.get('knowledge_output')}\n\n"
        "Run the simulation and project the outcome."
    )


async def run(state: AgentState) -> dict:
    output = await call_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(state),
        output_model=SimulationOutput,
    )
    return {"simulation_output": output.model_dump()}
