import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Building2,
  Truck,
  PackageX,
  Clock3,
  Wallet,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";
import { AppShell } from "../components/layout/AppShell";
import { StatCard } from "../components/dashboard/StatCard";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Badge, statusTone } from "../components/ui/Badge";
import { api } from "../lib/api";
import type {
  Page,
  Department,
  Supplier,
  InventoryItem,
  Order,
  Budget,
  BusinessKPI,
  Simulation,
} from "../types";

interface DashboardData {
  departmentCount: number;
  avgReliability: number;
  lowStockCount: number;
  delayedOrders: number;
  pendingOrders: number;
  totalAllocated: number;
  totalSpent: number;
  recentKpis: BusinessKPI[];
  recentSimulations: Simulation[];
}

export function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const [departments, suppliers, inventory, orders, budgets, kpis, simulations] =
          await Promise.all([
            api.get<Page<Department>>("/departments", { params: { limit: 1 } }),
            api.get<Page<Supplier>>("/suppliers", { params: { limit: 200 } }),
            api.get<Page<InventoryItem>>("/inventory", { params: { limit: 200 } }),
            api.get<Page<Order>>("/orders", { params: { limit: 200 } }),
            api.get<Page<Budget>>("/budgets", { params: { limit: 200 } }),
            api.get<Page<BusinessKPI>>("/kpis", { params: { limit: 10 } }),
            api.get<Page<Simulation>>("/simulations", { params: { limit: 5 } }),
          ]);

        if (cancelled) return;

        const supplierItems = suppliers.data.items;
        const avgReliability = supplierItems.length
          ? supplierItems.reduce((sum, s) => sum + Number(s.reliability_score), 0) /
            supplierItems.length
          : 0;

        const lowStockCount = inventory.data.items.filter(
          (i) => i.quantity_on_hand <= i.reorder_point
        ).length;

        const delayedOrders = orders.data.items.filter((o) => o.status === "delayed").length;
        const pendingOrders = orders.data.items.filter((o) => o.status === "pending").length;

        const totalAllocated = budgets.data.items.reduce(
          (sum, b) => sum + Number(b.allocated),
          0
        );
        const totalSpent = budgets.data.items.reduce((sum, b) => sum + Number(b.spent), 0);

        setData({
          departmentCount: departments.data.total,
          avgReliability,
          lowStockCount,
          delayedOrders,
          pendingOrders,
          totalAllocated,
          totalSpent,
          recentKpis: kpis.data.items,
          recentSimulations: simulations.data.items,
        });
      } catch {
        if (!cancelled) setError("Couldn't load live operational data from the backend.");
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <AppShell title="Executive Dashboard">
      {error && (
        <div className="mb-6 rounded-md border border-coral/30 bg-coral/10 text-coral text-sm px-4 py-3">
          {error} Make sure the backend is running and reachable at the configured API URL.
        </div>
      )}

      {!data && !error && (
        <p className="text-fog text-sm font-mono">Pulling live operational snapshot…</p>
      )}

      {data && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">
            <StatCard
              label="Departments"
              value={String(data.departmentCount)}
              icon={Building2}
              tone="cyan"
            />
            <StatCard
              label="Avg. Supplier Reliability"
              value={`${data.avgReliability.toFixed(0)}%`}
              icon={Truck}
              tone={data.avgReliability < 70 ? "coral" : "cyan"}
            />
            <StatCard
              label="Low-Stock Items"
              value={String(data.lowStockCount)}
              icon={PackageX}
              tone={data.lowStockCount > 0 ? "amber" : "neutral"}
            />
            <StatCard
              label="Delayed Orders"
              value={String(data.delayedOrders)}
              hint={`${data.pendingOrders} pending`}
              icon={Clock3}
              tone={data.delayedOrders > 0 ? "coral" : "neutral"}
            />
            <StatCard
              label="Budget Utilization"
              value={
                data.totalAllocated > 0
                  ? `${((data.totalSpent / data.totalAllocated) * 100).toFixed(0)}%`
                  : "—"
              }
              hint={`$${data.totalSpent.toLocaleString()} / $${data.totalAllocated.toLocaleString()}`}
              icon={Wallet}
              tone="amber"
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card className="lg:col-span-2">
              <CardHeader>
                <h2 className="font-display font-semibold text-paper">Recent KPIs</h2>
                <p className="text-xs text-fog mt-1">
                  Latest business KPI readings, most recent period first.
                </p>
              </CardHeader>
              <CardBody className="h-72">
                {data.recentKpis.length === 0 ? (
                  <p className="text-fog text-sm">
                    No KPI records yet — ingest KPI data to populate this chart.
                  </p>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.recentKpis}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#2B3648" />
                      <XAxis dataKey="kpi_name" stroke="#8A94A6" fontSize={11} />
                      <YAxis stroke="#8A94A6" fontSize={11} />
                      <Tooltip
                        contentStyle={{
                          background: "#161D2B",
                          border: "1px solid #2B3648",
                          borderRadius: 8,
                          color: "#EDEFF4",
                        }}
                      />
                      <Bar dataKey="kpi_value" fill="#4FD1C5" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </CardBody>
            </Card>

            <Card>
              <CardHeader>
                <h2 className="font-display font-semibold text-paper">Recent Simulations</h2>
                <p className="text-xs text-fog mt-1">Latest digital-twin runs.</p>
              </CardHeader>
              <CardBody className="space-y-3">
                {data.recentSimulations.length === 0 ? (
                  <p className="text-fog text-sm">
                    No simulations yet.{" "}
                    <Link to="/simulator" className="text-cyan hover:underline">
                      Run your first scenario
                    </Link>
                    .
                  </p>
                ) : (
                  data.recentSimulations.map((sim) => (
                    <div
                      key={sim.id}
                      className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2"
                    >
                      <div className="min-w-0">
                        <p className="text-sm text-paper truncate font-mono">
                          {sim.id.slice(0, 8)}
                        </p>
                        {sim.risk_score !== null && (
                          <p className="text-xs text-fog">Risk score: {sim.risk_score}</p>
                        )}
                      </div>
                      <Badge tone={statusTone(sim.status)}>{sim.status}</Badge>
                    </div>
                  ))
                )}
              </CardBody>
            </Card>
          </div>
        </div>
      )}
    </AppShell>
  );
}
