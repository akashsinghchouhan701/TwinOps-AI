import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# --- Supplier ---
class SupplierCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    reliability_score: Decimal = Field(default=Decimal("90"), ge=0, le=100)
    avg_lead_time_days: int = Field(default=7, ge=0)


class SupplierUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    reliability_score: Decimal | None = Field(default=None, ge=0, le=100)
    avg_lead_time_days: int | None = Field(default=None, ge=0)


class SupplierRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    reliability_score: Decimal
    avg_lead_time_days: int
    created_at: datetime


# --- Inventory Item ---
class InventoryItemCreate(BaseModel):
    supplier_id: uuid.UUID
    sku: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=255)
    quantity_on_hand: int = Field(default=0, ge=0)
    reorder_point: int = Field(default=0, ge=0)
    unit_cost: Decimal = Field(default=Decimal("0"), ge=0)


class InventoryItemUpdate(BaseModel):
    quantity_on_hand: int | None = Field(default=None, ge=0)
    reorder_point: int | None = Field(default=None, ge=0)
    unit_cost: Decimal | None = Field(default=None, ge=0)


class InventoryItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    supplier_id: uuid.UUID
    sku: str
    name: str
    quantity_on_hand: int
    reorder_point: int
    unit_cost: Decimal
    created_at: datetime
    updated_at: datetime


# --- Order ---
class OrderCreate(BaseModel):
    inventory_item_id: uuid.UUID
    quantity: int = Field(gt=0)
    expected_at: datetime | None = None


class OrderUpdate(BaseModel):
    status: str | None = None
    delivered_at: datetime | None = None


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    inventory_item_id: uuid.UUID
    quantity: int
    status: str
    ordered_at: datetime
    expected_at: datetime | None
    delivered_at: datetime | None
    updated_at: datetime
