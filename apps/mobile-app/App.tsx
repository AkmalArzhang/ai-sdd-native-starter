import type { paths } from "@api-contract";
import { StatusBar } from "expo-status-bar";
import { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, useColorScheme, View } from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";

type Readiness = paths["/api/v1/ready"]["get"]["responses"][200]["content"]["application/json"];

const apiOrigin = process.env.EXPO_PUBLIC_API_URL?.replace(/\/+$/, "");
type Connection = "checking" | "online" | "offline" | "unconfigured";

function HealthScreen() {
  const dark = useColorScheme() === "dark";
  const [connection, setConnection] = useState<Connection>(apiOrigin ? "checking" : "unconfigured");
  const [attempt, setAttempt] = useState(0);

  const retry = useCallback(() => setAttempt((count) => count + 1), []);

  useEffect(() => {
    if (!apiOrigin) return;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 6000);
    let active = true;
    setConnection("checking");

    void (async () => {
      try {
        const response = await fetch(`${apiOrigin}/api/v1/ready`, { signal: controller.signal });
        if (!response.ok) throw new Error("Readiness request failed.");
        const health: Partial<Readiness> | null = await response.json();
        if (active) setConnection(health?.status === "ok" ? "online" : "offline");
      } catch {
        if (active) setConnection("offline");
      } finally {
        clearTimeout(timeout);
      }
    })();

    return () => {
      active = false;
      clearTimeout(timeout);
      controller.abort();
    };
  }, [attempt]);

  const background = dark ? "#131a15" : "#f8f9f4";
  const text = dark ? "#edf3e9" : "#151d16";
  const muted = dark ? "#b2c2b5" : "#526154";
  const primary = dark ? "#a0d9ab" : "#215a3e";
  const status = {
    checking: "Checking readiness",
    online: "API and database online",
    offline: "Readiness check failed",
    unconfigured: "API URL required",
  }[connection];

  return (
    <SafeAreaView style={[styles.screen, { backgroundColor: background }]}>
      <StatusBar style={dark ? "light" : "dark"} />
      <View style={styles.content}>
        <Text style={[styles.title, { color: text }]} accessibilityRole="header">AI Native Starter</Text>
        <Text style={[styles.description, { color: muted }]}>Expo and React Native</Text>
        <View style={[styles.card, { backgroundColor: dark ? "#1b251d" : "#fff", borderColor: dark ? "#3b4a3e" : "#dbe2d7" }]}>
          <View style={styles.statusRow}>
            {connection === "checking" && <ActivityIndicator color={primary} />}
            <Text accessibilityLiveRegion="polite" style={[styles.status, { color: text }]}>{status}</Text>
          </View>
          <Text style={[styles.description, { color: muted }]}>
            {apiOrigin ? "GET /api/v1/ready" : "Set EXPO_PUBLIC_API_URL in the mobile env file and restart Expo."}
          </Text>
          {apiOrigin && connection !== "checking" && (
            <Pressable accessibilityRole="button" style={styles.button} onPress={retry}>
              <Text style={[styles.buttonLabel, { color: primary }]}>Check again</Text>
            </Pressable>
          )}
        </View>
      </View>
    </SafeAreaView>
  );
}

export default function App() {
  return <SafeAreaProvider><HealthScreen /></SafeAreaProvider>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, justifyContent: "center", paddingHorizontal: 24 },
  content: { maxWidth: 460, width: "100%", alignSelf: "center", gap: 8 },
  title: { fontSize: 34, fontWeight: "700", letterSpacing: -1 },
  description: { fontSize: 15, lineHeight: 22 },
  card: { marginTop: 20, padding: 20, borderWidth: 1, borderRadius: 16, gap: 8 },
  statusRow: { flexDirection: "row", alignItems: "center", gap: 8 },
  status: { flexShrink: 1, fontSize: 17, fontWeight: "600" },
  button: { alignSelf: "flex-start", paddingVertical: 12, minHeight: 44, justifyContent: "center" },
  buttonLabel: { fontSize: 15, fontWeight: "600" },
});
