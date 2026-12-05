import { SignIn, SignUp } from "@clerk/react";
import { Link } from "@tanstack/react-router";
import { publishableKey } from "@/lib/auth";

export function AuthPage({ mode }: { mode: "sign-in" | "sign-up" }) {
  const signIn = mode === "sign-in";
  return (
    <main
      id="main-content"
      className="mx-auto flex max-w-xl flex-col items-center px-5 py-16"
    >
      {publishableKey ? (
        signIn ? (
          <SignIn
            routing="hash"
            signUpUrl="/sign-up"
            fallbackRedirectUrl="/dashboard"
          />
        ) : (
          <SignUp
            routing="hash"
            signInUrl="/sign-in"
            fallbackRedirectUrl="/dashboard"
          />
        )
      ) : (
        <section className="rounded-xl border border-border bg-card p-8">
          <h1 className="text-2xl font-semibold">
            Connect Clerk to {signIn ? "sign in" : "sign up"}
          </h1>
          <p className="mt-3 text-sm text-muted-foreground">
            Set the Clerk keys in the frontend and backend env files, then
            restart local development.
          </p>
          <Link
            className="mt-5 inline-block font-medium text-primary underline"
            to="/"
          >
            Back to home
          </Link>
        </section>
      )}
    </main>
  );
}
