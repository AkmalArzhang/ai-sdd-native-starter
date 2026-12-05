import {
  createFileRoute,
  Link,
  Outlet,
  redirect,
} from "@tanstack/react-router";
import { FileText, LayoutDashboard, LogOut, UserRound } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";

export const Route = createFileRoute("/_authenticated")({
  beforeLoad: ({ context }) => {
    if (!context.signedIn) throw redirect({ to: "/sign-in" });
  },
  component: WorkspaceLayout,
});

const routes = [
  { to: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { to: "/notes", label: "Notes", icon: FileText },
  { to: "/settings", label: "Profile", icon: UserRound },
] as const;

function WorkspaceLayout() {
  const { signOut } = Route.useRouteContext();
  const [signOutError, setSignOutError] = useState(false);
  return (
    <div className="mx-auto grid max-w-6xl gap-6 px-4 py-6 sm:px-8 md:grid-cols-[11rem_minmax(0,1fr)] md:gap-10">
      <aside>
        <nav
          aria-label="Workspace"
          className="flex flex-wrap gap-1 md:flex-col"
        >
          {routes.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              className="flex min-h-10 items-center gap-2 rounded-md px-3 text-sm font-medium hover:bg-accent"
              activeProps={{ className: "bg-accent text-primary" }}
            >
              <Icon size={16} aria-hidden="true" /> {label}
            </Link>
          ))}
          <Button
            variant="ghost"
            className="justify-start px-3"
            onClick={() => {
              setSignOutError(false);
              void signOut?.().catch(() => setSignOutError(true));
            }}
          >
            <LogOut size={16} aria-hidden="true" /> Sign out
          </Button>
        </nav>
        {signOutError && (
          <p role="alert" className="mt-2 text-sm text-destructive">
            Sign-out failed. Try again.
          </p>
        )}
      </aside>
      <main id="main-content" className="min-w-0">
        <Outlet />
      </main>
    </div>
  );
}
