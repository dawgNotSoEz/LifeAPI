import React, { useState, useEffect } from "react";
import {
  AppState,
  NativeModules,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  Pressable,
  View,
} from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";

type Status = {
  exclusions: string;
  access: boolean;
  enabled: boolean;
  paired: boolean;
  pending: number;
  gaps: number;
  duration: number;
};
type Telemetry = {
  refresh(): Promise<Status>;
  enable(on: boolean, exclusions: string): Promise<Status>;
  access(): void;
  scrollAccess(): void;
  connect(url: string, password: string, rotate: boolean): Promise<Status>;
  sync(): Promise<Status>;
};
const telemetry = NativeModules.LifeTelemetry as Telemetry;
function Button({
  text,
  onPress,
  disabled = false,
}: {
  text: string;
  onPress: () => void;
  disabled?: boolean;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      disabled={disabled}
      onPress={onPress}
      style={[styles.button, disabled && styles.disabled]}
    >
      <Text style={styles.action}>{text}</Text>
    </Pressable>
  );
}
export default function App() {
  const [status, setStatus] = useState<Status>(),
    [message, setMessage] = useState(""),
    [password, setPassword] = useState(""),
    [excluded, setExcluded] = useState<string>(),
    [url, setUrl] = useState(""),
    [busy, setBusy] = useState(false);
  async function run(work: () => Promise<Status>, note = "") {
    setBusy(true);
    setMessage("");
    try {
      setStatus(await work());
      setMessage(note);
    } catch {
      setMessage(
        "Action failed. Check Usage Access, the HTTPS address and account details."
      );
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    const refresh = () => {
      run(() => telemetry.refresh());
    };
    refresh();
    const listener = AppState.addEventListener("change", (state) => {
      if (state === "active") refresh();
      else setPassword("");
    });
    return () => listener.remove();
  }, []);
  const minutes = Math.floor((status?.duration ?? 0) / 60000);
  function connect(rotate: boolean) {
    const secret = password;
    setPassword("");
    run(
      () => telemetry.connect(url.trim(), secret, rotate),
      "Paired. Sync is queued."
    );
  }
  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.page}>
        <ScrollView
          contentContainerStyle={styles.content}
          keyboardShouldPersistTaps="handled"
        >
          <Text style={styles.label}>LIFEAPI / ANDROID</Text>
          <Text style={styles.heading}>Today</Text>
          <View style={styles.panel}>
            <Text style={styles.label}>
              {status?.enabled ? "TRACKING" : "PAUSED"}
            </Text>
            <Text style={styles.total}>
              {status
                ? Math.floor(minutes / 60) + "h " + (minutes % 60) + "m"
                : "—"}
            </Text>
            <Text style={styles.copy}>
              Completed app sessions on this phone
            </Text>
            <Text style={styles.copy}>
              {status?.pending ?? "—"} pending uploads · {status?.gaps ?? "—"}{" "}
              recorded gaps
            </Text>
          </View>
          <Text style={styles.title}>Activity access</Text>
          <Text style={styles.copy}>
            LifeAPI reads app names, time intervals and screen changes after you
            start tracking. History stays on this phone until you pair it.
            Pausing skips the open interval.
          </Text>
          {!status?.access && (
            <Button
              text="Open Usage Access settings"
              onPress={() => telemetry.access()}
            />
          )}
          {!status?.enabled && (
            <>
              <Text style={styles.copy}>
                Exclude apps by package ID, separated by commas.
              </Text>
              <TextInput
                style={styles.field}
                accessibilityLabel="Excluded package IDs"
                autoCorrect={false}
                autoCapitalize="none"
                placeholder="com.example.private"
                placeholderTextColor="#9baabb"
                value={excluded ?? status?.exclusions ?? ""}
                onChangeText={setExcluded}
              />
            </>
          )}
          <Button
            disabled={busy || !status?.access}
            text={status?.enabled ? "Pause tracking" : "Start tracking"}
            onPress={() =>
              run(() =>
                telemetry.enable(
                  !status?.enabled,
                  excluded ?? status?.exclusions ?? ""
                )
              )
            }
          />
          <Text style={styles.copy}>
            Optional scroll counts group scroll events by app each minute. When
            paired, counts sync to your server. No screen contents are read.
            Turn this off in Accessibility settings anytime.
          </Text>
          <Button
            text="Optional scroll settings"
            onPress={() => telemetry.scrollAccess()}
          />
          <Button
            text="Refresh summary"
            disabled={busy}
            onPress={() => run(() => telemetry.refresh())}
          />
          <Text style={styles.title}>
            {status?.paired ? "Device paired" : "Connect to LifeAPI"}
          </Text>
          {status?.paired ? (
            <Button
              text="Sync now"
              disabled={busy || !status.enabled}
              onPress={() =>
                run(
                  () => telemetry.sync(),
                  "Sync queued. Refresh to check pending uploads."
                )
              }
            />
          ) : (
            <>
              <Text style={styles.copy}>
                Use your own trusted HTTPS address ending in /api/v1. Your
                password is used once. Rotate only to replace an existing device
                credential.
              </Text>
              <TextInput
                style={styles.field}
                accessibilityLabel="API address"
                autoCapitalize="none"
                autoCorrect={false}
                placeholder="HTTPS API address"
                placeholderTextColor="#9baabb"
                value={url}
                onChangeText={setUrl}
              />
              <TextInput
                style={styles.field}
                accessibilityLabel="Owner password"
                secureTextEntry
                autoCapitalize="none"
                placeholder="Owner password"
                placeholderTextColor="#9baabb"
                value={password}
                onChangeText={setPassword}
              />
              <Button
                text="Pair phone"
                disabled={
                  busy ||
                  !status?.enabled ||
                  !password ||
                  !url.startsWith("https://")
                }
                onPress={() => connect(false)}
              />
              <Button
                text="Rotate existing credential"
                disabled={
                  busy ||
                  !status?.enabled ||
                  !password ||
                  !url.startsWith("https://")
                }
                onPress={() => connect(true)}
              />
            </>
          )}
          <Text accessibilityLiveRegion="polite" style={styles.copy}>
            {message}
          </Text>
        </ScrollView>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}
const styles = StyleSheet.create({
  page: { flex: 1, backgroundColor: "#0c1016" },
  content: { padding: 22, gap: 14 },
  heading: { fontSize: 35, fontWeight: "700", color: "white" },
  panel: { backgroundColor: "#182b30", padding: 20, borderRadius: 22, gap: 8 },
  label: {
    fontSize: 12,
    fontWeight: "700",
    letterSpacing: 1.4,
    color: "#76e2c1",
  },
  total: { fontSize: 46, fontWeight: "600", color: "white" },
  copy: { fontSize: 15, lineHeight: 23, color: "#bcc7d4" },
  title: { fontWeight: "600", color: "white", fontSize: 21, marginTop: 12 },
  button: {
    padding: 14,
    borderRadius: 12,
    backgroundColor: "#76e2c1",
    alignItems: "center",
  },
  action: { fontWeight: "600", fontSize: 16, color: "#0c2323" },
  field: {
    borderWidth: 1,
    borderColor: "#384659",
    color: "white",
    borderRadius: 10,
    padding: 13,
  },
  disabled: { opacity: 0.45 },
});
