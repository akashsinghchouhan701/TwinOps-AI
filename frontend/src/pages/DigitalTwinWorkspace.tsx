import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { api, getApiErrorMessage } from "../lib/api";
import type { Department, InventoryItem, Order, Page, Supplier } from "../types";

interface TwinData {
  departments: Department[];
  suppliers: Supplier[];
  inventory: InventoryItem[];
  orders: Order[];
}

export function DigitalTwinWorkspace() {
  const [data, setData] = useState<TwinData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [departments, suppliers, inventory, orders] = await Promise.all([
          api.get<Page<Department>>("/departments", { params: { limit: 200 } }),
          api.get<Page<Supplier>>("/suppliers", { params: { limit: 200 } }),
          api.get<Page<InventoryItem>>("/inventory", { params: { limit: 200 } }),
          api.get<Page<Order>>("/orders", { params: { limit: 200 } }),
        ]);
        if (cancelled) return;
        setData({
          departments: departments.data.items,
          suppliers: suppliers.data.items,
          inventory: inventory.data.items,
          orders: orders.data.items,
        });
      } catch (err) {
        if (!cancelled) setError(getApiErrorMessage(err, "Couldn't load the operational snapshot."));
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  const lowStock = data?.inventory.filter((i) => i.quantity_on_hand <= i.reorder_point) ?? [];
  const openOrders = data?.orders.filter((o) => o.status === "pending" || o.status === "delayed") ?? [];

  function inventoryName(id: string) {
    return data?.inventory.find((i) => i.id === id)?.name ?? id.slice(0, 8);
  }

  return (
    <AppShell title="Digital Twin Workspace">
      <p className="text-fog text-sm mb-6 max-w-3xl">
        The live mirror of current operations — the same snapshot{" "}
        <code className="font-mono text-xs text-cyan">simulation_orchestrator.py</code> pulls from
        Postgres before handing it to the agent pipeline. Anything flagged here is exactly what the
        Data Intelligence agent sees.
      </p>

      {error && (
        <div className="mb-6 rounded-md border border-coral/30 bg-coral/10 text-coral text-sm px-4 py-3">
          {error}
        </div>
      )}

      {!data && !error && <p className="text-fog text-sm font-mono">Pulling operational state…</p>}

      {data && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader className="flex items-center justify-between">
              <div>
                <h2 className="font-display font-semibold text-paper">Supplier reliability</h2>
                <p className="text-xs text-fog mt-1">{data.suppliers.length} suppliers on record</p>
              </div>
            </CardHeader>
            <CardBody className="space-y-2 max-h-80 overflow-y-auto">
              {data.suppliers.length === 0 && <p className="text-fog text-sm">No suppliers yet.</p>}
              {data.suppliers
                .slice()
                .sort((a, b) => Number(a.reliability_score) - Number(b.reliability_score))
                .map((s) => (
                  <div
                    key={s.id}
                    className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2"
                  >
                    <div>
                      <p className="text-sm text-paper">{s.name}</p>
                      <p className="text-xs text-fog">{s.avg_lead_time_days}d avg. lead time</p>
                    </div>
                    <Badge tone={Number(s.reliability_score) < 70 ? "coral" : "green"}>
                      {Number(s.reliability_score).toFixed(0)}%
                    </Badge>
                  </div>
                ))}
            </CardBody>
          </Card>

          <Card>
            <CardHeader>
              <h2 className="font-display font-semibold text-paper">Low-stock items</h2>
              <p className="text-xs text-fog mt-1">
                {lowStock.length} of {data.inventory.length} SKUs at or below reorder point
              </p>
            </CardHeader>
            <CardBody className="space-y-2 max-h-80 overflow-y-auto">
              {lowStock.length === 0 && (
                <p className="text-fog text-sm">Nothing below its reorder point right now.</p>
              )}
              {lowStock.map((i) => (
                <div
                  key={i.id}
                  className="flex items-center justify-between rounded-md border border-amber/30 bg-amber-soft px-3 py-2"
                >
                  <div>
                    <p className="text-sm text-paper">{i.name}</p>
                    <p className="text-xs text-fog font-mono">{i.sku}</p>
                  </div>
                  <p className="text-xs text-amber font-mono">
                    {i.quantity_on_hand} / {i.reorder_point}
                  </p>
                </div>
              ))}
            </CardBody>
          </Card>

          <Card>
            <CardHeader>
              <h2 className="font-display font-semibold text-paper">Open orders</h2>
              <p className="text-xs text-fog mt-1">
                {openOrders.length} pending or delayed of {data.orders.length} total
              </p>
            </CardHeader>
            <CardBody className="space-y-2 max-h-80 overflow-y-auto">
              {openOrders.length === 0 && <p className="text-fog text-sm">No open orders.</p>}
              {openOrders.map((o) => (
                <div
                  key={o.id}
                  className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2"
                >
                  <div>
                    <p className="text-sm text-paper">{inventoryName(o.inventory_item_id)}</p>
                    <p className="text-xs text-fog">Qty {o.quantity}</p>
                  </div>
                  <Badge tone={o.status === "delayed" ? "coral" : "neutral"}>{o.status}</Badge>
                </div>
              ))}
            </CardBody>
          </Card>

          <Card>
            <CardHeader>
              <h2 className="font-display font-semibold text-paper">Departments</h2>
              <p className="text-xs text-fog mt-1">{data.departments.length} tracked</p>
            </CardHeader>
            <CardBody className="space-y-2 max-h-80 overflow-y-auto">
              {data.departments.length === 0 && <p className="text-fog text-sm">No departments yet.</p>}
              {data.departments.map((d) => (
                <div
                  key={d.id}
                  className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2"
                >
                  <p className="text-sm text-paper">{d.name}</p>
                  <p className="text-xs text-fog font-mono">
                    headcount target {d.headcount_target}
                  </p>
                </div>
              ))}
            </CardBody>
          </Card>
        </div>
      )}

      <div className="mt-6 flex items-center justify-between rounded-md border border-slate-600 bg-slate-800 px-5 py-4">
        <p className="text-sm text-fog">
          Want to see how a hypothetical change ripples through this snapshot?
        </p>
        <Link to="/simulator">
          <Button variant="secondary" size="sm">
            Open Scenario Simulator
          </Button>
        </Link>
      </div>
    </AppShell>
  );
}
