import { useEffect, useState } from "react";
import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Badge, statusTone } from "../components/ui/Badge";
import { api, getApiErrorMessage } from "../lib/api";
import type { Page, Scenario, Simulation } from "../types";

export function HistoryPage() {
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [simulations, setSimulations] = useState<Simulation[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [s, sim] = await Promise.all([
          api.get<Page<Scenario>>("/scenarios", { params: { limit: 200 } }),
          api.get<Page<Simulation>>("/simulations", { params: { limit: 200 } }),
        ]);
        setScenarios(s.data.items);
        setSimulations(sim.data.items);
      } catch (err) {
        setError(getApiErrorMessage(err, "Couldn't load history."));
      } finally {
        setLoaded(true);
      }
    }
    load();
  }, []);

  function scenarioName(id: string) {
    return scenarios.find((s) => s.id === id)?.name ?? id.slice(0, 8);
  }

  return (
    <AppShell title="History">
      {error && (
        <div className="mb-6 rounded-md border border-coral/30 bg-coral/10 text-coral text-sm px-4 py-3">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Scenarios</h2>
            <p className="text-xs text-fog mt-1">{scenarios.length} created</p>
          </CardHeader>
          <CardBody className="space-y-2 max-h-[32rem] overflow-y-auto">
            {loaded && scenarios.length === 0 && !error && (
              <p className="text-fog text-sm">No scenarios yet.</p>
            )}
            {[...scenarios]
              .sort((a, b) => b.created_at.localeCompare(a.created_at))
              .map((s) => (
                <div
                  key={s.id}
                  className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2.5"
                >
                  <div className="min-w-0">
                    <p className="text-sm text-paper truncate">{s.name}</p>
                    <p className="text-xs text-fog font-mono">
                      {new Date(s.created_at).toLocaleString()}
                    </p>
                  </div>
                  <Badge tone="neutral">{s.scenario_type}</Badge>
                </div>
              ))}
          </CardBody>
        </Card>

        <Card>
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Simulation runs</h2>
            <p className="text-xs text-fog mt-1">{simulations.length} recorded</p>
          </CardHeader>
          <CardBody className="space-y-2 max-h-[32rem] overflow-y-auto">
            {loaded && simulations.length === 0 && !error && (
              <p className="text-fog text-sm">No simulations yet.</p>
            )}
            {[...simulations]
              .sort((a, b) => b.created_at.localeCompare(a.created_at))
              .map((sim) => (
                <div
                  key={sim.id}
                  className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2.5"
                >
                  <div className="min-w-0">
                    <p className="text-sm text-paper truncate">{scenarioName(sim.scenario_id)}</p>
                    <p className="text-xs text-fog font-mono">
                      {new Date(sim.created_at).toLocaleString()}
                      {sim.risk_score !== null ? ` · risk ${sim.risk_score}` : ""}
                    </p>
                  </div>
                  <Badge tone={statusTone(sim.status)}>{sim.status}</Badge>
                </div>
              ))}
          </CardBody>
        </Card>
      </div>
    </AppShell>
  );
}
