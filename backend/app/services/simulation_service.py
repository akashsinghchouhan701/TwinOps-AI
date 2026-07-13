import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.twin import Scenario, Simulation
from app.schemas.twin import SimulationCreate


async def create_simulation(db: AsyncSession, data: SimulationCreate) -> Simulation:
    scenario = await db.get(Scenario, data.scenario_id)
    if scenario is None:
        raise NotFoundError(f"Scenario '{data.scenario_id}' not found")

    simulation = Simulation(scenario_id=data.scenario_id, status="queued")
    db.add(simulation)
    await db.flush()
    await db.refresh(simulation)
    return simulation


async def get_simulation(db: AsyncSession, id: uuid.UUID) -> Simulation:
    simulation = await db.get(Simulation, id)
    if simulation is None:
        raise NotFoundError(f"Simulation '{id}' not found")
    return simulation
