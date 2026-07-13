import { AppShell } from "../components/layout/AppShell";
import { Card, CardBody } from "../components/ui/Card";

/** Placeholder for Milestone 4 pages not yet built. Honest "not implemented
 * yet" state rather than a broken route — see TASKS.md for what's left. */
export function ComingSoon({ title }: { title: string }) {
  return (
    <AppShell title={title}>
      <Card>
        <CardBody className="py-16 text-center">
          <p className="font-mono text-xs uppercase tracking-wide text-amber mb-2">
            Under construction
          </p>
          <p className="text-fog text-sm">
            {title} hasn't been built yet — it's next up in Milestone 4.
          </p>
        </CardBody>
      </Card>
    </AppShell>
  );
}
