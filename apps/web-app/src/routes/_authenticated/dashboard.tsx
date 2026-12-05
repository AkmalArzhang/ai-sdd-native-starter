import { useQuery } from "@tanstack/react-query";
import { createFileRoute, Link } from "@tanstack/react-router";
import { ArrowRight } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { errorMessage } from "@/lib/api/client";
import { profileQuery } from "@/lib/api/queries";

export const Route = createFileRoute("/_authenticated/dashboard")({
  component: Dashboard,
});

function Dashboard() {
  const { api } = Route.useRouteContext();
  const profile = useQuery(profileQuery(api));
  return (
    <section className="max-w-3xl">
      <h1 className="text-3xl font-bold tracking-tight">Overview</h1>
      <div className="mt-6 rounded-xl border border-border bg-card p-6">
        {profile.isPending && <p role="status">Loading your profile…</p>}
        {profile.isError && (
          <p role="alert" className="text-destructive">
            {errorMessage(profile.error, "Could not load your profile.")}
          </p>
        )}
        {profile.data && (
          <h2 className="text-xl font-semibold">
            {profile.data.name ? `Welcome, ${profile.data.name}` : "Welcome"}
          </h2>
        )}
        <p className="mt-2 text-sm text-muted-foreground">
          Create a note or open an existing one to generate a summary.
        </p>
        <Link to="/notes" className={`mt-5 ${buttonVariants()}`}>
          Open notes <ArrowRight size={16} />
        </Link>
      </div>
    </section>
  );
}
