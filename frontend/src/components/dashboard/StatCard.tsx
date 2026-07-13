import type { LucideIcon } from "lucide-react";
import { Card, CardBody } from "../ui/Card";
import { cn } from "../../lib/utils";

interface StatCardProps {
  label: string;
  value: string;
  icon: LucideIcon;
  tone?: "cyan" | "amber" | "coral" | "neutral";
  hint?: string;
}

const toneClasses = {
  cyan: "text-cyan bg-cyan-soft",
  amber: "text-amber bg-amber-soft",
  coral: "text-coral bg-coral-soft",
  neutral: "text-fog bg-slate-700",
};

export function StatCard({ label, value, icon: Icon, tone = "cyan", hint }: StatCardProps) {
  return (
    <Card>
      <CardBody className="flex items-start justify-between">
        <div>
          <p className="text-xs font-mono uppercase tracking-wide text-fog mb-2">{label}</p>
          <p className="font-display text-3xl font-semibold text-paper">{value}</p>
          {hint && <p className="text-xs text-fog mt-1">{hint}</p>}
        </div>
        <div className={cn("rounded-md p-2", toneClasses[tone])}>
          <Icon size={18} />
        </div>
      </CardBody>
    </Card>
  );
}
