import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { errorMessage } from "@/lib/api/client";
import { profileQuery } from "@/lib/api/queries";

export const Route = createFileRoute("/_authenticated/settings")({
  component: Settings,
});

function Settings() {
  const { api } = Route.useRouteContext();
  const profile = useQuery(profileQuery(api));
  return (
    <section className="max-w-3xl">
      <h1 className="text-3xl font-bold tracking-tight">Profile</h1>
      {profile.isPending && (
        <p className="mt-4" role="status">
          Loading your profile…
        </p>
      )}
      {profile.isError && (
        <p className="mt-4 text-destructive" role="alert">
          {errorMessage(profile.error, "Could not load your profile.")}
        </p>
      )}
      {profile.data && (
        <dl className="mt-6 grid gap-5 rounded-xl border border-border bg-card p-6 sm:grid-cols-3">
          <div>
            <dt className="text-sm text-muted-foreground">Name</dt>
            <dd className="mt-1 break-words font-medium">
              {profile.data.name || "—"}
            </dd>
          </div>
          <div>
            <dt className="text-sm text-muted-foreground">Email</dt>
            <dd className="mt-1 break-words font-medium">
              {profile.data.email || "—"}
            </dd>
          </div>
          <div>
            <dt className="text-sm text-muted-foreground">Role</dt>
            <dd className="mt-1 font-medium capitalize">{profile.data.role}</dd>
          </div>
        </dl>
      )}
    </section>
  );
}
