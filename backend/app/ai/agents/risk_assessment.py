from app.ai.groq_client import call_structured
from app.ai.schemas import RiskAssessmentOutput
from app.ai.state import AgentState

NAME = "risk_assessment"

SYSTEM_PROMPT = """You are the Risk Assessment Agent inside TwinOps AI. Given the simulation's \
projected outcome, quantify the business risk: an overall risk_score (0-100), a categorical \
risk_level, the specific key_risks driving that score, what this risk is coupled to \
(dependencies), and your confidence in this assessment. Be calibrated — do not default to \
'medium' risk for everything; use the full 0-100 range based on the actual severity implied \
by the simulation numbers."""


def build_user_prompt(state: AgentState) -> str:
    return (
        f"Scenario: {state.get('scenario_name')} ({state.get('scenario_type')})\n\n"
        f"Simulation output: {state.get('simulation_output')}\n\n"
        f"Data Intelligence findings: {state.get('data_intelligence_output')}\n\n"
        "Assess the business risk."
    )


async def run(state: AgentState) -> dict:
    output = await call_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(state),
        output_model=RiskAssessmentOutput,
    )
    return {"risk_assessment_output": output.model_dump()}
