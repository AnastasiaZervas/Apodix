import { useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";

import { api, type Connection } from "../api";
import { colors, ui } from "../theme";

type Props = { initial: Connection | null; onSaved: (c: Connection) => void; onCancel?: () => void };

export function SettingsScreen({ initial, onSaved, onCancel }: Props) {
  const [baseUrl, setBaseUrl] = useState(initial?.baseUrl ?? "");
  const [token, setToken] = useState(initial?.token ?? "");
  const [state, setState] = useState<{ busy: boolean; message?: string; ok?: boolean }>({ busy: false });

  async function test() {
    setState({ busy: true });
    try {
      const h = await api.health({ baseUrl, token });
      await api.list({ baseUrl, token }); // checks the token too, not only that the server answers
      setState({ busy: false, ok: true, message: `Συνδέθηκε · ${String(h.pipeline.strategy)} · ${String(h.pipeline.model)}` });
    } catch (e) {
      setState({ busy: false, ok: false, message: `Αποτυχία: ${(e as Error).message}` });
    }
  }

  return (
    <View style={ui.screen}>
      <Text style={ui.title}>Σύνδεση με τον server</Text>
      <Text style={ui.label}>Διεύθυνση (μέσω WireGuard)</Text>
      <TextInput style={ui.input} value={baseUrl} onChangeText={setBaseUrl} autoCapitalize="none"
                 autoCorrect={false} keyboardType="url" placeholder="π.χ. http://10.66.0.1:8000"
                 placeholderTextColor={colors.muted} />
      <Text style={ui.label}>Κλειδί πρόσβασης (APODIX_API_TOKEN)</Text>
      <TextInput style={ui.input} value={token} onChangeText={setToken} autoCapitalize="none"
                 autoCorrect={false} secureTextEntry />
      <View style={styles.row}>
        <Pressable style={ui.secondary} onPress={test} disabled={state.busy}>
          <Text style={ui.secondaryText}>Έλεγχος</Text>
        </Pressable>
        <Pressable style={ui.primary} onPress={() => onSaved({ baseUrl: baseUrl.trim(), token: token.trim() })}
                   disabled={!baseUrl || !token}>
          <Text style={ui.primaryText}>Αποθήκευση</Text>
        </Pressable>
      </View>
      {state.busy && <ActivityIndicator color={colors.accent} />}
      {state.message && <Text style={{ color: state.ok ? colors.ok : colors.warn }}>{state.message}</Text>}
      {onCancel && (
        <Pressable onPress={onCancel}><Text style={ui.link}>Πίσω</Text></Pressable>
      )}
    </View>
  );
}

const styles = StyleSheet.create({ row: { flexDirection: "row", gap: 12, marginVertical: 16 } });
