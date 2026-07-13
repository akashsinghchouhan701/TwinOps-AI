// Mirrors backend/app/schemas/*.py exactly. Keep in sync when the API changes.

export type Role = "admin" | "executive" | "analyst" | "viewer";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
  expires_in_minutes: number;
}

export const SCENARIO_TYPES = [
  "supplier_delay",
  "employee_availability",
  "customer_demand",
  "inventory_level",
  "budget_change",
  "cloud_cost",
  "production_capacity",
  "vendor_performance",
] as const;
export type ScenarioType = (typeof SCENARIO_TYPES)[number];

export interface Scenario {
  id: string;
  created_by: string | null;
  name: string;
  scenario_type: ScenarioType;
  input_parameters: Record<string, unknown>;
  created_at: string;
}

export type SimulationStatus = "queued" | "running" | "completed" | "failed";

export interface Simulation {
  id: string;
  scenario_id: string;
  status: SimulationStatus;
  business_impact_summary: string | null;
  revenue_impact: number | null;
  cost_impact: number | null;
  risk_score: number | null;
  operational_health: number | null;
  recommendations: unknown[];
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export const AGENT_NAMES = [
  "planner",
  "data_intelligence",
  "knowledge",
  "simulation",
  "risk_assessment",
  "optimization",
  "executive_report",
] as const;
export type AgentName = (typeof AGENT_NAMES)[number];

export type AgentRunStatus = "pending" | "running" | "completed" | "failed";

export interface AgentRun {
  id: string;
  simulation_id: string;
  agent_name: AgentName;
  sequence_order: number;
  status: AgentRunStatus;
  confidence: number | null;
  latency_ms: number | null;
  started_at: string | null;
  completed_at: string | null;
}

export interface Page<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}

// --- Core operational entities (mirrors backend/app/schemas/{core,finance,supply_chain,knowledge}.py) ---
export interface Department {
  id: string;
  name: string;
  headcount_target: number;
  created_at: string;
}

export interface Supplier {
  id: string;
  name: string;
  reliability_score: number;
  avg_lead_time_days: number;
  created_at: string;
}

export interface InventoryItem {
  id: string;
  supplier_id: string;
  sku: string;
  name: string;
  quantity_on_hand: number;
  reorder_point: number;
  unit_cost: number;
  created_at: string;
  updated_at: string;
}

export interface Order {
  id: string;
  inventory_item_id: string;
  quantity: number;
  status: "pending" | "delayed" | "fulfilled" | "cancelled" | string;
  ordered_at: string;
  expected_at: string | null;
  delivered_at: string | null;
  updated_at: string;
}

export interface Budget {
  id: string;
  department_id: string;
  allocated: number;
  spent: number;
  fiscal_period: string;
  created_at: string;
  updated_at: string;
}

export interface BusinessKPI {
  id: string;
  kpi_name: string;
  kpi_value: number;
  unit: string | null;
  period: string;
  created_at: string;
}

export interface RevenueRecord {
  id: string;
  period: string;
  amount: number;
  segment: string | null;
  created_at: string;
}

export interface CloudUsage {
  id: string;
  period: string;
  provider: string;
  cost: number;
  usage_units: number;
  created_at: string;
}

export interface KnowledgeDocument {
  id: string;
  uploaded_by: string | null;
  title: string;
  doc_type: string;
  source_path: string;
  chroma_collection: string;
  chunk_count: number;
  ingested_at: string | null;
  created_at: string;
}

export interface Report {
  id: string;
  simulation_id: string | null;
  generated_by: string | null;
  title: string;
  file_path: string | null;
  format: string;
  created_at: string;
}

// --- Write payloads used by the pages that create records ---
export interface ScenarioCreatePayload {
  name: string;
  scenario_type: ScenarioType;
  input_parameters: Record<string, unknown>;
}

export interface SimulationCreatePayload {
  scenario_id: string;
}

export interface KnowledgeDocumentCreatePayload {
  title: string;
  doc_type: string;
  source_path: string;
}

export interface ReportCreatePayload {
  simulation_id?: string | null;
  title: string;
  format?: string;
}
