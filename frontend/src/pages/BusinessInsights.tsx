import { useEffect, useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { api, getApiErrorMessage } from "../lib/api";
import type { BusinessKPI, CloudUsage, Page, RevenueRecord } from "../types";

const chartTooltipStyle = {
  background: "#161D2B",
  border: "1px solid #2B3648",
  borderRadius: 8,
  color: "#EDEFF4",
};

export function BusinessInsights() {
  const [kpis, setKpis] = useState<BusinessKPI[] | null>(null);
  const [revenue, setRevenue] = useState<RevenueRecord[] | null>(null);
  const [cloudUsage, setCloudUsage] = useState<CloudUsage[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [k, r, c] = await Promise.all([
          api.get<Page<BusinessKPI>>("/kpis", { params: { limit: 100 } }),
          api.get<Page<RevenueRecord>>("/revenue", { params: { limit: 100 } }),
          api.get<Page<CloudUsage>>("/cloud-usage", { params: { limit: 100 } }),
        ]);
        if (cancelled) return;
        setKpis([...k.data.items].sort((a, b) => a.period.localeCompare(b.period)));
        setRevenue([...r.data.items].sort((a, b) => a.period.localeCompare(b.period)));
        setCloudUsage([...c.data.items].sort((a, b) => a.period.localeCompare(b.period)));
      } catch (err) {
        if (!cancelled) setError(getApiErrorMessage(err, "Couldn't load business insights."));
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  const loading = kpis === null && !error;

  return (
    <AppShell title="Business Insights">
      {error && (
        <div className="mb-6 rounded-md border border-coral/30 bg-coral/10 text-coral text-sm px-4 py-3">
          {error}
        </div>
      )}
      {loading && <p className="text-fog text-sm font-mono">Loading trends…</p>}

      {!loading && !error && (
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <h2 className="font-display font-semibold text-paper">KPI trend</h2>
              <p className="text-xs text-fog mt-1">All recorded KPI readings by period.</p>
            </CardHeader>
            <CardBody className="h-72">
              {kpis && kpis.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={kpis}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#2B3648" />
                    <XAxis dataKey="period" stroke="#8A94A6" fontSize={11} />
                    <YAxis stroke="#8A94A6" fontSize={11} />
                    <Tooltip contentStyle={chartTooltipStyle} />
                    <Line type="monotone" dataKey="kpi_value" stroke="#4FD1C5" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-fog text-sm">No KPI records yet.</p>
              )}
            </CardBody>
          </Card>

          <Card>
            <CardHeader>
              <h2 className="font-display font-semibold text-paper">Revenue by period</h2>
              <p className="text-xs text-fog mt-1">Recorded revenue, across all segments.</p>
            </CardHeader>
            <CardBody className="h-72">
              {revenue && revenue.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={revenue}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#2B3648" />
                    <XAxis dataKey="period" stroke="#8A94A6" fontSize={11} />
                    <YAxis stroke="#8A94A6" fontSize={11} />
                    <Tooltip contentStyle={chartTooltipStyle} />
                    <Bar dataKey="amount" fill="#F2A73B" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-fog text-sm">No revenue records yet.</p>
              )}
            </CardBody>
          </Card>

          <Card className="xl:col-span-2">
            <CardHeader>
              <h2 className="font-display font-semibold text-paper">Cloud cost by provider</h2>
              <p className="text-xs text-fog mt-1">Cost per period, split by cloud provider.</p>
            </CardHeader>
            <CardBody className="h-72">
              {cloudUsage && cloudUsage.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={cloudUsage}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#2B3648" />
                    <XAxis dataKey="period" stroke="#8A94A6" fontSize={11} />
                    <YAxis stroke="#8A94A6" fontSize={11} />
                    <Tooltip contentStyle={chartTooltipStyle} />
                    <Legend wrapperStyle={{ fontSize: 12, color: "#8A94A6" }} />
                    <Line type="monotone" dataKey="cost" name="Cost ($)" stroke="#E8604C" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-fog text-sm">No cloud usage records yet.</p>
              )}
            </CardBody>
          </Card>
        </div>
      )}
    </AppShell>
  );
}
