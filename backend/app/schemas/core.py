import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# --- Department ---
class DepartmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    headcount_target: int = Field(default=0, ge=0)


class DepartmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    headcount_target: int | None = Field(default=None, ge=0)


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    headcount_target: int
    created_at: datetime


# --- Employee ---
class EmployeeCreate(BaseModel):
    department_id: uuid.UUID
    full_name: str = Field(min_length=1, max_length=255)
    title: str = Field(min_length=1, max_length=150)
    availability_pct: Decimal = Field(default=Decimal("100"), ge=0, le=100)
    hourly_cost: Decimal = Field(default=Decimal("0"), ge=0)
    hired_at: date | None = None


class EmployeeUpdate(BaseModel):
    department_id: uuid.UUID | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    title: str | None = Field(default=None, min_length=1, max_length=150)
    availability_pct: Decimal | None = Field(default=None, ge=0, le=100)
    hourly_cost: Decimal | None = Field(default=None, ge=0)


class EmployeeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    department_id: uuid.UUID
    full_name: str
    title: str
    availability_pct: Decimal
    hourly_cost: Decimal
    hired_at: date
    created_at: datetime


# --- Project ---
class ProjectCreate(BaseModel):
    department_id: uuid.UUID
    name: str = Field(min_length=1, max_length=255)
    status: str = Field(default="active")
    budget: Decimal = Field(default=Decimal("0"), ge=0)
    start_date: date | None = None
    end_date: date | None = None


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    status: str | None = None
    budget: Decimal | None = Field(default=None, ge=0)
    end_date: date | None = None


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    department_id: uuid.UUID
    name: str
    status: str
    budget: Decimal
    start_date: date
    end_date: date | None
    created_at: datetime
