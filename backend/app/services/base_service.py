import uuid
from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class CRUDService(Generic[ModelT]):
    """
    Generic CRUD operations for a single SQLAlchemy model. Entity-specific
    services (e.g. SimulationService) either wrap an instance of this for
    the boring parts, or bypass it entirely when the operation has real
    business logic that doesn't fit the generic shape.
    """

    def __init__(self, model: type[ModelT]):
        self.model = model
        self.entity_name = model.__tablename__.rstrip("s")  # good enough for error messages

    async def list(
        self,
        db: AsyncSession,
        limit: int = 50,
        offset: int = 0,
        filters: dict[str, Any] | None = None,
    ) -> tuple[list[ModelT], int]:
        stmt = select(self.model)
        count_stmt = select(func.count()).select_from(self.model)

        if filters:
            for field, value in filters.items():
                if value is None:
                    continue
                column = getattr(self.model, field)
                stmt = stmt.where(column == value)
                count_stmt = count_stmt.where(column == value)

        stmt = stmt.limit(limit).offset(offset)

        total = (await db.execute(count_stmt)).scalar_one()
        items = (await db.execute(stmt)).scalars().all()
        return list(items), total

    async def get(self, db: AsyncSession, id: uuid.UUID) -> ModelT:
        obj = await db.get(self.model, id)
        if obj is None:
            raise NotFoundError(f"{self.entity_name} '{id}' not found")
        return obj

    async def create(self, db: AsyncSession, data: dict[str, Any]) -> ModelT:
        obj = self.model(**data)
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update(self, db: AsyncSession, id: uuid.UUID, data: dict[str, Any]) -> ModelT:
        """
        Applies every field present in `data`. Callers are expected to pass
        an already-filtered dict (e.g. via Pydantic's `exclude_unset=True`,
        as `build_crud_router` does) containing only fields the client
        actually provided in the PATCH body. Do NOT re-filter `value is not
        None` here: that would silently ignore an explicit `{"field": null}`
        sent by the client to clear a nullable column (e.g.
        `EmployeeUpdate.department_id` to unassign an employee), since
        "not provided" is already handled upstream by `exclude_unset=True`
        and "explicitly set to null" is a distinct, valid intent.
        """
        obj = await self.get(db, id)
        for field, value in data.items():
            setattr(obj, field, value)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def delete(self, db: AsyncSession, id: uuid.UUID) -> None:
        obj = await self.get(db, id)
        await db.delete(obj)
        await db.flush()
