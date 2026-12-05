import { MonitorCog, Moon, Sun } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";

export function initializeTheme() {
  const stored = localStorage.getItem("theme");
  document.documentElement.classList.toggle(
    "dark",
    stored === "dark" ||
      (stored !== "light" &&
        matchMedia("(prefers-color-scheme: dark)").matches),
  );
}

export function ThemeButton() {
  const [dark, setDark] = useState(() =>
    document.documentElement.classList.contains("dark"),
  );
  return (
    <Button
      aria-label={dark ? "Use light theme" : "Use dark theme"}
      title={dark ? "Use light theme" : "Use dark theme"}
      variant="ghost"
      className="size-10 px-0"
      onClick={() => {
        document.documentElement.classList.toggle("dark", !dark);
        localStorage.setItem("theme", dark ? "light" : "dark");
        setDark(!dark);
      }}
    >
      {dark ? <Sun size={18} /> : <Moon size={18} />}
    </Button>
  );
}

export function BrandMark() {
  return (
    <span className="inline-grid size-9 shrink-0 place-items-center rounded-lg bg-primary text-primary-foreground">
      <MonitorCog size={19} aria-hidden="true" />
    </span>
  );
}
