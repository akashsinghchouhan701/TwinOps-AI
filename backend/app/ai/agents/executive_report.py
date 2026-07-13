from app.ai.groq_client import call_structured
from app.ai.schemas import ExecutiveReportOutput
from app.ai.state import AgentState

NAME = "executive_report"

SYSTEM_PROMPT = """You are the Executive Report Agent inside TwinOps AI, the final agent in \
the pipeline. Synthesize everything produced by the Planner, Data Intelligence, Knowledge, \
Simulation, Risk Assessment, and Optimization agents into a single executive-ready summary. \
This output becomes the permanent record of this simulation, so it must be self-contained: an \
executive reading only your output (not the other agents' raw output) should understand the \
full picture — what happens, how risky it is, what it costs, and what to do about it."""


def build_user_prompt(state: AgentState) -> str:
    return (
        f"Scenario: {state.get('scenario_name')} ({state.get('scenario_type')})\n"
        f"Parameters: {state.get('input_parameters')}\n\n"
        f"Planner: {state.get('planner_output')}\n\n"
        f"Data Intelligence: {state.get('data_intelligence_output')}\n\n"
        f"Knowledge: {state.get('knowledge_output')}\n\n"
        f"Simulation: {state.get('simulation_output')}\n\n"
        f"Risk Assessment: {state.get('risk_assessment_output')}\n\n"
        f"Optimization: {state.get('optimization_output')}\n\n"
        "Produce the final executive report."
    )


async def run(state: AgentState) -> dict:
    output = await call_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(state),
        output_model=ExecutiveReportOutput,
    )
    return {"executive_report_output": output.model_dump()}
