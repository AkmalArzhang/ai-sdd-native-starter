import { ClerkProvider, useAuth, useClerk } from "@clerk/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { createRouter, RouterProvider } from "@tanstack/react-router";
import { StrictMode, useState } from "react";
import { createRoot } from "react-dom/client";
import { ApiError, createApiClient, type GetToken } from "@/lib/api/client";
import { publishableKey } from "@/lib/auth";
import { initializeTheme } from "@/providers/theme";
import { routeTree } from "./routeTree.gen";
import "./styles/index.css";

export type RouterContext = {
  api: ReturnType<typeof createApiClient>;
  signedIn: boolean;
  signOut?: () => Promise<void>;
};

function createAppRouter(context: RouterContext) {
  return createRouter({ routeTree, context, defaultPreload: "intent" });
}

declare module "@tanstack/react-router" {
  interface Register {
    router: ReturnType<typeof createAppRouter>;
  }
}

function RouterSession({
  signedIn,
  getToken,
  signOut,
}: {
  signedIn: boolean;
  getToken?: GetToken;
  signOut?: () => Promise<void>;
}) {
  const [context] = useState<RouterContext>(() => ({
    api: createApiClient(getToken),
    signedIn,
    signOut,
  }));
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 15_000,
            retry: (attempt, error) =>
              attempt < 1 && !(error instanceof ApiError && error.status < 500),
          },
        },
      }),
  );
  const [router] = useState(() => createAppRouter(context));

  return (
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  );
}

function ClerkSession() {
  const auth = useAuth();
  const { signOut } = useClerk();
  if (!auth.isLoaded)
    return (
      <main className="p-8" role="status">
        Loading session…
      </main>
    );
  return (
    <RouterSession
      key={auth.isSignedIn ? auth.sessionId : "guest"}
      signedIn={auth.isSignedIn}
      getToken={auth.isSignedIn ? auth.getToken : undefined}
      signOut={() => signOut({ redirectUrl: "/" })}
    />
  );
}

function App() {
  if (!publishableKey) return <RouterSession signedIn={false} />;
  return (
    <ClerkProvider
      publishableKey={publishableKey}
      signInUrl="/sign-in"
      signUpUrl="/sign-up"
    >
      <ClerkSession />
    </ClerkProvider>
  );
}

initializeTheme();
const root = document.getElementById("root");
if (!root) throw new Error("Missing root element.");
createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
