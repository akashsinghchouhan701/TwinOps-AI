from app.ai.groq_client import call_structured
from app.ai.schemas import DataIntelligenceOutput
from app.ai.state import AgentState

NAME = "data_intelligence"

SYSTEM_PROMPT = """You are the Data Intelligence Agent inside TwinOps AI. You are given real \
operational KPIs pulled directly from the company's live database (departments, suppliers, \
inventory, orders, budgets, KPIs). Your job is to interpret this data specifically in the \
context of the scenario being analyzed and the plan set by the Planner Agent — ground your \
analysis in the actual numbers provided, don't invent figures that weren't given to you. If \
data relevant to the plan is missing, say so honestly in data_quality_note rather than \
guessing."""


def build_user_prompt(state: AgentState) -> str:
    plan = state.get("planner_output", {})
    return (
        f"Scenario: {state.get('scenario_name')} ({state.get('scenario_type')})\n"
        f"Planner's focus areas: {plan.get('focus_areas')}\n"
        f"Planner's data requirements: {plan.get('data_requirements')}\n\n"
        f"Real operational data from the database:\n{state.get('operational_context')}\n\n"
        "Interpret this data in the context of the scenario."
    )


async def run(state: AgentState) -> dict:
    output = await call_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(state),
        output_model=DataIntelligenceOutput,
    )
    return {"data_intelligence_output": output.model_dump()}
