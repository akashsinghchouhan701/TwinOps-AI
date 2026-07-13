import time
from collections.abc import Callable

from langgraph.graph import END, START, StateGraph

from app.ai.agents import (
    data_intelligence,
    executive_report,
    knowledge,
    optimization,
    planner,
    risk_assessment,
    simulation,
)
from app.ai.state import AgentState
from app.core.logging_config import get_logger

logger = get_logger("app.ai.graph")

# --- Agent registry: the single place that defines pipeline order. ---
# To add a new agent later: write a module with NAME + async run(state)->dict,
# import it here, and add one line to this list — nothing else changes.
AGENT_REGISTRY: list[Callable] = [
    planner,
    data_intelligence,
    knowledge,
    simulation,
    risk_assessment,
    optimization,
    executive_report,
]


def _make_persisted_node(agent_module, sequence_order: int, persist_agent_run):
    """
    Wraps a pure agent module's `async run(state) -> dict` with AgentRun
    persistence (running -> completed/failed), without the agent module
    itself needing any knowledge of the database. `persist_agent_run` is an
    async callback (see orchestrator) that writes/updates the AgentRun row
    using the same AsyncSession the rest of the request uses.
    """

    async def node(state: AgentState) -> dict:
        await persist_agent_run(
            agent_name=agent_module.NAME,
            sequence_order=sequence_order,
            status="running",
            input_state=dict(state),
        )
        start = time.perf_counter()
        try:
            result = await agent_module.run(state)
        except Exception as exc:
            latency_ms = int((time.perf_counter() - start) * 1000)
            logger.error(
                "agent_run_failed",
                extra={"context": {"agent": agent_module.NAME, "error": str(exc)}},
            )
            await persist_agent_run(
                agent_name=agent_module.NAME,
                sequence_order=sequence_order,
                status="failed",
                output_state={"error": str(exc)},
                latency_ms=latency_ms,
            )
            raise

        latency_ms = int((time.perf_counter() - start) * 1000)
        output_key = f"{agent_module.NAME}_output"
        confidence = result.get(output_key, {}).get("confidence")
        await persist_agent_run(
            agent_name=agent_module.NAME,
            sequence_order=sequence_order,
            status="completed",
            output_state=result,
            confidence=confidence,
            latency_ms=latency_ms,
        )
        return result

    return node


def build_graph(persist_agent_run):
    """
    Builds and compiles the LangGraph pipeline. `persist_agent_run` is an
    async callback the orchestrator supplies for persisting AgentRun rows per
    step (kept out of the agent modules themselves so they stay pure and
    independently testable — a unit test can call `planner.run(state)`
    directly with no database involved at all).

    The graph is a linear chain built from AGENT_REGISTRY, but nothing about
    `add_node`/`add_edge` requires that — a future agent that needs to run in
    parallel with another, or conditionally, can be added with LangGraph's
    normal branching/fan-out primitives without touching existing nodes.
    """
    graph = StateGraph(AgentState)

    for i, agent_module in enumerate(AGENT_REGISTRY):
        graph.add_node(agent_module.NAME, _make_persisted_node(agent_module, i, persist_agent_run))

    graph.add_edge(START, AGENT_REGISTRY[0].NAME)
    for prev, nxt in zip(AGENT_REGISTRY, AGENT_REGISTRY[1:]):
        graph.add_edge(prev.NAME, nxt.NAME)
    graph.add_edge(AGENT_REGISTRY[-1].NAME, END)

    return graph.compile()
