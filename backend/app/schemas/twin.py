import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

SCENARIO_TYPES = (
    "supplier_delay",
    "employee_availability",
    "customer_demand",
    "inventory_level",
    "budget_change",
    "cloud_cost",
    "production_capacity",
    "vendor_performance",
)


# --- Scenario ---
class ScenarioCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    scenario_type: str
    input_parameters: dict[str, Any] = Field(default_factory=dict)


class ScenarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_by: uuid.UUID | None
    name: str
    scenario_type: str
    input_parameters: dict[str, Any]
    created_at: datetime


# --- Simulation ---
class SimulationCreate(BaseModel):
    scenario_id: uuid.UUID


class SimulationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    scenario_id: uuid.UUID
    status: str
    business_impact_summary: str | None
    revenue_impact: Decimal | None
    cost_impact: Decimal | None
    risk_score: Decimal | None
    operational_health: Decimal | None
    recommendations: list[Any]
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime


# --- Agent Run (read-only via API in Milestone 2; written by the agent
# graph itself in Milestone 3) ---
class AgentRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    simulation_id: uuid.UUID
    agent_name: str
    sequence_order: int
    status: str
    confidence: Decimal | None
    latency_ms: int | None
    started_at: datetime | None
    completed_at: datetime | None
