import { LogOut } from "lucide-react";
import { useAuth } from "../../hooks/useAuth";
import { Badge } from "../ui/Badge";

export function TopBar({ title }: { title: string }) {
  const { user, logout } = useAuth();
  return (
    <header className="flex items-center justify-between h-16 px-6 border-b border-slate-600 bg-slate-900/80 backdrop-blur">
      <h1 className="font-display text-lg font-semibold">{title}</h1>
      <div className="flex items-center gap-4">
        {user && <Badge tone="cyan">{user.role}</Badge>}
        <span className="text-sm text-fog">{user?.full_name}</span>
        <button
          onClick={logout}
          className="flex items-center gap-1.5 text-sm text-fog hover:text-coral transition-colors"
        >
          <LogOut size={15} /> Sign out
        </button>
      </div>
    </header>
  );
}
