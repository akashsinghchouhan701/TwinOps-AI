import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { useAuth } from "../hooks/useAuth";

export function Settings() {
  const { user, logout } = useAuth();

  return (
    <AppShell title="Settings">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 max-w-3xl">
        <Card>
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Account</h2>
            <p className="text-xs text-fog mt-1">From your active session (`/auth/me`).</p>
          </CardHeader>
          <CardBody className="space-y-3 text-sm">
            <div className="flex items-center justify-between">
              <span className="text-fog">Name</span>
              <span className="text-paper">{user?.full_name}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-fog">Email</span>
              <span className="text-paper">{user?.email}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-fog">Role</span>
              <Badge tone="cyan">{user?.role}</Badge>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-fog">Status</span>
              <Badge tone={user?.is_active ? "green" : "coral"}>
                {user?.is_active ? "active" : "inactive"}
              </Badge>
            </div>
          </CardBody>
        </Card>

        <Card>
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Session</h2>
            <p className="text-xs text-fog mt-1">
              Editable profile/preferences (password change, notification settings, etc.) aren't
              wired up yet — the backend doesn't expose a user-update endpoint. This page shows
              what's real rather than a form that goes nowhere.
            </p>
          </CardHeader>
          <CardBody>
            <Button variant="danger" onClick={logout} className="w-full">
              Sign out
            </Button>
          </CardBody>
        </Card>
      </div>
    </AppShell>
  );
}
