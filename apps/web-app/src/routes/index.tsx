import { useQuery } from "@tanstack/react-query";
import { createFileRoute, Link } from "@tanstack/react-router";
import {
  ArrowUpRight,
  Database,
  FileText,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { apiDocsUrl } from "@/lib/api/client";
import { readinessQuery } from "@/lib/api/queries";

export const Route = createFileRoute("/")({ component: Home });

const features = [
  {
    icon: ShieldCheck,
    title: "Clerk authentication",
    description: "Sign in and manage your application profile.",
  },
  {
    icon: FileText,
    title: "Private notes",
    description: "Create, edit, and delete notes stored in MongoDB.",
  },
  {
    icon: Sparkles,
    title: "AI summaries",
    description:
      "Use a configured model to turn a note into a summary and themes.",
  },
];

function Home() {
  const { api, signedIn } = Route.useRouteContext();
  const status = useQuery(readinessQuery(api));
  return (
    <main id="main-content" className="mx-auto max-w-6xl px-4 sm:px-8">
      <section className="grid items-center gap-10 py-14 sm:py-20 md:grid-cols-[1.3fr_1fr] md:gap-14 lg:py-28">
        <div>
          <p className="mb-5 font-mono text-xs font-semibold tracking-widest text-primary uppercase">
            Full-stack starter
          </p>
          <h1 className="text-5xl leading-[0.98] font-bold tracking-[-0.07em] sm:text-7xl lg:text-8xl">
            Build from here.
          </h1>
          <p className="mt-6 max-w-lg text-base leading-relaxed text-muted-foreground sm:text-lg">
            A typed FastAPI backend, a React workspace, and an optional Expo
            app. Start with private notes, then build what your project needs.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              className={buttonVariants()}
              to={signedIn ? "/dashboard" : "/sign-in"}
            >
              {signedIn ? "Open workspace" : "Sign in"}{" "}
              <ArrowUpRight size={16} />
            </Link>
            <a
              className={buttonVariants({ variant: "outline" })}
              href={apiDocsUrl}
            >
              API docs <ArrowUpRight size={16} />
            </a>
          </div>
        </div>
        <div className="dot-grid rounded-2xl border border-border bg-muted p-5 sm:p-8">
          <div className="overflow-hidden rounded-xl border border-border bg-card shadow-sm">
            <div className="flex items-center justify-between gap-3 border-b border-border px-5 py-4">
              <span className="text-sm font-semibold">Service status</span>
              <Database size={17} className="text-primary" aria-hidden="true" />
            </div>
            <div className="px-5 py-6">
              <p
                className="flex items-center gap-2 text-base font-semibold"
                role="status"
              >
                <span
                  className={`size-2 rounded-full ${status.isSuccess ? "bg-primary" : status.isError ? "bg-destructive" : "bg-muted-foreground"}`}
                />
                {status.isPending
                  ? "Checking readiness"
                  : status.isSuccess
                    ? "API and database online"
                    : "Readiness check failed"}
              </p>
              <p className="mt-3 font-mono text-xs text-muted-foreground">
                GET /api/v1/ready
              </p>
              {status.isError && (
                <button
                  type="button"
                  className="mt-3 text-sm font-medium text-primary underline"
                  onClick={() => void status.refetch()}
                >
                  Retry
                </button>
              )}
            </div>
          </div>
        </div>
      </section>
      <section
        aria-label="Included features"
        className="mb-16 grid divide-y divide-border border-y border-border sm:grid-cols-3 sm:divide-x sm:divide-y-0"
      >
        {features.map(({ icon: Icon, title, description }) => (
          <article key={title} className="py-6 sm:px-6 sm:first:pl-0">
            <Icon size={20} className="text-primary" aria-hidden="true" />
            <h2 className="mt-4 text-base font-semibold">{title}</h2>
            <p className="mt-1 text-sm leading-relaxed text-muted-foreground">
              {description}
            </p>
          </article>
        ))}
      </section>
    </main>
  );
}
