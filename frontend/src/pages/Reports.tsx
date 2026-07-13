import { useEffect, useState, type FormEvent } from "react";
import { FileText } from "lucide-react";
import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Label, Input, Select } from "../components/ui/Field";
import { api, getApiErrorMessage } from "../lib/api";
import type { Page, Report, Simulation } from "../types";

const FORMATS = ["pdf", "html", "markdown"];

export function Reports() {
  const [reports, setReports] = useState<Report[]>([]);
  const [simulations, setSimulations] = useState<Simulation[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loaded, setLoaded] = useState(false);

  const [title, setTitle] = useState("");
  const [simulationId, setSimulationId] = useState("");
  const [format, setFormat] = useState(FORMATS[0]);
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  async function load() {
    try {
      const [r, sim] = await Promise.all([
        api.get<Page<Report>>("/reports", { params: { limit: 100 } }),
        api.get<Page<Simulation>>("/simulations", {
          params: { limit: 100 },
        }),
      ]);
      setReports(r.data.items);
      const completed = sim.data.items.filter((s) => s.status === "completed");
      setSimulations(completed);
      if (completed.length > 0) setSimulationId(completed[0].id);
    } catch (err) {
      setError(getApiErrorMessage(err, "Couldn't load reports."));
    } finally {
      setLoaded(true);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    setCreateError(null);
    setCreating(true);
    try {
      await api.post("/reports", {
        title,
        format,
        simulation_id: simulationId || null,
      });
      setTitle("");
      await load();
    } catch (err) {
      setCreateError(getApiErrorMessage(err, "Couldn't create the report."));
    } finally {
      setCreating(false);
    }
  }

  return (
    <AppShell title="Reports">
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <Card className="xl:col-span-1">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Generate report</h2>
            <p className="text-xs text-fog mt-1">
              Attach a completed simulation to summarize its findings.
            </p>
          </CardHeader>
          <CardBody>
            <form onSubmit={handleCreate}>
              <Label>Title</Label>
              <Input
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Q3 supplier risk summary"
                className="mb-4"
              />

              <Label>Simulation (optional)</Label>
              <Select
                value={simulationId}
                onChange={(e) => setSimulationId(e.target.value)}
                className="mb-4"
              >
                <option value="">— none —</option>
                {simulations.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.id.slice(0, 8)} · risk {s.risk_score ?? "—"}
                  </option>
                ))}
              </Select>
              {simulations.length === 0 && (
                <p className="text-xs text-fog -mt-3 mb-4">
                  No completed simulations yet — reports can still be created without one.
                </p>
              )}

              <Label>Format</Label>
              <Select value={format} onChange={(e) => setFormat(e.target.value)} className="mb-4">
                {FORMATS.map((f) => (
                  <option key={f} value={f}>
                    {f.toUpperCase()}
                  </option>
                ))}
              </Select>

              {createError && (
                <p className="mb-4 text-sm text-coral bg-coral/10 border border-coral/30 rounded-md px-3 py-2">
                  {createError}
                </p>
              )}

              <Button type="submit" disabled={creating} className="w-full">
                {creating ? "Generating…" : "Generate report"}
              </Button>
            </form>
          </CardBody>
        </Card>

        <Card className="xl:col-span-2">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper flex items-center gap-2">
              <FileText size={16} className="text-cyan" /> Generated reports
            </h2>
            <p className="text-xs text-fog mt-1">{reports.length} on record</p>
          </CardHeader>
          <CardBody className="space-y-2 max-h-[28rem] overflow-y-auto">
            {error && <p className="text-sm text-coral">{error}</p>}
            {loaded && !error && reports.length === 0 && (
              <p className="text-fog text-sm">No reports generated yet.</p>
            )}
            {[...reports]
              .sort((a, b) => b.created_at.localeCompare(a.created_at))
              .map((r) => (
                <div
                  key={r.id}
                  className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2.5"
                >
                  <div className="min-w-0">
                    <p className="text-sm text-paper truncate">{r.title}</p>
                    <p className="text-xs text-fog font-mono">
                      {new Date(r.created_at).toLocaleString()}
                    </p>
                  </div>
                  <span className="text-xs font-mono uppercase text-fog shrink-0">{r.format}</span>
                </div>
              ))}
          </CardBody>
        </Card>
      </div>
    </AppShell>
  );
}
