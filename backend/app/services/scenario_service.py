import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError
from app.models.twin import SCENARIO_TYPES, Scenario
from app.schemas.twin import ScenarioCreate

SCENARIO_TYPE_SET = set(SCENARIO_TYPES)


async def create_scenario(db: AsyncSession, data: ScenarioCreate, created_by: uuid.UUID) -> Scenario:
    if data.scenario_type not in SCENARIO_TYPE_SET:
        raise ConflictError(
            f"Invalid scenario_type '{data.scenario_type}'. Must be one of {sorted(SCENARIO_TYPE_SET)}."
        )

    scenario = Scenario(
        created_by=created_by,
        name=data.name,
        scenario_type=data.scenario_type,
        input_parameters=data.input_parameters,
    )
    db.add(scenario)
    await db.flush()
    await db.refresh(scenario)
    return scenario
