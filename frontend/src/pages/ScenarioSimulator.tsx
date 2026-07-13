import { useEffect, useRef, useState, type FormEvent } from "react";
import { FlaskConical, Play, Loader2 } from "lucide-react";
import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Badge, statusTone } from "../components/ui/Badge";
import { Label, Input, Select, TextArea } from "../components/ui/Field";
import { AGENT_LABELS } from "../components/twin/PipelineSchematic";
import { api, getApiErrorMessage } from "../lib/api";
import {
  AGENT_NAMES,
  SCENARIO_TYPES,
  type AgentRun,
  type Page,
  type Scenario,
  type ScenarioType,
  type Simulation,
} from "../types";

const SCENARIO_TYPE_LABELS: Record<ScenarioType, string> = {
  supplier_delay: "Supplier delay",
  employee_availability: "Employee availability",
  customer_demand: "Customer demand",
  inventory_level: "Inventory level",
  budget_change: "Budget change",
  cloud_cost: "Cloud cost",
  production_capacity: "Production capacity",
  vendor_performance: "Vendor performance",
};

// Polling cadence while a simulation is running. The pipeline runs
// synchronously server-side (see backend/app/api/v1/simulations.py), so the
// creating request itself resolves only once all 7 agents are done — this
// poll is what lets the trace panel update turn-by-turn instead of jumping
// straight to a final state.
const POLL_MS = 1200;

export function ScenarioSimulator() {
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);

  // Create-scenario form state
  const [name, setName] = useState("");
  const [scenarioType, setScenarioType] = useState<ScenarioType>(SCENARIO_TYPES[0]);
  const [paramsText, setParamsText] = useState('{\n  "magnitude": 0.2\n}');
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  // Active run state
  const [activeScenarioId, setActiveScenarioId] = useState<string | null>(null);
  const [simulation, setSimulation] = useState<Simulation | null>(null);
  const [agentRuns, setAgentRuns] = useState<AgentRun[]>([]);
  const [launching, setLaunching] = useState<string | null>(null); // scenario id currently being launched
  const [runError, setRunError] = useState<string | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  async function loadScenarios() {
    try {
      const { data } = await api.get<Page<Scenario>>("/scenarios", { params: { limit: 100 } });
      setScenarios(data.items);
    } catch (err) {
      setLoadError(getApiErrorMessage(err, "Couldn't load scenarios."));
    }
  }

  useEffect(() => {
    loadScenarios();
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, []);

  async function handleCreateScenario(e: FormEvent) {
    e.preventDefault();
    setCreateError(null);

    let input_parameters: Record<string, unknown>;
    try {
      input_parameters = paramsText.trim() ? JSON.parse(paramsText) : {};
    } catch {
      setCreateError("Input parameters must be valid JSON.");
      return;
    }

    setCreating(true);
    try {
      await api.post("/scenarios", { name, scenario_type: scenarioType, input_parameters });
      setName("");
      await loadScenarios();
    } catch (err) {
      setCreateError(getApiErrorMessage(err, "Couldn't create the scenario."));
    } finally {
      setCreating(false);
    }
  }

  function stopPolling() {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }

  async function pollOnce(simulationId: string) {
    try {
      const [simRes, runsRes] = await Promise.all([
        api.get<Simulation>(`/simulations/${simulationId}`),
        api.get<AgentRun[]>(`/simulations/${simulationId}/agent-runs`),
      ]);
      setSimulation(simRes.data);
      setAgentRuns(runsRes.data);
      if (simRes.data.status === "completed" || simRes.data.status === "failed") {
        stopPolling();
      }
    } catch {
      // Transient poll failure — keep trying on the next tick rather than
      // surfacing a scary error for one dropped request.
    }
  }

  async function handleLaunch(scenario: Scenario) {
    setRunError(null);
    setLaunching(scenario.id);
    setActiveScenarioId(scenario.id);
    setSimulation(null);
    setAgentRuns([]);
    stopPolling();

    try {
      const { data: created } = await api.post<Simulation>("/simulations", {
        scenario_id: scenario.id,
      });
      setSimulation(created);

      // Fire the pipeline. This call itself blocks until all 7 agents
      // finish (or one fails) — see run_simulation_endpoint — but we start
      // polling in parallel so the trace panel fills in as rows land.
      pollRef.current = setInterval(() => pollOnce(created.id), POLL_MS);
      const { data: finished } = await api.post<Simulation>(`/simulations/${created.id}/run`);
      setSimulation(finished);
      await pollOnce(created.id);
      stopPolling();
    } catch (err) {
      setRunError(getApiErrorMessage(err, "Couldn't run the simulation."));
      stopPolling();
    } finally {
      setLaunching(null);
    }
  }

  const runsByAgent = new Map(agentRuns.map((r) => [r.agent_name, r]));

  return (
    <AppShell title="Scenario Simulator">
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <Card className="xl:col-span-1">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">New scenario</h2>
            <p className="text-xs text-fog mt-1">
              Define a hypothetical shift in operations for the agents to reason over.
            </p>
          </CardHeader>
          <CardBody>
            <form onSubmit={handleCreateScenario}>
              <Label>Name</Label>
              <Input
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Key supplier delayed 3 weeks"
                className="mb-4"
              />

              <Label>Scenario type</Label>
              <Select
                value={scenarioType}
                onChange={(e) => setScenarioType(e.target.value as ScenarioType)}
                className="mb-4"
              >
                {SCENARIO_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {SCENARIO_TYPE_LABELS[t]}
                  </option>
                ))}
              </Select>

              <Label>Input parameters (JSON)</Label>
              <TextArea
                rows={5}
                value={paramsText}
                onChange={(e) => setParamsText(e.target.value)}
                className="mb-4 font-mono text-xs"
              />

              {createError && (
                <p className="mb-4 text-sm text-coral bg-coral/10 border border-coral/30 rounded-md px-3 py-2">
                  {createError}
                </p>
              )}

              <Button type="submit" disabled={creating} className="w-full">
                {creating ? "Creating…" : "Create scenario"}
              </Button>
            </form>
          </CardBody>
        </Card>

        <Card className="xl:col-span-2">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Scenarios</h2>
            <p className="text-xs text-fog mt-1">Pick one to run through the 7-agent pipeline.</p>
          </CardHeader>
          <CardBody className="space-y-2 max-h-[26rem] overflow-y-auto">
            {loadError && <p className="text-sm text-coral">{loadError}</p>}
            {!loadError && scenarios.length === 0 && (
              <p className="text-fog text-sm">No scenarios yet — create one on the left.</p>
            )}
            {scenarios.map((s) => (
              <div
                key={s.id}
                className={`flex items-center justify-between rounded-md border px-3 py-2.5 ${
                  activeScenarioId === s.id
                    ? "border-cyan/50 bg-cyan-soft"
                    : "border-slate-600 bg-slate-900/60"
                }`}
              >
                <div className="min-w-0">
                  <p className="text-sm text-paper truncate">{s.name}</p>
                  <p className="text-xs text-fog font-mono">
                    {SCENARIO_TYPE_LABELS[s.scenario_type as ScenarioType] ?? s.scenario_type}
                  </p>
                </div>
                <Button
                  size="sm"
                  variant="secondary"
                  disabled={launching !== null}
                  onClick={() => handleLaunch(s)}
                >
                  {launching === s.id ? (
                    <Loader2 size={14} className="animate-spin" />
                  ) : (
                    <Play size={14} />
                  )}
                  Run
                </Button>
              </div>
            ))}
          </CardBody>
        </Card>
      </div>

      {(simulation || runError) && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6 mt-6">
          <Card className="xl:col-span-2">
            <CardHeader className="flex items-center justify-between">
              <div>
                <h2 className="font-display font-semibold text-paper flex items-center gap-2">
                  <FlaskConical size={16} className="text-cyan" /> Agent trace
                </h2>
                <p className="text-xs text-fog mt-1">
                  Live status of each node in the LangGraph pipeline for this run.
                </p>
              </div>
              {simulation && <Badge tone={statusTone(simulation.status)}>{simulation.status}</Badge>}
            </CardHeader>
            <CardBody>
              {runError && (
                <p className="mb-4 text-sm text-coral bg-coral/10 border border-coral/30 rounded-md px-3 py-2">
                  {runError}
                </p>
              )}
              <div className="space-y-2">
                {AGENT_NAMES.map((agent, i) => {
                  const run = runsByAgent.get(agent);
                  const status = run?.status ?? "pending";
                  return (
                    <div
                      key={agent}
                      className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2"
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <span className="text-xs font-mono text-fog w-5">
                          {String(i).padStart(2, "0")}
                        </span>
                        <span className="text-sm text-paper truncate">{AGENT_LABELS[agent]}</span>
                      </div>
                      <div className="flex items-center gap-3">
                        {run?.latency_ms != null && (
                          <span className="text-xs text-fog font-mono">{run.latency_ms}ms</span>
                        )}
                        {run?.confidence != null && (
                          <span className="text-xs text-fog font-mono">
                            {Number(run.confidence).toFixed(0)}% conf.
                          </span>
                        )}
                        <Badge tone={statusTone(status)}>{status}</Badge>
                      </div>
                    </div>
                  );
                })}
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardHeader>
              <h2 className="font-display font-semibold text-paper">Result</h2>
            </CardHeader>
            <CardBody className="space-y-3 text-sm">
              {!simulation || simulation.status === "queued" || simulation.status === "running" ? (
                <p className="text-fog">Waiting for the pipeline to finish…</p>
              ) : simulation.status === "failed" ? (
                <p className="text-coral">
                  {simulation.business_impact_summary ?? "Simulation failed — see agent trace."}
                </p>
              ) : (
                <>
                  {simulation.business_impact_summary && (
                    <p className="text-paper">{simulation.business_impact_summary}</p>
                  )}
                  <div className="grid grid-cols-2 gap-2 font-mono text-xs">
                    <div className="rounded-md border border-slate-600 bg-slate-900/60 p-2">
                      <p className="text-fog">Revenue impact</p>
                      <p className="text-paper text-sm">
                        {simulation.revenue_impact ?? "—"}
                      </p>
                    </div>
                    <div className="rounded-md border border-slate-600 bg-slate-900/60 p-2">
                      <p className="text-fog">Cost impact</p>
                      <p className="text-paper text-sm">{simulation.cost_impact ?? "—"}</p>
                    </div>
                    <div className="rounded-md border border-slate-600 bg-slate-900/60 p-2">
                      <p className="text-fog">Risk score</p>
                      <p className="text-paper text-sm">{simulation.risk_score ?? "—"}</p>
                    </div>
                    <div className="rounded-md border border-slate-600 bg-slate-900/60 p-2">
                      <p className="text-fog">Operational health</p>
                      <p className="text-paper text-sm">
                        {simulation.operational_health ?? "—"}
                      </p>
                    </div>
                  </div>
                  {simulation.recommendations.length > 0 && (
                    <div>
                      <p className="text-xs font-mono uppercase tracking-wide text-fog mb-1.5">
                        Recommendations
                      </p>
                      <ul className="list-disc list-inside space-y-1 text-paper text-sm">
                        {simulation.recommendations.map((r, i) => (
                          <li key={i}>{typeof r === "string" ? r : JSON.stringify(r)}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </>
              )}
            </CardBody>
          </Card>
        </div>
      )}
    </AppShell>
  );
}
