import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  FlaskConical,
  Boxes,
  BarChart3,
  BookOpen,
  Activity,
  History,
  FileText,
  Settings,
} from "lucide-react";
import { cn } from "../../lib/utils";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Executive Dashboard", icon: LayoutDashboard },
  { to: "/simulator", label: "Scenario Simulator", icon: FlaskConical },
  { to: "/twin", label: "Digital Twin", icon: Boxes },
  { to: "/insights", label: "Business Insights", icon: BarChart3 },
  { to: "/knowledge", label: "Knowledge Base", icon: BookOpen },
  { to: "/agent-activity", label: "Agent Activity", icon: Activity },
  { to: "/history", label: "History", icon: History },
  { to: "/reports", label: "Reports", icon: FileText },
  { to: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
  return (
    <aside className="hidden md:flex w-60 shrink-0 flex-col border-r border-slate-600 bg-slate-950">
      <div className="flex items-center gap-2 px-5 h-16 border-b border-slate-600">
        <span className="h-2 w-2 rounded-full bg-cyan animate-nodepulse" />
        <span className="font-display font-semibold tracking-tight text-paper">
          TwinOps<span className="text-cyan"> AI</span>
        </span>
      </div>
      <nav className="flex-1 overflow-y-auto py-4 px-3 space-y-0.5">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                isActive
                  ? "bg-cyan-soft text-cyan"
                  : "text-fog hover:bg-slate-800 hover:text-paper"
              )
            }
          >
            <Icon size={16} strokeWidth={1.75} />
            {label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
