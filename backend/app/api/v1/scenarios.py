import uuid
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.core import User
from app.models.twin import Scenario
from app.schemas.common import Page
from app.schemas.twin import ScenarioCreate, ScenarioRead
from app.services.audit_service import log_action
from app.services.base_service import CRUDService
from app.services.scenario_service import create_scenario

router = APIRouter(prefix="/scenarios", tags=["digital-twin"])
_service: CRUDService = CRUDService(Scenario)


@router.get("", response_model=Page[ScenarioRead])
async def list_scenarios(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Any:
    items, total = await _service.list(db, limit=limit, offset=offset)
    return Page(items=items, total=total, limit=limit, offset=offset)


@router.get("/{scenario_id}", response_model=ScenarioRead)
async def get_scenario(
    scenario_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Any:
    return await _service.get(db, scenario_id)


@router.post("", response_model=ScenarioRead, status_code=201)
async def create_scenario_endpoint(
    payload: ScenarioCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "executive", "analyst")),
) -> Any:
    scenario = await create_scenario(db, payload, created_by=current_user.id)
    await log_action(
        db,
        actor_id=current_user.id,
        action="scenario.create",
        entity_type="scenarios",
        entity_id=scenario.id,
        metadata={"scenario_type": scenario.scenario_type},
    )
    return scenario
