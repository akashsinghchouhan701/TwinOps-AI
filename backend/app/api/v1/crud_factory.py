import uuid
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.core import User
from app.schemas.common import Page
from app.services.audit_service import log_action
from app.services.base_service import CRUDService


def build_crud_router(
    *,
    model: type,
    create_schema: type[BaseModel],
    read_schema: type[BaseModel],
    update_schema: type[BaseModel] | None,
    prefix: str,
    tags: list[str],
    write_roles: tuple[str, ...] = ("admin", "analyst"),
    delete_roles: tuple[str, ...] = ("admin",),
) -> APIRouter:
    router = APIRouter(prefix=prefix, tags=tags)
    service: CRUDService = CRUDService(model)
    entity_type = model.__tablename__

    @router.get("", response_model=Page[read_schema], summary=f"List {entity_type}")
    async def list_items(
        limit: int = Query(default=50, ge=1, le=200),
        offset: int = Query(default=0, ge=0),
        db: AsyncSession = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> Any:
        items, total = await service.list(db, limit=limit, offset=offset)
        return Page(items=items, total=total, limit=limit, offset=offset)

    @router.get("/{item_id}", response_model=read_schema, summary=f"Get one {entity_type}")
    async def get_item(
        item_id: uuid.UUID,
        db: AsyncSession = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> Any:
        return await service.get(db, item_id)

    @router.post(
        "",
        response_model=read_schema,
        status_code=201,
        summary=f"Create {entity_type}",
    )
    async def create_item(
        payload: create_schema,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_roles(*write_roles)),
    ) -> Any:
        obj = await service.create(db, payload.model_dump())
        await log_action(
            db,
            actor_id=current_user.id,
            action=f"{entity_type}.create",
            entity_type=entity_type,
            entity_id=obj.id,
        )
        return obj

    if update_schema is not None:

        @router.patch("/{item_id}", response_model=read_schema, summary=f"Update {entity_type}")
        async def update_item(
            item_id: uuid.UUID,
            payload: update_schema,
            db: AsyncSession = Depends(get_db),
            current_user: User = Depends(require_roles(*write_roles)),
        ) -> Any:
            obj = await service.update(db, item_id, payload.model_dump(exclude_unset=True))
            await log_action(
                db,
                actor_id=current_user.id,
                action=f"{entity_type}.update",
                entity_type=entity_type,
                entity_id=obj.id,
            )
            return obj

    @router.delete("/{item_id}", status_code=204, summary=f"Delete {entity_type}")
    async def delete_item(
        item_id: uuid.UUID,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_roles(*delete_roles)),
    ) -> None:
        await service.delete(db, item_id)
        await log_action(
            db,
            actor_id=current_user.id,
            action=f"{entity_type}.delete",
            entity_type=entity_type,
            entity_id=item_id,
        )

    return router
