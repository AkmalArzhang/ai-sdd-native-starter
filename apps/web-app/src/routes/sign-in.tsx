import { createFileRoute, redirect } from "@tanstack/react-router";
import { AuthPage } from "@/components/layouts/auth-page";

export const Route = createFileRoute("/sign-in")({
  beforeLoad: ({ context }) => {
    if (context.signedIn) throw redirect({ to: "/dashboard" });
  },
  component: () => <AuthPage mode="sign-in" />,
});
