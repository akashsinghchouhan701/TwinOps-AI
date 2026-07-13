import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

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

AGENT_NAMES = (
    "planner",
    "data_intelligence",
    "knowledge",
    "simulation",
    "risk_assessment",
    "optimization",
    "executive_report",
)


class Scenario(Base):
    __tablename__ = "scenarios"
    __table_args__ = (
        CheckConstraint(f"scenario_type IN {SCENARIO_TYPES}", name="ck_scenarios_type"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    scenario_type: Mapped[str] = mapped_column(String(50), nullable=False)
    input_parameters: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    simulations: Mapped[list["Simulation"]] = relationship(back_populates="scenario")


class Simulation(Base):
    __tablename__ = "simulations"
    __table_args__ = (
        CheckConstraint("status IN ('queued','running','completed','failed')", name="ck_simulations_status"),
        CheckConstraint("risk_score BETWEEN 0 AND 100", name="ck_simulations_risk_score"),
        CheckConstraint("operational_health BETWEEN 0 AND 100", name="ck_simulations_op_health"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scenario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(50), default="queued")
    business_impact_summary: Mapped[str | None] = mapped_column(nullable=True)
    revenue_impact: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    cost_impact: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    risk_score: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    operational_health: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    recommendations: Mapped[list] = mapped_column(JSONB, default=list)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    scenario: Mapped["Scenario"] = relationship(back_populates="simulations")
    agent_runs: Mapped[list["AgentRun"]] = relationship(back_populates="simulation")


class AgentRun(Base):
    __tablename__ = "agent_runs"
    __table_args__ = (
        CheckConstraint(f"agent_name IN {AGENT_NAMES}", name="ck_agent_runs_name"),
        CheckConstraint("status IN ('pending','running','completed','failed')", name="ck_agent_runs_status"),
        CheckConstraint("confidence BETWEEN 0 AND 100", name="ck_agent_runs_confidence"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    simulation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("simulations.id", ondelete="CASCADE"), nullable=False
    )
    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    sequence_order: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    input_state: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    output_state: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    simulation: Mapped["Simulation"] = relationship(back_populates="agent_runs")
