import { cn } from "../../lib/utils";

type Tone = "neutral" | "cyan" | "amber" | "coral" | "green";

const tones: Record<Tone, string> = {
  neutral: "bg-slate-700 text-fog border-slate-600",
  cyan: "bg-cyan-soft text-cyan border-cyan/30",
  amber: "bg-amber-soft text-amber border-amber/30",
  coral: "bg-coral-soft text-coral border-coral/30",
  green: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
};

export function Badge({ tone = "neutral", children }: { tone?: Tone; children: React.ReactNode }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium font-mono uppercase tracking-wide",
        tones[tone]
      )}
    >
      {children}
    </span>
  );
}

/** Maps a simulation/agent-run status string to a Badge tone, consistently
 * across the whole app (dashboard, history, agent activity, twin workspace). */
export function statusTone(status: string): Tone {
  switch (status) {
    case "completed":
      return "green";
    case "running":
      return "cyan";
    case "failed":
      return "coral";
    case "queued":
    case "pending":
    default:
      return "neutral";
  }
}
