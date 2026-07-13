import { useEffect, useState } from "react";
import { Activity } from "lucide-react";
import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Badge, statusTone } from "../components/ui/Badge";
import { AGENT_LABELS } from "../components/twin/PipelineSchematic";
import { api, getApiErrorMessage } from "../lib/api";
import { AGENT_NAMES, type AgentRun, type Page, type Simulation } from "../types";

export function AgentActivity() {
  const [simulations, setSimulations] = useState<Simulation[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [runs, setRuns] = useState<AgentRun[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [runsError, setRunsError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const { data } = await api.get<Page<Simulation>>("/simulations", { params: { limit: 50 } });
        setSimulations(data.items);
        if (data.items.length > 0) setSelected(data.items[0].id);
      } catch (err) {
        setError(getApiErrorMessage(err, "Couldn't load simulations."));
      }
    }
    load();
  }, []);

  useEffect(() => {
    if (!selected) return;
    let cancelled = false;
    async function loadRuns() {
      setRunsError(null);
      try {
        const { data } = await api.get<AgentRun[]>(`/simulations/${selected}/agent-runs`);
        if (!cancelled) setRuns(data);
      } catch (err) {
        if (!cancelled) setRunsError(getApiErrorMessage(err, "Couldn't load the agent trace."));
      }
    }
    loadRuns();
    return () => {
      cancelled = true;
    };
  }, [selected]);

  const runsByAgent = new Map(runs.map((r) => [r.agent_name, r]));
  const selectedSim = simulations.find((s) => s.id === selected) ?? null;

  return (
    <AppShell title="Agent Activity">
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <Card className="xl:col-span-1">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Simulations</h2>
            <p className="text-xs text-fog mt-1">Select one to inspect its agent trace.</p>
          </CardHeader>
          <CardBody className="space-y-2 max-h-[32rem] overflow-y-auto">
            {error && <p className="text-sm text-coral">{error}</p>}
            {!error && simulations.length === 0 && (
              <p className="text-fog text-sm">No simulations have been run yet.</p>
            )}
            {simulations.map((s) => (
              <button
                key={s.id}
                onClick={() => setSelected(s.id)}
                className={`w-full flex items-center justify-between rounded-md border px-3 py-2 text-left transition-colors ${
                  selected === s.id
                    ? "border-cyan/50 bg-cyan-soft"
                    : "border-slate-600 bg-slate-900/60 hover:bg-slate-800"
                }`}
              >
                <span className="text-sm text-paper font-mono truncate">{s.id.slice(0, 8)}</span>
                <Badge tone={statusTone(s.status)}>{s.status}</Badge>
              </button>
            ))}
          </CardBody>
        </Card>

        <Card className="xl:col-span-2">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper flex items-center gap-2">
              <Activity size={16} className="text-cyan" /> Agent trace
            </h2>
            <p className="text-xs text-fog mt-1">
              {selectedSim ? `Simulation ${selectedSim.id.slice(0, 8)}` : "No simulation selected"}
            </p>
          </CardHeader>
          <CardBody className="space-y-2">
            {runsError && <p className="text-sm text-coral">{runsError}</p>}
            {!selected && <p className="text-fog text-sm">Pick a simulation on the left.</p>}
            {selected &&
              AGENT_NAMES.map((agent, i) => {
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
          </CardBody>
        </Card>
      </div>
    </AppShell>
  );
}
