from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    """
    Shared state threaded through the LangGraph pipeline. `total=False` means
    every key is optional — each agent only needs to read the keys written by
    agents before it, and writes exactly one new key of its own. This is what
    makes the graph extensible: a new agent added later just reads whatever
    upstream keys it needs and writes `<its_name>_output`, without any other
    agent's code changing.
    """

    # --- input context, set once by the orchestrator before the graph runs ---
    simulation_id: str
    scenario_id: str
    scenario_name: str
    scenario_type: str
    input_parameters: dict[str, Any]
    # real data pulled from Postgres by the orchestrator so agents reason over
    # actual business data instead of inventing numbers
    operational_context: dict[str, Any]

    # --- one output key per agent, populated progressively as the graph runs ---
    planner_output: dict[str, Any]
    data_intelligence_output: dict[str, Any]
    knowledge_output: dict[str, Any]
    simulation_output: dict[str, Any]
    risk_assessment_output: dict[str, Any]
    optimization_output: dict[str, Any]
    executive_report_output: dict[str, Any]

    # accumulated non-fatal issues (e.g. "knowledge base had zero documents")
    warnings: list[str]
