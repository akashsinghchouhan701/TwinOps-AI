import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.graph import build_graph
from app.ai.state import AgentState
from app.core.exceptions import NotFoundError
from app.core.logging_config import get_logger
from app.models.core import Department
from app.models.finance import Budget, BusinessKPI
from app.models.supply_chain import InventoryItem, Order, Supplier
from app.models.twin import AgentRun, Scenario, Simulation

logger = get_logger("app.services.simulation_orchestrator")


async def _gather_operational_context(db: AsyncSession) -> dict[str, Any]:
    """
    Pulls a compact, real snapshot of current operational data from Postgres
    so the Data Intelligence and Risk Assessment agents reason over actual
    numbers instead of inventing them. Deliberately lightweight (a handful of
    aggregate queries) rather than dumping entire tables into the prompt.
    """
    department_count = (await db.execute(select(func.count()).select_from(Department))).scalar_one()

    avg_supplier_reliability = (
        await db.execute(select(func.avg(Supplier.reliability_score)))
    ).scalar_one() or 0

    low_stock_items = (
        await db.execute(
            select(func.count())
            .select_from(InventoryItem)
            .where(InventoryItem.quantity_on_hand <= InventoryItem.reorder_point)
        )
    ).scalar_one()

    delayed_orders = (
        await db.execute(select(func.count()).select_from(Order).where(Order.status == "delayed"))
    ).scalar_one()

    pending_orders = (
        await db.execute(select(func.count()).select_from(Order).where(Order.status == "pending"))
    ).scalar_one()

    total_allocated = (await db.execute(select(func.sum(Budget.allocated)))).scalar_one() or 0
    total_spent = (await db.execute(select(func.sum(Budget.spent)))).scalar_one() or 0

    recent_kpis_stmt = select(BusinessKPI).order_by(BusinessKPI.period.desc()).limit(10)
    recent_kpis = (await db.execute(recent_kpis_stmt)).scalars().all()

    return {
        "department_count": department_count,
        "avg_supplier_reliability_score": float(avg_supplier_reliability),
        "inventory_items_at_or_below_reorder_point": low_stock_items,
        "delayed_orders": delayed_orders,
        "pending_orders": pending_orders,
        "total_budget_allocated": float(total_allocated),
        "total_budget_spent": float(total_spent),
        "recent_kpis": [
            {"name": k.kpi_name, "value": float(k.kpi_value), "unit": k.unit, "period": str(k.period)}
            for k in recent_kpis
        ],
    }


def _make_persist_agent_run(db: AsyncSession, simulation_id: uuid.UUID):
    """
    Returns an async callback matching the signature `build_graph()` expects.
    Tracks one AgentRun row per agent across its two calls (running, then
    completed/failed) so each agent gets exactly one row, not two. Commits
    after every write (not just once at the end of the request) so other
    concurrent requests can observe simulation progress in near-real-time —
    this is the fix identified in the Milestone 3 architecture review.
    """
    rows: dict[str, AgentRun] = {}

    async def persist_agent_run(
        *,
        agent_name: str,
        sequence_order: int,
        status: str,
        input_state: dict | None = None,
        output_state: dict | None = None,
        confidence: float | None = None,
        latency_ms: int | None = None,
    ) -> None:
        now = datetime.now(timezone.utc)
        row = rows.get(agent_name)

        if row is None:
            row = AgentRun(
                simulation_id=simulation_id,
                agent_name=agent_name,
                sequence_order=sequence_order,
                status=status,
                input_state=input_state,
                started_at=now,
            )
            db.add(row)
            rows[agent_name] = row
        else:
            row.status = status
            if output_state is not None:
                row.output_state = output_state
            if confidence is not None:
                row.confidence = confidence
            if latency_ms is not None:
                row.latency_ms = latency_ms
            if status in ("completed", "failed"):
                row.completed_at = now

        await db.flush()
        await db.commit()

    return persist_agent_run


async def run_simulation(db: AsyncSession, simulation_id: uuid.UUID) -> Simulation:
    """
    Executes the full 7-agent LangGraph pipeline for a queued simulation.
    Always returns the Simulation row (status 'completed' or 'failed') rather
    than raising — a failed agent run (e.g. missing Groq key) is a normal,
    inspectable outcome, not a 500 error, so callers can show the person why
    it failed instead of just seeing a generic server error.
    """
    simulation = await db.get(Simulation, simulation_id)
    if simulation is None:
        raise NotFoundError(f"Simulation '{simulation_id}' not found")

    scenario = await db.get(Scenario, simulation.scenario_id)
    if scenario is None:
        raise NotFoundError(f"Scenario '{simulation.scenario_id}' not found for this simulation")

    simulation.status = "running"
    simulation.started_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(simulation)

    initial_state: AgentState = {
        "simulation_id": str(simulation.id),
        "scenario_id": str(scenario.id),
        "scenario_name": scenario.name,
        "scenario_type": scenario.scenario_type,
        "input_parameters": scenario.input_parameters,
        "operational_context": await _gather_operational_context(db),
        "warnings": [],
    }

    persist_agent_run = _make_persist_agent_run(db, simulation.id)
    graph = build_graph(persist_agent_run)

    try:
        final_state: AgentState = await graph.ainvoke(initial_state)
        report = final_state.get("executive_report_output")
        if report is None:
            raise RuntimeError("Executive Report Agent did not produce output")

        simulation.status = "completed"
        simulation.business_impact_summary = report["business_impact_summary"]
        simulation.revenue_impact = report["revenue_impact"]
        simulation.cost_impact = report["cost_impact"]
        simulation.risk_score = report["overall_risk_score"]
        simulation.operational_health = report["operational_health"]
        simulation.recommendations = report["top_recommendations"]
        simulation.completed_at = datetime.now(timezone.utc)

    except Exception as exc:  # noqa: BLE001 - a failed pipeline is a valid, inspectable outcome
        logger.error(
            "simulation_run_failed",
            extra={"context": {"simulation_id": str(simulation.id), "error": str(exc)}},
        )
        simulation.status = "failed"
        simulation.business_impact_summary = f"Simulation failed: {exc}"
        simulation.completed_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(simulation)
    return simulation
