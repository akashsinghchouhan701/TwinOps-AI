from app.ai.groq_client import call_structured
from app.ai.schemas import OptimizationOutput
from app.ai.state import AgentState

NAME = "optimization"

SYSTEM_PROMPT = """You are the Optimization Agent inside TwinOps AI. Given the simulation \
results and risk assessment, propose concrete, actionable improvements: cost reduction ideas, \
resource optimization ideas, and timeline optimization ideas. Recommendations must be specific \
to this scenario (not generic advice like 'communicate more') and should directly address the \
key_risks identified by the Risk Assessment Agent."""


def build_user_prompt(state: AgentState) -> str:
    return (
        f"Scenario: {state.get('scenario_name')} ({state.get('scenario_type')})\n\n"
        f"Simulation output: {state.get('simulation_output')}\n\n"
        f"Risk assessment: {state.get('risk_assessment_output')}\n\n"
        "Propose optimizations."
    )


async def run(state: AgentState) -> dict:
    output = await call_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(state),
        output_model=OptimizationOutput,
    )
    return {"optimization_output": output.model_dump()}
