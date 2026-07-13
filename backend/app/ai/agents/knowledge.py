import asyncio

from app.ai import rag_service
from app.ai.groq_client import call_structured
from app.ai.schemas import KnowledgeOutput
from app.ai.state import AgentState

NAME = "knowledge"

SYSTEM_PROMPT = """You are the Knowledge Agent inside TwinOps AI. You are given retrieved \
excerpts (if any) from the company's SOPs, policies, contracts, and prior reports, relevant \
to the current scenario. Summarize what guidance, if any, these documents provide. If no \
documents were retrieved, say so plainly in retrieval_summary and set \
has_relevant_documents to false — do not fabricate policy guidance that wasn't retrieved."""


def build_user_prompt(state: AgentState, retrieved: list[dict]) -> str:
    scenario_name = state.get("scenario_name")
    scenario_type = state.get("scenario_type")
    if not retrieved:
        excerpts_text = "(no documents retrieved from the knowledge base)"
    else:
        excerpts_text = "\n\n".join(
            f"[Source: {r['metadata'].get('title', 'unknown')}]\n{r['text']}" for r in retrieved
        )
    return (
        f"Scenario: {scenario_name} ({scenario_type})\n\n"
        f"Retrieved knowledge base excerpts:\n{excerpts_text}\n\n"
        "Summarize any relevant guidance for this scenario."
    )


async def run(state: AgentState) -> dict:
    query_text = f"{state.get('scenario_name')} {state.get('scenario_type')}"
    # chromadb's client is synchronous/blocking (network + local embedding
    # inference) — offload to a thread so it doesn't stall the event loop
    # that the rest of the async pipeline (and the FastAPI server) runs on.
    retrieved = await asyncio.to_thread(rag_service.query, query_text, 3)

    output = await call_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(state, retrieved),
        output_model=KnowledgeOutput,
    )
    result = output.model_dump()

    updates: dict = {"knowledge_output": result}
    if not retrieved:
        updates["warnings"] = [*state.get("warnings", []), "Knowledge base had zero documents to retrieve from."]
    return updates
