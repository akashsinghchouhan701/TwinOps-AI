-- =========================================================
-- TwinOps AI — Core Database Schema
-- PostgreSQL 15+
-- =========================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =========================================================
-- 1. IDENTITY & AUTH
-- =========================================================

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email           VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name       VARCHAR(255) NOT NULL,
    role            VARCHAR(50) NOT NULL DEFAULT 'analyst'
                        CHECK (role IN ('admin', 'executive', 'analyst', 'viewer')),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- NOTE: no explicit index on `email` — the UNIQUE constraint above already
-- creates one implicitly; a duplicate index just doubles write cost.
CREATE INDEX idx_users_role ON users (role);

-- =========================================================
-- 2. ORGANIZATIONAL STRUCTURE
-- =========================================================

-- NOTE: department-level budget figures live exclusively in the `budgets`
-- table (allocated/spent per fiscal_period) so there is a single source of
-- truth. A `departments.budget` scalar column was removed to avoid two
-- disagreeing numbers for the same concept.
CREATE TABLE departments (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            VARCHAR(150) NOT NULL UNIQUE,
    headcount_target INTEGER NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE employees (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    department_id   UUID NOT NULL REFERENCES departments(id) ON DELETE RESTRICT,
    full_name       VARCHAR(255) NOT NULL,
    title           VARCHAR(150) NOT NULL,
    availability_pct NUMERIC(5,2) NOT NULL DEFAULT 100 CHECK (availability_pct BETWEEN 0 AND 100),
    hourly_cost     NUMERIC(10,2) NOT NULL DEFAULT 0,
    hired_at        DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_employees_department ON employees (department_id);

CREATE TABLE projects (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    department_id   UUID NOT NULL REFERENCES departments(id) ON DELETE RESTRICT,
    name            VARCHAR(255) NOT NULL,
    status          VARCHAR(50) NOT NULL DEFAULT 'active'
                        CHECK (status IN ('planned', 'active', 'on_hold', 'completed', 'cancelled')),
    budget          NUMERIC(14,2) NOT NULL DEFAULT 0,
    start_date      DATE NOT NULL DEFAULT CURRENT_DATE,
    end_date        DATE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE INDEX idx_projects_department ON projects (department_id);
CREATE INDEX idx_projects_status ON projects (status);

-- =========================================================
-- 3. SUPPLY CHAIN & INVENTORY
-- =========================================================

CREATE TABLE suppliers (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name                VARCHAR(255) NOT NULL,
    reliability_score   NUMERIC(5,2) NOT NULL DEFAULT 90 CHECK (reliability_score BETWEEN 0 AND 100),
    avg_lead_time_days  INTEGER NOT NULL DEFAULT 7,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE inventory_items (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    supplier_id     UUID NOT NULL REFERENCES suppliers(id) ON DELETE RESTRICT,
    sku             VARCHAR(100) NOT NULL UNIQUE,
    name            VARCHAR(255) NOT NULL,
    quantity_on_hand INTEGER NOT NULL DEFAULT 0 CHECK (quantity_on_hand >= 0),
    reorder_point   INTEGER NOT NULL DEFAULT 0,
    unit_cost       NUMERIC(10,2) NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- NOTE: no explicit index on `sku` — UNIQUE constraint already indexes it.
CREATE INDEX idx_inventory_supplier ON inventory_items (supplier_id);

CREATE TABLE orders (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    inventory_item_id UUID NOT NULL REFERENCES inventory_items(id) ON DELETE RESTRICT,
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    status          VARCHAR(50) NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'shipped', 'delivered', 'delayed', 'cancelled')),
    ordered_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    expected_at     TIMESTAMPTZ,
    delivered_at    TIMESTAMPTZ,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_orders_item ON orders (inventory_item_id);
CREATE INDEX idx_orders_status ON orders (status);

-- =========================================================
-- 4. FINANCE & KPIs
-- =========================================================

CREATE TABLE budgets (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    department_id   UUID NOT NULL REFERENCES departments(id) ON DELETE CASCADE,
    fiscal_period   VARCHAR(20) NOT NULL,   -- e.g. '2026-Q3'
    allocated       NUMERIC(14,2) NOT NULL DEFAULT 0,
    spent           NUMERIC(14,2) NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (department_id, fiscal_period)
);

CREATE TABLE revenue_records (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period          DATE NOT NULL,
    amount          NUMERIC(14,2) NOT NULL,
    segment         VARCHAR(150),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_revenue_period ON revenue_records (period);

CREATE TABLE cloud_usage (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period          DATE NOT NULL,
    provider        VARCHAR(50) NOT NULL,
    cost            NUMERIC(12,2) NOT NULL,
    usage_units     NUMERIC(14,2) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE business_kpis (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period          DATE NOT NULL,
    kpi_name        VARCHAR(150) NOT NULL,
    kpi_value       NUMERIC(14,4) NOT NULL,
    unit            VARCHAR(50),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (period, kpi_name)
);

-- NOTE: no explicit index on (period, kpi_name) — UNIQUE constraint above
-- already covers that composite lookup.

-- =========================================================
-- 5. DIGITAL TWIN — SCENARIOS & SIMULATIONS
-- =========================================================

CREATE TABLE scenarios (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    -- created_by is nullable by design: ON DELETE SET NULL requires it, so a
    -- scenario/simulation history survives the deletion of the user who
    -- created it (audit trail is preserved even after account removal).
    created_by      UUID REFERENCES users(id) ON DELETE SET NULL,
    name            VARCHAR(255) NOT NULL,
    scenario_type   VARCHAR(50) NOT NULL
                        CHECK (scenario_type IN (
                            'supplier_delay', 'employee_availability', 'customer_demand',
                            'inventory_level', 'budget_change', 'cloud_cost',
                            'production_capacity', 'vendor_performance'
                        )),
    input_parameters JSONB NOT NULL DEFAULT '{}',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_scenarios_type ON scenarios (scenario_type);
CREATE INDEX idx_scenarios_created_by ON scenarios (created_by);
CREATE INDEX idx_scenarios_params_gin ON scenarios USING GIN (input_parameters);

CREATE TABLE simulations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    scenario_id     UUID NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    status          VARCHAR(50) NOT NULL DEFAULT 'queued'
                        CHECK (status IN ('queued', 'running', 'completed', 'failed')),
    business_impact_summary TEXT,
    revenue_impact  NUMERIC(14,2),
    cost_impact     NUMERIC(14,2),
    risk_score      NUMERIC(5,2) CHECK (risk_score BETWEEN 0 AND 100),
    operational_health NUMERIC(5,2) CHECK (operational_health BETWEEN 0 AND 100),
    recommendations JSONB DEFAULT '[]',
    started_at      TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_simulations_scenario ON simulations (scenario_id);
CREATE INDEX idx_simulations_status ON simulations (status);
CREATE INDEX idx_simulations_created ON simulations (created_at DESC);

-- =========================================================
-- 6. MULTI-AGENT SYSTEM — EXECUTION TRACES
-- =========================================================

CREATE TABLE agent_runs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    simulation_id   UUID NOT NULL REFERENCES simulations(id) ON DELETE CASCADE,
    agent_name      VARCHAR(100) NOT NULL
                        CHECK (agent_name IN (
                            'planner', 'data_intelligence', 'knowledge', 'simulation',
                            'risk_assessment', 'optimization', 'executive_report'
                        )),
    sequence_order  INTEGER NOT NULL,
    status          VARCHAR(50) NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'running', 'completed', 'failed')),
    input_state     JSONB,
    output_state    JSONB,
    confidence      NUMERIC(5,2) CHECK (confidence BETWEEN 0 AND 100),
    latency_ms      INTEGER,
    started_at      TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_agent_runs_simulation ON agent_runs (simulation_id);
CREATE INDEX idx_agent_runs_agent_name ON agent_runs (agent_name);
CREATE INDEX idx_agent_runs_sequence ON agent_runs (simulation_id, sequence_order);

-- =========================================================
-- 7. RAG — KNOWLEDGE BASE DOCUMENTS
-- =========================================================

CREATE TABLE knowledge_documents (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    uploaded_by     UUID REFERENCES users(id) ON DELETE SET NULL,
    title           VARCHAR(255) NOT NULL,
    doc_type        VARCHAR(50) NOT NULL
                        CHECK (doc_type IN ('sop', 'policy', 'contract', 'report', 'meeting_notes', 'other')),
    source_path     TEXT NOT NULL,
    chroma_collection VARCHAR(150) NOT NULL DEFAULT 'twinops_knowledge',
    chunk_count     INTEGER NOT NULL DEFAULT 0,
    ingested_at     TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_knowledge_doc_type ON knowledge_documents (doc_type);

-- =========================================================
-- 8. REPORTS
-- =========================================================

CREATE TABLE reports (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    simulation_id   UUID REFERENCES simulations(id) ON DELETE SET NULL,
    generated_by    UUID REFERENCES users(id) ON DELETE SET NULL,
    title           VARCHAR(255) NOT NULL,
    file_path       TEXT,
    format          VARCHAR(20) NOT NULL DEFAULT 'pdf' CHECK (format IN ('pdf', 'pptx')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_reports_simulation ON reports (simulation_id);

-- =========================================================
-- 9. AUDIT LOG (generic, append-only)
-- =========================================================

CREATE TABLE audit_logs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    actor_id        UUID REFERENCES users(id) ON DELETE SET NULL,
    action          VARCHAR(100) NOT NULL,          -- e.g. 'simulation.create'
    entity_type     VARCHAR(100) NOT NULL,           -- e.g. 'simulation'
    entity_id       UUID,
    metadata        JSONB DEFAULT '{}',
    ip_address      INET,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_audit_actor ON audit_logs (actor_id);
CREATE INDEX idx_audit_entity ON audit_logs (entity_type, entity_id);
CREATE INDEX idx_audit_created ON audit_logs (created_at DESC);

-- =========================================================
-- 10. UPDATED_AT TRIGGER
-- =========================================================

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_budgets_updated_at
    BEFORE UPDATE ON budgets
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_inventory_items_updated_at
    BEFORE UPDATE ON inventory_items
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_orders_updated_at
    BEFORE UPDATE ON orders
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_simulations_updated_at
    BEFORE UPDATE ON simulations
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_agent_runs_updated_at
    BEFORE UPDATE ON agent_runs
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
