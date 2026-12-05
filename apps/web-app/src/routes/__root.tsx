import {
  createRootRouteWithContext,
  Link,
  Outlet,
} from "@tanstack/react-router";
import type { RouterContext } from "@/main";
import { BrandMark, ThemeButton } from "@/providers/theme";

export const Route = createRootRouteWithContext<RouterContext>()({
  component: RootLayout,
  notFoundComponent: () => (
    <main className="mx-auto max-w-5xl px-6 py-16">
      <h1 className="text-3xl font-semibold">Page not found</h1>
      <Link className="mt-4 inline-block text-primary underline" to="/">
        Back to home
      </Link>
    </main>
  ),
});

function RootLayout() {
  return (
    <>
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:z-10 focus:bg-card focus:p-3"
      >
        Skip to content
      </a>
      <header className="border-b border-border bg-background">
        <div className="mx-auto flex h-18 max-w-6xl items-center justify-between gap-2 px-4 sm:px-8">
          <Link
            to="/"
            className="flex items-center gap-2 font-semibold tracking-tight"
          >
            <BrandMark /> AI Native Starter
          </Link>
          <ThemeButton />
        </div>
      </header>
      <Outlet />
    </>
  );
}
