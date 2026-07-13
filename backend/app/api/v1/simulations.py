import uuid
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_roles
from app.core.exceptions import ConflictError
from app.db.session import get_db
from app.models.core import User
from app.models.twin import AgentRun, Simulation
from app.schemas.common import Page
from app.schemas.twin import AgentRunRead, SimulationCreate, SimulationRead
from app.services.audit_service import log_action
from app.services.base_service import CRUDService
from app.services.simulation_orchestrator import run_simulation
from app.services.simulation_service import create_simulation, get_simulation

router = APIRouter(prefix="/simulations", tags=["digital-twin"])
_service: CRUDService = CRUDService(Simulation)


@router.get("", response_model=Page[SimulationRead])
async def list_simulations(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Any:
    items, total = await _service.list(db, limit=limit, offset=offset)
    return Page(items=items, total=total, limit=limit, offset=offset)


@router.get("/{simulation_id}", response_model=SimulationRead)
async def get_simulation_endpoint(
    simulation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Any:
    return await get_simulation(db, simulation_id)


@router.get("/{simulation_id}/agent-runs", response_model=list[AgentRunRead])
async def list_agent_runs(
    simulation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Any:
    # Validates the simulation exists (404s cleanly) before returning its trace.
    await get_simulation(db, simulation_id)
    stmt = (
        select(AgentRun)
        .where(AgentRun.simulation_id == simulation_id)
        .order_by(AgentRun.sequence_order)
    )
    return (await db.execute(stmt)).scalars().all()


@router.post("", response_model=SimulationRead, status_code=201)
async def create_simulation_endpoint(
    payload: SimulationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "executive", "analyst")),
) -> Any:
    simulation = await create_simulation(db, payload)
    await log_action(
        db,
        actor_id=current_user.id,
        action="simulation.create",
        entity_type="simulations",
        entity_id=simulation.id,
        metadata={"scenario_id": str(payload.scenario_id)},
    )
    return simulation


@router.post("/{simulation_id}/run", response_model=SimulationRead)
async def run_simulation_endpoint(
    simulation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "executive", "analyst")),
) -> Any:
    """
    Triggers the 7-agent LangGraph pipeline (Planner -> Data Intelligence ->
    Knowledge -> Simulation -> Risk Assessment -> Optimization -> Executive
    Report) for a queued simulation. Runs synchronously within the request —
    for a hackathon-scale demo this is simpler and more debuggable than a
    background job queue; the tradeoff is the HTTP request stays open for the
    duration of all 7 LLM calls (typically well under the platform's request
    timeout). Returns the simulation with status 'completed' or 'failed' —
    a failed agent run is a normal, inspectable result, not a 500.
    """
    simulation = await get_simulation(db, simulation_id)
    if simulation.status not in ("queued", "failed"):
        raise ConflictError(
            f"Simulation is '{simulation.status}' and cannot be re-run from this state. "
            "Only 'queued' or 'failed' simulations can be run."
        )

    result = await run_simulation(db, simulation_id)
    await log_action(
        db,
        actor_id=current_user.id,
        action="simulation.run",
        entity_type="simulations",
        entity_id=simulation_id,
        metadata={"result_status": result.status},
    )
    return result
