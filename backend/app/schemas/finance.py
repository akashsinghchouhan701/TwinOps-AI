import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# --- Budget ---
class BudgetCreate(BaseModel):
    department_id: uuid.UUID
    fiscal_period: str = Field(min_length=1, max_length=20)
    allocated: Decimal = Field(default=Decimal("0"), ge=0)
    spent: Decimal = Field(default=Decimal("0"), ge=0)


class BudgetUpdate(BaseModel):
    allocated: Decimal | None = Field(default=None, ge=0)
    spent: Decimal | None = Field(default=None, ge=0)


class BudgetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    department_id: uuid.UUID
    fiscal_period: str
    allocated: Decimal
    spent: Decimal
    created_at: datetime
    updated_at: datetime


# --- Revenue Record ---
class RevenueRecordCreate(BaseModel):
    period: date
    amount: Decimal
    segment: str | None = Field(default=None, max_length=150)


class RevenueRecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    period: date
    amount: Decimal
    segment: str | None
    created_at: datetime


# --- Cloud Usage ---
class CloudUsageCreate(BaseModel):
    period: date
    provider: str = Field(min_length=1, max_length=50)
    cost: Decimal = Field(ge=0)
    usage_units: Decimal = Field(ge=0)


class CloudUsageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    period: date
    provider: str
    cost: Decimal
    usage_units: Decimal
    created_at: datetime


# --- Business KPI ---
class BusinessKPICreate(BaseModel):
    period: date
    kpi_name: str = Field(min_length=1, max_length=150)
    kpi_value: Decimal
    unit: str | None = Field(default=None, max_length=50)


class BusinessKPIRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    period: date
    kpi_name: str
    kpi_value: Decimal
    unit: str | None
    created_at: datetime
